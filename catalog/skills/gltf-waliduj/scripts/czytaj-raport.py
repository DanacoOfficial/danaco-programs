#!/usr/bin/env python3
# skill: gltf-waliduj
# danaco-id: danaco-id-0018
# program: gltf-waliduj
# plik: scripts/czytaj-raport.py
import json
import sys

NAZWY_WAGI = {0: "BLAD", 1: "OSTRZEZENIE", 2: "INFORMACJA", 3: "PODPOWIEDZ"}


def wczytaj_raport(sciezka: str) -> dict:
    with open(sciezka, encoding="utf-8") as plik:
        return json.load(plik)


def opisz_komunikat(komunikat: dict) -> str:
    waga = NAZWY_WAGI.get(komunikat.get("severity"), "NIEZNANA")
    wskaznik = komunikat.get("pointer", "")
    return "[{}] {} {} {}".format(
        waga, komunikat.get("code", ""), komunikat.get("message", ""), wskaznik
    ).strip()


def main() -> int:
    if len(sys.argv) != 2:
        print("użycie: czytaj-raport.py raport.json", file=sys.stderr)
        return 2
    raport = wczytaj_raport(sys.argv[1])
    problemy = raport["issues"]
    informacje = raport.get("info", {})
    for komunikat in problemy.get("messages", []):
        print(opisz_komunikat(komunikat))
    print(
        "bledy={} ostrzezenia={} trojkaty={} materialy={}".format(
            problemy["numErrors"],
            problemy["numWarnings"],
            informacje.get("totalTriangleCount"),
            informacje.get("materialCount"),
        )
    )
    return 1 if problemy["numErrors"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

# Skill `gltf-waliduj` · danaco-id-0018 · plik `scripts/czytaj-raport.py`
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
