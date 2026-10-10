#!/bin/bash
# skill: krita · danaco-id: danaco-id-0575 · program: krita · plik: scripts/partia-krita.sh
# Eksport wielu plików Krity po kolei (równoległe instancje zakłócają się): partia-krita.sh KATALOG_WEJŚCIOWY KATALOG_WYJŚCIOWY [rozszerzenie].
# Wynik: lista nieudanych plików na stderr i kod 1, gdy choć jeden eksport się nie udał.
set -uo pipefail
we=${1:?użycie: partia-krita.sh KATALOG_WE KATALOG_WY [rozszerzenie]}
wy=${2:?brak katalogu wyjściowego}
roz=${3:-png}
skrypt=$(dirname "$(readlink -f "$0")")/eksport-krita.sh
mkdir -p "$wy"
blad=0
for f in "$we"/*.kra "$we"/*.psd; do
  [ -f "$f" ] || continue
  nazwa=$(basename "${f%.*}")
  "$skrypt" "$f" "$wy/$nazwa.$roz" || { echo "NIEUDANY: $f" >&2; blad=1; }
done
exit $blad
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
