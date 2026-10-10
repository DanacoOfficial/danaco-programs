#!/usr/bin/env python3
# skill: pysemgrep · danaco-id: danaco-id-0084 · program: pysemgrep · plik: scripts/mcp-klient.py
"""Minimalny klient stdio serwera MCP `pysemgrep mcp` bez telemetrii.

Użycie:
  mcp-klient.py narzedzia                      lista narzędzi serwera
  mcp-klient.py regula REGULA.yaml PLIK...     skan plików własną regułą (semgrep_scan_with_custom_rule)
Wynik reguły: wiersze `plik:linia check_id ważność`. Kod 0 bez trafień, 1 z trafieniami, 3 przy błędzie.
"""
import json
import os
import subprocess
import sys


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("narzedzia", "regula"):
        print(__doc__, file=sys.stderr)
        return 3
    env = {**os.environ, "SEMGREP_MCP_DISABLE_TRACING": "true"}
    serwer = subprocess.Popen(["pysemgrep", "mcp", "-t", "stdio"], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)

    def wyslij(komunikat):
        serwer.stdin.write(json.dumps(komunikat) + "\n")
        serwer.stdin.flush()

    def odpowiedz(numer):
        # Serwer w trakcie wywołania pyta klienta o katalogi robocze (roots/list) i czeka na odpowiedź.
        for wiersz in serwer.stdout:
            komunikat = json.loads(wiersz)
            if komunikat.get("method") == "roots/list":
                korzen = {"uri": "file://" + os.getcwd(), "name": "praca"}
                wyslij({"jsonrpc": "2.0", "id": komunikat["id"], "result": {"roots": [korzen]}})
            elif komunikat.get("id") == numer and "method" not in komunikat:
                return komunikat
        raise RuntimeError("serwer MCP zakończył pracę bez odpowiedzi")

    try:
        wyslij({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2025-06-18", "capabilities": {"roots": {}},
                           "clientInfo": {"name": "danaco-skill", "version": "1"}}})
        odpowiedz(1)
        wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
        if sys.argv[1] == "narzedzia":
            wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            for narzedzie in odpowiedz(2)["result"]["tools"]:
                print(narzedzie["name"])
            return 0
        regula = open(sys.argv[2], encoding="utf-8").read()
        pliki = [{"path": p, "content": open(p, encoding="utf-8").read()} for p in sys.argv[3:]]
        wyslij({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                "params": {"name": "semgrep_scan_with_custom_rule",
                           "arguments": {"code_files": pliki, "rule": regula}}})
        wynik = odpowiedz(3)["result"]
        if wynik.get("isError"):
            print(wynik["content"][0]["text"], file=sys.stderr)
            return 3
        trafienia = wynik["structuredContent"]["results"]
        for t in trafienia:
            print(f"{t['path']}:{t['start']['line']} {t['check_id']} {t['extra']['severity']}")
        return 1 if trafienia else 0
    finally:
        serwer.terminate()


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pysemgrep` · danaco-id-0084 · plik `scripts/mcp-klient.py`
