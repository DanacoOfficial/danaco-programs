#!/usr/bin/env python3
# skill: pwabuilder
# danaco-id: danaco-id-1099
# program: pwabuilder
# plik: scripts/ustaw-manifest.py
"""Ustawia pola manifestu PWA w public/manifest.json projektu z szablonu default, bez dotykania pozostałych.
Użycie: ustaw-manifest.py KATALOG_PROJEKTU [--nazwa N] [--krotka N] [--opis T] [--motyw #hex] [--tlo #hex] [--jezyk pl]
        [--bez-przykladow]   usuwa z manifestu przykładowe skróty, widżety i kategorie szablonu.
Ikony i zrzuty ekranu podmieniasz osobno (pwa-asset-generator), bo szablon ma ikony przykładowe."""
import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("projekt")
    parser.add_argument("--nazwa")
    parser.add_argument("--krotka")
    parser.add_argument("--opis")
    parser.add_argument("--motyw")
    parser.add_argument("--tlo")
    parser.add_argument("--jezyk")
    parser.add_argument("--bez-przykladow", action="store_true")
    argumenty = parser.parse_args()
    plik = Path(argumenty.projekt) / "public" / "manifest.json"
    if not plik.is_file():
        sys.exit(f"brak {plik}")
    manifest = json.loads(plik.read_text(encoding="utf-8"))
    pola = {
        "name": argumenty.nazwa,
        "short_name": argumenty.krotka,
        "description": argumenty.opis,
        "theme_color": argumenty.motyw,
        "background_color": argumenty.tlo,
        "lang": argumenty.jezyk,
    }
    for klucz, wartosc in pola.items():
        if wartosc is not None:
            manifest[klucz] = wartosc
    if argumenty.krotka and len(argumenty.krotka) > 12:
        print("uwaga: short_name dłuższe niż 12 znaków bywa przycinane pod ikoną", file=sys.stderr)
    if argumenty.bez_przykladow:
        for klucz in ("shortcuts", "widgets", "features", "categories"):
            manifest.pop(klucz, None)
    plik.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"zapisano {plik}: name={manifest.get('name')!r}, short_name={manifest.get('short_name')!r}, lang={manifest.get('lang')!r}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pwabuilder` · danaco-id-1099 · plik `scripts/ustaw-manifest.py`
