#!/usr/bin/env bash
# skill: acestep-mp3-codec
# danaco-id: danaco-id-0479
# program: acestep-mp3-codec
# plik: scripts/obieg-mp3.sh
set -euo pipefail

if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
  echo "użycie: obieg-mp3.sh PLIK.wav KATALOG_WYNIKOW [PRZEPŁYWNOŚĆ_KB_S]" >&2
  exit 2
fi

wejscie="$1"
katalog="$2"
przeplywnosc="${3:-192}"

if [ ! -f "$wejscie" ]; then
  echo "brak pliku: $wejscie" >&2
  exit 1
fi

case "$przeplywnosc" in
  ''|*[!0-9]*)
    echo "przepływność musi być liczbą całkowitą: $przeplywnosc" >&2
    exit 2
    ;;
esac

nazwa="$(basename "$wejscie" .wav)"
mp3="$katalog/$nazwa.mp3"
wav="$katalog/$nazwa-z-mp3.wav"

mkdir -p "$katalog"

for wynik in "$mp3" "$wav"; do
  if [ -e "$wynik" ]; then
    echo "plik wynikowy już istnieje: $wynik" >&2
    exit 1
  fi
done

acestep-mp3-codec -i "$wejscie" -o "$mp3" -b "$przeplywnosc"
acestep-mp3-codec -i "$mp3" -o "$wav"

echo "mp3: $(wc -c < "$mp3" | tr -d '[:space:]') bajtów ($mp3)"
echo "wav po dekodowaniu: $(wc -c < "$wav" | tr -d '[:space:]') bajtów ($wav)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-mp3-codec` · danaco-id-0479 · plik `scripts/obieg-mp3.sh`
