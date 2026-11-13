#!/usr/bin/env python3
# skill: danaco-descriptions-test
# danaco-id: danaco-id-1197
# program: danaco-descriptions-test
# plik: scripts/psuj-opis.py
"""Kopiuje rejestr i categories.json do katalogu roboczego i psuje short_description wskazanego programu (za długi,
nazwa programu na początku, bez polskich liter) albo z --adnotacja dopisuje do purpose zdanie o prawach
programu, żeby pokazać reakcję danaco-descriptions-test bez ruszania rejestru.

Użycie: psuj-opis.py KATALOG_ROBOCZY POLECENIE [--adnotacja]   potem: danaco-descriptions-test --katalog KATALOG_ROBOCZY --polecenie POLECENIE
"""
import glob
import json
import os
import shutil
import sys

ZRODLO = "/danaco-nexus/danaco-programs/catalog"


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != "--adnotacja"):
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    cel, polecenie = sys.argv[1], sys.argv[2]
    adnotacja = len(sys.argv) == 4
    shutil.copytree(os.path.join(ZRODLO, "registry"), os.path.join(cel, "registry"), dirs_exist_ok=True)
    shutil.copy(os.path.join(ZRODLO, "categories.json"), cel)
    for sciezka in glob.glob(os.path.join(cel, "registry", "*.json")):
        with open(sciezka, encoding="utf-8") as plik:
            dane = json.load(plik)
        for wpis in dane.get("tools", []):
            if wpis.get("command") == polecenie:
                if adnotacja:
                    wpis["purpose"] = wpis.get("purpose", "") + " Released under the MIT License."
                else:
                    wpis["short_description"] = (polecenie + " robi rzeczy. ") * 40
                with open(sciezka, "w", encoding="utf-8") as plik:
                    json.dump(dane, plik, ensure_ascii=False, indent=2)
                pole = "purpose" if adnotacja else "short_description"
                print(f"zepsute pole {pole}: {polecenie} w {os.path.basename(sciezka)}")
                return
    print(f"brak programu {polecenie} w rejestrze", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-descriptions-test` · danaco-id-1197 · plik `scripts/psuj-opis.py`
