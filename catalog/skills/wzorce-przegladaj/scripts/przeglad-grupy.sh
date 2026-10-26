#!/bin/sh
# skill: wzorce-przegladaj
# danaco-id: danaco-id-1263
# program: wzorce-przegladaj
# plik: scripts/przeglad-grupy.sh
# Wymagany przegląd grupy kategorii: 3 arkusze i lista plików do obejrzenia narzędziem Read.
# Użycie: przeglad-grupy.sh GRUPA [BRANŻA]   (GRUPA: web, znak, druk, obraz)
set -eu
grupa="${1:?podaj grupę: web, znak, druk albo obraz}"
branza="${2:-}"
if [ -n "$branza" ]; then
	wzorce-przegladaj arkusz -k "$grupa" -b "$branza" --arkuszy 1 --kolumny 6 --wiersze 4
fi
wzorce-przegladaj arkusz -k "$grupa" --arkuszy 2 --kolumny 6 --wiersze 4 --powtorz
wzorce-przegladaj losowo -k "$grupa" --arkuszy 1 --kolumny 6 --wiersze 4
# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `wzorce-przegladaj` · danaco-id-1263 · plik `scripts/przeglad-grupy.sh`
