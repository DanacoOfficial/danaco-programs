#!/usr/bin/env python3
# skill: darktable-mcp
# danaco-id: danaco-id-0958
# program: darktable-mcp
# plik: scripts/mcp-wywolaj.py
"""Klient stdio serwera darktable-mcp z izolowanym katalogiem domowym.

Użycie: mcp-wywolaj.py KATALOG_DOMOWY lista
        mcp-wywolaj.py KATALOG_DOMOWY NARZEDZIE '{"argument": "wartość"}'
Wypisuje liczbę narzędzi albo tekst odpowiedzi; kod 1, gdy treść zawiera znany wzorzec błędu.
"""
import json
import os
import re
import subprocess
import sys

BLEDY = r"Error:|Plugin error|not installed|not running|timeout|failed: [1-9]|errors: [1-9]"


def main():
    if len(sys.argv) < 3:
        sys.exit("Użycie: mcp-wywolaj.py KATALOG_DOMOWY lista|NARZEDZIE [JSON]")
    dom = os.path.abspath(sys.argv[1])
    os.makedirs(dom, exist_ok=True)
    env = dict(os.environ, HOME=dom, XDG_CONFIG_HOME=f"{dom}/.config",
               XDG_CACHE_HOME=f"{dom}/.cache", XDG_DATA_HOME=f"{dom}/.local/share")
    proc = subprocess.Popen(["darktable-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, env=env, text=True)

    def wyslij(obj):
        proc.stdin.write(json.dumps(obj) + "\n")
        proc.stdin.flush()

    def odbierz():
        return json.loads(proc.stdout.readline())

    wyslij({"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                       "clientInfo": {"name": "danaco", "version": "1"}}})
    odbierz()
    wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
    if sys.argv[2] == "lista":
        wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        narzedzia = odbierz()["result"]["tools"]
        print(f"narzędzi: {len(narzedzia)}")
        kod = 0
    else:
        argumenty = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
        wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                "params": {"name": sys.argv[2], "arguments": argumenty}})
        wynik = odbierz().get("result", {})
        tekst = "\n".join(c.get("text", "") for c in wynik.get("content", []) if c.get("type") == "text")
        print(tekst)
        kod = 1 if wynik.get("isError") or re.search(BLEDY, tekst) else 0
    proc.terminate()
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `darktable-mcp` · danaco-id-0958 · plik `scripts/mcp-wywolaj.py`
