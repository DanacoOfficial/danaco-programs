#!/usr/bin/env bash
# skill: appimagetool
# danaco-id: danaco-id-0629
# program: appimagetool
# plik: scripts/runtime-lokalny.sh
#
# Wycina runtime type2 (x86_64) z AppImage appimagetool zainstalowanego na serwerze, żeby budowa nie
# pobierała runtime z gałęzi continuous przy każdym uruchomieniu (wynik niezależny od sieci i dnia).
# Runtime to początek pliku AppImage aż do przesunięcia obrazu squashfs (--appimage-offset).
# Użycie: runtime-lokalny.sh <plik-wyjściowy>
set -euo pipefail

wyjscie="${1:?podaj plik wyjściowy runtime}"
zrodlo=/danaco-nexus/danaco-programs/code/appimage/program/appimagetool-x86_64.AppImage
przesuniecie=$("$zrodlo" --appimage-offset)
head -c "$przesuniecie" "$zrodlo" > "$wyjscie"
echo "runtime: $wyjscie ($przesuniecie B), sha256 $(sha256sum "$wyjscie" | cut -c1-16)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `appimagetool` · danaco-id-0629 · plik `scripts/runtime-lokalny.sh`
