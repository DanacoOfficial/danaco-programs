#!/bin/sh
# skill: lmms
# danaco-id: danaco-id-0508
# program: lmms
# plik: scripts/pomiar-wyniku.sh
# Użycie: pomiar-wyniku.sh PLIK.wav [OCZEKIWANA_DLUGOSC_S]
# Mierzy wynik renderu: długość, szczyt, poziom RMS i liczbę próbek na szczycie.
# Kod wyjścia 0, gdy wynik nie jest pusty ani przesterowany i (gdy podano) długość
# zgadza się z oczekiwaną w granicach 15 procent; kod 1 w przeciwnym razie.
set -e
plik="$1"
oczekiwana="$2"
if [ ! -s "$plik" ]; then
  echo "brak pliku albo plik pusty: $plik" >&2
  exit 1
fi
dlugosc=$(soxi -D "$plik")
statystyki=$(sox "$plik" -n stats 2>&1)
szczyt=$(printf '%s\n' "$statystyki" | awk '/Pk lev dB/ {print $4}')
rms=$(printf '%s\n' "$statystyki" | awk '/RMS lev dB/ {print $4}')
liczba_szczytow=$(printf '%s\n' "$statystyki" | awk '/Pk count/ {print $3}')
echo "dlugosc_s=$dlugosc szczyt_db=$szczyt rms_db=$rms pk_count=$liczba_szczytow"
wynik=0
if [ "$rms" = "-inf" ]; then
  echo "cisza w wyniku" >&2
  wynik=1
fi
if [ "$szczyt" != "-inf" ] && awk -v s="$szczyt" 'BEGIN { exit !(s + 0 >= -0.1) }'; then
  echo "możliwy przester: szczyt $szczyt dB, próbek na szczycie $liczba_szczytow" >&2
  wynik=1
fi
if [ -n "$oczekiwana" ]; then
  if ! awk -v d="$dlugosc" -v o="$oczekiwana" 'BEGIN { r = (d - o) / o; if (r < 0) r = -r; exit !(r <= 0.15) }'; then
    echo "długość $dlugosc s odbiega od oczekiwanej $oczekiwana s" >&2
    wynik=1
  fi
fi
exit "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lmms` · danaco-id-0508 · plik `scripts/pomiar-wyniku.sh`
