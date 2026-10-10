#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/zrzut-sceny.sh
# skill: godot
# program: godot
# plik: scripts/zrzut-sceny.sh
#
# Zapisuje zrzut sceny Godot do pliku PNG: wirtualny ekran xvfb-run i renderer OpenGL (nie --headless).
# Użycie: zrzut-sceny.sh <scena res://...> <wyjscie.png> [rozdzielczość, domyślnie 640x360]
# Zmienne: PROJEKT - katalog z project.godot (domyślnie bieżący), LIMIT - limit czasu w sekundach (domyślnie 60).
set -u

if [ "$#" -lt 2 ]; then
    echo "użycie: zrzut-sceny.sh <scena res://...> <wyjscie.png> [rozdzielczość]" >&2
    exit 2
fi

katalog_skilla=$(cd "$(dirname "$0")/.." && pwd)
scena=$1
wyjscie=$(realpath -m "$2")
rozdzielczosc=${3:-640x360}

exec timeout -k 3 "${LIMIT:-60}" xvfb-run -a -s "-screen 0 1280x720x24" \
    godot --rendering-driver opengl3 --resolution "$rozdzielczosc" \
    --path "${PROJEKT:-.}" --script "$katalog_skilla/scripts/zrzut-sceny.gd" -- "$scena" "$wyjscie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/zrzut-sceny.sh`
