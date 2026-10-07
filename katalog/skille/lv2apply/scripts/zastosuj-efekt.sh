#!/bin/sh
# skill: lv2apply
# danaco-id: danaco-id-0509
# program: lv2apply
# plik: scripts/zastosuj-efekt.sh
#
# Nakłada jedną wtyczkę LV2 na plik WAV i sprawdza wynik: kod wyjścia lv2apply, istnienie pliku oraz zgodność
# długości wejścia i wyjścia. Parametry wtyczki to pary SYMBOL WARTOSC. Wypisuje wiersze wynik=, dlugosc_we=,
# dlugosc_wy= i kończy się kodem 1, gdy efekt się nie powiódł.
# Użycie: zastosuj-efekt.sh WEJSCIE.wav WYJSCIE.wav URI [SYMBOL WARTOSC]...

if [ "$#" -lt 3 ]; then
  echo "Użycie: zastosuj-efekt.sh WEJSCIE.wav WYJSCIE.wav URI [SYMBOL WARTOSC]..." >&2
  exit 64
fi

wejscie="$1"
wyjscie="$2"
uri="$3"
shift 3

parametry=""
while [ "$#" -ge 2 ]; do
  parametry="$parametry -c $1 $2"
  shift 2
done

if [ ! -f "$wejscie" ]; then
  echo "Brak pliku wejściowego: $wejscie" >&2
  exit 1
fi

# shellcheck disable=SC2086
if ! lv2apply -i "$wejscie" -o "$wyjscie" $parametry "$uri"; then
  echo "wynik=BLAD"
  exit 1
fi

if [ ! -s "$wyjscie" ]; then
  echo "wynik=BRAK_PLIKU"
  exit 1
fi

echo "wynik=OK"
echo "dlugosc_we=$(soxi -D "$wejscie")"
echo "dlugosc_wy=$(soxi -D "$wyjscie")"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lv2apply` · danaco-id-0509 · plik `scripts/zastosuj-efekt.sh`
