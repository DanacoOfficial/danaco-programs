#!/usr/bin/env bash
# skill: acestep-ace-synth
# danaco-id: danaco-id-0477
# program: acestep-ace-synth
# plik: scripts/dostawa.sh
# Użycie: dostawa.sh UTWOR.wav CEL [WYNIK.wav]   (CEL: siec, film, podklad albo LUFS,SUFIT, np. -16,-1)
# Mastering do celu dostawy przez python-dzwiek i kontrola wyniku; kod 1, gdy cel lub sufit nie zostały dotrzymane.
set -euo pipefail
katalog=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-4}
exec python-dzwiek "$katalog/dostawa.py" "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-synth` · danaco-id-0477 · plik `scripts/dostawa.sh`
