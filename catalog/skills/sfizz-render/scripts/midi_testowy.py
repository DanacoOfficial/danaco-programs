#!/usr/bin/env python3
# skill: sfizz-render
# danaco-id: danaco-id-0532
# program: sfizz_render
# plik: scripts/midi_testowy.py
"""Tworzy krótki plik MIDI do prób renderu: melodia albo rytm perkusji General MIDI.

Użycie: python-dzwiek midi_testowy.py WYNIK.mid [melodia|perkusja]
Melodia: C-dur w górę i akord, ok. 4 s. Perkusja: kanał 10, stopa 36, werbel 38, hi-hat 42, 2 takty.
"""
import sys

import pretty_midi


def main():
    if len(sys.argv) < 2:
        sys.exit("Użycie: midi_testowy.py WYNIK.mid [melodia|perkusja]")
    rodzaj = sys.argv[2] if len(sys.argv) > 2 else "melodia"
    midi = pretty_midi.PrettyMIDI(initial_tempo=120)
    if rodzaj == "perkusja":
        zestaw = pretty_midi.Instrument(program=0, is_drum=True)
        for takt in range(8):
            t = takt * 0.5
            zestaw.notes.append(pretty_midi.Note(velocity=100, pitch=36 if takt % 2 == 0 else 38, start=t, end=t + 0.2))
            zestaw.notes.append(pretty_midi.Note(velocity=70, pitch=42, start=t + 0.25, end=t + 0.4))
        midi.instruments.append(zestaw)
    else:
        fortepian = pretty_midi.Instrument(program=0)
        for i, wysokosc in enumerate([60, 62, 64, 65, 67]):
            fortepian.notes.append(pretty_midi.Note(velocity=80 + 3 * i, pitch=wysokosc, start=i * 0.5, end=i * 0.5 + 0.45))
        for wysokosc in (60, 64, 67):
            fortepian.notes.append(pretty_midi.Note(velocity=85, pitch=wysokosc, start=2.5, end=4.0))
        midi.instruments.append(fortepian)
    midi.write(sys.argv[1])


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sfizz-render` · danaco-id-0532 · plik `scripts/midi_testowy.py`
