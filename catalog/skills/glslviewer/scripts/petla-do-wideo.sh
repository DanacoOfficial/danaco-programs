#!/bin/bash
# skill: glslviewer · danaco-id: danaco-id-0565 · program: glslViewer · plik: scripts/petla-do-wideo.sh
# Bezszwowa pętla: renderuje sekwencję klatek shadera z okresem OKRES s, sprawdza domknięcie (klatka OKRES·fps == klatka 0) i koduje MP4.
# Użycie: petla-do-wideo.sh shader.frag wynik.mp4 OKRES_S [fps] [szerokość] [wysokość]; shader musi używać fazy fract(u_time/OKRES).
set -uo pipefail
shader=$(readlink -f "${1:?użycie: petla-do-wideo.sh shader.frag wynik.mp4 OKRES_S [fps] [szer] [wys]}")
wynik=$(readlink -f -m "${2:?brak pliku wynikowego}")
okres=${3:?brak okresu w sekundach}
fps=${4:-30}
szer=${5:-1280}
wys=${6:-720}
[ -f "$shader" ] || { echo "BŁĄD: brak pliku $shader" >&2; exit 2; }
n=$(( okres * fps ))
katalog=$(mktemp -d "${TMPDIR:-/tmp}/petla.XXXXXX")
trap 'rm -r "$katalog"' EXIT
cd "$katalog" || exit 2
env -u DISPLAY LP_NUM_THREADS=8 nice -n 19 timeout 600 glslViewer "$shader" --headless -w "$szer" -h "$wys" -E "sequence,0,$okres,$fps" > log.txt 2>&1
grep -qi error log.txt && { echo "BŁĄD kompilacji shadera" >&2; grep -i error log.txt | head -5 >&2; exit 1; }
liczba=$(ls ./*.png 2>/dev/null | wc -l)
echo "klatek: $liczba (potrzeba co najmniej $((n + 1)))"
[ "$liczba" -ge $((n + 1)) ] || { echo "BŁĄD: za mało klatek; liczba plików nie zawsze równa się okres·fps+1, sprawdź parametry" >&2; exit 1; }
ostatnia=$(printf '%05d.png' "$n")
roznica=$(magick compare -metric AE 00000.png "$ostatnia" null: 2>&1 || true)
echo "roznica klatki 0 i $n: $roznica"
[ "${roznica%% *}" = "0" ] || { echo "BŁĄD: pętla się nie domyka, ruch musi być funkcją okresową fazy" >&2; exit 1; }
ffmpeg -v error -y -framerate "$fps" -i '%05d.png' -frames:v "$n" -c:v libx264 -pix_fmt yuv420p -crf 18 "$wynik"
echo "OK $wynik ($(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wynik") s)"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
