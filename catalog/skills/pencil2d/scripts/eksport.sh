#!/usr/bin/env bash
# skill: pencil2d
# danaco-id: danaco-id-1151
# program: pencil2d
# plik: scripts/eksport.sh
# Eksport projektu Pencil2D (.pclx) do filmu, GIF-a albo serii klatek z kontrolą wyniku.
# Użycie: eksport.sh PROJEKT.pclx WYNIK.EXT [SZEROKOŚĆ WYSOKOŚĆ]     (zmienna PRZEZROCZYSTOSC=1 zachowuje alfę)
#   EXT: mp4 | gif | apng | avi  -> jeden plik;  png | jpg | webp | bmp | tiff -> seria WYNIK0001.EXT, ...
#        webm -> seria PNG kodowana ffmpeg (eksport webm w pencil2d daje pusty plik); z alfą VP9 yuva420p
# Szerokość i wysokość muszą być parzyste (kodek H.264 yuv420p); bez nich bierze rozmiar kamery projektu.
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: eksport.sh PROJEKT.pclx WYNIK.EXT [SZER WYS]" >&2; exit 2; }
projekt=$1; wynik=$2; szer=${3:-}; wys=${4:-}
[ -f "$projekt" ] || { echo "brak projektu: $projekt" >&2; exit 2; }
rozm=()
if [ -n "$szer" ] || [ -n "$wys" ]; then
  [ -n "$szer" ] && [ -n "$wys" ] || { echo "podaj oba wymiary albo żadnego" >&2; exit 2; }
  (( szer % 2 == 0 && wys % 2 == 0 )) || { echo "wymiary muszą być parzyste (podano ${szer}x${wys})" >&2; exit 2; }
  rozm=(--width "$szer" --height "$wys")
fi
alfa=(); [ "${PRZEZROCZYSTOSC:-0}" = 1 ] && alfa=(--transparency)
rozszerzenie=${wynik##*.}
export QT_QPA_PLATFORM=offscreen
pencil() { nice -n 10 timeout "${LIMIT_S:-600}" pencil2d "$projekt" -o "$1" "${rozm[@]}" "${alfa[@]}" >/dev/null 2>&1 || { echo "pencil2d zakończył się błędem dla $1" >&2; exit 1; }; }
case "$rozszerzenie" in
  mp4|gif|apng|avi)
    pencil "$wynik"
    [ -s "$wynik" ] || { echo "pencil2d nie utworzył $wynik" >&2; exit 1; }
    ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,nb_read_frames,r_frame_rate -of csv=p=0 "$wynik" ;;
  png|jpg|webp|bmp|tiff)
    pencil "$wynik"
    pliki=$(ls "${wynik%.*}"[0-9][0-9][0-9][0-9]."$rozszerzenie" 2>/dev/null | wc -l)
    (( pliki > 0 )) || { echo "pencil2d nie utworzył serii ${wynik%.*}0001.$rozszerzenie" >&2; exit 1; }
    echo "seria: $pliki plików ${wynik%.*}0001.$rozszerzenie" ;;
  webm)
    praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
    pencil "$praca/k.png"
    fps=$(python3 -c "import re,sys,zipfile; print(re.search(r'currentFps value=\"(\d+)\"', zipfile.ZipFile(sys.argv[1]).read('main.xml').decode()).group(1))" "$projekt")
    format=yuv420p; [ "${PRZEZROCZYSTOSC:-0}" = 1 ] && format=yuva420p
    ffmpeg -nostdin -v error -y -framerate "$fps" -i "$praca/k%04d.png" -c:v libvpx-vp9 -pix_fmt "$format" -b:v 0 -crf 32 "$wynik"
    [ -s "$wynik" ] || { echo "ffmpeg nie utworzył $wynik" >&2; exit 1; }
    ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,nb_read_frames,r_frame_rate -of csv=p=0 "$wynik" ;;
  *) echo "nieobsługiwane rozszerzenie '$rozszerzenie' (mp4, gif, apng, avi, webm, png, jpg, webp, bmp, tiff)" >&2; exit 2 ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pencil2d` · danaco-id-1151 · plik `scripts/eksport.sh`
