#!/bin/sh
# skill: aubio
# danaco-id: danaco-id-0482
# program: aubio
# plik: scripts/material-testowy.sh
set -eu

if [ "$#" -gt 1 ]; then
    echo "użycie: material-testowy.sh [KATALOG]" >&2
    exit 2
fi

katalog=${1:-.}
mkdir -p "$katalog/skladniki"
cd "$katalog"

sox -n -r 44100 skladniki/pstryk.wav synth 0.05 sine 2000 vol 0.8
sox -n -r 44100 skladniki/cisza.wav synth 0.45 sine 1 vol 0
sox skladniki/pstryk.wav skladniki/cisza.wav skladniki/takt.wav
sox skladniki/takt.wav skladniki/takt.wav skladniki/takt.wav skladniki/takt.wav \
    skladniki/takt.wav skladniki/takt.wav skladniki/takt.wav skladniki/takt.wav klikniecia.wav

sox -n -r 44100 ton440.wav synth 2 sine 440

sox -n -r 44100 skladniki/nuta1.wav synth 0.3 sine 261.63
sox -n -r 44100 skladniki/nuta2.wav synth 0.3 sine 329.63
sox -n -r 44100 skladniki/nuta3.wav synth 0.3 sine 392.00
sox skladniki/nuta1.wav skladniki/nuta2.wav skladniki/nuta3.wav melodia.wav

sox -n -r 44100 skladniki/cichy.wav synth 1 sine 300 vol 0.05
sox -n -r 44100 skladniki/glosny.wav synth 1 sine 300 vol 0.9
sox skladniki/cichy.wav skladniki/glosny.wav cichy_glosny.wav

echo "gotowe: klikniecia.wav ton440.wav melodia.wav cichy_glosny.wav"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `aubio` · danaco-id-0482 · plik `scripts/material-testowy.sh`
