#!/bin/bash
# skill: ltx-video
# danaco-id: danaco-id-1271
# program: ltx-video
# plik: scripts/kontrola-klipu.sh
# Kontrola klipu: kontrola-klipu.sh KLIP.mp4 [KLIP2.mp4 ...]
# Kolumny: plik, klatki, czas_s, wymiary, fps, ruch, skok_jasnosci, werdykt.
#   ruch = średnia bezwzględna różnica jasności między kolejnymi klatkami (skala 0-255)
#   skok_jasnosci = największa zmiana średniej jasności między sąsiednimi klatkami
# Werdykt: USZKODZONY (brak klatek lub czarny obraz: średnia jasność poniżej 17 w skali 16-235), STATYCZNY (ruch poniżej progu), MIGOTANIE (skok powyżej progu), OK.
# Progi: RUCH_MIN (domyślnie 0.15) i SKOK_MAX (domyślnie 6).
set -uo pipefail
export LC_ALL=C
ruch_min=${RUCH_MIN:-0.15}
skok_max=${SKOK_MAX:-6}
[ $# -ge 1 ] || { echo "użycie: kontrola-klipu.sh KLIP.mp4 [...]" >&2; exit 2; }
printf 'plik\tklatki\tczas_s\twymiary\tfps\truch\tskok_jasnosci\twerdykt\n'
kod=0
for klip in "$@"; do
  if ! sonda=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,width,height,r_frame_rate,duration -of csv=p=0 "$klip" 2>/dev/null) || [ -z "$sonda" ]; then
    printf '%s\t0\t0\t-\t-\t-\t-\tUSZKODZONY\n' "$klip"; kod=1; continue
  fi
  IFS=, read -r szer wys ulamek czas klatki <<< "$sonda"
  fps=$(awk -v u="$ulamek" 'BEGIN { split(u, a, "/"); printf "%.2f", a[1] / a[2] }')
  ruch=$(ffmpeg -nostdin -v error -i "$klip" -vf "tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>/dev/null \
    | awk -F= '/YAVG/ { s += $2; n++ } END { if (n) printf "%.3f", s / n; else printf "0" }')
  skok=$(ffmpeg -nostdin -v error -i "$klip" -vf "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null - 2>/dev/null \
    | awk -F= '/YAVG/ { if (n && ($2 - p > m || p - $2 > m)) m = ($2 > p ? $2 - p : p - $2); p = $2; n++; s += $2 } END { printf "%.2f %.2f", m, (n ? s / n : 0) }')
  jasnosc=${skok#* }
  skok=${skok% *}
  werdykt=OK
  if awk -v j="$jasnosc" -v k="$klatki" 'BEGIN { exit !(k == 0 || j < 17) }'; then werdykt=USZKODZONY
  elif awk -v r="$ruch" -v m="$ruch_min" 'BEGIN { exit !(r < m) }'; then werdykt=STATYCZNY
  elif awk -v s="$skok" -v m="$skok_max" 'BEGIN { exit !(s > m) }'; then werdykt=MIGOTANIE
  fi
  [ "$werdykt" = OK ] || kod=1
  printf '%s\t%s\t%.2f\t%sx%s\t%s\t%s\t%s\t%s\n' "$klip" "$klatki" "$czas" "$szer" "$wys" "$fps" "$ruch" "$skok" "$werdykt"
done
exit $kod

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ltx-video` · danaco-id-1271 · plik `scripts/kontrola-klipu.sh`
