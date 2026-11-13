#!/usr/bin/env bash
# skill: blender-launcher
# danaco-id: danaco-id-0007
# program: blender-launcher
# plik: scripts/ograniczony-start.sh
#
# blender-launcher bez okna z limitami serwera współdzielonego: --factory-startup (powtarzalność),
# -t WATKI (domyślnie 8; bez tego Cycles bierze wszystkie wątki), nice 19 / ionice idle, timeout LIMIT (s),
# katalogi Blendera poza zamkniętym ~ (XDG_CACHE_HOME, BLENDER_USER_RESOURCES), --python-exit-code 1.
# Użycie: ograniczony-start.sh [plik.blend] [argumenty blendera...]
#         ograniczony-start.sh scena.blend -E CYCLES -o "$TMPDIR/r/k_####" -F PNG -f 1
K=/danaco-nexus/danaco-cache/accounts/$(id -un)
case "${TMPDIR:-$HOME}" in "$HOME"*) TMPDIR=$K/tmp;; esac
export TMPDIR XDG_CACHE_HOME="$K/.cache" BLENDER_USER_RESOURCES="$K/blender"
mkdir -p "$TMPDIR" "$BLENDER_USER_RESOURCES" 2>/dev/null
pierwszy=()
case "${1:-}" in *.blend) pierwszy=("$1"); shift;; esac
exec nice -n 19 ionice -c3 timeout "${LIMIT:-1800}" /danaco-nexus/danaco-programs/bin/blender-launcher \
  -b "${pierwszy[@]}" --factory-startup -noaudio -t "${WATKI:-8}" --python-exit-code 1 "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-launcher` · danaco-id-0007 · plik `scripts/ograniczony-start.sh`
