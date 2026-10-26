#!/usr/bin/env bash
# skill: fastwan
# danaco-id: danaco-id-1129
# program: fastwan
# plik: scripts/warianty.sh
# Kilka wariantów tego samego opisu w małej rozdzielczości (różne ziarna), pomiar ruchu i ostrości każdego, siatka porównawcza.
# Użycie: warianty.sh "OPIS PO ANGIELSKU" KATALOG [ZDJĘCIE|-] [SZER=352] [WYS=640] [KLATKI=5] ["ZIARNA"="1 2 3"]
# Wynik: KATALOG/z<ziarno>.webm, KATALOG/z<ziarno>-klatki/, KATALOG/porownanie.png (wiersz = wariant) i KATALOG/miary.tsv.
# Zmienna ISTNIEJACE=1 pomija generowanie ziaren, których film już leży w KATALOGU (samo przeliczenie miar i siatki).
# Zmienna OCENA=1 dolicza ocenę estetyki środkowej klatki (ocena-estetyki, ok. 1-10).
set -euo pipefail
export LC_ALL=C
[ $# -ge 2 ] || { echo "użycie: warianty.sh OPIS KATALOG [ZDJĘCIE|-] [SZER] [WYS] [KLATKI] [\"ZIARNA\"]" >&2; exit 2; }
opis=$1; kat=$2; start=${3:--}; szer=${4:-352}; wys=${5:-640}; klatki=${6:-5}; ziarna=${7:-1 2 3}
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
mkdir -p "$kat"
miary="$kat/miary.tsv"
printf 'ziarno\truch\tostrosc\tjasnosc\tdryf_od_zdjecia\testetyka\twerdykt\n' >"$miary"
wiersze=()
for z in $ziarna; do
  film="$kat/z$z.webm"; kl="$kat/z$z-klatki"
  if [ "${ISTNIEJACE:-0}" != 1 ] || [ ! -s "$film" ]; then
    bash "$skrypty/ujecie.sh" "$opis" "$film" "$start" "$szer" "$wys" "$klatki" "$z" >/dev/null
  fi
  rm -rf "$kl"; mkdir -p "$kl"
  ffmpeg -nostdin -v error -y -i "$film" "$kl/%02d.png"
  pierwsza="$kl/01.png"; ostatnia=$(ls "$kl"/*.png | tail -1); srodek=$(ls "$kl"/*.png | sed -n "$(( (klatki + 1) / 2 ))p")
  ruch=$(magick "$pierwsza" "$ostatnia" -compose difference -composite -colorspace Gray -format '%[fx:mean]' info:)
  ostrosc=$(magick "$srodek" -colorspace Gray -morphology Convolve Laplacian:0 -format '%[fx:standard_deviation*standard_deviation*1e4]' info:)
  jasnosc=$(magick "$srodek" -colorspace Gray -format '%[fx:mean]' info:)
  dryf="-"
  if [ "$start" != "-" ]; then
    dryf=$(magick "$ostatnia" \( "$start" -resize "${szer}x${wys}!" \) -compose difference -composite -colorspace Gray -format '%[fx:mean]' info:)
  fi
  est="-"
  if [ "${OCENA:-0}" = 1 ]; then
    est=$(ocena-estetyki "$srodek" --json 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); v=d[0] if isinstance(d,list) else d; print(next((round(x,2) for k,x in (v.items() if isinstance(v,dict) else []) if isinstance(x,(int,float))),"-"))' 2>/dev/null || echo "-")
  fi
  werdykt=$(awk -v r="$ruch" -v o="$ostrosc" -v j="$jasnosc" 'BEGIN{ if (j<0.04||j>0.96) print "USZKODZONY"; else if (r<0.008) print "STATYCZNY"; else if (r>0.20) print "ROZPAD"; else print "OK" }')
  printf '%s\t%.4f\t%.1f\t%.3f\t%s\t%s\t%s\n' "$z" "$ruch" "$ostrosc" "$jasnosc" "$dryf" "$est" "$werdykt" >>"$miary"
  magick "$kl"/*.png +append -resize 1600x "$kat/wiersz-$z.png"
  wiersze+=("$kat/wiersz-$z.png")
done
magick "${wiersze[@]}" -append "$kat/porownanie.png"
rm -f "${wiersze[@]}"
column -t -s$'\t' "$miary"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `fastwan` · danaco-id-1129 · plik `scripts/warianty.sh`
