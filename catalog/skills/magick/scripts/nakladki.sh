#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/nakladki.sh
# Nakładki na obraz: napis czytelny na zdjęciu (miękki ciemny gradient pod tekstem, cień, rozmiar liczony
# od szerokości), znak wodny (róg albo kafelki po przekątnej), ramka (passe-partout z cienką linią).
# Użycie:
#   nakladki.sh napis  WEJ WYJ "Tekst z polskimi znakami" [dol|gora|srodek] [ROZMIAR_%_SZEROKOSCI=5]
#   nakladki.sh znak   WEJ WYJ "tekst"|logo.png [rog|kafelki] [KRYCIE_%=40]
#   nakladki.sh ramka  WEJ WYJ [GRUBOSC_%_KRÓTSZEGO_BOKU=4] [KOLOR=#f4f1ea]
# Krój: KROJ=DejaVu-Sans-Bold (zmień na dowolny z `magick -list font`).
set -uo pipefail; export LC_ALL=C
CMD=${1:?napis|znak|ramka}; IN=${2:?wejście}; OUT=${3:?wyjście}; KROJ=${KROJ:-DejaVu-Sans-Bold}
read -r W H < <(magick identify -format '%w %h\n' "$IN[0]")
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/nakladki.XXXX"); trap 'rm -r "$T"' EXIT
case $CMD in
napis)
  TXT=${4:?tekst}; POZ=${5:-dol}; PCT=${6:-5}; PT=$(( W*PCT/100 )); MARG=$(( W*4/100 ))
  case $POZ in dol) G=south; GR=0 ;; gora) G=north; GR=1 ;; *) G=center; GR=2 ;; esac
  # tekst łamany w polu o szerokości obrazu minus marginesy, wyrównany do lewej (czytelniej niż środek)
  magick -background none -fill white -font "$KROJ" -pointsize "$PT" -size "$((W-2*MARG))x" -gravity west caption:"$TXT" "$T/t.png"
  TH=$(magick identify -format '%h' "$T/t.png")
  magick "$T/t.png" \( +clone -background black -shadow 70x3+0+3 \) +swap -background none -layers merge +repage "$T/ts.png"
  SH=$(( TH + 2*MARG )); [ $SH -gt $H ] && SH=$H
  # gradient (przezroczysty → 78% czerni) tylko tam, gdzie leży tekst; środek dostaje równą przyciemnioną wstęgę
  if [ $GR = 2 ]; then magick -size "${W}x${SH}" xc:'rgba(0,0,0,0.45)' "$T/g.png"
  else magick -size "${W}x${SH}" gradient:'rgba(0,0,0,0)-rgba(0,0,0,0.78)' "$T/g.png"; [ $GR = 1 ] && magick "$T/g.png" -flip "$T/g.png"; fi
  magick "$IN[0]" -auto-orient "$T/g.png" -gravity "$G" -composite "$T/ts.png" -gravity "$G" -geometry "+0+$MARG" -composite -strip "$OUT" ;;
znak)
  ZN=${4:?tekst lub logo.png}; TR=${5:-rog}; KR=${6:-40}
  if [ -f "$ZN" ]; then magick "$ZN" -resize "$((W*18/100))x" -alpha set -channel A -evaluate multiply "0.$KR" +channel "$T/z.png"
  else magick -background none -fill white -font "$KROJ" -pointsize "$(( W*3/100 ))" label:"$ZN" \
       \( +clone -background black -shadow 60x2+1+1 \) +swap -background none -layers merge +repage \
       -alpha set -channel A -evaluate multiply "0.$KR" +channel "$T/z.png"; fi
  if [ "$TR" = kafelki ]; then
    ZW=$(magick identify -format '%w' "$T/z.png")
    # obrót po przekątnej i siatka z przesunięciem co drugi rząd; kafelki zbierane na płótnie większym o przekątną
    magick "$T/z.png" -background none -gravity center -extent "$((ZW*2))x$((ZW))" -rotate -28 +repage "$T/k.png"
    magick -size "${W}x${H}" tile:"$T/k.png" "$T/w.png"
    magick "$IN[0]" -auto-orient "$T/w.png" -compose over -composite -strip "$OUT"
  else
    M=$(( W*2/100 )); magick "$IN[0]" -auto-orient "$T/z.png" -gravity southeast -geometry "+$M+$M" -composite -strip "$OUT"
  fi ;;
ramka)
  GR=${4:-4}; KOL=${5:-#f4f1ea}; B=$(( (W<H?W:H)*GR/100 )); L=$(( B/5 )); [ $L -lt 1 ] && L=1
  # cienka linia wewnątrz passe-partout, w odstępie równym 1/3 grubości, w odcieniu ciemniejszym od tła
  magick "$IN[0]" -auto-orient -bordercolor "$KOL" -border "${B}x${B}" \
    -fill none -stroke 'rgba(0,0,0,0.35)' -strokewidth "$L" \
    -draw "rectangle $((B*2/3)),$((B*2/3)) $((W+B+B/3)),$((H+B+B/3))" -strip "$OUT" ;;
*) echo "nieznane podpolecenie: $CMD"; exit 2 ;;
esac
magick identify -format '%f %wx%h\n' "$OUT"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/nakladki.sh`
