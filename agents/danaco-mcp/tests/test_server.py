# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Testy serwera MCP danaco-programs-mcp (JSON-RPC po stdio) na tymczasowym katalogu programów.

Uruchomienie: pytest z plikiem test_server.py. Serwer startuje w trybie local z katalogiem wymiany w katalogu
tymczasowym, więc testy nie dotykają /danaco-nexus.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parents[1] / "danaco-programs-mcp.py"
S, C, D, R, V = ("danaco_programs_search", "danaco_programs_catalog", "danaco_programs_describe", "danaco_programs_run",
                 "danaco_vm_catalog")
TOOLS = {S, C, D, R, V}
CATEGORY_TOOLS = {f"danaco_programs_{category}" for category in ("code", "danaco", "data", "video")}  # kategorie katalogu testowego
RETIRED = ("search", "describe", "run", "categories", "list", "vms", "vm", "programs_data")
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
                        DANACO_EXCHANGE_DIR=str(self.exchange), HOME=str(root), TMPDIR=str(root),
                        DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT="1", MAX_MCP_OUTPUT_TOKENS="25000")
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
        return response["result"]["content"][0]["text"].partition("\n")[2]

    def test_tools_list_names_and_parameters(self):
        tools = self.session([])[1]["result"]["tools"]
        self.assertEqual({t["name"] for t in tools}, TOOLS | CATEGORY_TOOLS)
        for name in CATEGORY_TOOLS:  # narzędzie „otwórz kategorię”: jedno opcjonalne pole query
            by_category = next(t for t in tools if t["name"] == name)
            self.assertEqual(list(by_category["inputSchema"]["properties"]), ["query"], name)
            self.assertNotIn("required", by_category["inputSchema"], name)
        names = {t["name"] for t in tools} | {p for t in tools for p in t["inputSchema"]["properties"]}
        self.assertEqual(names & POLISH_NAMES, set())
        by_name = {t["name"]: t for t in tools}
        self.assertEqual(set(by_name[R]["inputSchema"]["properties"]), {"command", "files", "results_dir", "timeout_s", "keep_job"})
        self.assertEqual(set(by_name[D]["inputSchema"]["properties"]), {"name", "include_skill"})
        self.assertEqual(set(by_name[S]["inputSchema"]["properties"]), {"query", "category", "kind", "limit"})
        self.assertEqual(set(by_name[C]["inputSchema"]["properties"]), {"category"})
        self.assertEqual(set(by_name[V]["inputSchema"]["properties"]), {"pool", "include_skill"})
        self.assertEqual(by_name[C]["inputSchema"]["properties"]["category"]["enum"], ["code", "danaco", "data", "video"])
        for tool in tools:
            self.assertNotIn("_meta", tool, tool["name"])

    def test_tools_follow_engine_pattern(self):
        """Wzór narzędzi Code CLI: nazwa w [a-zA-Z0-9_-] do 64 znaków z prefiksem MCP, opis krótki do 160 i długi do 2000 znaków,
        płaski schemat bez pól dodatkowych, opis każdego pola pełnym zdaniem, tytuł i adnotacje."""
        tools = self.session([])[1]["result"]["tools"]
        for tool in tools:
            with self.subTest(tool=tool["name"]):
                full_name = f"mcp__danaco-programs-mcp__{tool['name']}"
                self.assertRegex(full_name, r"^[a-zA-Z0-9_-]{1,64}$")
                self.assertTrue(tool["name"].startswith("danaco_"))
                self.assertLessEqual(len(tool["description"]), 2000)
                self.assertLessEqual(len(tool["description"].split("\n", 1)[0]), 160)
                self.assertIn("# Instrukcje", tool["description"])
                self.assertIn("NIE", tool["description"])
                self.assertTrue(tool["title"])
                self.assertIn("readOnlyHint", tool["annotations"])
                schema = tool["inputSchema"]
                self.assertIs(schema["additionalProperties"], False)
                for field, definition in schema["properties"].items():
                    self.assertRegex(definition["description"], r"^[A-ZĄĆĘŁŃÓŚŹŻ].*\.$", field)
                    self.assertNotEqual(definition.get("type"), "object", field)

    def test_retired_tool_names_are_rejected(self):
        for name in ("szukaj", "opis", "uruchom", "dzialy", "lista", "maszyny", "maszyna", *RETIRED):
            out = subprocess.run([sys.executable, str(SERVER)], input=json.dumps(
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": name, "arguments": {}}}) + "\n",
                text=True, capture_output=True, env=self.env, check=True).stdout
            self.assertEqual(json.loads(out)["error"]["code"], -32602, name)

    def test_unknown_and_invalid_arguments_rejected_with_sentence(self):
        r = self.session([(S, {"zapytanie": "json"}), (D, {"name": "jq", "full": False}), (S, {"query": "json", "limit": 99}),
                          (S, {"query": "json", "limit": "5"}), (R, {"command": "true", "keep": True}),
                          (D, {"name": "jq", "include_skill": "tak"}), (S, {"query": "json", "category": "brak"})])
        for response in (r[2], r[3], r[4], r[6], r[7], r[8]):
            self.assertTrue(response["result"]["isError"], response)
            self.assertTrue(self.text(response).startswith("Błąd argumentów: "), self.text(response))
            self.assertTrue(self.text(response).rstrip().endswith("."), self.text(response))
        self.assertIn("Pola zapytanie nie należą do narzędzia", self.text(r[2]))
        self.assertIn("od 1 do 60", self.text(r[4]))
        self.assertFalse(r[5]["result"]["isError"])
        self.assertIn("- jq", self.text(r[5]))

    def catalog_resource(self) -> str:
        """Tekst zasobu `danaco://programs/catalog` (resources/read) w sesji na katalogu testowym."""
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                 {"jsonrpc": "2.0", "id": 2, "method": "resources/read", "params": {"uri": "danaco://programs/catalog"}}]
        out = subprocess.run([sys.executable, str(SERVER)], input="\n".join(json.dumps(m) for m in lines) + "\n", text=True,
                             capture_output=True, env=self.env, check=True, timeout=60).stdout
        return next(json.loads(line) for line in out.splitlines() if json.loads(line)["id"] == 2)["result"]["contents"][0]["text"]

    def test_instructions_stage_one_groups_limited_and_below_description_limit(self):
        """Instrukcja serwera jest krótka (zasady trzech poziomów); wykaz kategorii z limitem opisu leży w zasobie katalogu."""
        instructions = self.session([])[0]["result"]["instructions"]
        self.assertNotIn("Kategorie (4, razem 5 programów):", instructions)
        self.assertIn("danaco_programs_<kategoria>", instructions)
        resource = self.catalog_resource()
        self.assertIn("Kategorie (4, razem 5 programów):", resource)
        group_lines = [w for w in resource.splitlines() if re.match(r"^- (data|video|code|danaco) \(", w)]
        self.assertEqual(len(group_lines), 4)
        for line in group_lines:
            self.assertLessEqual(len(line), 500 + 40, line[:60])
        self.assertTrue(next(w for w in group_lines if w.startswith("- data")).endswith("…"))
        self.assertLess(len(instructions), 40000)
        self.assertLess(len(resource), 40000)
        for forbidden in ("punkt końcow", "szukaj", "uruchom`", "dawn", "Claude", "dostawc"):  # nazwy-ok
            self.assertNotIn(forbidden, instructions)
        self.assertIsNone(re.search(r"w(l|ł)a(s|ś)ciciel|owner|miejsc[aeu]", instructions, re.IGNORECASE))  # nazwy-ok

    def test_category_tool_reuses_catalog_listing_and_search(self):
        """Narzędzie kategorii bez query daje wykaz jak `catalog` z category, z query wynik `search` zawężony do kategorii."""
        r = self.session([("danaco_programs_data", {}), (C, {"category": "data"}), ("danaco_programs_data", {"query": "jq"}),
                          (S, {"query": "jq", "category": "data", "limit": 30}), ("danaco_programs_data", {"query": "j"}),
                          ("danaco_programs_data", {"kategoria": "data"})])
        self.assertEqual(self.text(r[2]), self.text(r[3]))
        self.assertEqual(self.text(r[4]), self.text(r[5]))
        self.assertIn("- jq", self.text(r[4]))
        self.assertTrue(r[6]["result"]["isError"])  # query krótsze niż 2 znaki
        self.assertTrue(r[7]["result"]["isError"])  # pole spoza schematu

    def test_list_stage_two_limits_line_length(self):
        r = self.session([(C, {"category": "data"}), (C, {"category": "code"})])
        jq_line = next(w for w in self.text(r[2]).splitlines() if w.startswith("- jq"))
        self.assertLessEqual(len(jq_line), 250 + len("- jq (+skill): "))
        self.assertTrue(jq_line.endswith("…"))
        self.assertIn("- wc [skill opcjonalny]:", self.text(r[3]))

    def test_describe_stage_three_card_limited_and_skill_appended(self):
        r = self.session([(D, {"name": "jq"}), (D, {"name": "jq", "include_skill": False})])
        full, short = self.text(r[2]), self.text(r[3])
        self.assertIn("Treść jq-skill.", full)
        self.assertNotIn("--- SKILL:", short)
        card = short.split("\n[opis skrócony")[0]
        header = card.split("\n", 2)[2]
        self.assertLessEqual(len(header), 1500)
        self.assertIn("[opis skrócony do 1500 znaków; pełny wpis:", short)
        self.assertNotIn("Test działania", short)

    def test_result_limit_with_remainder_in_file(self):
        r = self.session([(D, {"name": "duzy"}), (C, {})])
        text = self.text(r[2])
        self.assertLessEqual(len(text), 10000 + 400)
        match = re.search(r"całość: (\S+) \(odczytaj plik narzędziem mcp__danaco-files-mcp__danaco_read\)", text)
        self.assertIsNotNone(match, text[-300:])
        self.assertEqual(len(Path(match.group(1)).read_text(encoding="utf-8")), len("Wiersz skilla.\n" * 3000) + len(
            "---\nname: duzy-skill\ndescription: opis duzy-skill\n---\n"))

    def test_search_describe_list_categories(self):
        r = self.session([(S, {"query": "json"}), (D, {"name": "jq"}), (C, {"category": "data"}),
                          (C, {}), (S, {"query": "wc", "category": "code"})])
        search, describe, listing, categories, filtered = (self.text(x) for x in r[2:])
        self.assertIn("- jq (+skill) [data]", search)
        self.assertIn("Treść jq-skill.", describe)
        self.assertIn("- jq:", listing)
        self.assertIn("Kategorie katalogu", categories)
        self.assertIn("wc", filtered)

    def test_optional_skill_marker(self):
        r = self.session([(D, {"name": "wc"}), (C, {"category": "code"})])
        self.assertIn("[skill opcjonalny]", self.text(r[2]))
        self.assertIn("wc [skill opcjonalny]", self.text(r[3]))

    def test_run_output_limited_with_full_output_in_results_dir(self):
        results = Path(self.tmp.name) / "wyniki-duze"
        r = self.session([(R, {"command": 'seq 1 5000; seq 1 3000 >&2; echo koniec', "results_dir": str(results)}),
                          (R, {"command": "echo krotko", "results_dir": str(Path(self.tmp.name) / "wyniki-male")})])
        text = self.text(r[2])
        stdout_part = text.split("--- stdout ---\n")[1].split("\n\n--- stderr ---")[0]
        stderr_part = text.split("--- stderr ---\n")[1].split("\n\nWyniki:")[0]
        for part in (stdout_part, stderr_part):
            self.assertLessEqual(len(part), 4300)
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
        r = self.session([(R, {"command": 'cat "$INPUT_DIR/wejscie.txt" > "$OUTPUT_DIR/ok.txt"; env > "$OUTPUT_DIR/env.txt"',
                                   "files": [str(source)], "results_dir": str(results)})])
        self.assertIn("kod wyjścia 0", self.text(r[2]))
        self.assertEqual((results / "ok.txt").read_text(encoding="utf-8"), "dane")
        environment = (results / "env.txt").read_text(encoding="utf-8")
        self.assertIn("INPUT_DIR=", environment)
        self.assertNotIn("WE=", environment)
        self.assertNotIn("WY=", environment)

    def test_run_and_server_environment_without_tokens(self):
        results = Path(self.tmp.name) / "wyniki-srodowisko"
        env = dict(self.env, **SECRETS, DANACO_CODE_CLI_TEST_VALUE="1")
        process = self.start(env)
        requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": R, "arguments": {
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
        self.assertIn("DANACO_CODE_CLI_TEST_VALUE", names)
        self.assertNotIn("DANACO_CODE_CLI_TEST_VALUE", command_names)
        self.assertIn("kod wyjścia 0", call["result"]["content"][0]["text"])

    def test_vm_and_vms(self):
        r = self.session([(V, {"pool": "linux"}), (V, {"pool": "design-studio"}), (V, {"pool": "nie-ma"}),
                          (V, {}), (V, {"zone": "linux"}), (V, {"pool": "linux", "include_skill": False}),
                          (V, {"include_skill": False})])
        self.assertIn("Maszyna linux — Debian 13", self.text(r[2]))
        self.assertIn("Treść ", self.text(r[2]))
        self.assertIn("Wspólna nazwa", self.text(r[3]))
        self.assertIn("Maszyna „nie-ma” nie istnieje", self.text(r[4]))
        self.assertIn("Maszyny (2)", self.text(r[5]))
        self.assertIn("Pola zone nie należą do narzędzia", self.text(r[6]))
        self.assertNotIn("--- SKILL:", self.text(r[7]))
        self.assertIn("działa wyłącznie razem z polem pool", self.text(r[8]))

    def test_assignment_keys_and_categories(self):
        for assignment in ({"categories": ["data"], "programs": [], "all": False},
                           {"categories": ["Data"], "programs": ["jq"]}):
            with self.subTest(assignment=assignment):
                r = self.session([(S, {"query": "wc"}), (C, {"category": "data"})], assignment)
                self.assertIn("Brak wyników", self.text(r[2]))
                self.assertIn("- jq:", self.text(r[3]))
                self.assertIn("ograniczony przydziałem", r[0]["result"]["instructions"])

    def test_assignment_with_old_keys_gives_empty_catalog(self):
        r = self.session([(C, {"category": "data"})], {"dziedziny": ["data"], "programy": ["jq"], "wszystkie": False})
        self.assertIn("Kategoria „data” nie istnieje", self.text(r[2]))

    def test_assignment_blocks_run_outside(self):
        r = self.session([(R, {"command": "ffmpeg9 -version"})], {"categories": ["data"], "all": False})
        self.assertIn("spoza przydziału", self.text(r[2]))
        self.assertEqual(r[2]["result"]["structuredContent"]["type"], "blocked")
        self.assertTrue(r[2]["result"]["isError"])

    def test_run_structured_content_matches_output_schema(self):
        results = Path(self.tmp.name) / "wyniki-struktura"
        r = self.session([(R, {"command": "echo ok > wynik.txt", "results_dir": str(results)}),
                          (R, {"command": "exit 3", "results_dir": str(results) + "-blad"}),
                          (R, {"command": "true", "files": ["/nie/ma/pliku"]})])
        schema = next(t for t in r[1]["result"]["tools"] if t["name"] == R)["outputSchema"]
        for response, kind in ((r[2], "success"), (r[3], "error"), (r[4], "error")):
            data = response["result"]["structuredContent"]
            self.assertEqual(data["type"], kind)
            self.assertEqual(set(schema["required"]) - set(data), set())
            self.assertEqual(set(data) - set(schema["properties"]), set())
        success = r[2]["result"]["structuredContent"]
        self.assertEqual((success["exitCode"], success["resultsDir"], success["truncated"]), (0, str(results), False))
        self.assertEqual(success["files"], [str(results / "wynik.txt")])
        self.assertEqual(r[3]["result"]["structuredContent"]["exitCode"], 3)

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
