#!/bin/sh
# skill: deep-filter
# danaco-id: danaco-id-0492
# program: deep-filter
# plik: scripts/material-testowy.sh
set -eu

if [ "$#" -gt 1 ]; then
    echo "użycie: material-testowy.sh [KATALOG]" >&2
    exit 2
fi
cd "${1:-.}"
sox -n -r 48000 -b 16 -c 1 szum.wav synth 3 whitenoise vol 0.1
sox -n -r 48000 -b 16 -c 1 ton.wav synth 3 sine 440 vol 0.3 fade 0.5 3 0
sox -m ton.wav szum.wav -b 16 mieszanka.wav
rm szum.wav ton.wav
echo "mieszanka.wav: 3 s, 48 kHz, 16 bit; 0–0,4 s sam szum, potem ton z szumem"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `deep-filter` · danaco-id-0492 · plik `scripts/material-testowy.sh`
