#!/usr/bin/env python3
# skill: fluidsynth
# danaco-id: danaco-id-0498
# program: fluidsynth
# plik: scripts/rozdziel_kanaly.py
"""Dzieli plik MIDI na pliki po jednym kanale: nuty kanału N, pozostałe zdarzenia bez zmian."""

import sys
from pathlib import Path

import mido


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: rozdziel_kanaly.py PLIK.mid KATALOG_WYNIKOW")
    wej, katalog = Path(sys.argv[1]), Path(sys.argv[2])
    katalog.mkdir(parents=True, exist_ok=True)
    mid = mido.MidiFile(wej)
    nutowe = ("note_on", "note_off")
    kanaly = sorted({m.channel for t in mid.tracks for m in t if m.type in nutowe})
    for k in kanaly:
        nowy = mido.MidiFile(type=mid.type, ticks_per_beat=mid.ticks_per_beat)
        for t in mid.tracks:
            nt, zalegle = mido.MidiTrack(), 0
            for m in t:
                if m.type in nutowe and m.channel != k:
                    zalegle += m.time
                    continue
                nt.append(m.copy(time=m.time + zalegle))
                zalegle = 0
            nowy.tracks.append(nt)
        cel = katalog / f"{wej.stem}-k{k:02d}.mid"
        nowy.save(cel)
        print(cel)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fluidsynth` · danaco-id-0498 · plik `scripts/rozdziel_kanaly.py`
