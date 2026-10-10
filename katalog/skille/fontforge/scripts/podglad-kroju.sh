#!/usr/bin/env bash
# skill: fontforge
# danaco-id: danaco-id-0557
# program: fontforge
# plik: scripts/podglad-kroju.sh
# Rysuje próbkę kroju (polskie znaki, cyfry, opcjonalny glif z obszaru prywatnego) do PNG, żeby obejrzeć krój po edycji.
# Użycie: podglad-kroju.sh KROJ.otf WYNIK.png [ROZMIAR_PT, domyślnie 64] [DODATKOWY_TEKST]
set -euo pipefail
[ $# -ge 2 ] && [ -f "$1" ] || { echo "użycie: podglad-kroju.sh KROJ WYNIK.png [ROZMIAR] [TEKST]" >&2; exit 2; }
tekst="Zażółć gęślą jaźń 0123456789 ĄĆĘŁŃÓŚŹŻ ${4:-}"
hb-view --font-size="${3:-64}" --background=FFFFFFFF --foreground=111111FF -o "$2" "$1" "$tekst" > /dev/null
echo "zapisano $2"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fontforge` · danaco-id-0557 · plik `scripts/podglad-kroju.sh`
