#!/usr/bin/env bash
# skill: dssim
# danaco-id: danaco-id-0961
# program: dssim
# plik: scripts/porownaj-obrazy.sh
# Porównuje warianty z oryginałem miarą dssim i drukuje tabelę z werdyktem; WebP i AVIF dekoduje przez magick.
# Użycie: porownaj-obrazy.sh ORYGINAL WARIANT... [--prog 0.0025]
#   ORYGINAL i warianty o identycznych wymiarach. Werdykt OK gdy dssim <= próg, POZA-PROGIEM w przeciwnym razie.
# Kod wyjścia: 0 wszystkie warianty w progu, 1 co najmniej jeden poza progiem lub niepoprawny, 2 błąd użycia.
set -uo pipefail

prog=0.0025
pliki=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --prog) prog=$2; shift 2 ;;
    *) pliki+=("$1"); shift ;;
  esac
done

if [ "${#pliki[@]}" -lt 2 ]; then
  echo "BŁĄD: użycie: porownaj-obrazy.sh ORYGINAL WARIANT... [--prog 0.0025]" >&2
  exit 2
fi

katalog=$(mktemp -d "${TMPDIR:-/tmp}/porownanie-obrazow.XXXXXX")
trap '/danaco-nexus/danaco-programs/bin/rm -rf "$katalog"' EXIT

# Zwraca ścieżkę czytelną dla dssim (PNG lub JPEG): inne formaty są dekodowane do PNG.
czytelny() {
  case "${1,,}" in
    *.png | *.jpg | *.jpeg) printf '%s\n' "$1" ;;
    *)
      local cel
      cel="$katalog/$(basename "$1").png"
      magick "$1" "$cel" || return 1
      printf '%s\n' "$cel"
      ;;
  esac
}

oryginal=$(czytelny "${pliki[0]}") || { echo "BŁĄD: nie można wczytać ${pliki[0]}" >&2; exit 2; }
kod=0
printf '%-30s %12s %10s %s\n' wariant dssim bajty werdykt
for wariant in "${pliki[@]:1}"; do
  plik=$(czytelny "$wariant") || { echo "BŁĄD: nie można wczytać $wariant" >&2; kod=1; continue; }
  if ! wynik=$(dssim "$oryginal" "$plik" 2>&1); then
    echo "BŁĄD: $wariant: $(printf '%s' "$wynik" | head -1)" >&2
    kod=1
    continue
  fi
  wartosc=$(printf '%s\n' "$wynik" | cut -f1)
  if awk -v d="$wartosc" -v p="$prog" 'BEGIN { exit !(d + 0 <= p + 0) }'; then
    werdykt=OK
  else
    werdykt=POZA-PROGIEM
    kod=1
  fi
  printf '%-30s %12s %10s %s\n' "$(basename "$wariant")" "$wartosc" "$(stat -c %s "$wariant")" "$werdykt"
done
echo "próg dssim: $prog"
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dssim` · danaco-id-0961 · plik `scripts/porownaj-obrazy.sh`
