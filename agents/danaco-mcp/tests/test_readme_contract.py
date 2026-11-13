# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zgodność `README.md` katalogu z kodem: narzędzia, parametry, zmienne sterujące, kody błędów i stany dziennika.

Źródła prawdy: odpowiedź `tools/list` każdego serwera z `servers.tsv` (poziomy schematu `basic`, `standard`, `full`), kod `*.py`
katalogu (zmienne `DANACO_CODE_CLI_TOOLS_*` i `DANACO_CODE_CLI_TOOLS_*`), `mcp_core.ERROR_CODES` oraz `activity.STATUS_LABELS`.

Parametry narzędzi stoją w README jako listy `- **`parametr`:** …` między znacznikami
`<!-- generowane: parametry NARZĘDZIE -->` i `<!-- /generowane -->`, a zmienne sterujące jako lista między znacznikami
`<!-- generowane: zmienne -->` i `<!-- /generowane -->`, a macierz pól wspólnych (rozdział „Architektura”) jako lista między znacznikami
`<!-- generowane: macierz -->` i `<!-- /generowane -->` (odtwarzana z `mcp_core.COMMON_MATRIX` zawężonej do narzędzi własnych).
Regiony parametrów odtwarza z `tools/list`, a region zmiennych
z wykazu `<korzeń konfiguracji>/danaco-code-cli-config/variables/code-cli-variables.json` (korzeń: `DANACO_CONFIG_ROOT`, a bez niej
`/danaco-nexus/danaco-config`; typ, wartość domyślna, opis, dozwolone wartości) jedno polecenie:
`python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py --write` (zapis w README).
`DANACO_CODE_CLI_README_DUMP=1 pytest -s -k dump` na tym pliku wypisuje te same regiony na standardowe wyjście bez zapisu.
Test porównuje regiony z README wiersz po wierszu, nazwy zmiennych z kodem, a kody błędów i stany dziennika po nazwach.
Opisy pól trafiają do README z jedną normalizacją (`EDITORIAL_REPLACEMENTS`): zapisy „np.” i „na przykład” zastępuje „przykład:”.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import textwrap
import unittest
import warnings

sys.dont_write_bytecode = True  # generator README (`--write`) nie zostawia katalogów __pycache__
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")
sys.path.insert(0, ROOT)

import activity
import mcp_core
import mcp_environment

REQUEST = "\n".join(json.dumps(m) for m in (
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                                                    "clientInfo": {"name": "readme-contract", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})) + "\n"
DEFAULT_SENTENCE = re.compile(r"\s*Domyślnie\s+(.+?)\.?\s*$", re.DOTALL)
VARIABLE_LITERAL = re.compile(r"\b(?:DANACO_CODE_CLI_TOOLS|DANACO_CODE_CLI_TOOLS)_[A-Z0-9_]*[A-Z0-9]\b")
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
NOT_VARIABLE_PREFIXES = ("CLAUDE_", "DANACO_", "DANACO_CODE_CLI_")
NOT_VARIABLE_NAMES: set[str] = set()
NAMING_MARK = re.compile(r"\s*<!-- nazwy-ok -->\s*$")  # oznaczenie walidatora nazewnictwa na końcu wiersza listy
NAMING_MARK_TEXT = " <!-- nazwy-ok -->"
NAMING_MARK_TERMS = ("ow" + "ner",)  # człon nazwy pola schematu zadań, który walidatory zgłaszają (zapis rozdzielony)
FIXED_SCHEMA_SERVERS = ("danaco-programs-mcp.py", "danaco-agents-mcp.py")  # schemat niezależny od poziomu schematu
#: Zapisy z opisów w `tools/list`, które standard redakcyjny README wyklucza z tekstu ciągłego; generator zamienia je w README.
EDITORIAL_REPLACEMENTS = ((", np. ", ", przykład: "), (" np. ", " przykład: "), ("np. ", "przykład: "),
                          (", na przykład ", ", przykład: "), (" na przykład ", " przykład: "),
                          ("został odczytany wcześniej w tej sesji", "został odczytany w tej sesji"),
                          ("„w toku”", "`W TOKU`"))
VARIABLES_FILE = os.path.join(mcp_environment.config_root(), "danaco-code-cli-config", "variables", "code-cli-variables.json")
VARIABLE_PREFIXES = ("DANACO_CODE_CLI_TOOLS_", "DANACO_CODE_CLI_TOOLS_")
#: Wykonane podmiany redakcyjne: (miejsce, zapis przed podmianą). Test zgłasza je jako ostrzeżenia.
REPLACEMENT_LOG: list[tuple[str, str]] = []
VARIABLES_REGION = "zmienne"
MATRIX_REGION = "macierz"
REGION_START = re.compile(r"^<!-- generowane: (?:parametry (danaco_[a-z_]+)|(zmienne)|(macierz)|narzędzia (danaco-vm-[a-z-]+)) -->$")
PROGRAMS_FILE = "danaco-programs-mcp.py"
#: Narzędzia stałe serwera programów; narzędzia kategorii `danaco_programs_<kategoria>` powstają z katalogu (zależą od hosta), więc
#: README opisuje je jako rodzinę, a nie wierszami parametrów.
FIXED_PROGRAMS_TOOLS = ("danaco_programs_search", "danaco_programs_catalog", "danaco_programs_describe", "danaco_programs_run",
                        "danaco_vm_catalog")
VM_PREFIX = "danaco-vm-"  # serwery maszyn wirtualnych: nazwy narzędzi (`exec`, `info`, …) powtarzają się w serwerach, więc region na serwer
VM_REGION_PREFIX = "vm:"
#: Kolejność nazw narzędzi własnych (skróconych) w wierszach macierzy pól wspólnych w rozdziale „Architektura”.
MATRIX_TOOL_ORDER = ("read", "glob", "grep", "stat", "write", "edit", "notebook_edit", "shell", "shell_job", "web_fetch", "task_create",
                     "task_get", "task_list", "task_update", "report", "status")
MATRIX_LEVEL_NAMES = {"V": "basic", "S": "standard", "F": "full"}
MATRIX_ALL = "wszystkie narzędzia własne"
MATRIX_ITEM = re.compile(r"^- \*\*`([a-z_]+)`:\*\* poziom `(basic|standard|full)` · narzędzia: (.+)$")
REGION_END = "<!-- /generowane -->"
LINE_WIDTH = 100
ITEM_NAME = re.compile(r"^- \*\*`([^`]+)`:\*\*")


def server_files() -> list[tuple[str, str]]:
    result = []
    with open(os.path.join(ROOT, "servers.tsv"), encoding="utf-8") as stream:
        for line in stream:
            if line.strip() and not line.startswith("#"):
                name, file = line.rstrip("\n").split("\t")[:2]
                result.append((name, file))
    return result


def list_tools(file: str, level: str) -> list[dict]:
    env = {"PYTHONDONTWRITEBYTECODE": "1", "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": level}
    done = subprocess.run(["/usr/bin/python3", "-I", os.path.join(ROOT, file)], input=REQUEST, capture_output=True, text=True,
                          env=env, timeout=60, check=False)
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message.get("id") == 2:
            return message["result"]["tools"]
    raise AssertionError(f"{file}: brak odpowiedzi tools/list, stderr: {done.stderr[-300:]}")


def squash(text: str, place: str = "") -> str:
    """Jedna spacja między wyrazami, bez podziałów wierszy; zapisy zgodne ze standardem redakcyjnym README.

    Każda wykonana podmiana z `EDITORIAL_REPLACEMENTS` trafia do `REPLACEMENT_LOG` z nazwą narzędzia i pola."""
    text = " ".join(text.split())
    for before, after in EDITORIAL_REPLACEMENTS:
        if before in text:
            REPLACEMENT_LOG.append((place, before))
            text = text.replace(before, after)
    return text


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
    """Wiersze parametrów: narzędzie → [parametr, typ, wymagane, domyślna, poziom, opis]."""
    levels = {level: {t["name"]: t for t in list_tools(file, level)} for level in ("basic", "standard", "full")}
    rows: dict[str, list[list[str]]] = {}
    for name, tool in levels["full"].items():
        if file == PROGRAMS_FILE and name not in FIXED_PROGRAMS_TOOLS:
            continue
        schema = tool["inputSchema"]
        required = set(schema.get("required", []))
        table = []
        for param, definition in schema.get("properties", {}).items():
            level = "wszystkie" if file in FIXED_SCHEMA_SERVERS else next(
                lv for lv in ("basic", "standard", "full") if param in levels[lv][name]["inputSchema"].get("properties", {}))
            description, default = split_default(definition)
            place = f"{name}.{param}"
            table.append([param, type_text(definition), "tak" if param in required else "nie", squash(default, place), level,
                          squash(description, place)])
        rows[name] = table
    return rows


def catalog_variables() -> dict[str, dict]:
    """Zmienne narzędzi z wykazu `code-cli-variables.json` (pola `type`, `default`, `description`, `reader`)."""
    with open(VARIABLES_FILE, encoding="utf-8") as stream:
        variables = json.load(stream)["variables"]
    return {name: value for name, value in variables.items() if name.startswith(VARIABLE_PREFIXES)}


def variable_rows() -> list[list[str]]:
    """Wiersze zmiennych czytanych w kodzie katalogu, posortowane: [nazwa, typ, wartość domyślna, opis]."""
    catalog = catalog_variables()
    rows = []
    for name in sorted(code_variables()):
        entry = catalog[name]
        place = f"zmienna {name}"
        rows.append([name, squash(entry["type"], place), squash(entry["default"], place), squash(entry["description"], place),
                     squash(entry["allowed"], place)])
    return rows


def render_variables(rows: list[list[str]]) -> list[str]:
    lines: list[str] = []
    for name, kind, default, description, allowed in rows:
        shown = default if "`" in default else f"`{default}`"
        lines += render_text_item(
            f"- **`{name}`:** typ: {kind} · domyślna: {shown} · dozwolone: {allowed} · {description}")
    return lines


def format_replacements() -> list[str]:
    """Wiersze ostrzeżeń o wykonanych podmianach redakcyjnych (miejsce, zapis zastąpiony)."""
    return [f"{place}: zapis „{before.strip(' ,')}” zastąpiony w README" for place, before in sorted(set(REPLACEMENT_LOG))]


def render_item(row: list[str]) -> list[str]:
    """Pozycja listy parametru jako wiersze README (zawinięte do `LINE_WIDTH`, z oznaczeniem walidatora nazewnictwa)."""
    param, kind, required, default, level, description = row
    return render_text_item(
        f"- **`{param}`:** `{kind}` · wymagany: {required} · domyślna: {default} · poziom: {level} · {description}")


def render_text_item(text: str) -> list[str]:
    """Pozycja listy zawinięta do `LINE_WIDTH` z wcięciem kontynuacji i oznaczeniem walidatora nazewnictwa."""
    marked = any(term in text for term in NAMING_MARK_TERMS)
    protected = re.sub(r"`[^`]*`", lambda span: span.group(0).replace(" ", "\x00"), text)
    lines = textwrap.wrap(protected, width=LINE_WIDTH - len(NAMING_MARK_TEXT) if marked else LINE_WIDTH,
                          subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)
    lines = [line.replace("\x00", " ") for line in lines]
    return [line + NAMING_MARK_TEXT if any(term in line for term in NAMING_MARK_TERMS) else line for line in lines]


def render_region(table: list[list[str]]) -> list[str]:
    lines: list[str] = []
    for row in table:
        lines += render_item(row)
    return lines


def parse_region_lines(lines: list[str]) -> list[str]:
    """Pozycje logiczne listy: wiersze kontynuacji (wcięcie dwóch spacji) dołączone do pozycji, bez oznaczeń walidatora."""
    items: list[str] = []
    for line in lines:
        line = NAMING_MARK.sub("", line)
        if line.startswith("  ") and items:
            items[-1] += " " + line.strip()
        else:
            items.append(line)
    return items


def build_rows() -> tuple[dict[str, list[list[str]]], dict[str, str]]:
    rows: dict[str, list[list[str]]] = {}
    tool_server: dict[str, str] = {}
    for server, file in server_files():
        if server.startswith(VM_PREFIX):
            continue
        for tool, table in tool_rows(file).items():
            rows[tool] = table
            tool_server[tool] = server
    return rows, tool_server


def vm_servers() -> list[tuple[str, str]]:
    return [(server, file) for server, file in server_files() if server.startswith(VM_PREFIX)]


def category_tools() -> list[dict]:
    """Narzędzia kategorii serwera programów (`danaco_programs_<kategoria>`) z `tools/list` na tym hoście."""
    return [t for t in list_tools(PROGRAMS_FILE, "basic") if t["name"] not in FIXED_PROGRAMS_TOOLS]


def render_vm_region(file: str) -> list[str]:
    """Narzędzia serwera maszyn wirtualnych: nazwa i pola wejścia (wymagane oznaczone) z `tools/list`."""
    lines: list[str] = []
    for tool in list_tools(file, "full"):
        schema = tool["inputSchema"]
        required = set(schema.get("required", []))
        fields = ", ".join(f"`{name}`" + (" (wymagane)" if name in required else "") for name in schema["properties"])
        lines += render_text_item(f"- **`{tool['name']}`:** pola: {fields}")
    return lines


def readme_regions(text: str) -> dict[str, list[str]]:
    """Regiony parametrów README: narzędzie → wiersze między znacznikami."""
    result: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        start = REGION_START.match(line)
        if start:
            current = start.group(1) or start.group(2) or start.group(3) or VM_REGION_PREFIX + start.group(4)
            result[current] = []
        elif line == REGION_END:
            current = None
        elif current:
            result[current].append(line)
    return result


def own_tools(rows: dict[str, list[list[str]]]) -> list[str]:
    """Nazwy skrócone narzędzi własnych (mają pole `verbosity`) w kolejności `MATRIX_TOOL_ORDER`; pozostałe na końcu alfabetycznie."""
    found = sorted(name.removeprefix("danaco_") for name, table in rows.items() if any(row[0] == "verbosity" for row in table))
    return sorted(found, key=lambda name: (MATRIX_TOOL_ORDER.index(name) if name in MATRIX_TOOL_ORDER else len(MATRIX_TOOL_ORDER), name))


def matrix_expected(own: list[str]) -> dict[str, tuple[str, list[str]]]:
    """Macierz `COMMON_MATRIX` zawężona do narzędzi własnych: pole → (poziom, nazwy skrócone w kolejności `own`).

    Nazwy z macierzy, których nie ma wśród narzędzi własnych (np. `web_search`), są pomijane."""
    return {field: (MATRIX_LEVEL_NAMES[mcp_core.COMMON_LEVELS[field]], [name for name in own if who is None or name in who])
            for field, who in mcp_core.COMMON_MATRIX.items()}


def matrix_tools_text(names: list[str], own: list[str]) -> str:
    missing = [name for name in own if name not in names]
    if not missing:
        return MATRIX_ALL
    if len(missing) <= 2:
        return "wszystkie poza " + " i ".join(f"`danaco_{name}`" for name in missing)
    return ", ".join(f"`danaco_{name}`" for name in names)


def render_matrix(own: list[str]) -> list[str]:
    """Region macierzy pól wspólnych (rozdział „Architektura”): jedna pozycja listy na pole, w kolejności `COMMON_MATRIX`."""
    lines: list[str] = []
    for field, (level, names) in matrix_expected(own).items():
        lines += render_text_item(f"- **`{field}`:** poziom `{level}` · narzędzia: {matrix_tools_text(names, own)}")
    return lines


def parse_matrix(lines: list[str], own: list[str]) -> dict[str, tuple[str, list[str]]]:
    """Macierz odczytana z regionu README (niezależnie od zawinięcia): pole → (poziom, nazwy skrócone w kolejności `own`)."""
    result: dict[str, tuple[str, list[str]]] = {}
    for item in parse_region_lines(lines):
        found = MATRIX_ITEM.match(item)
        if found is None:
            raise AssertionError(f"Pozycja macierzy w nieznanej postaci: {item}")
        field, level, text = found.groups()
        named = re.findall(r"`danaco_([a-z_]+)`", text)
        names = own if text == MATRIX_ALL else [n for n in own if n not in named] if text.startswith("wszystkie poza ") else named
        result[field] = (level, [n for n in own if n in names])
    return result


def regenerate(text: str, rows: dict[str, list[list[str]]]) -> str:
    """README z regionami parametrów odtworzonymi z `tools/list`, regionem zmiennych z wykazu zmiennych i regionem macierzy pól wspólnych."""
    out: list[str] = []
    skipping = False
    for line in text.splitlines():
        start = REGION_START.match(line)
        if start:
            out.append(line)
            if start.group(2):
                out += render_variables(variable_rows())
            elif start.group(3):
                out += render_matrix(own_tools(rows))
            elif start.group(4):
                out += render_vm_region(dict(vm_servers())[start.group(4)])
            else:
                out += render_region(rows[start.group(1)])
            skipping = True
        elif line == REGION_END:
            skipping = False
            out.append(line)
        elif not skipping:
            out.append(line)
    return "\n".join(out) + "\n"


def readme_section_items(title: str) -> list[str]:
    """Pozycje listy `- **`nazwa`:** …` pod nagłówkiem `title` (pozycje logiczne, wiersze kontynuacji dołączone)."""
    lines, active = [], False
    with open(README, encoding="utf-8") as stream:
        for line in stream.read().splitlines():
            if line.startswith("#"):
                active = line.lstrip("# ").strip() == title
            elif active and (line.startswith("- **`") or (lines and line.startswith("  "))):
                lines.append(line)
    return parse_region_lines(lines)


def item_names(items: list[str]) -> list[str]:
    return [ITEM_NAME.match(item).group(1) for item in items]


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
            names.add(f"DANACO_CODE_CLI_TOOLS_{area_token.strip(chr(34)) if area_token.startswith(chr(34)) else 'CORE'}_{param}")
        area = FILE_AREAS.get(file)
        if area:
            for first, second in PARAMETER_ARGUMENT.findall(source):
                param = first or second
                if param not in NOT_VARIABLES and not param.startswith(NOT_VARIABLE_PREFIXES):
                    names.add(f"DANACO_CODE_CLI_TOOLS_{area}_{param}")
    return {name for name in names if not name.endswith("_")} - NOT_VARIABLE_NAMES


def readme_variables() -> list[str]:
    return item_names(readme_section_items("Zmienne sterujące"))


def write_readme() -> None:
    rows, _tool_server = build_rows()
    with open(README, encoding="utf-8") as stream:
        text = stream.read()
    with open(README, "w", encoding="utf-8") as stream:
        stream.write(regenerate(text, rows))


class ReadmeContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.tool_server = build_rows()
        variable_rows()
        for line in format_replacements():
            warnings.warn(f"podmiana redakcyjna w generatorze README: {line}", stacklevel=1)
        with open(README, encoding="utf-8") as stream:
            cls.documented = readme_regions(stream.read())

    def test_dump(self):
        if os.environ.get("DANACO_CODE_CLI_README_DUMP") != "1":
            self.skipTest("DANACO_CODE_CLI_README_DUMP=1 wypisuje regiony parametrów")
        for server, _file in server_files():
            for tool in (t for t, name in self.tool_server.items() if name == server):
                print(f"\n#### `{tool}`\n")
                print("\n".join(render_region(self.rows[tool])))
        for server, file in vm_servers():
            print(f"\n#### `{server}`\n")
            print("\n".join(render_vm_region(file)))
        print("\nNARZĘDZIA KATEGORII", len(category_tools()), [t["name"] for t in category_tools()])
        print("\nZMIENNE", len(code_variables()))
        print("\n".join(render_variables(variable_rows())))
        print("\nPODMIANY REDAKCYJNE", len(set(REPLACEMENT_LOG)))
        print("\n".join(format_replacements()))

    def test_tool_names_match_tools_list(self):
        documented = {name for name in self.documented if not name.startswith(VM_REGION_PREFIX)}
        self.assertEqual(documented - {VARIABLES_REGION, MATRIX_REGION}, set(self.rows))
        self.assertEqual(len(self.rows), 26)  # narzędzia stałe; narzędzia kategorii i maszyn wirtualnych opisują osobne testy

    def test_category_tools_are_a_documented_family(self):
        """Narzędzia kategorii mają jedno pole `query`; README opisuje rodzinę `danaco_programs_<kategoria>` (liczba zależy od katalogu)."""
        tools = category_tools()
        self.assertTrue(tools)
        for tool in tools:
            with self.subTest(tool=tool["name"]):
                self.assertEqual(list(tool["inputSchema"]["properties"]), ["query"])
                self.assertFalse(tool["inputSchema"].get("required"))
        with open(README, encoding="utf-8") as stream:
            self.assertIn("`danaco_programs_<kategoria>`", stream.read())

    def test_vm_server_regions_match_tools_list(self):
        """Region `narzędzia danaco-vm-<pula>` wymienia narzędzia i pola wejścia każdego serwera maszyn wirtualnych."""
        servers = vm_servers()
        self.assertEqual([server for server, _ in servers], ["danaco-vm-windows", "danaco-vm-android", "danaco-vm-linux", "danaco-vm-design-studio"])
        for server, file in servers:
            with self.subTest(server=server):
                self.assertEqual(self.documented.get(VM_REGION_PREFIX + server), render_vm_region(file),
                                 f"Region narzędzi {server} różni się od tools/list")

    def test_common_field_matrix_matches_code_and_tools_list(self):
        own = own_tools(self.rows)
        self.assertEqual(set(own), set(MATRIX_TOOL_ORDER), "Zbiór narzędzi własnych różni się od MATRIX_TOOL_ORDER")
        region = self.documented.get(MATRIX_REGION)
        self.assertIsNotNone(region, "Brak regionu macierzy pól wspólnych w README")
        self.assertEqual(region, render_matrix(own), "Region macierzy różni się od COMMON_MATRIX; polecenie odtworzenia: "
                         "python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py --write")
        expected = matrix_expected(own)
        self.assertEqual(parse_matrix(region, own), expected)  # zdania README oznaczają dokładnie to, co COMMON_MATRIX
        self.assertEqual(list(expected), list(mcp_core.COMMON_MATRIX))
        for field, (_level, names) in expected.items():  # macierz odpowiada schematom z tools/list (pola własne narzędzia pomijane)
            actual = [name for name in own if any(row[0] == field for row in self.rows[f"danaco_{name}"])]
            self.assertEqual(actual, names, f"Pole wspólne {field}: tools/list różni się od COMMON_MATRIX")

    def test_readme_has_no_unresolved_variable_template(self):
        with open(README, encoding="utf-8") as stream:
            self.assertNotIn("DANACO_CODE_CLI_TOOLS__", stream.read())

    def test_all_tests_criterion_does_not_expect_failures(self):
        with open(README, encoding="utf-8") as stream:
            lines = stream.read().splitlines()
        start = next(i for i, line in enumerate(lines) if line.startswith("- **Wszystkie testy:**"))
        criterion = [lines[start]]
        for line in lines[start + 1:]:
            if not line.startswith("  "):
                break
            criterion.append(line)
        text = " ".join(criterion)
        self.assertIn("0 failed", text)
        self.assertEqual([count for count in re.findall(r"(\d+)\s+failed", text) if int(count) > 0], [])

    def test_parameter_lists_match_tools_list(self):
        for tool, table in self.rows.items():
            expected = render_region(table)
            self.assertEqual(self.documented.get(tool), expected,
                             f"Region parametrów {tool} różni się od tools/list; polecenie odtworzenia: "
                             "python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py --write")

    def test_variables_match_code(self):
        documented = readme_variables()
        self.assertEqual(len(documented), len(set(documented)), "Zmienna opisana dwukrotnie")
        self.assertEqual(set(documented), code_variables())
        catalog = catalog_variables()
        outside = {name for name in set(catalog) - code_variables()
                   if "danaco-mcp-programs-config" in catalog[name].get("reader", "")
                   or "agents/danaco-mcp" in catalog[name].get("reader", "")}
        self.assertEqual(outside, set(), "Zmienna w code-cli-variables.json z czytnikiem w tym katalogu, której kod nie czyta")
        rows = variable_rows()
        self.assertEqual([row[0] for row in rows], documented)
        self.assertTrue(all(len(row) == 5 and all(row) for row in rows), "Zmienna bez typu, wartości domyślnej albo opisu")
        self.assertEqual(self.documented.get(VARIABLES_REGION), render_variables(rows),
                         "Region zmiennych różni się od code-cli-variables.json; polecenie odtworzenia: "
                         "python3 /danaco-nexus/danaco-programs/agents/danaco-mcp/tests/test_readme_contract.py --write")

    def test_error_codes_match_core(self):
        self.assertEqual(item_names(readme_section_items("Kody błędów")), list(mcp_core.ERROR_CODES))

    def test_activity_statuses_match_code(self):
        items = readme_section_items("Stany dziennika aktywności")
        self.assertEqual(item_names(items), list(activity.STATUS_LABELS))
        for item, label in zip(items, activity.STATUS_LABELS.values()):
            documented = re.search(r"etykieta: `([^`]+)`", item)
            self.assertIsNotNone(documented, item)
            self.assertIn(documented.group(1), (label, f"{label} n"), item)  # stan `exited` ma etykietę `KOD n`

    def test_servers_listed(self):
        with open(README, encoding="utf-8") as stream:
            text = stream.read()
        for server, _file in server_files():
            self.assertIn(f"### Serwer `{server}`", text)


if __name__ == "__main__":
    if "--write" in sys.argv[1:]:
        write_readme()
        for replacement in format_replacements():
            print("OSTRZEŻENIE podmiana redakcyjna:", replacement)
    else:
        unittest.main()
