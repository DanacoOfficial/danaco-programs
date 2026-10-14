"""Testy serwera MCP danaco-programs (JSON-RPC po stdio) na tymczasowym katalogu programów.

Uruchomienie: python3 tests/test_server.py. Serwer startuje w trybie local z katalogiem wymiany w katalogu
tymczasowym, więc testy nie dotykają /danaco-nexus.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1] / "danaco-programs.py"
OLD_TOOLS = {"szukaj", "opis", "uruchom", "dzialy", "lista", "maszyny", "maszyna"}
NEW_TOOLS = {"search", "describe", "run", "categories", "list", "vms", "vm"}


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class ServerTests(unittest.TestCase):
    #: nazwy katalogów i pól katalogu: dawne (Polish) albo obecne (English)
    LAYOUT = "new"

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.catalog = root / "katalog"
        self.exchange = root / "wymiana"
        self.exchange.mkdir()
        self.build_catalog()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.exchange), HOME=str(root))
        for name in ("DANACO_ASSIGNMENT", "DANACO_PRZYDZIAL", "DANACO_KATALOG", "DANACO_PROGRAMY_TRYB"):
            self.env.pop(name, None)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def build_catalog(self) -> None:
        new = self.LAYOUT == "new"
        registry = self.catalog / ("registry" if new else "rejestr")
        entries = [
            {"command" if new else "polecenie": "jq", "category" if new else "dzial": "data" if new else "dane",
             "do_czego": "filtruje JSON", "skill": "jq-skill", "kiedy_uzywac": ["json"]},
            {"command" if new else "polecenie": "ffmpeg9", "category" if new else "dzial": "video" if new else "wideo",
             "do_czego": "koduje wideo", "skill": "ffmpeg-skill"},
            {"command" if new else "polecenie": "wc", "category" if new else "dzial": "code" if new else "kod",
             "do_czego": "liczy wiersze", "skill_optional" if new else "skill_opcjonalny": True},
            {"command" if new else "polecenie": "danaco-vm" if new else "danaco-srodowisko",
             "category" if new else "dzial": "danaco", "do_czego": "strefy maszyn", "skill": "vm-common" if new else "maszyny-wirtualne"},
        ]
        write_json(registry / "all.json", {"tools" if new else "narzedzia": entries})
        write_json(self.catalog / ("categories.json" if new else "dzialy.json"),
                   {"data" if new else "dane": "Dane.", "video" if new else "wideo": "Wideo.", "code" if new else "kod": "Kod.",
                    "danaco": "Własne."})
        skills = self.catalog / ("skills" if new else "skille")
        for name in ("jq-skill", "ffmpeg-skill", "vm-linux" if new else "maszyna-linux",
                     "vm-common" if new else "maszyny-wirtualne"):
            (skills / name).mkdir(parents=True)
            (skills / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: opis {name}\n---\nTreść {name}.\n",
                                                    encoding="utf-8")
        write_json(self.catalog / ("vms.json" if new else "maszyny.json"), {
            ("command" if new else "polecenie"): "danaco-vm" if new else "danaco-srodowisko",
            "skill_ogolny": "vm-common" if new else "maszyny-wirtualne",
            "kolejka": ["nexus", "admin"],
            "grupy": {"design-studio" if new else "studio-projektowe": ["design-studio-3d" if new else "studio-projektowe-3d"]},
            ("vms" if new else "maszyny"): {
                "linux": {"system": "Debian 13", "gniazda": 2, "skill": "vm-linux" if new else "maszyna-linux", "opis": "Linux."},
                "design-studio-3d" if new else "studio-projektowe-3d": {
                    "system": "Sandbox", "gniazda": 2, "profile": ["3d"], "skill": "vm-linux" if new else "maszyna-linux",
                    "opis": "Studio."}}})

    def session(self, calls: list[tuple[str, dict]], assignment: dict | None = None) -> list[dict]:
        env = dict(self.env)
        if assignment is not None:
            path = Path(self.tmp.name) / "assignment.json"
            write_json(path, assignment)
            env["DANACO_ASSIGNMENT"] = str(path)
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        lines += [{"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call", "params": {"name": n, "arguments": a}}
                  for i, (n, a) in enumerate(calls)]
        out = subprocess.run([sys.executable, str(SERVER)], input="\n".join(json.dumps(m) for m in lines) + "\n",
                             text=True, capture_output=True, env=env, check=True, timeout=60).stdout
        return sorted((json.loads(line) for line in out.splitlines()), key=lambda r: r["id"])

    def text(self, response: dict) -> str:
        return response["result"]["content"][0]["text"]

    def test_both_tool_sets_listed(self):
        responses = self.session([])
        names = {t["name"] for t in responses[1]["result"]["tools"]}
        self.assertEqual(names, OLD_TOOLS | NEW_TOOLS)
        by_name = {t["name"]: t for t in responses[1]["result"]["tools"]}
        self.assertIn("query", by_name["search"]["inputSchema"]["properties"])
        self.assertIn("zapytanie", by_name["szukaj"]["inputSchema"]["properties"])

    def test_run_output_limited_with_full_output_in_results_dir(self):
        results = Path(self.tmp.name) / "wyniki-duze"
        r = self.session([("run", {"command": 'seq 1 5000; seq 1 3000 >&2; echo koniec', "results_dir": str(results)}),
                          ("run", {"command": "echo krotko", "results_dir": str(Path(self.tmp.name) / "wyniki-male")})])
        text = self.text(r[2])
        stdout_part = text.split("--- stdout ---\n")[1].split("\n\n--- stderr ---")[0]
        stderr_part = text.split("--- stderr ---\n")[1].split("\n\nWyniki:")[0]
        for part in (stdout_part, stderr_part):
            self.assertLessEqual(len(part), 4300)
        self.assertIn(f"pełne wyjście: {results}/wyjscie-stdout.txt", text)
        self.assertIn(f"pełne wyjście: {results}/wyjscie-stderr.txt", text)
        self.assertTrue(stdout_part.rstrip().endswith("koniec"))
        self.assertEqual((results / "wyjscie-stdout.txt").read_text(encoding="utf-8").split()[-2:], ["5000", "koniec"])
        small = self.text(r[3])
        self.assertIn("krotko", small)
        self.assertNotIn("pełne wyjście", small)
        self.assertFalse((Path(self.tmp.name) / "wyniki-male" / "wyjscie-stdout.txt").exists())

    def test_result_size_meta_on_listing_tools_not_on_run(self):
        tools = {t["name"]: t for t in self.session([])[1]["result"]["tools"]}
        for name in ("search", "describe", "categories", "list", "vms", "vm", "szukaj", "opis", "dzialy", "lista", "maszyny", "maszyna"):
            self.assertGreaterEqual(tools[name]["_meta"]["anthropic/maxResultSizeChars"], 60000, name)
        for name in ("run", "uruchom"):
            self.assertNotIn("_meta", tools[name])

    def test_instructions_use_new_names(self):
        instructions = self.session([])[0]["result"]["instructions"]
        self.assertIn("Kategorie (", instructions)
        self.assertIn("`describe`", instructions)
        self.assertIn("data (1)", instructions)
        self.assertNotIn("Dziedziny", instructions)

    def test_search_describe_list_categories_new_and_old(self):
        r = self.session([("search", {"query": "json"}), ("szukaj", {"zapytanie": "json"}),
                          ("describe", {"name": "jq"}), ("opis", {"nazwa": "jq"}),
                          ("list", {"category": "data"}), ("lista", {"dzial": "dane"}),
                          ("categories", {}), ("dzialy", {}), ("search", {"query": "wc", "category": "kod"})])
        search_new, search_old, describe_new, describe_old, list_new, list_old, cat_new, cat_old, filtered = (self.text(x) for x in r[2:])
        self.assertIn("- jq (+skill) [data]", search_new)
        self.assertEqual(search_new, search_old)
        self.assertIn("Treść jq-skill.", describe_new)
        self.assertEqual(describe_new, describe_old)
        self.assertIn("- jq:", list_new)
        self.assertEqual(list_new, list_old)
        self.assertIn("Kategorie katalogu", cat_new)
        self.assertEqual(cat_new, cat_old)
        self.assertIn("wc", filtered)

    def test_describe_without_full(self):
        r = self.session([("describe", {"name": "jq", "full": False}), ("opis", {"nazwa": "jq", "pelny": False})])
        for response in r[2:]:
            self.assertNotIn("--- SKILL:", self.text(response))

    def test_optional_skill_marker(self):
        r = self.session([("describe", {"name": "wc"}), ("list", {"category": "code"})])
        self.assertIn("[skill opcjonalny]", self.text(r[2]))
        self.assertIn("wc [skill opcjonalny]", self.text(r[3]))

    def test_run_new_and_old_names_both_environment_sets(self):
        results = Path(self.tmp.name) / "wyniki"
        old_results = Path(self.tmp.name) / "stare-wyniki"
        source = Path(self.tmp.name) / "wejscie.txt"
        source.write_text("dane", encoding="utf-8")
        r = self.session([
            ("run", {"command": 'cat "$INPUT_DIR/wejscie.txt" > "$OUTPUT_DIR/ok.txt"; echo "$WE:$WY" > "$OUTPUT_DIR/env.txt"',
                     "files": [str(source)], "results_dir": str(results)}),
            ("uruchom", {"polecenie": 'echo stare > "$WY/stare.txt"', "wyniki_do": str(old_results)})])
        self.assertIn("kod wyjścia 0", self.text(r[2]))
        self.assertEqual((results / "ok.txt").read_text(encoding="utf-8"), "dane")
        self.assertIn("/input:", (results / "env.txt").read_text(encoding="utf-8"))
        self.assertIn("kod wyjścia 0", self.text(r[3]))
        self.assertEqual((old_results / "stare.txt").read_text(encoding="utf-8").strip(), "stare")

    def test_vm_new_and_old_zone_names(self):
        r = self.session([("vm", {"pool": "linux"}), ("maszyna", {"strefa": "linux"}),
                          ("vm", {"pool": "design-studio"}), ("vm", {"zone": "studio-projektowe"}),
                          ("vm", {"zone": "nie-ma"}), ("vms", {}), ("maszyny", {})])
        self.assertIn("Maszyna linux — Debian 13", self.text(r[2]))
        self.assertIn("Treść ", self.text(r[2]))
        self.assertEqual(self.text(r[2]), self.text(r[3]))
        self.assertIn("Wspólna nazwa", self.text(r[4]))
        self.assertIn("Wspólna nazwa", self.text(r[5]))
        self.assertIn("Nie ma maszyny", self.text(r[6]))
        self.assertIn("Maszyny (2)", self.text(r[7]))
        self.assertEqual(self.text(r[7]), self.text(r[8]))

    def test_assignment_new_and_old_keys_and_category_names(self):
        for assignment in ({"categories": ["data"], "programs": [], "all": False},
                           {"dziedziny": ["dane"], "programy": [], "wszystkie": False},
                           {"dziedziny": ["Dane"], "programs": []}):
            with self.subTest(assignment=assignment):
                r = self.session([("search", {"query": "wc"}), ("list", {"category": "data"})], assignment)
                self.assertIn("Brak wyników", self.text(r[2]))
                self.assertIn("- jq:", self.text(r[3]))
                self.assertIn("ograniczony przydziałem", r[0]["result"]["instructions"])

    def test_assignment_blocks_run_outside(self):
        r = self.session([("run", {"command": "ffmpeg9 -version"})], {"categories": ["data"], "all": False})
        self.assertIn("spoza przydziału", self.text(r[2]))

    def test_unreadable_assignment_gives_empty_catalog(self):
        env = dict(self.env, DANACO_PRZYDZIAL=str(Path(self.tmp.name) / "brak.json"))
        out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n",
            text=True, capture_output=True, env=env, check=True).stdout
        self.assertIn("nieczytelny", json.loads(out)["result"]["instructions"])

    def test_unknown_tool_is_error(self):
        out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "x", "arguments": {}}}) + "\n",
            text=True, capture_output=True, env=self.env, check=True).stdout
        self.assertEqual(json.loads(out)["error"]["code"], -32602)


class OldLayoutTests(ServerTests):
    """Te same przypadki na katalogu w dawnym układzie (rejestr/, skille/, maszyny.json, dzialy.json, pole dzial)."""
    LAYOUT = "old"

    def test_instructions_use_new_names(self):
        instructions = self.session([])[0]["result"]["instructions"]
        self.assertIn("data (1)", instructions)  # dawna nazwa kategorii `dane` pokazana jako `data`
        self.assertIn("video (1)", instructions)
        self.assertIn("code (1)", instructions)


if __name__ == "__main__":
    unittest.main()
