#!/usr/bin/env bash
# skill: blender-thumbnailer
# danaco-id: danaco-id-0010
# program: blender-thumbnailer
# plik: scripts/miniatury-katalogu.sh
#
# Wsad miniatur: dla każdego pliku .blend w katalogu wejściowym (rekurencyjnie) wyciąga miniaturę
# do katalogu wyjściowego z zachowaniem układu podkatalogów. Pomija miniatury nowsze od pliku,
# sprawdza kod wyjścia każdego wywołania i drukuje raport.
# Użycie: miniatury-katalogu.sh KATALOG_WEJSCIOWY KATALOG_WYJSCIOWY
# Kody wyjścia skryptu: 0 wszystko w porządku albo same pliki bez miniatury, 1 wystąpił błąd
# odczytu lub zapisu albo plik niebędący plikiem Blendera, 2 błędne wywołanie.
set -u

if [ "$#" -ne 2 ] || [ ! -d "$1" ]; then
  echo "użycie: miniatury-katalogu.sh KATALOG_WEJSCIOWY KATALOG_WYJSCIOWY" >&2
  exit 2
fi

wejscie=${1%/}
wyjscie=${2%/}
udane=0
swieze=0
bez_miniatury=0
nie_blender=0
bledy=0

while IFS= read -r -d '' plik; do
  wzgledna=${plik#"$wejscie"/}
  wynik="$wyjscie/${wzgledna%.blend}.png"
  if [ -e "$wynik" ] && [ "$wynik" -nt "$plik" ]; then
    swieze=$((swieze + 1))
    continue
  fi
  mkdir -p "$(dirname "$wynik")"
  blender-thumbnailer "$plik" "$wynik"
  kod=$?
  case $kod in
    0) udane=$((udane + 1)) ;;
    6) bez_miniatury=$((bez_miniatury + 1)); echo "bez miniatury: $plik" ;;
    9) nie_blender=$((nie_blender + 1)); echo "nie jest plikiem Blendera: $plik" ;;
    *) bledy=$((bledy + 1)); echo "błąd odczytu lub zapisu (kod $kod): $plik" ;;
  esac
done < <(find "$wejscie" -type f -name '*.blend' -print0 | sort -z)

echo "udane: $udane swieze: $swieze bez miniatury: $bez_miniatury nie-blender: $nie_blender bledy: $bledy"
[ $((nie_blender + bledy)) -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender-thumbnailer` · danaco-id-0010 · plik `scripts/miniatury-katalogu.sh`
