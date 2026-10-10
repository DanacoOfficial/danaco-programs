#!/usr/bin/env bash
# skill: flux-kontext
# danaco-id: danaco-id-0035
# program: flux-kontext
# plik: scripts/warianty.sh
# Seria wariantów jednej edycji: te same polecenie i obraz, różne ziarna; plansza z oryginałem na początku.
# Użycie: warianty.sh ORYGINAL.png "polecenie po angielsku" KATALOG [--ziarna "1 2 3"] [--rozmiar 256x144] [--kroki 4] [--opcje "--guidance 2"]
#   Generuje po kolei (jeden proces dyfuzyjny naraz, 13 GB RAM każdy): KATALOG/wariant-<ziarno>.png i KATALOG/plansza.png.
#   Wątki: KONTEXT_WATKI (domyślnie 8). Na zajętym serwerze uruchom przez ciezka-proba.sh albo nice -n 10.
set -uo pipefail
ORYG=${1:?oryginal}; POLECENIE=${2:?polecenie}; KAT=${3:?katalog}; shift 3
ZIARNA="1 2 3"; ROZMIAR=256x144; KROKI=4; OPCJE=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --ziarna) ZIARNA=$2; shift 2 ;;
    --rozmiar) ROZMIAR=$2; shift 2 ;;
    --kroki) KROKI=$2; shift 2 ;;
    --opcje) OPCJE=$2; shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done
W=${ROZMIAR%x*}; Hh=${ROZMIAR#*x}
mkdir -p "$KAT"
magick "$ORYG" -resize "${ROZMIAR}!" "$KAT/oryginal.png"
export KONTEXT_WATKI=${KONTEXT_WATKI:-8}
lista=("$KAT/oryginal.png")
for z in $ZIARNA; do
  flux-kontext -r "$KAT/oryginal.png" -p "$POLECENIE" -o "$KAT/wariant-$z.png" -W "$W" -H "$Hh" --steps "$KROKI" --seed "$z" $OPCJE > "$KAT/wariant-$z.log" 2>&1 \
    || { echo "BŁĄD: ziarno $z, log $KAT/wariant-$z.log" >&2; continue; }
  lista+=("$KAT/wariant-$z.png")
done
[ "${#lista[@]}" -gt 1 ] || exit 1
magick montage "${lista[@]}" -tile "${#lista[@]}x1" -geometry "+6+6" -background '#202020' "$KAT/plansza.png"
echo "plansza: $KAT/plansza.png (kolejność: oryginał, ziarna $ZIARNA)"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flux-kontext` · danaco-id-0035 · plik `scripts/warianty.sh`
