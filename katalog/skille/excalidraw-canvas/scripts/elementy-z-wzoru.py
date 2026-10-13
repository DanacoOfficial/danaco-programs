#!/usr/bin/env python3
# skill: excalidraw-canvas · danaco-id: danaco-id-0550 · program: excalidraw-canvas · plik: scripts/elementy-z-wzoru.py
"""Wypisuje samą tablicę elementów Excalidraw z pliku JSON: elementy-z-wzoru.py PLIK.json > elementy.json.

Plik może być tablicą elementów albo obiektem z kluczem "elementy" (taki są wzory w assets/, bo nagłówek i stopka
paczki wymagają obiektu). Polecenie add kanwy przyjmuje wyłącznie tablicę.

Wynik idzie na standardowe wyjście w jednym wierszu, z polskimi znakami bez zamiany na sekwencje \\u.
Gdy w pliku nie ma tablicy elementów, skrypt kończy się komunikatem i kodem 1.
"""
import json
import sys


def main():
    dane = json.load(open(sys.argv[1], encoding="utf-8"))
    if isinstance(dane, dict):
        dane = dane.get("elementy")
    if not isinstance(dane, list):
        sys.exit("brak tablicy elementów (tablica JSON albo obiekt z kluczem 'elementy')")
    json.dump(dane, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
