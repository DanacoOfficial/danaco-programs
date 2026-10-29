"""Testy serwera MCP danaco-programs-mcp (JSON-RPC po stdio) na tymczasowym katalogu programów.

Uruchomienie: python3 tests/test_server.py. Serwer startuje w trybie local z katalogiem wymiany w katalogu
tymczasowym, więc testy nie dotykają /danaco-nexus.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1] / "danaco-programs-mcp.py"
TOOLS = {"search", "describe", "run", "categories", "list", "vms", "vm"}
POLISH_NAMES = {"szukaj", "opis", "uruchom", "dzialy", "lista", "maszyny", "maszyna", "zapytanie", "dzial", "nazwa", "pelny",
                "polecenie", "pliki", "wyniki_do", "zostaw", "limit_s", "strefa", "zone"}
SECRETS = {"CLAUDE_CODE_MESSAGING_TOKEN": "token-wiadomosci", "ANTHROPIC_API_KEY": "klucz-api", "MOJ_SEKRET": "sekret",
           "DANACO_PASSWORD": "haslo", "GITHUB_TOKEN": "token-git"}


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class ServerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.catalog = root / "catalog"
        self.exchange = root / "exchange"
        self.exchange.mkdir()
        self.build_catalog()
        self.env = dict(os.environ, DANACO_CATALOG=str(self.catalog), DANACO_PROGRAMS_MODE="local",
                        DANACO_EXCHANGE_DIR=str(self.exchange), HOME=str(root), TMPDIR=str(root))
        self.env.pop("DANACO_ASSIGNMENT", None)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def build_catalog(self) -> None:
        long_text = "Zdanie opisu programu. " * 200
        entries = [
            {"command": "jq", "category": "data", "purpose": "filtruje JSON", "skill": "jq-skill", "when_to_use": ["json"],
             "path": "/bin/jq", "short_description": "Krótki opis jq. " * 40, "detailed_description":
                 "Do czego: " + long_text + "\nPułapki:\n- pierwsza pułapka\nTest działania: jq --version\nPowiązane programy: yq."},
            {"command": "ffmpeg9", "category": "video", "purpose": "koduje wideo", "skill": "ffmpeg-skill"},
            {"command": "wc", "category": "code", "purpose": "liczy wiersze", "skill_optional": True},
            {"command": "danaco-vm", "category": "danaco", "purpose": "pule maszyn", "skill": "vm-common"},
            {"command": "duzy", "category": "data", "purpose": "program z dużym skillem", "skill": "duzy-skill"},
        ]
        write_json(self.catalog / "registry" / "all.json", {"tools": entries})
        write_json(self.catalog / "categories.json", {"data": "Dane. " * 300, "video": "Wideo.", "code": "Kod.", "danaco": "Własne."})
        skills = self.catalog / "skills"
        for name in ("jq-skill", "ffmpeg-skill", "vm-linux", "vm-common", "duzy-skill"):
            (skills / name).mkdir(parents=True)
            body = "Wiersz skilla.\n" * 3000 if name == "duzy-skill" else f"Treść {name}.\n"
            (skills / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: opis {name}\n---\n{body}", encoding="utf-8")
        write_json(self.catalog / "vms.json", {
            "command": "danaco-vm", "common_skill": "vm-common", "queue": ["nexus", "danaco-official", "agent", "remote", "staging"],
            "groups": {"design-studio": ["design-studio-3d"]},
            "vms": {
                "linux": {"system": "Debian 13", "slots": 2, "skill": "vm-linux", "description": "Linux.",
                          "resources": {"cpu": "wszystkie", "ram": "16G"}, "limits": {"command_max_s": 7200, "reserve": 1},
                          "role_limits": {"nexus": {"slots_max": 2, "session_max_s": 7200, "idle_s": 900}}},
                "design-studio-3d": {"system": "Sandbox", "slots": 2, "profiles": ["3d"], "skill": "vm-linux", "description": "Studio."}}})

    def start(self, env: dict | None = None) -> subprocess.Popen:
        return subprocess.Popen([sys.executable, str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                                env=env or self.env)

    def session(self, calls: list[tuple[str, dict]], assignment: dict | None = None, extra_env: dict | None = None) -> list[dict]:
        env = dict(self.env, **(extra_env or {}))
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

    def test_tools_list_has_only_english_names(self):
        tools = self.session([])[1]["result"]["tools"]
        # Narzędzia stałe + jedno narzędzie-grupa na kategorię katalogu (programs_<kategoria>); testowy katalog ma 4 kategorie.
        group_tools = {"programs_data", "programs_video", "programs_code", "programs_danaco"}
        self.assertEqual({t["name"] for t in tools}, TOOLS | group_tools)
        names = {t["name"] for t in tools} | {p for t in tools for p in t["inputSchema"]["properties"]}
        self.assertEqual(names & POLISH_NAMES, set())
        by_name = {t["name"]: t for t in tools}
        self.assertEqual(set(by_name["run"]["inputSchema"]["properties"]),
                         {"command", "files", "results_dir", "timeout_s", "keep"})
        self.assertEqual(set(by_name["describe"]["inputSchema"]["properties"]), {"name", "full"})
        self.assertEqual(set(by_name["search"]["inputSchema"]["properties"]), {"query", "category", "limit"})
        for tool in tools:
            self.assertNotIn("_meta", tool, tool["name"])

    def test_old_tool_names_are_rejected(self):
        for name in ("szukaj", "opis", "uruchom", "dzialy", "lista", "maszyny", "maszyna"):
            out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": name, "arguments": {}}}) + "\n",
                text=True, capture_output=True, env=self.env, check=True).stdout
            self.assertEqual(json.loads(out)["error"]["code"], -32602, name)

    def test_old_parameter_names_are_ignored(self):
        r = self.session([("search", {"zapytanie": "json"}), ("describe", {"nazwa": "jq"}), ("list", {"dzial": "data"})])
        self.assertIn("Podaj `query`", self.text(r[2]))
        self.assertIn("Nie znam „”", self.text(r[3]))
        self.assertIn("Nie ma kategorii „”", self.text(r[4]))

    def test_instructions_stage_one_groups_limited_and_below_description_limit(self):
        instructions = self.session([])[0]["result"]["instructions"]
        self.assertIn("Kategorie (4, razem 5 programów):", instructions)
        group_lines = [w for w in instructions.splitlines() if re.match(r"^- (data|video|code|danaco) \(", w)]
        self.assertEqual(len(group_lines), 4)
        for line in group_lines:
            self.assertLessEqual(len(line), 500 + 40, line[:60])
        self.assertTrue(next(w for w in group_lines if w.startswith("- data")).endswith("…"))
        self.assertLess(len(instructions), 40000)
        for forbidden in ("punkt końcow", "szukaj", "uruchom`", "dawn", "Claude", "dostawc"):  # nazwy-ok
            self.assertNotIn(forbidden, instructions)
        self.assertIsNone(re.search(r"w(l|ł)a(s|ś)ciciel|owner|miejsc[aeu]", instructions, re.IGNORECASE))  # nazwy-ok

    def test_list_stage_two_limits_line_length(self):
        r = self.session([("list", {"category": "data"}), ("list", {"category": "code"})])
        jq_line = next(w for w in self.text(r[2]).splitlines() if w.startswith("- jq"))
        self.assertLessEqual(len(jq_line), 250 + len("- jq (+skill): "))
        self.assertTrue(jq_line.endswith("…"))
        self.assertIn("- wc [skill opcjonalny]:", self.text(r[3]))

    def test_describe_stage_three_card_limited_and_skill_appended(self):
        r = self.session([("describe", {"name": "jq"}), ("describe", {"name": "jq", "full": False})])
        full, short = self.text(r[2]), self.text(r[3])
        self.assertIn("Treść jq-skill.", full)
        self.assertNotIn("--- SKILL:", short)
        card = short.split("\n[opis skrócony")[0]
        header, body = card.split("\n", 2)[2], card
        self.assertLessEqual(len(header), 1500)
        self.assertIn("[opis skrócony do 1500 znaków; pełny wpis:", short)
        self.assertNotIn("Test działania", short)

    def test_result_limit_with_remainder_in_file(self):
        # Limit 4000 tokenów MCP daje 10000 znaków wyniku (2,5 znaku na token); test sprawdza mechanizm, nie bieżący limit sesji.
        r = self.session([("describe", {"name": "duzy"}), ("categories", {})], extra_env={"MAX_MCP_OUTPUT_TOKENS": "4000"})
        text = self.text(r[2])
        self.assertLessEqual(len(text), 10000 + 400)
        match = re.search(r"całość: (\S+) \(odczytaj plik narzędziem Read\)", text)
        self.assertIsNotNone(match, text[-300:])
        self.assertEqual(len(Path(match.group(1)).read_text(encoding="utf-8")), len("Wiersz skilla.\n" * 3000) + len(
            f"---\nname: duzy-skill\ndescription: opis duzy-skill\n---\n"))

    def test_search_describe_list_categories(self):
        r = self.session([("search", {"query": "json"}), ("describe", {"name": "jq"}), ("list", {"category": "data"}),
                          ("categories", {}), ("search", {"query": "wc", "category": "code"})])
        search, describe, listing, categories, filtered = (self.text(x) for x in r[2:])
        self.assertIn("- jq (+skill) [data]", search)
        self.assertIn("Treść jq-skill.", describe)
        self.assertIn("- jq:", listing)
        self.assertIn("Kategorie katalogu", categories)
        self.assertIn("wc", filtered)

    def test_optional_skill_marker(self):
        r = self.session([("describe", {"name": "wc"}), ("list", {"category": "code"})])
        self.assertIn("[skill opcjonalny]", self.text(r[2]))
        self.assertIn("wc [skill opcjonalny]", self.text(r[3]))

    def test_run_output_limited_with_full_output_in_results_dir(self):
        results = Path(self.tmp.name) / "wyniki-duze"
        r = self.session([("run", {"command": 'seq 1 5000; seq 1 3000 >&2; echo koniec', "results_dir": str(results)}),
                          ("run", {"command": "echo krotko", "results_dir": str(Path(self.tmp.name) / "wyniki-male")})],
                         extra_env={"MAX_MCP_OUTPUT_TOKENS": "4000"})
        text = self.text(r[2])
        stdout_part = text.split("--- stdout ---\n")[1].split("\n\n--- stderr ---")[0]
        stderr_part = text.split("--- stderr ---\n")[1].split("\n\nWyniki:")[0]
        for part in (stdout_part, stderr_part):
            self.assertLessEqual(len(part), 5300)
        self.assertIn(f"pełne wyjście: {results}/output-stdout.txt", text)
        self.assertIn(f"pełne wyjście: {results}/output-stderr.txt", text)
        self.assertTrue(stdout_part.rstrip().endswith("koniec"))
        self.assertEqual((results / "output-stdout.txt").read_text(encoding="utf-8").split()[-2:], ["5000", "koniec"])
        small = self.text(r[3])
        self.assertIn("krotko", small)
        self.assertNotIn("pełne wyjście", small)

    def test_run_environment_variables_input_output_only(self):
        results = Path(self.tmp.name) / "wyniki"
        source = Path(self.tmp.name) / "wejscie.txt"
        source.write_text("dane", encoding="utf-8")
        r = self.session([("run", {"command": 'cat "$INPUT_DIR/wejscie.txt" > "$OUTPUT_DIR/ok.txt"; env > "$OUTPUT_DIR/env.txt"',
                                   "files": [str(source)], "results_dir": str(results)})])
        self.assertIn("kod wyjścia 0", self.text(r[2]))
        self.assertEqual((results / "ok.txt").read_text(encoding="utf-8"), "dane")
        environment = (results / "env.txt").read_text(encoding="utf-8")
        self.assertIn("INPUT_DIR=", environment)
        self.assertNotIn("WE=", environment)
        self.assertNotIn("WY=", environment)

    def test_run_and_server_environment_without_tokens(self):
        results = Path(self.tmp.name) / "wyniki-srodowisko"
        env = dict(self.env, **SECRETS, DCC_TEST_VALUE="1")
        process = self.start(env)
        requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "run", "arguments": {
                        "command": 'env > "$OUTPUT_DIR/env.txt"', "results_dir": str(results)}}}]
        process.stdin.write("\n".join(json.dumps(m) for m in requests) + "\n")
        process.stdin.flush()
        initialize, call = (json.loads(process.stdout.readline()) for _ in range(2))
        self.assertIn("instructions", initialize["result"])
        server_environment = Path(f"/proc/{process.pid}/environ").read_bytes().decode().split("\0")
        process.stdin.close()
        process.wait(timeout=30)
        names = {item.split("=", 1)[0] for item in server_environment if item}
        command_names = {line.split("=", 1)[0] for line in (results / "env.txt").read_text(encoding="utf-8").splitlines()}
        for name in SECRETS:
            self.assertNotIn(name, names, name)
            self.assertNotIn(name, command_names, name)
        self.assertIn("DCC_TEST_VALUE", names)
        self.assertNotIn("DCC_TEST_VALUE", command_names)
        self.assertIn("kod wyjścia 0", call["result"]["content"][0]["text"])

    def test_vm_and_vms(self):
        r = self.session([("vm", {"pool": "linux"}), ("vm", {"pool": "design-studio"}), ("vm", {"pool": "nie-ma"}),
                          ("vms", {}), ("vm", {"zone": "linux"})])
        self.assertIn("Maszyna linux — Debian 13", self.text(r[2]))
        self.assertIn("Treść ", self.text(r[2]))
        self.assertIn("Wspólna nazwa", self.text(r[3]))
        self.assertIn("Nie ma maszyny", self.text(r[4]))
        self.assertIn("Maszyny (2)", self.text(r[5]))
        self.assertIn("Nie ma maszyny „”", self.text(r[6]))

    def test_assignment_keys_and_categories(self):
        for assignment in ({"categories": ["data"], "programs": [], "all": False},
                           {"categories": ["Data"], "programs": ["jq"]}):
            with self.subTest(assignment=assignment):
                r = self.session([("search", {"query": "wc"}), ("list", {"category": "data"})], assignment)
                self.assertIn("Brak wyników", self.text(r[2]))
                self.assertIn("- jq:", self.text(r[3]))
                self.assertIn("ograniczony przydziałem", r[0]["result"]["instructions"])

    def test_assignment_with_old_keys_gives_empty_catalog(self):
        r = self.session([("list", {"category": "data"})], {"dziedziny": ["data"], "programy": ["jq"], "wszystkie": False})
        self.assertIn("Nie ma kategorii", self.text(r[2]))

    def test_assignment_blocks_run_outside(self):
        r = self.session([("run", {"command": "ffmpeg9 -version"})], {"categories": ["data"], "all": False})
        self.assertIn("spoza przydziału", self.text(r[2]))

    def test_unreadable_assignment_gives_empty_catalog(self):
        env = dict(self.env, DANACO_ASSIGNMENT=str(Path(self.tmp.name) / "brak.json"))
        out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}) + "\n",
            text=True, capture_output=True, env=env, check=True).stdout
        self.assertIn("nieczytelny", json.loads(out)["result"]["instructions"])

    def test_unknown_tool_is_error(self):
        out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "x", "arguments": {}}}) + "\n",
            text=True, capture_output=True, env=self.env, check=True).stdout
        self.assertEqual(json.loads(out)["error"]["code"], -32602)


if __name__ == "__main__":
    unittest.main()
