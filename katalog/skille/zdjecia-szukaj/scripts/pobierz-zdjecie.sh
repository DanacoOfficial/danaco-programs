#!/bin/sh
# skill: zdjecia-szukaj
# danaco-id: danaco-id-0625
# program: zdjecia-szukaj
# plik: scripts/pobierz-zdjecie.sh
# Użycie: pobierz-zdjecie.sh ID KATALOG [SZEROKOSC[:FORMAT] ...]
# Pobiera zdjęcie z indeksu Unsplash Lite poleceniem zdjecia-szukaj --pobierz, po jednym pliku na
# każdą podaną szerokość i format. Bez argumentów szerokości pobiera 1920 px (kopia lokalna, bez sieci).
# Inne szerokości są pobierane z Unsplash i wymagają sieci. Obok każdego zdjęcia program zapisuje
# plik z licencją; skrypt wypisuje na końcu wykaz plików katalogu.
set -e
id="$1"
katalog="$2"
if [ -z "$id" ] || [ -z "$katalog" ]; then
  echo "Użycie: pobierz-zdjecie.sh ID KATALOG [SZEROKOSC[:FORMAT] ...]" >&2
  exit 2
fi
shift 2
if [ "$#" -eq 0 ]; then
  set -- 1920
fi
mkdir -p "$katalog"
bledy=0
for pozycja in "$@"; do
  szerokosc="${pozycja%%:*}"
  format=""
  if [ "$pozycja" != "$szerokosc" ]; then
    format="${pozycja#*:}"
  fi
  if [ -n "$format" ]; then
    zdjecia-szukaj --pobierz "$id" --szer "$szerokosc" --format "$format" -o "$katalog" || bledy=$((bledy + 1))
  else
    zdjecia-szukaj --pobierz "$id" --szer "$szerokosc" -o "$katalog" || bledy=$((bledy + 1))
  fi
done
echo "Pliki w $katalog:"
ls -l "$katalog"
if [ "$bledy" -gt 0 ]; then
  echo "Nie pobrano pozycji: $bledy (zdjęcie mogło zostać usunięte z Unsplash po wydaniu zbioru)" >&2
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zdjecia-szukaj` · danaco-id-0625 · plik `scripts/pobierz-zdjecie.sh`
