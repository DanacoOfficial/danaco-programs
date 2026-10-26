#!/usr/bin/env python3
# skill: swift · danaco-id-0894 · program: swift · plik: scripts/lsp-inicjalizacja.py
"""Wysyła do serwera LSP żądanie initialize przez stdio i wypisuje nazwę serwera oraz klucze capabilities.

Użycie: lsp-inicjalizacja.py [--katalog KATALOG] POLECENIE [ARG...]
Kod wyjścia 0, gdy serwer odpowiedział na initialize, 1 w przeciwnym razie.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import threading
import time


def ramka(wiadomosc):
    tresc = json.dumps(wiadomosc).encode("utf-8")
    return f"Content-Length: {len(tresc)}\r\n\r\n".encode("ascii") + tresc


def czytaj(strumien, bufor):
    for kawalek in iter(lambda: strumien.read1(4096), b""):
        bufor.append(kawalek)


def odpowiedzi(dane):
    wynik, poz = [], 0
    while (sep := dane.find(b"\r\n\r\n", poz)) != -1:
        naglowek = dane[poz:sep].decode("ascii", "replace").lower()
        dlugosc = int(naglowek.split("content-length:")[1].split("\r\n")[0])
        wynik.append(json.loads(dane[sep + 4:sep + 4 + dlugosc]))
        poz = sep + 4 + dlugosc
    return wynik


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--katalog", default=".")
    parser.add_argument("polecenie", nargs=argparse.REMAINDER)
    arg = parser.parse_args()
    korzen = pathlib.Path(arg.katalog).resolve().as_uri()
    proc = subprocess.Popen(arg.polecenie, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL)
    bufor = []
    threading.Thread(target=czytaj, args=(proc.stdout, bufor), daemon=True).start()
    proc.stdin.write(ramka({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                            "params": {"processId": None, "rootUri": korzen, "capabilities": {}}}))
    proc.stdin.flush()
    odp = None
    for _ in range(300):
        time.sleep(0.1)
        odp = next((m for m in odpowiedzi(b"".join(bufor)) if m.get("id") == 1), None)
        if odp:
            break
    proc.stdin.write(ramka({"jsonrpc": "2.0", "id": 2, "method": "shutdown"}))
    proc.stdin.write(ramka({"jsonrpc": "2.0", "method": "exit"}))
    proc.stdin.close()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
    if not odp or "result" not in odp:
        print("brak odpowiedzi na initialize", file=sys.stderr)
        return 1
    wynik = odp["result"]
    print("serwer:", wynik.get("serverInfo", {}).get("name", "nieznany"))
    print("capabilities:", ", ".join(sorted(wynik.get("capabilities", {}))))
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
