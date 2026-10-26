#!/bin/sh
# skill: optipng
# danaco-id: danaco-id-1269
# program: optipng
# plik: scripts/optymalizuj-katalog.sh
#
# Bezstratnie optymalizuje wszystkie pliki PNG z katalogu do osobnego katalogu wynikowego (oryginały
# zostają bez zmian) i wypisuje tabelę rozmiarów przed i po oraz sumę oszczędności.
# Zmienna POZIOM (domyślnie 2) ustawia opcję -o. Pliki, których nie da się otworzyć, są zgłaszane i pomijane.
# Użycie: optymalizuj-katalog.sh KATALOG_ZRODLOWY KATALOG_WYNIKOWY

if [ "$#" -ne 2 ]; then
  echo "Użycie: optymalizuj-katalog.sh KATALOG_ZRODLOWY KATALOG_WYNIKOWY" >&2
  exit 64
fi

zrodlo=$1
wynik=$2
poziom=${POZIOM:-2}

mkdir -p "$wynik" || exit 1
przed_suma=0
po_suma=0
bledy=0

for plik in "$zrodlo"/*.png; do
  [ -e "$plik" ] || continue
  nazwa=$(basename "$plik")
  if optipng -quiet -o"$poziom" -out "$wynik/$nazwa" "$plik" 2> /dev/null; then
    przed=$(stat -c %s "$plik")
    po=$(stat -c %s "$wynik/$nazwa")
    przed_suma=$((przed_suma + przed))
    po_suma=$((po_suma + po))
    echo "$nazwa $przed -> $po"
  else
    bledy=$((bledy + 1))
    echo "$nazwa: nie udało się zoptymalizować" >&2
  fi
done

echo "razem $przed_suma -> $po_suma bajtów, błędów: $bledy"
[ "$bledy" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `optipng` · danaco-id-1269 · plik `scripts/optymalizuj-katalog.sh`
