#!/usr/bin/env python3
# skill: single-file
# danaco-id: danaco-id-1104
# program: single-file
# plik: scripts/sprawdz-zapis.py
"""Sprawdza, czy zapisany plik HTML jest samodzielny: wypisuje odwołania do zasobów zewnętrznych i liczy zasoby osadzone.
Użycie: sprawdz-zapis.py PLIK.html   Kod wyjścia 1, gdy plik odwołuje się do adresów http(s) w src, href stylów lub url()."""
import re
import sys


def main():
    if len(sys.argv) != 2:
        sys.exit("użycie: sprawdz-zapis.py PLIK.html")
    tresc = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    zewnetrzne = set()
    for wzorzec in (
        r'<(?:img|script|iframe|source|video|audio)\b[^>]*\bsrc=["\']?(https?://[^"\'\s>]+)',
        r'<link\b[^>]*\brel=["\']?stylesheet["\']?[^>]*\bhref=["\']?(https?://[^"\'\s>]+)',
        r'url\(\s*["\']?(https?://[^"\')\s]+)',
    ):
        zewnetrzne.update(re.findall(wzorzec, tresc))
    osadzone = len(re.findall(r"data:[a-z]+/[a-z0-9.+-]+(?:;[a-z0-9=-]+)*,", tresc))
    tytul = re.search(r"<title>(.*?)</title>", tresc, re.S)
    print(f"tytuł: {tytul.group(1).strip() if tytul else '(brak)'}")
    print(f"zasoby osadzone (data:): {osadzone}")
    print(f"skrypty: {len(re.findall(r'<script', tresc))}")
    for adres in sorted(zewnetrzne):
        print(f"zasób zewnętrzny: {adres}")
    sys.exit(1 if zewnetrzne else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `single-file` · danaco-id-1104 · plik `scripts/sprawdz-zapis.py`
