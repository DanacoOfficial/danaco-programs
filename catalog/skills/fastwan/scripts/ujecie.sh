#!/usr/bin/env bash
# skill: fastwan
# danaco-id: danaco-id-1129
# program: fastwan
# plik: scripts/ujecie.sh
# Krótkie ujęcie wideo z opisu albo zdjęcia startowego przez fastwan, z kontrolą parametrów i wyniku.
# Użycie: ujecie.sh "OPIS PO ANGIELSKU" WYNIK.webm [ZDJĘCIE|-] [SZEROKOŚĆ=352] [WYSOKOŚĆ=640] [KLATKI=17] [ZIARNO=42]
# Boki muszą być wielokrotnością 32, liczba klatek ma postać 4n+1; wynik trwa KLATKI/16 s.
# Zmienne: LIMIT_S (domyślnie 3600), FASTWAN_WATKI (domyślnie 16).
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: ujecie.sh OPIS WYNIK.webm [ZDJĘCIE|-] [SZER] [WYS] [KLATKI] [ZIARNO]" >&2; exit 2; }
opis=$1; wynik=$2; start=${3:--}; szer=${4:-352}; wys=${5:-640}; klatki=${6:-17}; ziarno=${7:-42}
(( szer % 32 == 0 && wys % 32 == 0 )) || { echo "boki muszą być wielokrotnością 32 (podano ${szer}x${wys})" >&2; exit 2; }
(( klatki % 4 == 1 )) || { echo "liczba klatek musi mieć postać 4n+1 (podano $klatki)" >&2; exit 2; }
if (( szer < 320 && wys < 320 )); then
  echo "uwaga: obraz poniżej 320 px w obu wymiarach wychodzi zniekształcony; to rozmiar tylko do próby przepływu" >&2
fi
dodatkowe=()
if [ "$start" != "-" ]; then
  [ -f "$start" ] || { echo "brak zdjęcia startowego: $start" >&2; exit 2; }
  dodatkowe=(-i "$start")
fi
log=$(mktemp); trap 'rm -f "$log"' EXIT
rm -f "$wynik"
nice -n 10 timeout "${LIMIT_S:-3600}" fastwan -p "$opis" -o "$wynik" -W "$szer" -H "$wys" \
  --video-frames "$klatki" --seed "$ziarno" "${dodatkowe[@]}" >"$log" 2>&1 \
  || { tr '\r' '\n' <"$log" | grep -E 'ERROR|error|Error' | tail -5 >&2; echo "fastwan zakończył się błędem" >&2; exit 1; }
[ -s "$wynik" ] || { echo "fastwan nie utworzył pliku $wynik" >&2; tail -3 "$log" >&2; exit 1; }
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,nb_read_frames -of csv=p=0 "$wynik"
tr '\r' '\n' <"$log" | grep -E 'generate_video completed' | sed 's/.*completed/czas całkowity/'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fastwan` · danaco-id-1129 · plik `scripts/ujecie.sh`
