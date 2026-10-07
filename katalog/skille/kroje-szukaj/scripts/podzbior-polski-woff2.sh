#!/bin/sh
# skill: kroje-szukaj
# danaco-id: danaco-id-0578
# program: kroje-szukaj
# plik: scripts/podzbior-polski-woff2.sh
# Użycie: podzbior-polski-woff2.sh PLIK_KROJU.ttf KATALOG_WYJSCIA RODZINA [WAGA]
# Tworzy podzbiór WOFF2 z polskimi znakami, typografią i euro oraz wiersz @font-face
# z tym samym zakresem unicode-range. WAGA to wartość CSS font-weight (domyślnie "100 900").
# Wynik: KATALOG_WYJSCIA/<rodzina>-pl.woff2 i KATALOG_WYJSCIA/<rodzina>-pl.css.
set -e
plik="$1"
katalog="$2"
rodzina="$3"
waga="${4:-100 900}"
if [ -z "$plik" ] || [ -z "$katalog" ] || [ -z "$rodzina" ]; then
  echo "Użycie: podzbior-polski-woff2.sh PLIK_KROJU.ttf KATALOG_WYJSCIA RODZINA [WAGA]" >&2
  exit 2
fi
if [ ! -f "$plik" ]; then
  echo "brak pliku kroju: $plik" >&2
  exit 1
fi
zakres="U+0000-00FF,U+0104-0107,U+0118-0119,U+0141-0144,U+015A-015B,U+0179-017C,U+2010-2027,U+2030-203A,U+20AC,U+2122"
nazwa=$(printf '%s' "$rodzina" | tr 'A-Z ' 'a-z-')
mkdir -p "$katalog"
pyftsubset "$plik" --unicodes="$zakres" --layout-features='*' --flavor=woff2 \
  --output-file="$katalog/$nazwa-pl.woff2"
zakres_css=$(printf '%s' "$zakres" | sed 's/,/, /g')
cat > "$katalog/$nazwa-pl.css" <<KONIEC
@font-face {
  font-family: "$rodzina";
  src: url("$nazwa-pl.woff2") format("woff2");
  font-weight: $waga;
  font-style: normal;
  font-display: swap;
  unicode-range: $zakres_css;
}
KONIEC
ls -l "$katalog/$nazwa-pl.woff2" "$katalog/$nazwa-pl.css"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kroje-szukaj` · danaco-id-0578 · plik `scripts/podzbior-polski-woff2.sh`
