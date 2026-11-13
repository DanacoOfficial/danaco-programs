# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Odnośniki `resource_link` do skilli w wyniku `danaco_programs_search` (serwer danaco-programs-mcp, serwer w trybie local na
tymczasowym katalogu programów): adres, nazwa i opis odnośnika, zakres przydziału, wyłączniki oraz stały `tools/list`."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
MCP = TESTS.parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(MCP))

import tools_list_snapshot  # noqa: E402
from test_prompts import CATEGORIES, SKILLS, TOOLS, Client, write_json  # noqa: E402

PREFIX = "danaco://programs/skill/"
PROMPT = "/mcp__danaco-programs-mcp__"
TOOLS_LIST_BASELINE = TESTS / "fixtures" / "programs_tools_list.jsonl"


class SearchLinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = self.root / "catalog"
        write_json(self.catalog / "registry" / "all.json", {"tools": TOOLS})
        write_json(self.catalog / "categories.json", CATEGORIES)
        for name, body in SKILLS.items():
            path = self.catalog / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body if body.startswith("---") else f"---\nname: {name}\ndescription: opis {name}\n---\n{body}", encoding="utf-8")
        (self.root / "exchange").mkdir()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.root / "exchange"), HOME=str(self.root), TMPDIR=str(self.root))
        for variable in ("DANACO_ASSIGNMENT", "DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS", "DANACO_CODE_CLI_TOOLS_CORE_RESOURCES", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS",
                         "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX"):
            self.env.pop(variable, None)
        self.clients: list[Client] = []

    def tearDown(self) -> None:
        for client in self.clients:
            client.close()
        self.tmp.cleanup()

    def start(self, assignment: dict | None = None, **env: str) -> Client:
        variables = dict(self.env, **env)
        if assignment is not None:
            path = self.root / "assignment.json"
            write_json(path, assignment)
            variables["DANACO_ASSIGNMENT"] = str(path)
        client = Client(variables)
        self.clients.append(client)
        return client

    @staticmethod
    def search(client: Client, **arguments) -> dict:
        return client.request("tools/call", {"name": "danaco_programs_search", "arguments": arguments})["result"]

    @staticmethod
    def links(result: dict) -> list[dict]:
        return [block for block in result["content"] if block["type"] == "resource_link"]

    def test_program_with_skill_has_link_after_text(self):
        result = self.search(self.start(), query="koduje")
        self.assertEqual(result["isError"], False)
        self.assertEqual(result["content"][0]["type"], "text")
        self.assertIn("ffmpeg9 (+skill)", result["content"][0]["text"])
        links = self.links(result)
        self.assertGreaterEqual(len(links), 1)
        self.assertEqual([block["type"] for block in result["content"]], ["text", "resource_link"])
        self.assertEqual(links[0]["uri"], PREFIX + "ffmpeg-skill")
        self.assertEqual(links[0]["name"], "ffmpeg-skill")
        self.assertEqual(links[0]["mimeType"], "text/markdown")
        self.assertEqual(links[0]["description"], f"SKILL.md · prompt {PROMPT}ffmpeg-skill")

    def test_link_uri_is_readable_resource(self):
        client = self.start()
        uri = self.links(self.search(client, query="koduje"))[0]["uri"]
        contents = client.request("resources/read", {"uri": uri})["result"]["contents"]
        self.assertIn("Treść skilla ffmpeg.", contents[0]["text"])

    def test_links_follow_result_order(self):
        result = self.search(self.start(), query="skill", limit=60)
        names = [line.split(" ")[1] for line in result["content"][0]["text"].splitlines()[1:]]
        uris = [block["uri"] for block in self.links(result)]
        self.assertEqual(len(uris), len(set(uris)))
        self.assertTrue(uris)
        order = {PREFIX + name: number for number, name in enumerate(names)}
        positions = [order[uri] for uri in uris if uri in order]
        self.assertEqual(positions, sorted(positions))

    def test_kind_programs_without_skill_has_no_links(self):
        result = self.search(self.start(), query="liczy", kind="programs")
        self.assertIn("- wc [skill opcjonalny] [data]", result["content"][0]["text"])
        self.assertEqual(self.links(result), [])
        self.assertEqual(len(result["content"]), 1)

    def test_standalone_skill_has_link(self):
        result = self.search(self.start(), query="wspolny", kind="skills")
        self.assertIn("- wspolny-skill [skill]:", result["content"][0]["text"])
        links = self.links(result)
        self.assertEqual([(block["uri"], block["name"]) for block in links], [(PREFIX + "wspolny-skill", "wspolny-skill")])

    def test_item_outside_assignment_has_no_link(self):
        client = self.start({"categories": ["data"]})
        result = self.search(client, query="koduje")
        self.assertIn("Brak wyników.", result["content"][0]["text"])
        self.assertEqual(self.links(result), [])
        everything = self.search(client, query="skill", limit=60)
        for block in self.links(everything):
            self.assertNotIn(block["uri"], (PREFIX + "ffmpeg-skill", PREFIX + "obcy-skill"))

    def test_disabled_links_keep_text_identical(self):
        enabled = self.search(self.start(), query="koduje")
        disabled = self.search(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0"), query="koduje")
        self.assertEqual(len(self.links(enabled)), 1)
        self.assertEqual(self.links(disabled), [])
        self.assertEqual(disabled["content"], [enabled["content"][0]])

    def test_links_limit_is_applied(self):
        result = self.search(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX="1"), query="skill", limit=60)
        self.assertEqual(len(self.links(result)), 1)

    def test_argument_error_has_no_links(self):
        result = self.search(self.start(), query="koduje", limit=0)
        self.assertTrue(result["isError"])
        self.assertEqual([block["type"] for block in result["content"]], ["text"])

    def test_resources_disabled_gives_file_uri(self):
        result = self.search(self.start(DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0"), query="koduje")
        links = self.links(result)
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]["uri"], (self.catalog / "skills" / "ffmpeg-skill" / "SKILL.md").as_uri())
        self.assertEqual(links[0]["name"], "ffmpeg-skill")

    def test_prompts_disabled_description_without_prompt(self):
        result = self.search(self.start(DANACO_CODE_CLI_TOOLS_PROGRAMS_PROMPTS="0"), query="koduje")
        links = self.links(result)
        self.assertEqual(links[0]["uri"], PREFIX + "ffmpeg-skill")
        self.assertEqual(links[0]["description"], "SKILL.md")

    def test_tools_list_unchanged(self):
        with mock.patch.dict(os.environ):  # zmienne `DANACO_CODE_CLI_TOOLS_*` z innych testów zmieniają schemat (np. structured output)
            for variable in [name for name in os.environ if name.startswith("DANACO_CODE_CLI_TOOLS_")]:
                del os.environ[variable]
            dumped = tools_list_snapshot.dump("programs")
        self.assertEqual(dumped, TOOLS_LIST_BASELINE.read_bytes())

    def test_tools_list_search_schema_has_no_new_fields(self):
        lines = [json.loads(line) for line in TOOLS_LIST_BASELINE.read_text(encoding="utf-8").splitlines()]
        tools = next(line for line in lines if line.get("id") == 3)["result"]["tools"]
        search = next(tool for tool in tools if tool["name"] == "danaco_programs_search")
        self.assertEqual(sorted(search["inputSchema"]["properties"]), ["category", "kind", "limit", "query"])


if __name__ == "__main__":
    unittest.main()
