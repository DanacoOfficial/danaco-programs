#!/usr/bin/env python3
# skill: extract-msg
# danaco-id: danaco-id-0401
# program: extract_msg
# plik: scripts/msg_do_json.py
"""Czyste podsumowanie wiadomości Outlook .msg w JSON (jeden obiekt na wiersz).

Użycie: python-biuro msg_do_json.py wiadomosc.msg [inna.msg ...] [--zalaczniki KATALOG]
Usuwa znaki NUL z pól, odbiorców deduplikuje i dzieli na Do, DW i UDW, podaje nazwy załączników,
a z --zalaczniki zapisuje je do KATALOG/<nazwa pliku msg>/. Kod 1, gdy któregoś pliku nie da się
otworzyć (komunikat na stderr), pozostałe pliki są przetwarzane dalej.
"""
import argparse
import json
import pathlib
import sys

import extract_msg

TYPY = {1: "do", 2: "dw", 3: "udw"}


def czysty(wartosc):
    return None if wartosc is None else str(wartosc).replace("\x00", "").strip()


def podsumuj(sciezka, katalog_zalacznikow):
    with extract_msg.openMsg(str(sciezka)) as msg:
        odbiorcy = {"do": [], "dw": [], "udw": []}
        for odbiorca in msg.recipients:
            typ = TYPY.get(int(odbiorca.type), "do")
            adres = czysty(odbiorca.email)
            if adres and adres not in odbiorcy[typ]:
                odbiorcy[typ].append(adres)
        zalaczniki = []
        for zalacznik in msg.attachments:
            nazwa = czysty(getattr(zalacznik, "longFilename", None) or getattr(zalacznik, "shortFilename", None))
            zalaczniki.append(nazwa)
            if katalog_zalacznikow:
                cel = pathlib.Path(katalog_zalacznikow) / sciezka.stem
                cel.mkdir(parents=True, exist_ok=True)
                zalacznik.save(customPath=str(cel))
        return {
            "plik": sciezka.name,
            "temat": czysty(msg.subject),
            "nadawca": czysty(msg.sender),
            "data": msg.date.isoformat() if msg.date else None,
            "odbiorcy": odbiorcy,
            "tresc": czysty(msg.body),
            "zalaczniki": zalaczniki,
        }


def main():
    parser = argparse.ArgumentParser(description="Podsumowanie plików .msg w JSON.")
    parser.add_argument("pliki", nargs="+", type=pathlib.Path)
    parser.add_argument("--zalaczniki", help="katalog na załączniki")
    arg = parser.parse_args()
    kod = 0
    for sciezka in arg.pliki:
        try:
            print(json.dumps(podsumuj(sciezka, arg.zalaczniki), ensure_ascii=False))
        except Exception as blad:
            print(f"{sciezka}: nie można odczytać: {blad}", file=sys.stderr)
            kod = 1
    sys.exit(kod)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `extract-msg` · danaco-id-0401 · plik `scripts/msg_do_json.py`
