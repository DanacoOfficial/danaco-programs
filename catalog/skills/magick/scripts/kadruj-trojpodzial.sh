#!/usr/bin/env bash
# skill: magick · danaco-id: danaco-id-0976 · program: magick · plik: scripts/kadruj-trojpodzial.sh
# Przycina obraz do zadanych proporcji tak, aby punkt zainteresowania wypadł na przecięciu linii
# trójpodziału (a nie w środku kadru). Punkt zainteresowania: środek ciężkości lokalnego kontrastu
# i nasycenia (mapa 64 px), albo podany ręcznie jako procenty X Y.
# Użycie: kadruj-trojpodzial.sh WEJ WYJ PROPORCJE [X% Y%]      np. kadruj-trojpodzial.sh f.jpg k.jpg 16:9
# Wypisuje: punkt, okno kadru i odległość punktu od najbliższej linii trójpodziału (cel: < 6% szerokości).
set -uo pipefail; export LC_ALL=C
IN=${1:?wejście}; OUT=${2:?wyjście}; PROP=${3:?proporcje np. 16:9}
PW=${PROP%%:*}; PH=${PROP##*:}
read -r W H < <(magick identify -format '%w %h\n' "$IN[0]")
if [ $# -ge 5 ]; then PX=$4; PY=$5; else
  # kontrast lokalny (odchylenie standardowe w oknie) + nasycenie, zwężone do 64 px; waga = wartość²,
  # żeby jedna wyraźna plama przeważyła tło o słabej fakturze
  read -r PX PY < <(magick "$IN[0]" -auto-orient -resize 64x64 \
      \( +clone -colorspace gray -statistic StandardDeviation 5x5 -normalize \) \
      \( -clone 0 -colorspace HSL -channel G -separate +channel -normalize \) -delete 0 \
      -evaluate-sequence mean -level 15%,100% txt:- |
    awk -F'[,: ()]+' 'NR>1 && $1!="" { x=$1; y=$2; v=$3/255; w=v*v; sx+=x*w; sy+=y*w; s+=w; mx=x>mx?x:mx; my=y>my?y:my }
         END { if (s==0) { print 50, 50; exit } printf "%.1f %.1f\n", 100*(sx/s+0.5)/(mx+1), 100*(sy/s+0.5)/(my+1) }')
fi
read -r CW CH CX CY NEAR < <(awk -v W="$W" -v H="$H" -v pw="$PW" -v ph="$PH" -v px="$PX" -v py="$PY" 'BEGIN{
  ar=pw/ph; if (W/H > ar) { ch=H; cw=int(H*ar+0.5) } else { cw=W; ch=int(W/ar+0.5) }
  ipx=W*px/100; ipy=H*py/100
  # w obrębie okna szukamy położenia, w którym punkt leży na najbliższej linii trójpodziału
  best=1e9
  for (i=1;i<=2;i++) for (j=1;j<=2;j++) {
    cx=ipx-cw*i/3; cy=ipy-ch*j/3
    cx=cx<0?0:(cx>W-cw?W-cw:cx); cy=cy<0?0:(cy>H-ch?H-ch:cy)
    dx=(cw<W)?((ipx-cx)/cw-i/3):0; dy=(ch<H)?((ipy-cy)/ch-j/3):0   # oś bez luzu nie liczy się do odchyłki
    d=sqrt(dx^2+dy^2)
    if (d<best) { best=d; bx=cx; by=cy }
  }
  printf "%d %d %d %d %.1f\n", cw, ch, bx+0.5, by+0.5, best*100 }')
magick "$IN[0]" -auto-orient -crop "${CW}x${CH}+${CX}+${CY}" +repage "$OUT"
echo "punkt zainteresowania: ${PX}% ${PY}% | kadr ${CW}x${CH}+${CX}+${CY} z ${W}x${H} | odchyłka od przecięcia trójpodziału: ${NEAR}%"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `magick` · danaco-id-0976 · plik `scripts/kadruj-trojpodzial.sh`
