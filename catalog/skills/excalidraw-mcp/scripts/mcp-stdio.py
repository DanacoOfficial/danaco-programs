#!/usr/bin/env python3
# skill: excalidraw-mcp
# danaco-id: danaco-id-0552
# program: excalidraw-mcp
# plik: scripts/mcp-stdio.py
"""Klient MCP po stdio (JSON-RPC 2.0, jedna wiadomość w jednym wierszu) do diagnostyki serwera bez hosta AI.

Użycie:
  mcp-stdio.py "POLECENIE SERWERA" lista
  mcp-stdio.py "POLECENIE SERWERA" wywolaj NARZĘDZIE '{"arg": 1}' [NARZĘDZIE2 '{...}' ...]

Wszystkie wywołania idą w jednej sesji (jeden proces serwera), co ma znaczenie dla serwerów ze stanem.
Stderr serwera trafia do pliku mcp-stderr.log w bieżącym katalogu. Kod wyjścia 1, gdy serwer zwróci
błąd JSON-RPC albo isError; 2 przy złym użyciu; 3, gdy serwer nie odpowie w czasie MCP_LIMIT_S.
"""
import json
import os
import select
import shlex
import subprocess
import sys
import time

LIMIT_S = float(os.environ.get("MCP_LIMIT_S", "60"))


class Sesja:
    def __init__(self, polecenie):
        self.log = open("mcp-stderr.log", "w", encoding="utf-8")
        self.proc = subprocess.Popen(shlex.split(polecenie), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=self.log, text=True, bufsize=1)

    def wyslij(self, wiadomosc):
        self.proc.stdin.write(json.dumps(wiadomosc) + "\n")
        self.proc.stdin.flush()

    def odbierz(self, ident):
        koniec = time.time() + LIMIT_S
        while time.time() < koniec:
            gotowe, _, _ = select.select([self.proc.stdout], [], [], 1)
            if not gotowe:
                continue
            wiersz = self.proc.stdout.readline()
            if not wiersz:
                break
            try:
                wiadomosc = json.loads(wiersz)
            except ValueError:
                print(f"pominięto wiersz spoza JSON-RPC: {wiersz.strip()[:200]}", file=sys.stderr)
                continue
            if wiadomosc.get("id") == ident:
                return wiadomosc
        raise TimeoutError(f"brak odpowiedzi serwera na żądanie id={ident} (zobacz mcp-stderr.log)")

    def zamknij(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self.log.close()


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in ("lista", "wywolaj") or (sys.argv[2] == "wywolaj" and len(sys.argv) % 2 == 0):
        print(__doc__, file=sys.stderr)
        return 2
    sesja = Sesja(sys.argv[1])
    kod = 0
    try:
        sesja.wyslij({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                      "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "mcp-stdio", "version": "1"}}})
        info = sesja.odbierz(1)["result"]["serverInfo"]
        print(f"serwer: {info.get('name')} {info.get('version')}")
        sesja.wyslij({"jsonrpc": "2.0", "method": "notifications/initialized"})
        if sys.argv[2] == "lista":
            sesja.wyslij({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            narzedzia = sesja.odbierz(2)["result"]["tools"]
            print(f"narzędzi: {len(narzedzia)}")
            for narzedzie in narzedzia:
                parametry = ", ".join(narzedzie.get("inputSchema", {}).get("properties", {}))
                print(f"{narzedzie['name']} - {parametry}")
        else:
            argumenty = sys.argv[3:]
            for i in range(0, len(argumenty), 2):
                ident = 10 + i
                sesja.wyslij({"jsonrpc": "2.0", "id": ident, "method": "tools/call",
                              "params": {"name": argumenty[i], "arguments": json.loads(argumenty[i + 1])}})
                odpowiedz = sesja.odbierz(ident)
                if "error" in odpowiedz:
                    print(f"BŁĄD {argumenty[i]}: {odpowiedz['error']}")
                    kod = 1
                    continue
                for tresc in odpowiedz["result"].get("content", []):
                    print(tresc.get("text", "")[:4000])
                if odpowiedz["result"].get("isError"):
                    kod = 1
    except TimeoutError as blad:
        print(blad, file=sys.stderr)
        kod = 3
    finally:
        sesja.zamknij()
    return kod


if __name__ == "__main__":
    sys.exit(main())

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `excalidraw-mcp` · danaco-id-0552 · plik `scripts/mcp-stdio.py`
