#!/usr/bin/env python3
# skill: krita-mcp · danaco-id: danaco-id-0576 · program: krita-mcp · plik: scripts/klient-mcp.py
"""Klient MCP po stdio (JSON-RPC 2.0, jedna wiadomość = jedna linia) dla krita-mcp i innych serwerów bez hosta AI.

Użycie: klient-mcp.py POLECENIE_SERWERA lista
        klient-mcp.py POLECENIE_SERWERA wywolaj NARZĘDZIE '{"arg": 1}' [NARZĘDZIE2 '{…}' …]
Kilka wywołań w jednej sesji używa tego samego procesu serwera. Odpowiedzi czyta się treściowo: krita-mcp zgłasza
błąd połączenia z isError=false, więc skrypt traktuje teksty zaczynające się od „Error” i „Cannot connect” jako porażkę (kod 1).
"""
import json
import select
import shlex
import subprocess
import sys
import time

BLEDY = ("Error", "Cannot connect")


def wyslij(proces, wiadomosc):
    proces.stdin.write(json.dumps(wiadomosc) + "\n")
    proces.stdin.flush()


def odbierz(proces, id_, limit=120):
    koniec = time.time() + limit
    while time.time() < koniec:
        gotowe, _, _ = select.select([proces.stdout], [], [], 1)
        if not gotowe:
            continue
        linia = proces.stdout.readline()
        if not linia:
            break
        try:
            wiadomosc = json.loads(linia)
        except ValueError:
            continue
        if wiadomosc.get("id") == id_:
            return wiadomosc
    raise TimeoutError(f"brak odpowiedzi na id={id_}")


def main():
    polecenie, tryb, *argumenty = sys.argv[1:]
    proces = subprocess.Popen(shlex.split(polecenie), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, bufsize=1)
    wyslij(proces, {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "klient-mcp", "version": "1"}}})
    odbierz(proces, 1)
    wyslij(proces, {"jsonrpc": "2.0", "method": "notifications/initialized"})
    kod = 0
    if tryb == "lista":
        wyslij(proces, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        for narzedzie in odbierz(proces, 2)["result"]["tools"]:
            print(narzedzie["name"], "-", ", ".join(narzedzie.get("inputSchema", {}).get("properties", {})))
    else:
        for i in range(0, len(argumenty), 2):
            wyslij(proces, {"jsonrpc": "2.0", "id": 10 + i, "method": "tools/call",
                            "params": {"name": argumenty[i], "arguments": json.loads(argumenty[i + 1])}})
            odpowiedz = odbierz(proces, 10 + i)
            if "error" in odpowiedz:
                print("BŁĄD", odpowiedz["error"])
                kod = 1
                continue
            for tresc in odpowiedz["result"].get("content", []):
                tekst = tresc.get("text", "")
                print(tekst[:4000])
                if tekst.startswith(BLEDY):
                    kod = 1
            if odpowiedz["result"].get("isError"):
                kod = 1
    proces.stdin.close()
    proces.wait(timeout=30)
    sys.exit(kod)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
