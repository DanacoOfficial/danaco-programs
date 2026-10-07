#!/usr/bin/env bash
# Profil CPU programu w Pythonie bez zmian w kodzie: py-spy (próbkowanie 100 Hz, prawie bez narzutu)
# → SVG flame graph + speedscope JSON + tabela SELF/TOTAL w terminalu; opcjonalnie scalene (linie,
# podział Python/natywny/system) i memray (pamięć).
# Użycie: profil-python.sh KATALOG [--scalene] [--memray] -- python skrypt.py args…
#   (albo -- python -m pytest -k wolny -p no:cacheprovider)
set -uo pipefail; export LC_ALL=C
K=${1:?katalog}; shift; SC=0; MR=0
while [ "${1:-}" != "--" ] && [ $# -gt 0 ]; do case $1 in --scalene) SC=1;; --memray) MR=1;; esac; shift; done
shift
mkdir -p "$K"; TU=$(dirname "$(readlink -f "$0")")
s=$(date +%s.%N); "$@" >/dev/null 2>&1; t=$(echo "$(date +%s.%N) - $s" | bc)
printf 'czas bez profilera: %.2f s\n' "$t"
py-spy record -r 200 -f raw -o "$K/py-spy.folded" -- "$@" >/dev/null 2>&1
py-spy record -r 200 -o "$K/flame.svg" -- "$@" >/dev/null 2>&1
py-spy record -r 200 -f speedscope -o "$K/speedscope.json" -- "$@" >/dev/null 2>&1
python3 "$TU/top-folded.py" "$K/py-spy.folded" --n 12
echo "pliki: $K/flame.svg (przeglądarka), $K/speedscope.json (https://www.speedscope.app – wczytaj lokalnie)"
if [ "$SC" = 1 ]; then
  # scalene: argumenty skryptu po „---”; pierwszy element polecenia (python) pomijamy
  shift; s=$(date +%s.%N)
  scalene run -o "$K/scalene.json" "$@" >/dev/null 2>&1
  printf '\nscalene (narzut: %.1f s):\n' "$(echo "$(date +%s.%N) - $s" | bc)"
  scalene view --cli --reduced "$K/scalene.json" 2>/dev/null | sed -E "s/\x1b\[[0-9;]*m//g" | head -40
fi
if [ "$MR" = 1 ]; then
  [ "$SC" = 1 ] || shift
  memray run -q -f -o "$K/memray.bin" "$@" >/dev/null 2>&1
  echo; memray stats "$K/memray.bin" 2>/dev/null | /usr/bin/grep -E -A6 "Peak memory|Top 5 largest allocating locations \(by size\)" | head -16
  memray flamegraph -f -o "$K/memray.html" "$K/memray.bin" >/dev/null 2>&1 && echo "pamięć: $K/memray.html"
fi
