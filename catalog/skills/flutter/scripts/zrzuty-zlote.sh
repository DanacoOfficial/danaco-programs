#!/bin/bash
# skill: flutter
# danaco-id: danaco-id-0940
# program: flutter
# plik: scripts/zrzuty-zlote.sh
# Odświeża złote zrzuty (test/zlote/*.png), liczy testy dostępności i wypisuje ścieżki PNG do obejrzenia narzędziem Read.
# Użycie: zrzuty-zlote.sh KATALOG_PROJEKTU [wzorzec_nazwy_testu]
set -uo pipefail
KAT="${1:?podaj katalog projektu Flutter}"
FILTR="${2:-}"
cd "$KAT" || exit 2
rm -rf test/zlote
ARGS=(--no-version-check test --update-goldens)
[ -n "$FILTR" ] && ARGS+=(--plain-name "$FILTR")
nice -n 10 flutter "${ARGS[@]}" 2>&1 | tail -n 8
kod=${PIPESTATUS[0]}
ls -1 "$PWD"/test/zlote/*.png 2>/dev/null
exit "$kod"
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter` · danaco-id-0940 · plik `scripts/zrzuty-zlote.sh`
