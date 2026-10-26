#!/bin/sh
# skill: mmdc
# danaco-id: danaco-id-0582
# program: mmdc
# plik: scripts/renderuj-diagram.sh
# Użycie: renderuj-diagram.sh WEJSCIE WYJSCIE [OPCJE_MMDC ...]
# Renderuje diagram poleceniem mmdc z flagą --no-sandbox (konfiguracja Chromium tworzona w katalogu
# tymczasowym) i sprawdza wynik: kod wyjścia, istnienie niepustego pliku oraz, dla SVG, liczbę
# elementów foreignObject, których nie renderują konwertery spoza przeglądarki (zero oznacza
# bezpieczny plik). Dodatkowe opcje mmdc (na przykład -t dark -b transparent -s 2) podaj po WYJSCIE.
set -e
wejscie="$1"
wyjscie="$2"
if [ -z "$wejscie" ] || [ -z "$wyjscie" ]; then
  echo "Użycie: renderuj-diagram.sh WEJSCIE WYJSCIE [OPCJE_MMDC ...]" >&2
  exit 2
fi
shift 2
katalog_roboczy=$(mktemp -d "${TMPDIR:-/tmp}/mmdc-XXXXXX")
echo '{"args":["--no-sandbox"]}' > "$katalog_roboczy/pcfg.json"
poczatek=$(date +%s)
if ! mmdc -q -p "$katalog_roboczy/pcfg.json" -i "$wejscie" -o "$wyjscie" "$@" 2> "$katalog_roboczy/blad.txt"; then
  echo "mmdc zakończył się błędem dla $wejscie:" >&2
  grep -i -m 3 'error' "$katalog_roboczy/blad.txt" >&2 || head -n 3 "$katalog_roboczy/blad.txt" >&2
  rm -r "$katalog_roboczy"
  exit 1
fi
koniec=$(date +%s)
rm -r "$katalog_roboczy"
if [ ! -s "$wyjscie" ]; then
  echo "brak pliku wynikowego albo plik pusty: $wyjscie" >&2
  exit 1
fi
rozmiar=$(wc -c < "$wyjscie")
echo "plik=$wyjscie bajty=$rozmiar sekundy=$((koniec - poczatek))"
case "$wyjscie" in
  *.svg)
    liczba=$(grep -c 'foreignObject' "$wyjscie" || true)
    echo "foreignObject=$liczba"
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mmdc` · danaco-id-0582 · plik `scripts/renderuj-diagram.sh`
