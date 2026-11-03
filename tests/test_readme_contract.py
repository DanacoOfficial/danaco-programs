"""Zgodność `README.md` katalogu z kodem: narzędzia, parametry, zmienne sterujące, kody błędów i stany dziennika.

Źródła prawdy: odpowiedź `tools/list` każdego serwera z `servers.tsv` (poziomy schematu `basic`, `standard`, `full`), kod `*.py`
katalogu (zmienne `DCC_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*`), `mcp_core.ERROR_CODES` oraz `activity.STATUS_LABELS`.
Tabele parametrów README są generowane z `tools/list`: `DCC_README_DUMP=1 pytest -s -k dump` na pliku
`/danaco-nexus/danaco-config/danaco-mcp-programs-config/tests/test_readme_contract.py` wypisuje na standardowe wyjście tabele do wklejenia w README; test porównuje je z README wiersz po wierszu.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
sys.path.insert(0, ROOT)

import activity  # noqa: E402
import mcp_core  # noqa: E402

REQUEST = "\n".join(json.dumps(m) for m in (
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                                                    "clientInfo": {"name": "readme-contract", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})) + "\n"
DEFAULT_SENTENCE = re.compile(r"\s*Domyślnie\s+(.+?)\.?\s*$", re.S)
VARIABLE_LITERAL = re.compile(r"\b(?:DCC_TOOLS|DANACO_CODE_CLI_TOOLS)_[A-Z0-9_]*[A-Z0-9]\b")
SETTING_CALL = re.compile(r'\bsetting\(\s*("[A-Z]+"|area)\s*,\s*"([A-Z][A-Z0-9_]*)"')
#: Obszar zmiennych czytanych bez jawnego obszaru: parametr podany jako pierwszy napis wielkimi literami argumentu wywołania.
FILE_AREAS = {"danaco-files-mcp.py": "FILES", "files_ops.py": "FILES", "files_read_tools.py": "FILES", "files_search.py": "FILES",
              "files_state.py": "FILES", "files_write_tools.py": "FILES", "danaco-shell-mcp.py": "SHELL", "shell_jobs.py": "SHELL",
              "danaco-web-mcp.py": "WEB", "web_http.py": "WEB", "web_render.py": "WEB", "danaco-tasks-mcp.py": "TASKS",
              "tasks_store.py": "TASKS", "tasks_views.py": "TASKS"}
PARAMETER_ARGUMENT = re.compile(r'(?:\w*[sS]etting\w*|\b_opt|\bresolve_diff_mode)\([^"()]*?"([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*)"'
                                r'|\bcapped_limit\(.*"(LIMIT_[A-Z0-9_]+)"\)')
NOT_VARIABLES = {"LC_ALL", "GET", "HEAD", "POST", "TERM", "INT", "HUP", "KILL", "HOME", "PATH", "TMPDIR", "CORE", "FILES", "SHELL",
                 "WEB", "TASKS"}
NOT_VARIABLE_PREFIXES = ("CLAUDE_", "DANACO_", "DCC_")
NOT_VARIABLE_NAMES: set[str] = set()
NAMING_MARK = re.compile(r"\s*<!-- nazwy-ok -->\s*$")  # oznaczenie walidatora nazewnictwa na końcu wiersza tabeli
FIXED_SCHEMA_SERVERS = ("danaco-programs-mcp.py", "danaco-agents-mcp.py")  # schemat niezależny od poziomu schematu
README_HEADS = ("Parametr", "Typ", "Wymagane", "Domyślna", "Poziom", "Opis")


def server_files() -> list[tuple[str, str]]:
    result = []
    with open(os.path.join(ROOT, "servers.tsv"), encoding="utf-8") as stream:
        for line in stream:
            if line.strip() and not line.startswith("#"):
                name, file = line.rstrip("\n").split("\t")[:2]
                result.append((name, file))
    return result


def list_tools(file: str, level: str) -> list[dict]:
    env = {"PYTHONDONTWRITEBYTECODE": "1", "DCC_TOOLS_CORE_SCHEMA_LEVEL": level}
    done = subprocess.run(["/usr/bin/python3", "-I", os.path.join(ROOT, file)], input=REQUEST, capture_output=True, text=True,
                          env=env, timeout=60, check=False)
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message.get("id") == 2:
            return message["result"]["tools"]
    raise AssertionError(f"{file}: brak odpowiedzi tools/list, stderr: {done.stderr[-300:]}")


def escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def type_text(definition: dict) -> str:
    kind = definition.get("type", "")
    if kind == "array":
        item = definition.get("items", {}).get("type", "object")
        text = f"array[{item}]"
        if "maxItems" in definition:
            text += f" ≤{definition['maxItems']}"
        return text
    if "enum" in definition:
        text = "enum " + "/".join(str(v) for v in definition["enum"])
    else:
        text = kind
    low, high = definition.get("minimum"), definition.get("maximum")
    if low is not None or high is not None:
        text += f" {'' if low is None else low}…{'' if high is None else high}"
    if "maxLength" in definition:
        text += f" ≤{definition['maxLength']} zn."
    return text


def split_default(definition: dict) -> tuple[str, str]:
    description = definition.get("description", "")
    found = DEFAULT_SENTENCE.search(description)
    if found:
        return description[:found.start()].strip(), found.group(1)
    return description.strip(), str(definition["default"]) if "default" in definition else "brak"


def tool_rows(file: str) -> dict[str, list[list[str]]]:
    """Wiersze tabel parametrów: narzędzie → [parametr, typ, wymagane, domyślna, poziom, opis]."""
    levels = {level: {t["name"]: t for t in list_tools(file, level)} for level in ("basic", "standard", "full")}
    rows: dict[str, list[list[str]]] = {}
    for name, tool in levels["full"].items():
        schema = tool["inputSchema"]
        required = set(schema.get("required", []))
        table = []
        for param, definition in schema.get("properties", {}).items():
            level = "wszystkie" if file in FIXED_SCHEMA_SERVERS else next(
                lv for lv in ("basic", "standard", "full") if param in levels[lv][name]["inputSchema"].get("properties", {}))
            description, default = split_default(definition)
            table.append([f"`{param}`", f"`{type_text(definition)}`", "tak" if param in required else "nie", escape(default),
                          level, escape(description)])
        rows[name] = table
    return rows


def render_table(table: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(README_HEADS) + " |", "|" + "---|" * len(README_HEADS)]
    lines += ["| " + " | ".join(row) + " |" for row in table]
    return lines


def readme_tables() -> dict[str, list[str]]:
    """Tabele parametrów README: narzędzie z nagłówka `#### `nazwa`` → wiersze tabeli bez nagłówków."""
    result: dict[str, list[str]] = {}
    current = None
    with open(README, encoding="utf-8") as stream:
        for line in stream.read().splitlines():
            head = re.match(r"^#### `(danaco_[a-z_]+)`", line)
            if head:
                current = head.group(1)
                result[current] = []
            elif line.startswith("#"):
                current = None
            elif current and line.startswith("| `"):
                result[current].append(NAMING_MARK.sub("", line))
    return result


def readme_section_rows(title: str) -> list[str]:
    """Wiersze tabeli pod nagłówkiem `### title`."""
    rows, active = [], False
    with open(README, encoding="utf-8") as stream:
        for line in stream.read().splitlines():
            if line.startswith("#"):
                active = line.lstrip("# ").strip() == title
            elif active and line.startswith("| `"):
                rows.append(line)
    return rows


def code_variables() -> set[str]:
    """Zmienne sterujące czytane w kodzie: nazwy pełne, składane z obszaru i parametru oraz głowy obszarów."""
    names: set[str] = set()
    for file in sorted(os.listdir(ROOT)):
        path = os.path.join(ROOT, file)
        if not file.endswith(".py") or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as stream:
            source = stream.read()
        names.update(VARIABLE_LITERAL.findall(source))
        if "DANACO_CODE_CLI_TOOLS_{" in source:
            names.update(f"DANACO_CODE_CLI_TOOLS_{area}_ENABLED" for area in mcp_core.AREAS)
        for area_token, param in SETTING_CALL.findall(source):
            names.add(f"DCC_TOOLS_{area_token.strip(chr(34)) if area_token.startswith(chr(34)) else 'CORE'}_{param}")
        area = FILE_AREAS.get(file)
        if area:
            for first, second in PARAMETER_ARGUMENT.findall(source):
                param = first or second
                if param not in NOT_VARIABLES and not param.startswith(NOT_VARIABLE_PREFIXES):
                    names.add(f"DCC_TOOLS_{area}_{param}")
    return {name for name in names if not name.endswith("_")} - NOT_VARIABLE_NAMES


def readme_variables() -> list[str]:
    return [re.match(r"\| `([A-Z0-9_]+)`", row).group(1) for row in readme_section_rows("Zmienne sterujące")]


class ReadmeContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {}
        cls.owner = {}
        for server, file in server_files():
            for tool, table in tool_rows(file).items():
                cls.rows[tool] = table
                cls.owner[tool] = server
        cls.documented = readme_tables()

    def test_dump(self):
        if os.environ.get("DCC_README_DUMP") != "1":
            self.skipTest("DCC_README_DUMP=1 wypisuje tabele parametrów")
        for server, _file in server_files():
            for tool in (t for t, owner in self.owner.items() if owner == server):
                print(f"\n#### `{tool}`\n")
                print("\n".join(render_table(self.rows[tool])))
        print("\nZMIENNE", len(code_variables()))
        print("\n".join(sorted(code_variables())))

    def test_tool_names_match_tools_list(self):
        self.assertEqual(set(self.documented), set(self.rows))
        self.assertEqual(len(self.rows), 25)

    def test_parameter_tables_match_tools_list(self):
        for tool, table in self.rows.items():
            expected = ["| " + " | ".join(row) + " |" for row in table]
            self.assertEqual(self.documented.get(tool), expected, f"Tabela parametrów {tool} różni się od tools/list")

    def test_variables_match_code(self):
        documented = readme_variables()
        self.assertEqual(len(documented), len(set(documented)), "Zmienna opisana dwukrotnie")
        self.assertEqual(set(documented), code_variables())

    def test_error_codes_match_core(self):
        rows = readme_section_rows("Kody błędów")
        self.assertEqual([re.match(r"\| `([a-z_]+)`", row).group(1) for row in rows], list(mcp_core.ERROR_CODES))

    def test_activity_statuses_match_code(self):
        rows = readme_section_rows("Stany dziennika aktywności")
        self.assertEqual([re.match(r"\| `([a-z_]+)`", row).group(1) for row in rows], list(activity.STATUS_LABELS))

    def test_servers_listed(self):
        with open(README, encoding="utf-8") as stream:
            text = stream.read()
        for server, _file in server_files():
            self.assertIn(f"### Serwer `{server}`", text)


if __name__ == "__main__":
    unittest.main()
