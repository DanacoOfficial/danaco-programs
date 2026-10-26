#!/bin/sh
# skill: collink
# danaco-id: danaco-id-0541
# program: collink
# plik: scripts/zbuduj-link-i-sprawdz.sh
#
# Buduje profil device link z profilu źródłowego i docelowego w trybie Simple (-qm), sprawdza go opcją -V i wypisuje
# wiersze link=, rozmiar=, blad_sredni=. Postęp collink trafia na wyjście nawet przy -v0, więc jest odrzucany, a o
# powodzeniu decyduje plik wynikowy. Intencje: p percepcyjna, r względna kolorymetryczna, s nasycenie, a absolutna.
# Użycie: zbuduj-link-i-sprawdz.sh ZRODLOWY.icc DOCELOWY.icc WYNIK.icc [INTENCJA]

if [ "$#" -lt 3 ]; then
  echo "Użycie: zbuduj-link-i-sprawdz.sh ZRODLOWY.icc DOCELOWY.icc WYNIK.icc [INTENCJA]" >&2
  exit 64
fi

zrodlo="$1"
cel="$2"
wynik="$3"
intencja="${4:-p}"

for profil in "$zrodlo" "$cel"; do
  if [ ! -f "$profil" ]; then
    echo "Brak profilu: $profil" >&2
    exit 1
  fi
done

rm -f "$wynik"
collink -v0 -qm "-i$intencja" "-o$intencja" "$zrodlo" "$cel" "$wynik" > /dev/null 2>&1

if [ ! -s "$wynik" ]; then
  echo "link=BLAD"
  exit 1
fi

echo "link=OK"
echo "rozmiar=$(wc -c < "$wynik")"
blad=$(collink -V "$zrodlo" "$cel" "$wynik" 2>&1 | grep -o 'Average error = [0-9.]*%' | head -n 1)
echo "blad_sredni=${blad:-brak}"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `collink` · danaco-id-0541 · plik `scripts/zbuduj-link-i-sprawdz.sh`
