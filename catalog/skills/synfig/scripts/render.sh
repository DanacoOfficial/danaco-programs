#!/usr/bin/env bash
# skill: synfig
# danaco-id: danaco-id-1173
# program: synfig
# plik: scripts/render.sh
# Renderuje scenę Synfig (.sif/.sifz) do MP4, WebM, GIF-a albo serii PNG przez serię klatek i ffmpeg, z kontrolą wyniku.
# Użycie: render.sh SCENA.sif WYNIK.EXT [SZEROKOŚĆ WYSOKOŚĆ]
#   EXT: mp4 (H.264 yuv420p) | webm (VP9, z alfą przy PRZEZROCZYSTOSC=1) | gif | png (seria WYNIK_0000.png, ...)
# Zmienne: PETLA=1 pomija ostatnią klatkę (czas końcowy sceny jest włączny, więc pętla miałaby powtórzoną klatkę),
#          WATKI (domyślnie 4), LIMIT_S (domyślnie 900).
set -euo pipefail
[ $# -ge 2 ] || { echo "użycie: render.sh SCENA.sif WYNIK.EXT [SZER WYS]" >&2; exit 2; }
scena=$1; wynik=$2; szer=${3:-}; wys=${4:-}
[ -f "$scena" ] || { echo "brak sceny: $scena" >&2; exit 2; }
rozm=()
if [ -n "$szer" ] || [ -n "$wys" ]; then
  [ -n "$szer" ] && [ -n "$wys" ] || { echo "podaj oba wymiary albo żadnego" >&2; exit 2; }
  rozm=(-w "$szer" -h "$wys")
fi
rozszerzenie=${wynik##*.}
case "$rozszerzenie" in mp4|webm|gif|png) ;; *) echo "nieobsługiwane rozszerzenie '$rozszerzenie' (mp4, webm, gif, png)" >&2; exit 2 ;; esac
praca=$(mktemp -d); trap 'rm -rf "$praca"' EXIT
informacje=$(synfig "$scena" --canvas-info=frame_rate,w,h 2>/dev/null | grep -E '^(frame_rate|w|h)=' || true)
fps=$(sed -n 's/^frame_rate=//p' <<<"$informacje")
[ -n "$fps" ] || { echo "synfig nie wczytał sceny $scena (sprawdź składnię: synfig \"$scena\" --canvas-info=all)" >&2; exit 1; }
nice -n 10 timeout "${LIMIT_S:-900}" synfig -q -T "${WATKI:-4}" "${rozm[@]}" "$scena" -t png --sequence-separator=_ -o "$praca/k.png" >/dev/null 2>&1 \
  || { echo "synfig zakończył się błędem podczas renderu" >&2; exit 1; }
mapfile -t klatki < <(ls "$praca"/k_*.png 2>/dev/null | sort)
(( ${#klatki[@]} > 0 )) || { echo "synfig nie utworzył żadnej klatki" >&2; exit 1; }
if [ "${PETLA:-0}" = 1 ] && (( ${#klatki[@]} > 1 )); then rm -f "${klatki[-1]}"; klatki=("${klatki[@]:0:${#klatki[@]}-1}"); fi
wejscie=(-framerate "$fps" -i "$praca/k_%04d.png")
case "$rozszerzenie" in
  mp4) ffmpeg -nostdin -v error -y "${wejscie[@]}" -vf "pad=ceil(iw/2)*2:ceil(ih/2)*2" -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$wynik" ;;
  webm) format=yuv420p; [ "${PRZEZROCZYSTOSC:-0}" = 1 ] && format=yuva420p
        ffmpeg -nostdin -v error -y "${wejscie[@]}" -c:v libvpx-vp9 -pix_fmt "$format" -b:v 0 -crf 30 "$wynik" ;;
  gif) ffmpeg -nostdin -v error -y "${wejscie[@]}" -vf "split[a][b];[a]palettegen=reserve_transparent=0[p];[b][p]paletteuse" "$wynik" ;;
  png) for f in "${klatki[@]}"; do cp "$f" "${wynik%.png}_$(basename "$f" | sed 's/^k_//')"; done
       echo "seria: ${#klatki[@]} plików ${wynik%.png}_0000.png"; exit 0 ;;
esac
[ -s "$wynik" ] || { echo "ffmpeg nie utworzył $wynik" >&2; exit 1; }
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=codec_name,width,height,nb_read_frames -of csv=p=0 "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `synfig` · danaco-id-1173 · plik `scripts/render.sh`
