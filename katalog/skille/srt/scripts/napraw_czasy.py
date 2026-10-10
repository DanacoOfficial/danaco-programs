#!/usr/bin/env python3
# skill: srt
# danaco-id: danaco-id-1172
# program: srt
# plik: scripts/napraw_czasy.py
"""Naprawa czasów pliku SRT: minimalny czas planszy 1 s i przerwa co najmniej 80 ms bez nakładania.

Użycie: /danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/python napraw_czasy.py WE.srt WY.srt
Wymaga biblioteki srt (środowisko polecenia srt). Długich linii nie dzieli — to wymaga nowego podziału
tekstu (srt_ze_slow.py w skillu whisperx albo srt-process).
"""
import datetime as dt
import sys

import srt

PRZERWA = dt.timedelta(milliseconds=80)
MINIMUM = dt.timedelta(seconds=1)


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: napraw_czasy.py WE.srt WY.srt")
    with open(sys.argv[1], encoding="utf-8-sig") as plik:
        plansze = list(srt.parse(plik.read()))
    for biezaca, nastepna in zip(plansze, plansze[1:] + [None]):
        if biezaca.end - biezaca.start < MINIMUM:
            biezaca.end = biezaca.start + MINIMUM
        if nastepna and biezaca.end > nastepna.start - PRZERWA:
            biezaca.end = nastepna.start - PRZERWA
    with open(sys.argv[2], "w", encoding="utf-8") as plik:
        plik.write(srt.compose(plansze))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `srt` · danaco-id-1172 · plik `scripts/napraw_czasy.py`
