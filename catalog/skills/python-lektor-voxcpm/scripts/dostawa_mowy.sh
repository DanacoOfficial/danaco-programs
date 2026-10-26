#!/usr/bin/env bash
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/dostawa_mowy.sh
# Użycie: dostawa_mowy.sh LEKTOR.wav CEL BAZA [FORMATY]   (CEL: siec, nadawanie albo LUFS;SUFIT; FORMATY: wav,mp3,opus)
# siec: -16 LUFS, sufit -1,5 dBTP; nadawanie: -23 LUFS, sufit -1 dBTP. Mastering i kontrola w dostawa_mowy.py
# (python-dzwiek); kod 1, gdy głośność wypadła poza cel o więcej niż 1 LU albo true peak przekracza sufit.
set -euo pipefail
katalog=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
exec python-dzwiek "$katalog/dostawa_mowy.py" "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/dostawa_mowy.sh`
