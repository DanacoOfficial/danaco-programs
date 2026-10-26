#!/bin/sh
# skill: deep-filter
# danaco-id: danaco-id-0492
# program: deep-filter
# plik: scripts/rms-odcinka.sh
set -eu

if [ "$#" -lt 3 ]; then
    echo "użycie: rms-odcinka.sh POCZĄTEK_S DŁUGOŚĆ_S PLIK.wav… (RMS fragmentu ciszy przed i po odszumianiu)" >&2
    exit 2
fi
poczatek=$1
dlugosc=$2
shift 2
for plik in "$@"; do
    rms=$(OMP_NUM_THREADS=1 sox "$plik" -n trim "$poczatek" "$dlugosc" stat 2>&1 | awk '/RMS     amplitude/ {print $3}')
    printf '%s RMS=%s\n' "$plik" "$rms"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `deep-filter` · danaco-id-0492 · plik `scripts/rms-odcinka.sh`
