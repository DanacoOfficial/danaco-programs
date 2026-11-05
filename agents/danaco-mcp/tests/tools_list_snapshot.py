# Danaco Agent [danaco-agent-5-0] · Danaco Code CLI by Danaco Official
"""Zrzut odpowiedzi serwera MCP (initialize, ping, tools/list, błędy protokołu) do porównania bajt w bajt przed i po zmianie.

Użycie: python3 tools_list_snapshot.py <serwer: agents|programs> <bezwzględna ścieżka pliku wyjściowego>
Serwer programs startuje w trybie local na małym katalogu wzorcowym zakładanym w katalogu tymczasowym, więc zrzut nie zależy
od żywego katalogu programów. Wynik: surowe wiersze stdout serwera (bez zmian), posortowane po `id`.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MCP = Path(__file__).resolve().parents[1]
SERVERS = {"agents": MCP / "danaco-agents-mcp.py", "programs": MCP / "danaco-programs-mcp.py"}
PROBES = [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "ping"},
    {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
    {"jsonrpc": "2.0", "id": 4, "method": "nieistniejaca/metoda"},
    {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "danaco_nieistniejace", "arguments": {}}},
]


def build_catalog(root: Path) -> Path:
    catalog = root / "catalog"
    (catalog / "registry").mkdir(parents=True)
    (catalog / "skills").mkdir()
    (catalog / "registry" / "all.json").write_text(json.dumps({"tools": [
        {"command": "jq", "category": "data", "purpose": "filtruje JSON", "skill_optional": True},
        {"command": "ffmpeg9", "category": "video", "purpose": "koduje wideo", "skill_optional": True}]}), encoding="utf-8")
    (catalog / "categories.json").write_text(json.dumps({"data": "Dane.", "video": "Wideo."}), encoding="utf-8")
    (catalog / "vms.json").write_text(json.dumps({"command": "danaco-vm", "queue": ["nexus"], "vms": {
        "linux": {"system": "Debian 13", "slots": 2, "description": "Linux."}}}), encoding="utf-8")
    return catalog


def dump(server: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "exchange").mkdir()
        env = dict(os.environ, HOME=str(root), TMPDIR=str(root), DANACO_PROGRAMS_MODE="local",
                   DANACO_CATALOG=str(build_catalog(root)), DANACO_EXCHANGE_DIR=str(root / "exchange"))
        env.pop("DANACO_ASSIGNMENT", None)
        probes = list(PROBES) + [{"jsonrpc": "2.0", "id": 6, "method": "tools/call",
                                  "params": {"name": json.loads(subprocess.run(
                                      [sys.executable, str(SERVERS[server])], input=json.dumps(PROBES[3]) + "\n", text=True,
                                      capture_output=True, env=env, timeout=60, check=True).stdout)["result"]["tools"][0]["name"],
                                             "arguments": {"pole_spoza_schematu": 1}}}]
        raw = "\n".join(json.dumps(m) for m in probes) + "\nnie-json\n"
        out = subprocess.run([sys.executable, str(SERVERS[server])], input=raw, text=True, capture_output=True, env=env,
                             timeout=60, check=True).stdout
        lines = [line for line in out.splitlines() if line]
        lines.sort(key=lambda line: (json.loads(line).get("id") is None, json.loads(line).get("id") or 0))
        return ("\n".join(lines) + "\n").encode("utf-8")


if __name__ == "__main__":
    Path(sys.argv[2]).write_bytes(dump(sys.argv[1]))
