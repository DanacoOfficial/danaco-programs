#!/bin/sh
# skill: copy-sprawdz
# danaco-id: danaco-id-0383
# program: copy-sprawdz
# plik: scripts/sprawdz-katalog.sh
#
# Sprawdza hurtem wszystkie pliki .txt z katalogu poleceniem copy-sprawdz i wypisuje wiersz "plik: WERDYKT":
# OK (kod 0), UWAGI (kod 1), USLUGA-NIEDOSTEPNA (kod 3), BLAD (inny kod).
# Kod wyjścia skryptu: 3 gdy usługa nie odpowiada, 1 gdy są pliki z uwagami, w pozostałych przypadkach 0.
# Użycie: sprawdz-katalog.sh KATALOG

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
  echo "Użycie: sprawdz-katalog.sh KATALOG" >&2
  exit 64
fi

wynik=0

for plik in "$1"/*.txt; do
  [ -e "$plik" ] || continue
  copy-sprawdz "$plik" > /dev/null 2>&1
  kod=$?
  nazwa=$(basename "$plik")
  case "$kod" in
    0) echo "$nazwa: OK" ;;
    1)
      echo "$nazwa: UWAGI"
      [ "$wynik" -lt 1 ] && wynik=1
      ;;
    3)
      echo "$nazwa: USLUGA-NIEDOSTEPNA"
      wynik=3
      ;;
    *) echo "$nazwa: BLAD" ;;
  esac
done

exit "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `copy-sprawdz` · danaco-id-0383 · plik `scripts/sprawdz-katalog.sh`
