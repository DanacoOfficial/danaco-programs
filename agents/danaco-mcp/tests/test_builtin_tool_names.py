# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Teksty dla modelu (opisy narzędzi, opisy pól, instrukcje serwerów, komunikaty rdzenia) nie zawierają nazw narzędzi wbudowanych
Code CLI (Read, Write, Edit, Bash, Glob, Grep, WebFetch, Task*); odesłania prowadzą do narzędzi własnych."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MCP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MCP))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import mcp_core as core
import module_servers

BUILTIN = re.compile(r"\b(?:Read|Write|Edit|MultiEdit|NotebookEdit|Bash|Glob|Grep|WebFetch|WebSearch|TodoWrite|"
                     r"Task(?:Create|Get|List|Update|Output|Stop)?)\b")
REQUESTS = "\n".join(json.dumps(message) for message in (
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})) + "\n"


def strings(value, path: str = "") -> list[tuple[str, str]]:
    """Wszystkie napisy z wartości JSON z ich ścieżką (klucze nie są sprawdzane: nazwy pól wejścia są częścią kontraktu)."""
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, list):
        return [item for index, element in enumerate(value) for item in strings(element, f"{path}[{index}]")]
    if isinstance(value, dict):
        return [item for key, element in value.items() for item in strings(element, f"{path}.{key}")]
    return []


def server_files() -> list[str]:
    """Moduły serwerów tego katalogu (własne narzędzia `danaco_*`). Serwer `Danaco` z `servers.tsv` nazywa własne narzędzia `Read`, `Write`,
    `Bash`, `TaskCreate` itd. (instrukcje serwera odsyłają do tych nazw), więc zakaz nazw wbudowanych go nie dotyczy."""
    return module_servers.module_files()


class ToolListTests(unittest.TestCase):
    def answers(self, file: str, level: str) -> dict:
        environment = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1", "DANACO_CODE_CLI_TOOLS_CORE_SCHEMA_LEVEL": level,
                       "DANACO_CODE_CLI_TOOLS_CORE_STRUCTURED_OUTPUT": "1", "DANACO_PROGRAMS_MODE": "local", "TMPDIR": tempfile.gettempdir()}
        done = subprocess.run([sys.executable, "-I", str(MCP / file)], input=REQUESTS, text=True, capture_output=True, env=environment,
                              timeout=60, check=False)
        return {message["id"]: message for message in map(json.loads, done.stdout.splitlines()) if "id" in message}

    def test_no_builtin_tool_name_in_instructions_descriptions_and_schemas(self):
        for file in server_files():
            for level in ("basic", "full"):
                answers = self.answers(file, level)
                self.assertIn(2, answers, f"{file}: brak odpowiedzi tools/list")
                texts = strings(answers[1]["result"]["instructions"], "instructions") + strings(answers[2]["result"]["tools"], "tools")
                found = [(path, match.group(0)) for path, text in texts for match in BUILTIN.finditer(text)]
                with self.subTest(server=file, level=level):
                    self.assertEqual(found, [])

    def test_scan_is_sensitive(self):
        self.assertTrue(BUILTIN.search("odczytaj plik narzędziem Read"))
        self.assertTrue(BUILTIN.search("w Bash albo przez run"))
        self.assertTrue(BUILTIN.search("zgodne z TaskCreate"))
        self.assertFalse(BUILTIN.search("narzędziem danaco_read i danaco_shell, Taskfile, Reading"))


class CoreMessageTests(unittest.TestCase):
    def test_default_read_tool_is_the_own_tool(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DANACO_CODE_CLI_TOOLS_CORE_READ_TOOL", None)
            self.assertEqual(core.read_tool_hint(), "mcp__danaco-files-mcp__danaco_read")
            self.assertIsNone(BUILTIN.search(core.read_tool_hint()))

    def test_overflow_messages_name_the_own_tool(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {"TMPDIR": tmp}):
            os.environ.pop("DANACO_CODE_CLI_TOOLS_CORE_READ_TOOL", None)
            message = core.deliver("\n".join(f"wiersz {i}" for i in range(3000)), "t")
            self.assertIn("odczytaj plik narzędziem mcp__danaco-files-mcp__danaco_read", message)
            self.assertIsNone(BUILTIN.search(message.replace("mcp__danaco-files-mcp__danaco_read", "")))

    def test_core_source_texts_do_not_name_builtin_tools(self):
        for file in ("mcp_core.py", "mcp_guard.py", "cache.py", "results_output.py", "activity.py", "programs_run.py", "mcp_environment.py"):
            text = (MCP / file).read_text(encoding="utf-8")
            literals = re.findall(r'"([^"\n]*[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ][^"\n]*)"', text)
            with self.subTest(file=file):
                self.assertEqual([item for item in literals if BUILTIN.search(item)], [])


if __name__ == "__main__":
    unittest.main()
