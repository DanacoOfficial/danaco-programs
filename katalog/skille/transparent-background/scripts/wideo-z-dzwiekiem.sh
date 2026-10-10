#!/usr/bin/env bash
# skill: transparent-background
# danaco-id: danaco-id-0996
# program: transparent-background
# plik: scripts/wideo-z-dzwiekiem.sh
# Usuwa tło z wideo (zielone, białe lub rozmyte) i przywraca ścieżkę dźwiękową oryginału.
# Użycie: wideo-z-dzwiekiem.sh KLIP.mp4 KATALOG_WYNIKOW [green|white|blur]   (domyślnie green, tryb fast)
# Wynik: KATALOG_WYNIKOW/NAZWA_TYP_dzwiek.mp4. Kod wyjścia: 0 sukces, 1 błąd przetwarzania, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 2 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: użycie: wideo-z-dzwiekiem.sh KLIP.mp4 KATALOG_WYNIKOW [green|white|blur]" >&2
  exit 2
fi

klip=$1
wyniki=$2
typ=${3:-green}
case "$typ" in
  green | white | blur) ;;
  *) echo "BŁĄD: typ wideo to green, white albo blur (rgba nie działa dla wideo)" >&2; exit 2 ;;
esac

nazwa=$(basename "${klip%.*}")
mkdir -p "$wyniki"
export OMP_NUM_THREADS=8

if ! nice -n 10 transparent-background -s "$klip" -d "$wyniki" -m fast -t "$typ" > "$wyniki/log.txt" 2>&1; then
  tail -3 "$wyniki/log.txt" >&2
  echo "BŁĄD: przetwarzanie wideo nie powiodło się" >&2
  exit 1
fi

bez_dzwieku="$wyniki/${nazwa}_${typ}.mp4"
if [ ! -f "$bez_dzwieku" ]; then
  echo "BŁĄD: brak pliku $bez_dzwieku" >&2
  exit 1
fi

wynik="$wyniki/${nazwa}_${typ}_dzwiek.mp4"
if ! ffmpeg -v error -y -i "$bez_dzwieku" -i "$klip" -map 0:v:0 -map '1:a:0?' -c:v copy -c:a aac -shortest "$wynik"; then
  echo "BŁĄD: ffmpeg nie połączył obrazu z dźwiękiem" >&2
  exit 1
fi
echo "zapisano $wynik ($(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$wynik" | tr '\n' ' '))"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `transparent-background` · danaco-id-0996 · plik `scripts/wideo-z-dzwiekiem.sh`
