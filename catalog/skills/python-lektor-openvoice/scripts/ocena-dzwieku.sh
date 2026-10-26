#!/usr/bin/env bash
# skill: python-lektor-openvoice
# danaco-id: danaco-id-0525
# program: python-lektor-openvoice
# plik: scripts/ocena-dzwieku.sh
# Ocenia plik dźwiękowy miarami: długość, szczyt, RMS, przesterowanie (czynnik płaski), przesunięcie DC,
# cisza na początku i końcu. Progi zależą od rodzaju: efekt (krótki dźwięk interfejsu), muzyka, mowa.
# Użycie: ocena-dzwieku.sh PLIK.wav [efekt|muzyka|mowa]    Kod 0 = bez uwag, 1 = są uwagi, 2 = błąd użycia.
set -euo pipefail
export LC_ALL=C
[ $# -ge 1 ] && [ -f "$1" ] || { echo "użycie: ocena-dzwieku.sh PLIK.wav [efekt|muzyka|mowa]" >&2; exit 2; }
rodzaj=${2:-efekt}
case "$rodzaj" in
  efekt)  rms_min=-34; rms_max=-9;  glowa_max=0.030; ogon_max=1.5 ;;
  muzyka) rms_min=-26; rms_max=-10; glowa_max=0.5;   ogon_max=4.0 ;;
  mowa)   rms_min=-30; rms_max=-16; glowa_max=0.4;   ogon_max=1.0 ;;
  *) echo "rodzaj: efekt, muzyka albo mowa" >&2; exit 2 ;;
esac
roboczy=$(mktemp -d "${TMPDIR:-/tmp}/ocena-dzwieku.XXXXXX")
trap 'rm -rf "$roboczy"' EXIT
sox "$1" -n stats > /dev/null 2> "$roboczy/stats.txt" || { echo "sox nie odczytał pliku" >&2; exit 2; }
pole() { awk -v p="$1" '$0 ~ "^" p { print $NF; exit }' "$roboczy/stats.txt"; }
dlugosc=$(soxi -D "$1"); szczyt=$(pole "Pk lev dB"); rms=$(pole "RMS lev dB")
plaski=$(pole "Flat factor"); dc=$(pole "DC offset")
# ciszą jest fragment poniżej -60 dBFS (0,1%); długość po odcięciu ciszy z jednej strony daje jej czas
sox "$1" "$roboczy/g.wav" silence 1 0.01 0.1% 2> /dev/null || true
sox "$1" "$roboczy/o.wav" reverse silence 1 0.01 0.1% reverse 2> /dev/null || true
dg=$(soxi -D "$roboczy/g.wav" 2> /dev/null || echo "$dlugosc")
do=$(soxi -D "$roboczy/o.wav" 2> /dev/null || echo "$dlugosc")
glowa=$(awk -v d="$dlugosc" -v g="$dg" 'BEGIN { x = d - g; printf "%.3f", (x < 0 ? 0 : x) }')
ogon=$(awk -v d="$dlugosc" -v o="$do" 'BEGIN { x = d - o; printf "%.3f", (x < 0 ? 0 : x) }')
printf 'dlugosc %.3f s, szczyt %s dBFS, RMS %s dBFS, czynnik plaski %s, DC %s\n' "$dlugosc" "$szczyt" "$rms" "$plaski" "$dc"
printf 'cisza na poczatku %s s, na koncu %s s (rodzaj: %s)\n' "$glowa" "$ogon" "$rodzaj"
uwagi=$(awk -v pk="$szczyt" -v r="$rms" -v fl="$plaski" -v dc="$dc" -v g="$glowa" -v o="$ogon" \
  -v rmin="$rms_min" -v rmax="$rms_max" -v gmax="$glowa_max" -v omax="$ogon_max" 'BEGIN {
  if (pk + 0 > -1.0) print "szczyt powyzej -1 dBFS: ryzyko przesterowania po konwersji do MP3 lub Opus"
  if (fl + 0 > 0.0) print "czynnik plaski powyzej 0: obciete szczyty, obniz poziom przed renderem"
  if (r + 0 < rmin) print "RMS ponizej " rmin " dBFS: dzwiek zbyt cichy, podnies poziom albo znormalizuj"
  if (r + 0 > rmax) print "RMS powyzej " rmax " dBFS: dzwiek zbyt glosny lub zbyt gesty"
  if (dc + 0 > 0.001 || dc + 0 < -0.001) print "przesuniecie DC: dodaj filtr gornoprzepustowy 20 Hz"
  if (g + 0 > gmax) print "cisza na poczatku dluzsza niz " gmax " s"
  if (o + 0 > omax) print "cisza na koncu dluzsza niz " omax " s"
}')
if [ -n "$uwagi" ]; then echo "uwagi:"; sed 's/^/  - /' <<< "$uwagi"; exit 1; fi
echo "uwagi: brak"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-openvoice` · danaco-id-0525 · plik `scripts/ocena-dzwieku.sh`
