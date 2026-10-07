#!/bin/sh
# skill: qrencode
# danaco-id: danaco-id-0603
# program: qrencode
# plik: scripts/generuj-i-sprawdz.sh
#
# Generuje kody QR w PNG z listy treści (jedna treść w wierszu) i sprawdza każdy odczytem zbarimg. Pliki
# nazywa kod-001.png, kod-002.png itd. Wypisuje wiersz na kod oraz podsumowanie zgodne=N bledne=N.
# Kod wyjścia 1, gdy którykolwiek kod nie odczytał się zgodnie z treścią.
# Użycie: generuj-i-sprawdz.sh LISTA.txt KATALOG_WYNIKOWY [OPCJE_QRENCODE...]

if [ "$#" -lt 2 ]; then
  echo "Użycie: generuj-i-sprawdz.sh LISTA.txt KATALOG_WYNIKOWY [OPCJE_QRENCODE...]" >&2
  exit 64
fi

lista="$1"
katalog="$2"
shift 2
mkdir -p "$katalog"

numer=0
zgodne=0
bledne=0

while IFS= read -r tresc || [ -n "$tresc" ]; do
  [ -z "$tresc" ] && continue
  numer=$((numer + 1))
  plik=$(printf '%s/kod-%03d.png' "$katalog" "$numer")
  printf '%s' "$tresc" > "$plik.tresc"
  qrencode "$@" -r "$plik.tresc" -o "$plik"
  odczyt=$(zbarimg --raw -q "$plik" 2>/dev/null)
  if [ "$odczyt" = "$tresc" ]; then
    zgodne=$((zgodne + 1))
    echo "kod-$(printf '%03d' "$numer"): zgodny"
  else
    bledne=$((bledne + 1))
    echo "kod-$(printf '%03d' "$numer"): bledny"
  fi
  rm -f "$plik.tresc"
done < "$lista"

echo "zgodne=$zgodne bledne=$bledne"
[ "$bledne" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qrencode` · danaco-id-0603 · plik `scripts/generuj-i-sprawdz.sh`
