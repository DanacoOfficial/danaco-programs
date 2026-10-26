#!/bin/bash
# skill: birdfont-export · danaco-id: danaco-id-0540 · program: birdfont-export · plik: scripts/litery-do-fontu.sh
# Składa prosty font TTF z glifów SVG (Birdfont): litery-do-fontu.sh KATALOG_SVG NAZWA_RODZINY WYNIK.ttf; pliki SVG nazwane znakiem (A.svg) albo kodem (U+0105.svg).
# Eksport zawsze nazywa rodzinę „Typeface”, więc skrypt ustawia nazwę (name ID 1, 4, 6) i kończy kodem 0 tylko, gdy w cmap są wszystkie podane glify.
set -uo pipefail
katalog=${1:?użycie: litery-do-fontu.sh KATALOG_SVG NAZWA_RODZINY WYNIK.ttf}
rodzina=${2:?brak nazwy rodziny}
wynik=${3:?brak pliku wynikowego}
pyton=/danaco-nexus/danaco-programs/code/narzedzia/fonttools/srodowisko/bin/python3
shopt -s nullglob
pliki=("$katalog"/*.svg)
[ "${#pliki[@]}" -gt 0 ] || { echo "BŁĄD: brak plików SVG w $katalog" >&2; exit 2; }
for p in "${pliki[@]}"; do
  n=$(basename "$p" .svg)
  [[ $n =~ ^(U\+[0-9A-Fa-f]{4,6}|.)$ ]] || { echo "BŁĄD: nazwa $n.svg musi być znakiem (A.svg) albo kodem (U+0105.svg); inne nazwy przerywają import" >&2; exit 2; }
done
robocze=$(mktemp -d "${TMPDIR:-/tmp}/birdfont.XXXXXX")
trap 'rm -r "$robocze"' EXIT
birdfont-import "$robocze/projekt.bf" "${pliki[@]}" > /dev/null 2>&1
[ -s "$robocze/projekt.bf" ] || { echo "BŁĄD: birdfont-import nie zapisał projektu" >&2; exit 1; }
mkdir "$robocze/out"
birdfont-export -t -o "$robocze/out" "$robocze/projekt.bf" > /dev/null 2>&1
[ -s "$robocze/out/Typeface.ttf" ] || { echo "BŁĄD: birdfont-export nie zapisał Typeface.ttf" >&2; exit 1; }
"$pyton" - "$robocze/out/Typeface.ttf" "$rodzina" "$wynik" "${pliki[@]}" <<'PY'
import os
import re
import sys
from fontTools.ttLib import TTFont

zrodlo, rodzina, wynik, *svg = sys.argv[1:]
font = TTFont(zrodlo)
for rekord in font["name"].names:
    if rekord.nameID in (1, 4, 16):
        rekord.string = rodzina
    elif rekord.nameID == 6:
        rekord.string = re.sub(r"[^A-Za-z0-9-]", "", rodzina)
cmap = font.getBestCmap()
brak = []
for sciezka in svg:
    nazwa = os.path.basename(sciezka)[:-4]
    kod = int(nazwa[2:], 16) if nazwa.startswith("U+") else ord(nazwa)
    if kod not in cmap:
        brak.append(nazwa)
font.save(wynik)
print(f"OK {wynik}: rodzina {rodzina}, glifów w cmap {len(cmap)}")
if brak:
    print("BŁĄD: brak w cmap: " + ", ".join(brak), file=sys.stderr)
    sys.exit(1)
PY
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
