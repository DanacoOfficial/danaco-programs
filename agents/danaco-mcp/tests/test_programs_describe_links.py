# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Bloki `resource_link` wyniku `danaco_programs_describe`: skill (zasób `danaco://programs/skill/…`), plik programu (`file://`, tylko gdy
istnieje lokalnie) i wpis rejestru (`file://…/registry/<kategoria>.json`); tekst wyniku bez zmian, brak bloków przy błędzie
i przy `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0`. Serwer w osobnym procesie na tymczasowym katalogu programów (tryb local)."""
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

from test_prompts import CATEGORIES, Client, write_json  # noqa: E402

TOOL = "danaco_programs_describe"
PROMPT_PREFIX = "/mcp__danaco-programs-mcp__"
SKILLS = {"jq-skill": "Treść skilla jq.\n", "wspolny-skill": "Treść skilla wspólnego.\n"}


class DescribeLinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = self.root / "catalog"
        self.binary = self.root / "bin" / "jq"
        self.binary.parent.mkdir()
        self.binary.write_text("#!/bin/sh\n", encoding="utf-8")
        write_json(self.catalog / "registry" / "data.json", {"tools": [
            {"command": "jq", "category": "data", "purpose": "filtruje JSON", "skill": "jq-skill", "path": str(self.binary)},
            {"command": "csvx", "category": "data", "purpose": "czyta CSV", "skill": "jq-skill", "path": str(self.root / "bin" / "missing")},
            {"command": "wc", "category": "data", "purpose": "liczy wiersze", "skill_optional": True}]})
        write_json(self.catalog / "registry" / "video.json", {"tools": [
            {"command": "ffmpeg9", "category": "video", "purpose": "koduje wideo", "skill_optional": True}]})
        write_json(self.catalog / "categories.json", CATEGORIES)
        write_json(self.catalog / "vms.json", {"command": "danaco-vm", "queue": ["nexus"], "vms": {}})
        for name, body in SKILLS.items():
            path = self.catalog / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"---\nname: {name}\ndescription: opis {name}\n---\n{body}", encoding="utf-8")
        (self.root / "exchange").mkdir()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.root / "exchange"), HOME=str(self.root), TMPDIR=str(self.root))
        for variable in ("DANACO_ASSIGNMENT", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS", "DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS"):
            self.env.pop(variable, None)
        self.clients: list[Client] = []

    def tearDown(self) -> None:
        for client in self.clients:
            client.close()
        self.tmp.cleanup()

    def describe(self, arguments: dict, assignment: dict | None = None, **env: str) -> dict:
        variables = dict(self.env, **env)
        if assignment is not None:
            path = self.root / "assignment.json"
            write_json(path, assignment)
            variables["DANACO_ASSIGNMENT"] = str(path)
        client = Client(variables)
        self.clients.append(client)
        return client.request("tools/call", {"name": TOOL, "arguments": arguments})["result"]

    @staticmethod
    def links(result: dict) -> list[dict]:
        return [block for block in result["content"] if block["type"] == "resource_link"]

    def test_program_with_skill_has_skill_program_and_registry_links_in_order(self):
        result = self.describe({"name": "jq"})
        self.assertFalse(result["isError"])
        self.assertEqual(result["content"][0]["type"], "text")
        self.assertIn("--- SKILL:", result["content"][0]["text"])
        links = self.links(result)
        self.assertEqual([b["uri"] for b in links], ["danaco://programs/skill/jq-skill", self.binary.as_uri(),
                                                     (self.catalog / "registry" / "data.json").as_uri()])
        self.assertEqual(links[0]["description"], "SKILL.md w całości · prompt " + PROMPT_PREFIX + "jq-skill")
        self.assertEqual(links[0]["mimeType"], "text/markdown")
        self.assertEqual(result["content"][1:], links, "bloki resource_link tuż po tekście")

    def test_program_file_link_only_when_file_exists(self):
        links = self.links(self.describe({"name": "csvx"}))
        self.assertEqual([b["uri"] for b in links], ["danaco://programs/skill/jq-skill", (self.catalog / "registry" / "data.json").as_uri()])

    def test_shared_skill_without_skill_text_keeps_skill_link(self):
        full = self.describe({"name": "csvx"})
        short = self.describe({"name": "csvx", "include_skill": False})
        self.assertNotIn("--- SKILL:", short["content"][0]["text"])
        self.assertIn("--- SKILL:", full["content"][0]["text"])
        self.assertEqual(self.links(short), self.links(full))
        self.assertEqual(self.links(short)[0]["uri"], "danaco://programs/skill/jq-skill")

    def test_standalone_skill_has_only_skill_link(self):
        links = self.links(self.describe({"name": "wspolny-skill"}))
        self.assertEqual([b["uri"] for b in links], ["danaco://programs/skill/wspolny-skill"])

    def test_program_without_skill_has_no_skill_link(self):
        links = self.links(self.describe({"name": "wc"}))
        self.assertEqual([b["uri"] for b in links], [(self.catalog / "registry" / "data.json").as_uri()])

    def test_prompts_disabled_description_without_prompt(self):
        links = self.links(self.describe({"name": "jq"}, DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS="0"))
        self.assertEqual(links[0]["description"], "SKILL.md w całości")

    def test_resources_disabled_skill_link_falls_back_to_file(self):
        links = self.links(self.describe({"name": "jq"}, DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0"))
        self.assertEqual(links[0]["uri"], (self.catalog / "skills" / "jq-skill" / "SKILL.md").as_uri())

    def test_outside_assignment_has_no_blocks(self):
        result = self.describe({"name": "ffmpeg9"}, assignment={"categories": ["data"]})
        self.assertEqual(len(result["content"]), 1)
        self.assertIn("Nie znam „ffmpeg9”", result["content"][0]["text"])

    def test_error_has_no_blocks(self):
        result = self.describe({"name": "nie-ma-takiego-programu"})
        self.assertEqual(len(result["content"]), 1)
        self.assertEqual(self.links(result), [])

    def test_result_links_disabled_gives_zero_blocks(self):
        result = self.describe({"name": "jq"}, DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0")
        self.assertEqual(self.links(result), [])
        self.assertEqual(len(result["content"]), 1)

    def test_text_is_identical_with_and_without_links(self):
        on = self.describe({"name": "jq"})["content"][0]["text"]
        off = self.describe({"name": "jq"}, DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0")["content"][0]["text"]
        self.assertEqual(on, off)

    def test_tools_list_schema_of_describe_is_unchanged(self):
        import tools_list_snapshot
        lines = [json.loads(line) for line in tools_list_snapshot.dump("programs").decode("utf-8").splitlines()]
        tools = next(line for line in lines if line.get("id") == 3)["result"]["tools"]
        schema = next(tool for tool in tools if tool["name"] == TOOL)["inputSchema"]
        self.assertEqual(sorted(schema["properties"]), ["include_skill", "name"])
        self.assertIs(schema["additionalProperties"], False)


if __name__ == "__main__":
    unittest.main()
