#!/usr/bin/env bash
# skill: logo3d
# danaco-id: danaco-id-0021
# program: logo3d
# plik: scripts/l3d.sh
#
# Te same argumenty co logo3d. Dodatkowo nice 19, ionice w klasie bezczynnej i limit czasu,
# bo serwer jest współdzielony. Zmienne: WATKI (domyślnie 8), LIMIT w sekundach (domyślnie 900).
K=/danaco-nexus/danaco-cache/konta/$(id -un)
case "${TMPDIR:-$HOME}" in "$HOME"*) TMPDIR=$K/tmp;; esac
export TMPDIR XDG_CACHE_HOME="$K/.cache" BLENDER_USER_RESOURCES="$K/blender-logo3d"
mkdir -p "$TMPDIR" "$BLENDER_USER_RESOURCES" 2>/dev/null
exec nice -n 19 ionice -c3 timeout "${LIMIT:-900}" \
  /danaco-nexus/danaco-programs/3d/blender/program/blender -b --factory-startup -t "${WATKI:-8}" --python-exit-code 1 \
  -P "${LOGO3D_SKRYPT:-/danaco-nexus/danaco-programs/grafika/logo3d/logo3d.py}" -- "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo3d` · danaco-id-0021 · plik `scripts/l3d.sh`
