#!/usr/bin/env python3
# skill: musescore
# danaco-id: danaco-id-0513
# program: musescore
# plik: scripts/kanon.py
"""Tworzy plik MusicXML z dwiema partiami (flet, fortepian) do prób eksportu MuseScore.

Użycie: python-dzwiek kanon.py [WYNIK.musicxml] [TYTUŁ]
Domyślnie kanon.musicxml i tytuł „Kanon Danaco”; 3 takty 4/4.
"""
import sys

import music21 as m


def main():
    wynik = sys.argv[1] if len(sys.argv) > 1 else "kanon.musicxml"
    tytul = sys.argv[2] if len(sys.argv) > 2 else "Kanon Danaco"
    partytura = m.stream.Score()
    partytura.metadata = m.metadata.Metadata(title=tytul, composer="Test")
    flet = m.stream.Part()
    flet.partName = "Flet"
    flet.insert(0, m.instrument.Flute())
    fortepian = m.stream.Part()
    fortepian.partName = "Fortepian"
    fortepian.insert(0, m.instrument.Piano())
    for nuta in "C5 D5 E5 F5 G5 A5 G5 F5 E5 D5 C5 C5".split():
        flet.append(m.note.Note(nuta, quarterLength=1))
    for nuta in "C3 G3 C3 G3 F3 C3 G3 C3".split():
        fortepian.append(m.note.Note(nuta, quarterLength=1.5))
    partytura.insert(0, flet)
    partytura.insert(0, fortepian)
    partytura.write("musicxml", fp=wynik)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `musescore` · danaco-id-0513 · plik `scripts/kanon.py`
