# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Rejestr serwerów w testach: serwer zarejestrowany w `servers.tsv` oraz moduły serwerów objęte testami tego katalogu.

Od 8.11.2026 `servers.tsv` rejestruje jeden serwer `Danaco` (`danaco-code-mcp.py`, launcher monorepo `agents/danaco-code-mcp`).
Moduły dawnych serwerów (`danaco-programs-mcp.py`, `danaco-files-mcp.py` i pozostałe) zostają w tym katalogu i są nadal kodem
testowanym tutaj: testy uruchamiają je bezpośrednio, tak jak dawniej uruchamiał je launcher, bez zmiany treści asercji."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
REGISTERED_SERVER = ("Danaco", "danaco-code-mcp.py")  # jedyny wpis `servers.tsv`: nazwa serwera (mcp__Danaco__<Narzędzie>) i launcher
# Moduły serwerów w tym katalogu: nazwa dawnego serwera (przedrostek narzędzi mcp__<nazwa>__) i plik; kolejność jak w dawnym `servers.tsv`.
MODULE_SERVERS = (
    ("danaco-programs-mcp", "danaco-programs-mcp.py"),
    ("danaco-agents-mcp", "danaco-agents-mcp.py"),
    ("danaco-files-mcp", "danaco-files-mcp.py"),
    ("danaco-shell-mcp", "danaco-shell-mcp.py"),
    ("danaco-web-mcp", "danaco-web-mcp.py"),
    ("danaco-tasks-mcp", "danaco-tasks-mcp.py"),
    ("danaco-vm-windows", "danaco-vm-windows-mcp.py"),
    ("danaco-vm-android", "danaco-vm-android-mcp.py"),
    ("danaco-vm-linux", "danaco-vm-linux-mcp.py"),
    ("danaco-vm-design-studio", "danaco-vm-design-studio-mcp.py"),
)


def registry_rows() -> list[list[str]]:
    """Wiersze `servers.tsv` bez komentarzy: `[nazwa, plik]`."""
    return [line.split("\t") for line in (MCP / "servers.tsv").read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]


def module_files() -> list[str]:
    return [file for _name, file in MODULE_SERVERS]


def registered_tool_names() -> list[str]:
    """Nazwy z `tools/list` serwera zarejestrowanego w `servers.tsv` (grupy narzędzi serwera Danaco), z podprocesu stdio."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {"PATH": os.environ["PATH"], "HOME": tmp, "TMPDIR": tmp, "PYTHONDONTWRITEBYTECODE": "1", "DANACO_PROGRAMS_MODE": "local"}
        lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
                 {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        out = subprocess.run([sys.executable, "-I", str(MCP / REGISTERED_SERVER[1])], input="\n".join(json.dumps(m) for m in lines) + "\n",
                             text=True, capture_output=True, env=env, timeout=60, check=True).stdout
    answers = {message["id"]: message for message in map(json.loads, out.splitlines()) if "id" in message}
    return [tool["name"] for tool in answers[2]["result"]["tools"]]
