#!/usr/bin/env bash
# logo3d z limitem zasobów (serwer współdzielony): te same argumenty co `logo3d`, ale Blender dostaje
# -t WATKI (domyślnie 8), proces nice 19 / ionice idle i limit czasu.
# Użycie: l3d.sh [logo3d argumenty...]        zmienne: WATKI=8 LIMIT=900 (s)
# Nakładka /danaco/programy/bin/logo3d od 02.10.2026 też ogranicza wątki (LOGO3D_WATKI, domyślnie 8); ten skrypt dodaje nice/ionice/timeout.
K=/danaco/cache/konta/$(id -un)
case "${TMPDIR:-$HOME}" in "$HOME"*) TMPDIR=$K/tmp;; esac
export TMPDIR XDG_CACHE_HOME="$K/.cache" BLENDER_USER_RESOURCES="$K/blender-logo3d"
mkdir -p "$TMPDIR" "$BLENDER_USER_RESOURCES" 2>/dev/null
exec nice -n 19 ionice -c3 timeout "${LIMIT:-900}" \
  /danaco/programy/3d/blender/program/blender -b --factory-startup -t "${WATKI:-8}" --python-exit-code 1 \
  -P "${LOGO3D_SKRYPT:-/danaco/programy/grafika/logo3d/logo3d.py}" -- "$@"
