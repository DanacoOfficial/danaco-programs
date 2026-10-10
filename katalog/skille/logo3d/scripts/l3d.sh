#!/usr/bin/env bash
# skill: logo3d
# danaco-id: danaco-id-0021
# program: logo3d
# plik: scripts/l3d.sh
# Argumenty jak logo3d; nice, ionice idle i limit czasu. WATKI (8), LIMIT (900 s).
export LOGO3D_WATKI="${WATKI:-8}"
exec nice -n 19 ionice -c3 timeout "${LIMIT:-900}" logo3d "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo3d` · danaco-id-0021 · plik `scripts/l3d.sh`
