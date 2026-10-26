#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/zrzut-sekwencji.sh
#
# Uruchamia scenę projektu pod Xvfb z wstrzykiwanymi akcjami wejścia i zapisuje zrzuty w wybranych klatkach.
# Użycie: zrzut-sekwencji.sh <scena res://...> <prefiks wyjścia> "<plan>" [rozdzielczość, domyślnie 1280x720]
# Plan: "klatka:akcje;klatka:akcje", akcje łączone plusem, "-" zwalnia wszystkie, "xN" ustawia Engine.time_scale.
#   przykład: "30:-;120:ruch_prawo+ruch_gora;200:x30" daje <prefiks>-0030.png, -0120.png, -0200.png
# Zmienne: PROJEKT - katalog z project.godot (domyślnie bieżący), LIMIT - limit czasu w sekundach (domyślnie 120),
#          FILM - plik .avi: dodatkowo zapisuje film z całego przebiegu (Motion JPEG; przekoduj ffmpeg9),
#          FPS - stały krok czasu (domyślnie 30; klatka N to N/FPS sekund gry niezależnie od szybkości serwera).
set -u

if [ "$#" -lt 3 ]; then
    echo "użycie: zrzut-sekwencji.sh <scena res://...> <prefiks wyjścia> \"<plan>\" [rozdzielczość]" >&2
    exit 2
fi

katalog_skilla=$(cd "$(dirname "$0")/.." && pwd)
scena=$1
prefiks=$(realpath -m "$2")
plan=$3
rozdzielczosc=${4:-1280x720}
mkdir -p "$(dirname "$prefiks")"

exec timeout -k 3 "${LIMIT:-120}" xvfb-run -a -s "-screen 0 ${rozdzielczosc}x24" \
    godot --no-header --rendering-driver opengl3 --resolution "$rozdzielczosc" --fixed-fps "${FPS:-30}" ${FILM:+--write-movie "$FILM"} \
    --path "${PROJEKT:-.}" --script "$katalog_skilla/scripts/zrzut-sekwencji.gd" -- "$scena" "$prefiks" "$plan"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/zrzut-sekwencji.sh`
