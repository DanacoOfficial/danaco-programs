#!/usr/bin/env bash
# skill: zopflipng
# danaco-id: danaco-id-0998
# program: zopflipng
# plik: scripts/porownaj-png.sh
# Porównuje kompresory PNG na kopiach pliku, drukuje tabelę rozmiarów i czasów i zapisuje najmniejszy wynik.
# Użycie: porownaj-png.sh wejscie.png wyjscie.png
#   Porównywane: oxipng -o max, oxipng -o max -z (Zopfli), zopflipng -m. Oryginał nie jest zmieniany.
# Kod wyjścia: 0 wynik zapisany, 1 żaden kompresor nie zmniejszył pliku, 2 błąd użycia.
set -uo pipefail

if [ "$#" -ne 2 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: użycie: porownaj-png.sh wejscie.png wyjscie.png" >&2
  exit 2
fi

wejscie=$1
wyjscie=$2
katalog=$(mktemp -d "${TMPDIR:-/tmp}/porownanie-png.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

oryginal=$(stat -c %s "$wejscie")
najlepszy=""
najlepszy_rozmiar=$oryginal

printf '%-24s %10s %8s\n' kompresor bajty sekundy
printf '%-24s %10s %8s\n' oryginał "$oryginal" -

sprawdz() {
  local nazwa=$1
  local plik=$2
  local czas=$3
  local rozmiar
  rozmiar=$(stat -c %s "$plik")
  printf '%-24s %10s %8s\n' "$nazwa" "$rozmiar" "$czas"
  if [ "$rozmiar" -lt "$najlepszy_rozmiar" ]; then
    najlepszy_rozmiar=$rozmiar
    najlepszy=$plik
    najlepsza_nazwa=$nazwa
  fi
}

najlepsza_nazwa=""
start=$(date +%s.%N)
cp "$wejscie" "$katalog/a.png"
oxipng -q -o max -s "$katalog/a.png" > /dev/null 2>&1
sprawdz "oxipng -o max" "$katalog/a.png" "$(awk -v s="$start" -v e="$(date +%s.%N)" 'BEGIN { printf "%.1f", e - s }')"

start=$(date +%s.%N)
cp "$wejscie" "$katalog/b.png"
oxipng -q -o max -z -s "$katalog/b.png" > /dev/null 2>&1
sprawdz "oxipng -o max -z" "$katalog/b.png" "$(awk -v s="$start" -v e="$(date +%s.%N)" 'BEGIN { printf "%.1f", e - s }')"

start=$(date +%s.%N)
zopflipng -y -m "$wejscie" "$katalog/c.png" > /dev/null 2>&1
if [ -f "$katalog/c.png" ]; then
  sprawdz "zopflipng -m" "$katalog/c.png" "$(awk -v s="$start" -v e="$(date +%s.%N)" 'BEGIN { printf "%.1f", e - s }')"
else
  printf '%-24s %10s %8s\n' "zopflipng -m" "bez zmiany" "-"
fi

if [ -z "$najlepszy" ]; then
  echo "żaden kompresor nie zmniejszył pliku (obraz o wysokiej entropii: zmień format)" >&2
  exit 1
fi
cp "$najlepszy" "$wyjscie"
echo "zwycięzca: $najlepsza_nazwa, $najlepszy_rozmiar B z $oryginal B ($(awk -v a="$najlepszy_rozmiar" -v b="$oryginal" 'BEGIN { printf "%.1f", 100 * (b - a) / b }')% mniej), zapisano $wyjscie"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zopflipng` · danaco-id-0998 · plik `scripts/porownaj-png.sh`
