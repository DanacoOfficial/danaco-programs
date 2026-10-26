#!/usr/bin/env python3
# skill: zoekt-webserver
# danaco-id: danaco-id-0929
# program: zoekt-webserver
# plik: scripts/szukaj-json.py
"""Zapytanie do zoekt-webserver przez /search?format=json i wypisanie trafień jako repo/plik:wiersz.

Użycie: python3 szukaj-json.py ADRES ZAPYTANIE [LIMIT]
        python3 szukaj-json.py http://127.0.0.1:29070 'oblicz_vat lang:python' 20
Kod wyjścia: 0 są trafienia, 1 brak trafień, 2 błąd połączenia albo odpowiedzi.
"""
import json
import sys
import urllib.parse
import urllib.request


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    adres, zapytanie = sys.argv[1].rstrip("/"), sys.argv[2]
    limit = sys.argv[3] if len(sys.argv) > 3 else "50"
    parametry = urllib.parse.urlencode({"q": zapytanie, "format": "json", "num": limit})
    try:
        with urllib.request.urlopen(f"{adres}/search?{parametry}", timeout=30) as odpowiedz:
            dane = json.load(odpowiedz)
    except (OSError, ValueError) as blad:
        print(f"błąd zapytania: {blad}", file=sys.stderr)
        return 2
    pliki = dane.get("result", {}).get("FileMatches") or []
    for plik in pliki:
        for trafienie in plik.get("Matches") or []:
            tekst = "".join(f["Pre"] + f["Match"] + f["Post"] for f in trafienie["Fragments"]).rstrip("\n")
            print(f"{plik['Repo']}/{plik['FileName']}:{trafienie['LineNum']}:{tekst}")
    return 0 if pliki else 1


if __name__ == "__main__":
    sys.exit(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zoekt-webserver` · danaco-id-0929 · plik `scripts/szukaj-json.py`
