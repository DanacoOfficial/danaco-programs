#!/usr/bin/env python3
# skill: fluidsynth
# danaco-id: danaco-id-0498
# program: fluidsynth
# plik: scripts/generuj_midi.py
"""Krótki utwór testowy MIDI: skrzypce (kanał 0), fortepian (kanał 1), perkusja (kanał 9)."""

import sys

import mido

TPB = 480


def sciezka(mid, nazwa, kanal, program, nuty):
    """Dopisuje ścieżkę; nuty to lista (wysokości, długość w ćwierćnutach, głośność)."""
    t = mido.MidiTrack([mido.MetaMessage("track_name", name=nazwa)])
    if kanal != 9:
        t.append(mido.Message("program_change", channel=kanal, program=program))
    for wysokosci, dl, vel in nuty:
        for n in wysokosci:
            t.append(mido.Message("note_on", channel=kanal, note=n, velocity=vel))
        for i, n in enumerate(wysokosci):
            czas = int(dl * TPB) if i == 0 else 0
            t.append(mido.Message("note_off", channel=kanal, note=n, time=czas))
    mid.tracks.append(t)


def main():
    mid = mido.MidiFile(type=1, ticks_per_beat=TPB)
    mid.tracks.append(mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(100))]))
    melodia = [([67], 1, 90), ([64], 0.5, 80), ([64], 0.5, 80), ([65], 1, 90)]
    melodia += [([62], 0.5, 80), ([62], 0.5, 80), ([60], 0.5, 80), ([64], 0.5, 80), ([67], 2, 100)]
    sciezka(mid, "Skrzypce", 0, 40, melodia)
    akordy = [([48, 52, 55], 2, 70), ([43, 47, 50, 53], 2, 70), ([48, 52, 55], 2, 70)]
    sciezka(mid, "Fortepian", 1, 0, akordy)
    sciezka(mid, "Perkusja", 9, 0, [([36, 42], 1, 100), ([38, 42], 1, 100)] * 3)
    mid.save(sys.argv[1] if len(sys.argv) > 1 else "test.mid")
    print(f"zapisano {len(mid.tracks)} ścieżki, długość {mid.length:.2f} s")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fluidsynth` · danaco-id-0498 · plik `scripts/generuj_midi.py`
