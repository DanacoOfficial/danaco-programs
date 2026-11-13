# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Bloki `resource_link` w wyniku `danaco_programs_catalog`: odnośnik do zasobu katalogu, odnośniki do skilli programów kategorii,
odnośniki `file://` przy wyłączonych zasobach, kategoria spoza przydziału, `DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS=0` i `tools/list` bez różnic."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
sys.path.insert(0, str(TESTS.parent))

import test_prompts as fixtures  # noqa: E402
import tools_list_snapshot  # noqa: E402

CATALOG_DESCRIPTION = "kategorie i programy przydziału (instrukcja serwera i wykaz programów kategorii)"


def links_of(result: dict) -> list[dict]:
    return [block for block in result["content"] if block["type"] == "resource_link"]


class CatalogLinksTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.catalog = self.root / "catalog"
        fixtures.write_json(self.catalog / "registry" / "all.json", {"tools": fixtures.TOOLS})
        fixtures.write_json(self.catalog / "categories.json", fixtures.CATEGORIES)
        for name, body in fixtures.SKILLS.items():
            path = self.catalog / "skills" / name / "SKILL.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body if body.startswith("---") else f"---\nname: {name}\ndescription: opis {name}\n---\n{body}", encoding="utf-8")
        (self.root / "exchange").mkdir()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.root / "exchange"), HOME=str(self.root), TMPDIR=str(self.root))
        for variable in ("DANACO_ASSIGNMENT", "DANACO_CODE_CLI_TOOLS_CORE_RESOURCES", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS", "DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX"):
            self.env.pop(variable, None)
        self.clients: list[fixtures.Client] = []

    def tearDown(self) -> None:
        for client in self.clients:
            client.close()
        self.tmp.cleanup()

    def call(self, arguments: dict, assignment: dict | None = None, **env: str) -> dict:
        variables = dict(self.env, **env)
        if assignment is not None:
            path = self.root / "assignment.json"
            fixtures.write_json(path, assignment)
            variables["DANACO_ASSIGNMENT"] = str(path)
        client = fixtures.Client(variables)
        self.clients.append(client)
        return client.request("tools/call", {"name": "danaco_programs_catalog", "arguments": arguments})["result"]

    def test_without_category_one_catalog_link(self):
        result = self.call({}, {"categories": ["data"]})
        self.assertIn("\nKategorie katalogu (", result["content"][0]["text"])
        links = links_of(result)
        self.assertEqual(len(links), 1)
        self.assertEqual((links[0]["uri"], links[0]["name"], links[0]["description"]), ("danaco://programs/catalog", "katalog", CATALOG_DESCRIPTION))
        self.assertEqual(result["content"][0]["type"], "text")

    def test_category_links_catalog_then_skills_of_programs_with_skill(self):
        result = self.call({"category": "data"}, {"categories": ["data"]})
        self.assertIn("\nKategoria data (3); ", result["content"][0]["text"])
        links = links_of(result)
        self.assertEqual([link["uri"] for link in links], ["danaco://programs/catalog", "danaco://programs/skill/csvx-skill",
                                                           "danaco://programs/skill/jq-skill"])
        self.assertEqual(links[0]["name"], "katalog")
        self.assertEqual([link["name"] for link in links[1:]], ["csvx-skill", "jq-skill"])
        self.assertTrue(all(link["mimeType"] == "text/markdown" for link in links))

    def test_category_outside_assignment_gives_error_without_links(self):
        result = self.call({"category": "video"}, {"categories": ["data"]})
        self.assertTrue(result["isError"])
        self.assertEqual(links_of(result), [])
        self.assertIn("nie istnieje", result["content"][0]["text"])

    def test_result_links_disabled_gives_no_blocks(self):
        for arguments in ({}, {"category": "data"}):
            result = self.call(arguments, {"categories": ["data"]}, DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0")
            self.assertEqual(links_of(result), [])
            self.assertEqual(len(result["content"]), 1)

    def test_resources_disabled_gives_file_links(self):
        result = self.call({"category": "data"}, {"categories": ["data"]}, DANACO_CODE_CLI_TOOLS_CORE_RESOURCES="0")
        links = links_of(result)
        self.assertEqual([link["uri"] for link in links],
                         [(self.catalog / "categories.json").as_uri(), (self.catalog / "skills" / "csvx-skill" / "SKILL.md").as_uri(),
                          (self.catalog / "skills" / "jq-skill" / "SKILL.md").as_uri()])
        self.assertEqual(links[0]["mimeType"], "application/json")

    def test_links_limit_keeps_catalog_first(self):
        result = self.call({"category": "data"}, {"categories": ["data"]}, DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS_MAX="2")
        self.assertEqual([link["uri"] for link in links_of(result)], ["danaco://programs/catalog", "danaco://programs/skill/csvx-skill"])

    def test_text_is_identical_with_and_without_links(self):
        for arguments in ({}, {"category": "data"}):
            with_links = self.call(arguments, {"categories": ["data"]})["content"][0]["text"]
            without = self.call(arguments, {"categories": ["data"]}, DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS="0")["content"][0]["text"]
            self.assertEqual(with_links, without)

    def test_tools_list_unchanged_by_links(self):
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "0"}):
            off = tools_list_snapshot.dump("programs")
        with mock.patch.dict(os.environ, {"DANACO_CODE_CLI_TOOLS_CORE_RESULT_LINKS": "1"}):
            on = tools_list_snapshot.dump("programs")
        self.assertEqual(on, off)
        names = [t["name"] for t in json.loads(on.decode("utf-8").splitlines()[2])["result"]["tools"]]
        self.assertIn("danaco_programs_catalog", names)


if __name__ == "__main__":
    unittest.main()
