#!/usr/bin/env python3
# skill: krita-mcp · danaco-id: danaco-id-0576 · program: krita-mcp · plik: scripts/sesja-malowania.py
"""Odtwarza zapisany scenariusz malowania w Kricie przez krita-mcp i zapisuje PNG: sesja-malowania.py SCENARIUSZ.json WYNIK.png.

Scenariusz to obiekt z kluczem "kroki": lista par {"narzedzie": "krita_set_color", "argumenty": {"color": "#d02020"}}.
Skrypt sprawdza most (krita_health), wykonuje kroki w jednej sesji MCP i dopisuje krita_save do podanego pliku;
zatrzymuje się na pierwszym kroku, którego tekst odpowiedzi zaczyna się od „Error” lub „Cannot connect”.
Most Krity musi działać (krita-mcp-krita); zmienna KRITA_URL wskazuje inny adres.
"""
import json
import os
import subprocess
import sys

KLIENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "klient-mcp.py")


def main():
    sciezka, wynik = sys.argv[1], os.path.abspath(sys.argv[2])
    kroki = json.load(open(sciezka, encoding="utf-8"))["kroki"]
    wywolania = ["krita_health", "{}"]
    for krok in kroki:
        wywolania += [krok["narzedzie"], json.dumps(krok.get("argumenty", {}))]
    wywolania += ["krita_save", json.dumps({"path": wynik})]
    proces = subprocess.run([sys.executable, KLIENT, "/danaco-nexus/danaco-programs/bin/krita-mcp", "wywolaj", *wywolania])
    if proces.returncode != 0 or not os.path.getsize(wynik):
        sys.exit("sesja nie zakończyła się zapisem pliku")
    print(f"OK {wynik} ({os.path.getsize(wynik)} B)")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
