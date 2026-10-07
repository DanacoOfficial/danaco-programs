#!/bin/bash
# Generuje material testowy uzyty w przepisach tego skilla (czysty sox, bez zewnetrznych plikow).
set -e
sox -n -r 44100 beep.wav synth 0.05 sine 2000 vol 0.8
sox -n -r 44100 cisza.wav synth 0.45 sine 1 vol 0
sox beep.wav cisza.wav segment.wav
sox segment.wav segment.wav segment.wav segment.wav segment.wav segment.wav segment.wav segment.wav klikniecia.wav
# klikniecia.wav: 8 klikniec co ~0.5s (4s razem) -> tempo ok. 120 BPM

sox -n -r 44100 ton440.wav synth 2 sine 440
# ton440.wav: czysty ton 440 Hz (A4) przez 2s

sox -n -r 44100 nuta1.wav synth 0.3 sine 261.63   # C4 = MIDI 60
sox -n -r 44100 nuta2.wav synth 0.3 sine 329.63   # E4 = MIDI 64
sox -n -r 44100 nuta3.wav synth 0.3 sine 392.00   # G4 = MIDI 67
sox nuta1.wav nuta2.wav nuta3.wav melodia.wav

sox -n -r 44100 cichy.wav synth 1 sine 300 vol 0.05
sox -n -r 44100 glosny.wav synth 1 sine 300 vol 0.9
sox cichy.wav glosny.wav cichy_glosny.wav
# cichy_glosny.wav: 1s cicho + 1s glosno, przejscie dokladnie w 1.0s
