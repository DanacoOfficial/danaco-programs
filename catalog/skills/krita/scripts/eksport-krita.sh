#!/bin/bash
# skill: krita · danaco-id: danaco-id-0575 · program: krita · plik: scripts/eksport-krita.sh
# Eksport pliku przez Kritę bez okna z kontrolą wyniku i ponowieniem; kod 0 tylko, gdy plik wynikowy powstał i nie jest pusty.
# Użycie: eksport-krita.sh WEJŚCIE WYJŚCIE [liczba prób]. Format wyniku wynika z rozszerzenia (png, jpg, tiff, webp, psd, kra, ora).
set -uo pipefail
we=${1:?użycie: eksport-krita.sh WEJŚCIE WYJŚCIE [liczba prób]}
wy=${2:?brak pliku wyjściowego}
proby=${3:-4}
[ -f "$we" ] || { echo "BŁĄD: brak pliku $we" >&2; exit 2; }
for ((i = 1; i <= proby; i++)); do
  rm -f "$wy"
  nice -n 10 timeout 120 xvfb-run -a -s "-noreset -screen 0 1920x1080x24" krita "$we" --export --export-filename "$wy" > /dev/null 2>&1
  kod=$?
  if [ -s "$wy" ]; then
    echo "OK $wy ($(stat -c %s "$wy") B, próba $i)"
    exit 0
  fi
  echo "próba $i: kod $kod, brak pliku $wy (obciążenie $(cut -d' ' -f1 /proc/loadavg))" >&2
  sleep $((i * 5))
done
echo "BŁĄD: Krita nie zapisała $wy po $proby próbach" >&2
exit 1
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
