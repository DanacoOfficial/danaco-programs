#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/uruchom-skrypt.sh
# skill: godot
# program: godot
# plik: scripts/uruchom-skrypt.sh
#
# Uruchamia skrypt GDScript w trybie bez okna z limitem czasu i zwraca kod wyjścia skryptu.
# Użycie: uruchom-skrypt.sh <skrypt.gd> [argumenty skryptu ...]
# Zmienne: PROJEKT - katalog z project.godot (domyślnie bieżący), LIMIT - limit czasu w sekundach (domyślnie 60).
# Argumenty skryptu są dostępne w GDScript przez OS.get_cmdline_user_args().
set -u

if [ "$#" -lt 1 ]; then
    echo "użycie: uruchom-skrypt.sh <skrypt.gd> [argumenty skryptu ...]" >&2
    exit 2
fi

skrypt=$1
shift

exec timeout -k 3 "${LIMIT:-60}" godot --headless --path "${PROJEKT:-.}" --script "$skrypt" -- "$@"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/uruchom-skrypt.sh`
