# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Bloki `resource_link` wyniku `danaco_vm_catalog`: wykaz maszyn (`danaco://programs/vms`), skill puli, skill wspólny i `vms.json`,
tekst wyniku bez zmian oraz wyłączenie odnośników zmienną `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS`. Serwer w osobnym procesie na katalogu próbnym."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(TESTS.parent))

import test_prompts as prompts_tests  # noqa: E402

POOLS = {
    "linux": {"system": "Debian 13", "slots": 2, "skill": "linux-machine", "description": "Linux."},
    "design-studio-graphics": {"system": "Debian 13", "slots": 1, "skill": "vm-design-studio", "profiles": ["gimp"],
                               "description": "Grafika."},
    "design-studio-3d": {"system": "Debian 13", "slots": 1, "skill": "vm-design-studio", "profiles": ["blender"], "description": "Modele 3D."},
    "design-studio-video": {"system": "Debian 13", "slots": 1, "skill": "vm-design-studio", "profiles": ["kdenlive"], "description": "Wideo."},
}
GROUPS = {"design-studio": ["design-studio-graphics", "design-studio-3d", "design-studio-video"]}
SKILLS = ("linux-machine", "vm-design-studio", "common-machines")


def links_of(reply: dict) -> list[dict]:
    return [block for block in reply["result"]["content"] if block["type"] == "resource_link"]


class VmCatalogLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = self.root / "catalog"
        prompts_tests.write_json(self.catalog / "registry" / "all.json", {"tools": prompts_tests.TOOLS})
        prompts_tests.write_json(self.catalog / "categories.json", prompts_tests.CATEGORIES)
        prompts_tests.write_json(self.catalog / "vms.json", {"command": "danaco-vm", "common_skill": "common-machines",
                                                              "queue": ["nexus"], "vms": POOLS, "groups": GROUPS})
        for name in SKILLS:
            path = self.catalog / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"---\nname: {name}\ndescription: opis {name}\n---\nSkill maszyny {name}.\n", encoding="utf-8")
        (self.root / "exchange").mkdir()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.root / "exchange"), HOME=str(self.root), TMPDIR=str(self.root))
        for variable in ("DANACO_ASSIGNMENT", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS", "DANACO_CODE_CLI_TOOLS_CORE_RESOURCES"):
            self.env.pop(variable, None)
        self.clients: list[prompts_tests.Client] = []

    def tearDown(self) -> None:
        for client in self.clients:
            client.close()
        self.tmp.cleanup()

    def start(self, **env: str) -> prompts_tests.Client:
        client = prompts_tests.Client(dict(self.env, **env))
        self.clients.append(client)
        return client

    def call(self, client: prompts_tests.Client, arguments: dict) -> dict:
        return client.request("tools/call", {"name": "danaco_vm_catalog", "arguments": arguments})

    def test_listing_has_single_vms_link(self):
        reply = self.call(self.start(), {})
        links = links_of(reply)
        self.assertEqual(reply["result"]["content"][0]["type"], "text")
        self.assertEqual([(b["uri"], b["description"]) for b in links], [("danaco://programs/vms", "wykaz maszyn wirtualnych")])
        self.assertEqual(reply["result"]["content"][1], links[0])

    def test_pool_links_follow_skill_common_and_definition(self):
        client = self.start()
        reply = self.call(client, {"pool": "linux", "include_skill": False})
        links = links_of(reply)
        self.assertEqual([b["uri"] for b in links], [
            "danaco://programs/skill/linux-machine", "danaco://programs/skill/common-machines",
            (self.catalog / "vms.json").as_uri()])
        self.assertEqual([b["description"] for b in links], ["skill puli linux", "skill wspólny maszyn wirtualnych", "definicja pul"])
        self.assertNotIn("SKILL:", reply["result"]["content"][0]["text"])
        with_skill = self.call(client, {"pool": "linux"})
        self.assertEqual(links_of(with_skill), links, "odnośniki nie zależą od include_skill")
        self.assertTrue(with_skill["result"]["content"][0]["text"].startswith(reply["result"]["content"][0]["text"]))
        read = client.request("resources/read", {"uri": links[0]["uri"]})["result"]["contents"][0]["text"]
        self.assertIn("Skill maszyny linux-machine.", read)

    def test_design_studio_links_cover_every_pool_skill(self):
        reply = self.call(self.start(), {"pool": "design-studio"})
        uris = [b["uri"] for b in links_of(reply)]
        self.assertGreaterEqual(len(uris), 3)
        self.assertEqual(uris, ["danaco://programs/skill/vm-design-studio", "danaco://programs/skill/common-machines",
                                (self.catalog / "vms.json").as_uri()])
        self.assertEqual(len(uris), len(set(uris)), "skill wspólny trzech pul występuje raz")

    def test_resources_disabled_use_file_links(self):
        reply = self.call(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0"), {"pool": "linux", "include_skill": False})
        self.assertEqual([b["uri"] for b in links_of(reply)], [
            (self.catalog / "skills" / "linux-machine" / "SKILL.md").as_uri(),
            (self.catalog / "skills" / "common-machines" / "SKILL.md").as_uri(), (self.catalog / "vms.json").as_uri()])
        self.assertEqual(links_of(self.call(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0"), {})), [])

    def test_result_links_off_keeps_text_and_adds_no_blocks(self):
        for arguments in ({}, {"pool": "linux", "include_skill": False}, {"pool": "design-studio"}):
            on = self.call(self.start(), arguments)
            off = self.call(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0"), arguments)
            self.assertEqual(links_of(off), [])
            self.assertEqual([b["type"] for b in off["result"]["content"]], ["text"])
            self.assertEqual(off["result"]["content"][0], on["result"]["content"][0])

    def test_errors_carry_no_links(self):
        client = self.start()
        for arguments in ({"pool": "nieistniejaca"}, {"include_skill": False}):
            reply = self.call(client, arguments)
            self.assertTrue(reply["result"]["isError"])
            self.assertEqual(links_of(reply), [])

    def test_tools_list_schema_has_no_new_fields(self):
        tools = self.start().request("tools/list")["result"]["tools"]
        schema = next(t for t in tools if t["name"] == "danaco_vm_catalog")["inputSchema"]
        self.assertEqual(sorted(schema["properties"]), ["include_skill", "pool"])
        self.assertIs(schema["additionalProperties"], False)
        self.assertEqual(json.loads(json.dumps(schema)), schema)


if __name__ == "__main__":
    unittest.main()
