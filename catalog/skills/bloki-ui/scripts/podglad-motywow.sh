#!/usr/bin/env bash
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/podglad-motywow.sh
# Podgląd bloku HTML w obu motywach: zrzut jasny i ciemny w jednej szerokości (domyślnie 1280 px), arkusz obok siebie
# i ocena, czy blok w ogóle ma ciemny motyw. Ciemny zrzut powstaje z emulacją colorScheme: dark i klasą `dark` na <html>.
# Gdy ciemny zrzut jest nadal głównie jasny (średnia jasność powyżej 0,70), skrypt pisze `brak: blok bez ciemnego motywu`
# i nie podaje ciemnego pliku jako podglądu: blok trzeba dostosować (tokeny, warianty `dark:`), a nie oglądać na siłę.
# Użycie: podglad-motywow.sh BLOK.html [--tokeny PLIK.css] [--katalog WYNIKI] [--nazwa PRZEDROSTEK] [--szerokosc 1280]
#        [--klasa-ciemna dark]
# Wynik (stdout): jasny: PLIK, ciemny: PLIK albo ciemny: brak: ..., motywy: PLIK (arkusz obok siebie).
# Kod wyjścia: 0 podgląd powstał, 2 błąd uruchomienia.
set -euo pipefail

skill=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tokeny="$skill/assets/tokeny.css"
katalog=podglad-motywow
nazwa=""
szerokosc=1280
klasa=dark
blok=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --tokeny) tokeny=$2; shift 2 ;;
    --katalog) katalog=$2; shift 2 ;;
    --nazwa) nazwa=$2; shift 2 ;;
    --szerokosc) szerokosc=$2; shift 2 ;;
    --klasa-ciemna) klasa=$2; shift 2 ;;
    -*) echo "Nieznana opcja: $1" >&2; exit 2 ;;
    *) blok=$1; shift ;;
  esac
done
if [ -z "$blok" ] || [ ! -f "$blok" ]; then
  echo "Użycie: $0 BLOK.html [--tokeny PLIK.css] [--katalog WYNIKI] [--nazwa X] [--szerokosc 1280] [--klasa-ciemna dark]" >&2
  exit 2
fi
[ -n "$nazwa" ] || nazwa=$(basename "$blok" .html)
mkdir -p "$katalog"
katalog=$(cd "$katalog" && pwd)
python=/danaco-nexus/danaco-programs/code/python/srodowiska/dane/bin/python

"$skill/scripts/podglad-bloku.sh" "$blok" --tokeny "$tokeny" --katalog "$katalog" --nazwa "$nazwa" --szerokosci "$szerokosc" > "$katalog/$nazwa-jasny.txt" 2>&1 || true
"$skill/scripts/podglad-bloku.sh" "$blok" --tokeny "$tokeny" --katalog "$katalog" --nazwa "$nazwa" --szerokosci "$szerokosc" \
  --ciemny --klasa-ciemna "$klasa" > "$katalog/$nazwa-ciemny.txt" 2>&1 || true
jasny="$katalog/$nazwa-$szerokosc.png"
ciemny="$katalog/$nazwa-$szerokosc-ciemny.png"
if [ ! -s "$jasny" ] || [ ! -s "$ciemny" ]; then
  echo "Zrzuty nie powstały; szczegóły: $katalog/$nazwa-jasny.txt i $katalog/$nazwa-ciemny.txt" >&2
  exit 2
fi
echo "jasny: $jasny"
jasnosc=$("$python" -c "
import sys
from PIL import Image, ImageStat
print(round(ImageStat.Stat(Image.open(sys.argv[1]).convert('L')).mean[0] / 255, 2))" "$ciemny")
if "$python" -c "import sys; sys.exit(0 if float(sys.argv[1]) > 0.70 else 1)" "$jasnosc"; then
  echo "ciemny: brak: blok bez ciemnego motywu (jasność zrzutu $jasnosc)"
else
  echo "ciemny: $ciemny"
fi
"$python" "$skill/scripts/kolumny.py" "$katalog/$nazwa-motywy.png" 640 "$jasny" "$ciemny" > /dev/null
echo "motywy: $katalog/$nazwa-motywy.png"
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/podglad-motywow.sh`
