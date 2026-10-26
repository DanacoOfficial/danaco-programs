#!/bin/bash
# skill: tlo-svg · danaco-id: danaco-id-0617 · program: tlo-svg · plik: scripts/zestaw-tel.sh
# Zestaw teł strony z jednej palety marki: hero (warstwy fal), przekładka (fala), blob za ilustracją i siatka gradientowa jako PNG; kod 0 tylko, gdy każdy plik jest poprawny.
# Użycie: zestaw-tel.sh KATALOG KOLOR_TŁA KOLOR_2 KOLOR_3 [ziarno=marka]; kolory w formacie #rrggbb (w cudzysłowie, bo # to komentarz powłoki).
set -uo pipefail
katalog=${1:?użycie: zestaw-tel.sh KATALOG KOLOR_TŁA KOLOR_2 KOLOR_3 [ziarno]}
tlo=${2:?brak koloru tła}
k2=${3:?brak drugiego koloru}
k3=${4:?brak trzeciego koloru}
ziarno=${5:-marka}
for k in "$tlo" "$k2" "$k3"; do
  [[ $k =~ ^#[0-9a-fA-F]{6}$ ]] || { echo "BŁĄD: kolor '$k' nie jest w formacie #rrggbb" >&2; exit 2; }
done
mkdir -p "$katalog"
kolory="$tlo,$k2,$k3"
tlo-svg warstwy --kolory "$kolory" --ziarno "$ziarno" --szer 1600 --wys 900 -o "$katalog/hero.svg" > /dev/null 2>&1
tlo-svg fale --kolory "$tlo,$k2" --ziarno "$ziarno" --wys 160 -o "$katalog/przekladka.svg" > /dev/null 2>&1
tlo-svg blob --kolory "$k2,$k3" --ziarno "$ziarno" --szer 800 --wys 800 -o "$katalog/blob.svg" > /dev/null 2>&1
tlo-svg siatka --kolory "$tlo,$k2,$k3" --ziarno "$ziarno" --szum 0.05 --szer 1200 --wys 630 -o "$katalog/siatka.png" --png-szer 1200 > /dev/null 2>&1
blad=0
for plik in hero.svg przekladka.svg blob.svg; do
  if [ -s "$katalog/$plik" ] && grep -q "<svg" "$katalog/$plik"; then
    echo "OK $plik ($(stat -c %s "$katalog/$plik") B, $(grep -o 'viewBox="[^"]*"' "$katalog/$plik" | head -1))"
  else
    echo "BŁĄD: $plik pusty albo niepoprawny" >&2; blad=1
  fi
done
if [ -s "$katalog/siatka.png" ]; then
  echo "OK siatka.png ($(magick identify -format '%wx%h' "$katalog/siatka.png"), $(stat -c %s "$katalog/siatka.png") B)"
else
  echo "BŁĄD: siatka.png nie powstał" >&2; blad=1
fi
exit $blad
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
