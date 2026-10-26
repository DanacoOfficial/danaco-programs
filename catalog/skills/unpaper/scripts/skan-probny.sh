#!/bin/sh
# skill: unpaper
# danaco-id: danaco-id-1268
# program: unpaper
# plik: scripts/skan-probny.sh
#
# Tworzy próbny skan: biała strona z 24 wierszami tekstu (czarne belki), obrócona o zadany kąt na czarnym
# albo wskazanym tle, w odcieniach szarości. Służy do prób prostowania bez prawdziwych dokumentów.
# Użycie: skan-probny.sh WYJSCIE.png [KAT_W_STOPNIACH] [KOLOR_TLA]

if [ "$#" -lt 1 ]; then
  echo "Użycie: skan-probny.sh WYJSCIE.png [KAT_W_STOPNIACH] [KOLOR_TLA]" >&2
  exit 64
fi

wyjscie=$1
kat=${2:-1.5}
tlo=${3:-black}

set -- magick -size 1000x1400 xc:white -fill '#222222'
y=140
for i in $(seq 1 24); do
  szerokosc=$((500 + (i * 37) % 400))
  set -- "$@" -draw "rectangle 100,$y $((100 + szerokosc)),$((y + 14))"
  y=$((y + 48))
done

"$@" png:- | magick png:- -rotate "$kat" -background "$tlo" -gravity center -extent 1000x1400 \
  -colorspace Gray "$wyjscie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unpaper` · danaco-id-1268 · plik `scripts/skan-probny.sh`
