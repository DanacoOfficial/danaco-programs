#!/bin/bash
# skill: qpdf
# danaco-id: danaco-id-0444
# program: qpdf
# plik: scripts/scal-katalog.sh
# Użycie: scal-katalog.sh KATALOG WYNIK.pdf
# Łączy pliki *.pdf z katalogu w kolejności nazw, sprawdza wynik poleceniem qpdf --check
# i porównuje liczbę stron z sumą stron plików wejściowych. Kolejność wyznacza sort nazw,
# dlatego numeruj pliki z zerami wiodącymi (01-, 02-).
set -euo pipefail
katalog="$1"
wynik="$2"
mapfile -t pliki < <(find "$katalog" -maxdepth 1 -name '*.pdf' | sort)
if [ "${#pliki[@]}" -eq 0 ]; then
  echo "brak plików pdf w katalogu $katalog" >&2
  exit 1
fi
suma=0
for plik in "${pliki[@]}"; do
  suma=$((suma + $(qpdf --show-npages "$plik")))
done
qpdf --empty --pages "${pliki[@]}" -- "$wynik"
qpdf --check "$wynik" > /dev/null
if [ "$(qpdf --show-npages "$wynik")" -ne "$suma" ]; then
  echo "zła liczba stron w pliku $wynik" >&2
  exit 1
fi
echo "$wynik: ${#pliki[@]} plików, $suma stron"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qpdf` · danaco-id-0444 · plik `scripts/scal-katalog.sh`
