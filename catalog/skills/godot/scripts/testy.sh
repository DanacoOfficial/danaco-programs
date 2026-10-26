#!/usr/bin/env bash
# skill: godot · danaco-id: danaco-id-0020 · program: godot · plik: scripts/testy.sh
#
# Testy logiki projektu: import zasobów (rejestr class_name), kontrola składni wszystkich .gd, potem skrypt testowy.
# Użycie: testy.sh [skrypt testowy względem projektu, domyślnie testy/testy.gd]
# Zmienne: PROJEKT - katalog z project.godot (domyślnie bieżący), LIMIT - limit czasu na krok (domyślnie 60).
# Kod wyjścia: 0 testy przeszły, 1 błąd składni albo nieudany test, 124 zawieszenie (brak quit()).
set -u

projekt=${PROJEKT:-.}
limit=${LIMIT:-60}
skrypt=${1:-testy/testy.gd}

timeout -k 3 "$limit" godot --headless --no-header --path "$projekt" --import > /dev/null 2>&1

kod=0
while IFS= read -r plik; do
    if ! timeout -k 3 "$limit" godot --headless --no-header --path "$projekt" --check-only --script "$plik" > /dev/null 2>&1; then
        echo "BŁĄD SKŁADNI: $plik"
        kod=1
    fi
done < <(cd "$projekt" && find . -name '*.gd' -not -path './.godot/*' | sed 's|^\./|res://|' | sort)
[ "$kod" -ne 0 ] && exit "$kod"

timeout -k 3 "$limit" godot --headless --no-header --path "$projekt" --script "$skrypt"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `godot` · danaco-id-0020 · plik `scripts/testy.sh`
