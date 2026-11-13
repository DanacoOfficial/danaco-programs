#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/wstaw-w-perspektywe.sh
# Mockup ze zdjęcia: grafika (logo, plakat, ekran) wstawiona w płaszczyznę na zdjęciu przez
# przekształcenie perspektywiczne 4 narożników + przejęcie światła i faktury podłoża.
# Użycie: wstaw-w-perspektywe.sh ZDJECIE GRAFIKA "x1,y1 x2,y2 x3,y3 x4,y4" WYJ [TRYB=nadruk] [SILA=0.85]
#   Narożniki w pikselach zdjęcia, kolejno: lewy-górny, prawy-górny, prawy-dolny, lewy-dolny.
#   TRYB: nadruk – farba na ścianie/tkaninie: grafika × cieniowanie podłoża (faktura przebija),
#         szyld   – płaski element (kaseton, tablica): grafika z lekkim cieniowaniem i cieniem,
#         ekran   – świecący ekran: grafika bez cieniowania, lekko rozjaśniona.
#   SILA – krycie grafiki (nadruk na murze 0,8–0,9).
set -uo pipefail; export LC_ALL=C
Z=${1:?zdjęcie}; G=${2:?grafika}; P=${3:?narożniki}; OUT=${4:?wyjście}; TRYB=${5:-nadruk}; S=${6:-0.85}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/persp.XXXX")
case "$G" in *.svg) resvg -w 2000 "$G" "$T/g.png" 2>/dev/null;; *) magick "$G" "$T/g.png";; esac
read -r ZW ZH < <(magick identify -format '%w %h\n' "$Z[0]" | head -1)
read -r GW GH < <(magick identify -format '%w %h\n' "$T/g.png")
read -r a b c d <<< "$P"
# 1) proporcje: grafika dopełniana przezroczystym marginesem do proporcji czworokąta (średnie długości
#    przeciwległych boków) – inaczej logo 4:1 w polu 2:1 zostałoby rozciągnięte. DOPASUJ=0 wyłącza.
read -r QW QH < <(awk -v a="$a" -v b="$b" -v c="$c" -v d="$d" 'BEGIN{
  split(a,A,","); split(b,B,","); split(c,C,","); split(d,D,",");
  w=(sqrt((B[1]-A[1])^2+(B[2]-A[2])^2)+sqrt((C[1]-D[1])^2+(C[2]-D[2])^2))/2;
  h=(sqrt((D[1]-A[1])^2+(D[2]-A[2])^2)+sqrt((C[1]-B[1])^2+(C[2]-B[2])^2))/2; printf "%.0f %.0f\n", w, h }')
if [ "${DOPASUJ:-1}" = 1 ]; then
  read -r NW NH < <(awk -v gw="$GW" -v gh="$GH" -v qw="$QW" -v qh="$QH" 'BEGIN{
    rq=qw/qh; rg=gw/gh; if (rg>rq) {nw=gw; nh=gw/rq} else {nh=gh; nw=gh*rq}; printf "%d %d\n", nw*1.08, nh*1.08 }')
  magick "$T/g.png" -background none -gravity center -extent "${NW}x${NH}" "$T/g.png"; GW=$NW; GH=$NH
fi
echo "czworokąt ~${QW}×${QH} px; grafika po dopasowaniu ${GW}×${GH} (margines 8%)"
magick "$T/g.png" -alpha set -virtual-pixel transparent -define distort:viewport="${ZW}x${ZH}+0+0" \
       -distort Perspective "0,0 $a  $GW,0 $b  $GW,$GH $c  0,$GH $d" "$T/w.png"
# 2) cieniowanie podłoża: luminancja zdjęcia rozmyta (światło), znormalizowana do mediany w obszarze grafiki
magick "$Z[0]" -colorspace gray -blur 0x3 "$T/szar.png"
med=$(magick "$T/szar.png" \( "$T/w.png" -alpha extract -threshold 50% \) -compose multiply -composite \
      -format '%[fx:mean]' info:); pole=$(magick "$T/w.png" -alpha extract -threshold 50% -format '%[fx:mean]' info:)
sr=$(awk -v m="$med" -v p="$pole" 'BEGIN{print (p>0? m/p : 0.5)}')
case "$TRYB" in
  nadruk) magick "$T/szar.png" -evaluate divide "$sr" -evaluate multiply 0.92 "$T/cien.png"
          magick "$T/w.png" \( "$T/cien.png" -alpha off \) -channel RGB -compose multiply -composite +channel "$T/w2.png";;
  szyld)  magick "$T/szar.png" -evaluate divide "$sr" -evaluate pow 0.35 "$T/cien.png"
          magick "$T/w.png" \( "$T/cien.png" -alpha off \) -channel RGB -compose multiply -composite +channel \
                 \( +clone -background black -shadow 50x6+4+6 \) +swap -background none -layers merge +repage \
                 -crop "${ZW}x${ZH}+0+0" +repage "$T/w2.png";;
  ekran)  magick "$T/w.png" -channel RGB -evaluate multiply 1.05 +channel "$T/w2.png";;
esac
magick "$T/w2.png" -channel A -evaluate multiply "$S" +channel "$T/w3.png"
magick "$Z[0]" "$T/w3.png" -compose over -composite -quality 90 "$OUT"
echo "zapisano $OUT (tryb $TRYB, krycie $S, średnie światło podłoża ×$(printf '%.2f' "$sr"))"
rm -r "$T" >/dev/null 2>&1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/wstaw-w-perspektywe.sh`
