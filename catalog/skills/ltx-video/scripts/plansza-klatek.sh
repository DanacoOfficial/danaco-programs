#!/bin/bash
# skill: ltx-video
# danaco-id: danaco-id-1271
# program: ltx-video
# plik: scripts/plansza-klatek.sh
# Plansza klatek klipu do oglądania: plansza-klatek.sh KLIP.mp4 PLANSZA.jpg [LICZBA_KLATEK=6] [KOLUMNY=3] [SZEROKOSC_KLATKI=384]
set -euo pipefail
klip=${1:?podaj klip}
plansza=${2:?podaj plik planszy}
liczba=${3:-6}
kolumny=${4:-3}
szerokosc=${5:-384}
wiersze=$(( (liczba + kolumny - 1) / kolumny ))
czas=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$klip")
ffmpeg -nostdin -v error -y -i "$klip" \
  -vf "fps=${liczba}/${czas},scale=${szerokosc}:-2,tile=${kolumny}x${wiersze}:padding=4:color=black" \
  -frames:v 1 -update 1 -q:v 3 "$plansza"
echo "plansza: $plansza ($liczba klatek, ${kolumny}x${wiersze})"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ltx-video` · danaco-id-1271 · plik `scripts/plansza-klatek.sh`
