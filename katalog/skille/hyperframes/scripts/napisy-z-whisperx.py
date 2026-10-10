#!/usr/bin/env python3
# skill: hyperframes
# danaco-id: danaco-id-1139
# program: hyperframes
# plik: scripts/napisy-z-whisperx.py
# Zamienia JSON z whisperx na listę słów [{text, start, end}], którą hyperframes transcribe
# importuje bez zmian (wprost JSON whisperx nie jest rozpoznawany). Opcjonalnie poprawia nazwy własne.
# Użycie: napisy-z-whisperx.py WEJSCIE.json WYJSCIE.json [--popraw "da na co=Danaco" ...]
import argparse
import json
import sys


def wczytaj_slowa(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        dane = json.load(plik)
    slowa = []
    pominiete = 0
    for segment in dane.get("segments", []):
        for slowo in segment.get("words", []):
            if "start" in slowo and "end" in slowo:
                slowa.append({"text": slowo["word"].strip(), "start": slowo["start"], "end": slowo["end"]})
            else:
                pominiete += 1
    return slowa, pominiete


def popraw_nazwy(slowa, poprawki):
    # Wyrażenie wielowyrazowe zastępuje jedno słowo o czasie od początku pierwszego do końca ostatniego.
    for wzorzec, zamiennik in poprawki:
        czesci = wzorzec.lower().split()
        i = 0
        while i <= len(slowa) - len(czesci):
            okno = [s["text"].lower().strip(".,;:!?") for s in slowa[i:i + len(czesci)]]
            if okno == czesci:
                slowa[i] = {"text": zamiennik, "start": slowa[i]["start"], "end": slowa[i + len(czesci) - 1]["end"]}
                del slowa[i + 1:i + len(czesci)]
            i += 1
    return slowa


def main():
    parser = argparse.ArgumentParser(description="Zamienia JSON z whisperx na listę słów dla hyperframes transcribe")
    parser.add_argument("wejscie")
    parser.add_argument("wyjscie")
    parser.add_argument("--popraw", action="append", default=[], metavar="BLEDNIE=POPRAWNIE")
    argumenty = parser.parse_args()
    slowa, pominiete = wczytaj_slowa(argumenty.wejscie)
    if not slowa:
        print("brak słów z czasami w pliku wejściowym", file=sys.stderr)
        return 1
    poprawki = [p.split("=", 1) for p in argumenty.popraw]
    slowa = popraw_nazwy(slowa, poprawki)
    with open(argumenty.wyjscie, "w", encoding="utf-8") as plik:
        json.dump(slowa, plik, ensure_ascii=False)
    print(f"zapisano {len(slowa)} słów, pominięto bez czasów: {pominiete}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hyperframes` · danaco-id-1139 · plik `scripts/napisy-z-whisperx.py`
