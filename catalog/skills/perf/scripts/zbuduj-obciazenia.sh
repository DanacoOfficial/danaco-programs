#!/usr/bin/env bash
# skill: perf
# danaco-id: danaco-id-0812
# program: perf
# plik: scripts/zbuduj-obciazenia.sh
# Buduje próbne programy z celowo wolnym kodem (C, Go, Rust) z assets/obciazenia do katalogu roboczym i kopiuje wersje Pythona i Node.
# Użycie: zbuduj-obciazenia.sh KATALOG_DOCELOWY   (KATALOG leży w $TMPDIR; $SKILL_DIR wskazuje paczkę)
# Każdy program przyjmuje argument "wolny" albo "szybki" i wypisuje ten sam wynik liczbowy; kompilacja ze symbolami i wskaźnikiem ramki.
set -euo pipefail
cel="${1:?podaj katalog docelowy}"
zrodla="${SKILL_DIR:-$(cd "$(dirname "$0")/.." && pwd)}/assets/obciazenia"
mkdir -p "$cel"
gcc -O1 -g -fno-omit-frame-pointer -fno-inline -o "$cel/macierz" "$zrodla/macierz.c"
GOTOOLCHAIN=local go build -o "$cel/sklejanie" "$zrodla/sklejanie.go"
rustc --edition 2024 -O -g -C force-frame-pointers=yes -o "$cel/kolejka" "$zrodla/kolejka.rs"
cp "$zrodla/raport_zamowien.py" "$zrodla/wyszukiwanie.js" "$zrodla/czekanie.py" "$cel/"
ls "$cel"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `perf` · danaco-id-0812 · plik `scripts/zbuduj-obciazenia.sh`
