#!/bin/sh
# skill: logo-marki
# danaco-id: danaco-id-0580
# program: logo-marki
# plik: scripts/eksport-logotypow.sh
# Użycie: eksport-logotypow.sh KATALOG ODNIESIENIE[=KOLOR] [ODNIESIENIE[=KOLOR] ...]
# Eksportuje logotypy poleceniem logo-marki --svg do KATALOGU, po jednym pliku SVG na odniesienie.
# ODNIESIENIE ma postać iconify:<zestaw>:<nazwa> albo jest ścieżką pliku SVG z biblioteki.
# Opcjonalny KOLOR (na przykład #FF5A00) nadaje logo kolor marki zamiast currentColor.
# Na końcu wypisuje wykaz plików SVG i plików z licencją, które powstały obok nich.
set -e
katalog="$1"
shift
if [ -z "$katalog" ] || [ "$#" -eq 0 ]; then
  echo "Użycie: eksport-logotypow.sh KATALOG ODNIESIENIE[=KOLOR] ..." >&2
  exit 2
fi
mkdir -p "$katalog"
bledy=0
for pozycja in "$@"; do
  odniesienie="${pozycja%%=*}"
  kolor=""
  if [ "$pozycja" != "$odniesienie" ]; then
    kolor="${pozycja#*=}"
  fi
  nazwa=$(basename "$odniesienie" .svg)
  nazwa="${nazwa##*:}"
  plik="$katalog/$nazwa.svg"
  if [ -n "$kolor" ]; then
    logo-marki --svg "$odniesienie" --kolor "$kolor" -o "$plik" || bledy=$((bledy + 1))
  else
    logo-marki --svg "$odniesienie" -o "$plik" || bledy=$((bledy + 1))
  fi
done
echo "Pliki w $katalog:"
ls -1 "$katalog"
if [ "$bledy" -gt 0 ]; then
  echo "Nie wyeksportowano pozycji: $bledy" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `logo-marki` · danaco-id-0580 · plik `scripts/eksport-logotypow.sh`
