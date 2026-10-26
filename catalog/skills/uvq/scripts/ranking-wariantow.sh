#!/bin/sh
# skill: uvq
# danaco-id: danaco-id-1262
# program: uvq
# plik: scripts/ranking-wariantow.sh
# Użycie: ranking-wariantow.sh WEJŚCIE KATALOG_WYNIKÓW CRF [CRF...]
# Koduje WEJŚCIE w libx264 z każdym podanym CRF, ocenia każdy wariant przez UVQ 1.5
# i wypisuje tabelę CSV: crf,rozmiar_bajtow,uvq. Dzięki temu widać, przy jakim CRF
# jakość odczuwana zaczyna spadać, bez pliku wzorcowego.
set -e
if [ "$#" -lt 3 ]; then
	echo "Użycie: $0 WEJŚCIE KATALOG_WYNIKÓW CRF [CRF...]" >&2
	exit 2
fi
wejscie=$1
wyniki=$2
shift 2
mkdir -p "$wyniki"
lista="$wyniki/lista.txt"
: > "$lista"
for crf in "$@"; do
	plik="$wyniki/crf-$crf.mp4"
	ffmpeg -v error -y -i "$wejscie" -c:v libx264 -preset medium -crf "$crf" -pix_fmt yuv420p -an "$plik"
	realpath "$plik" >> "$lista"
done
OMP_NUM_THREADS=${OMP_NUM_THREADS:-8} uvq "$lista" --output "$wyniki/uvq.csv" > /dev/null 2>&1
echo "crf,rozmiar_bajtow,uvq"
while IFS=, read -r nazwa wynik; do
	crf=${nazwa#crf-}
	crf=${crf%.mp4}
	printf '%s,%s,%.3f\n' "$crf" "$(stat -c %s "$wyniki/$nazwa")" "$wynik"
done < "$wyniki/uvq.csv"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `uvq` · danaco-id-1262 · plik `scripts/ranking-wariantow.sh`
