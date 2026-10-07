#!/usr/bin/env bash
# Profil CPU programu Node.js: wbudowany profiler V8 (--cpu-prof) → tabela SELF/TOTAL w terminalu
# (z plikiem:linią) + plik .cpuprofile (Chrome DevTools / speedscope); opcjonalnie flame graph 0x.
# Użycie: profil-node.sh KATALOG [--0x] -- node skrypt.js args…
# Serwer HTTP: uruchom pod profilem, obciąż (autocannon/k6), zakończ SIGINT – profil zapisze się
# przy wyjściu (patrz references/narzedzia.md).
set -uo pipefail; export LC_ALL=C
K=${1:?katalog}; shift; X=0
[ "${1:-}" = "--0x" ] && { X=1; shift; }
[ "${1:-}" = "--" ] && shift
mkdir -p "$K"; rm -f "$K"/*.cpuprofile
NODE=$1; shift
"$NODE" --cpu-prof --cpu-prof-dir="$K" --cpu-prof-interval 250 "$@" >/dev/null
python3 "$(dirname "$(readlink -f "$0")")/top-cpuprofile.py" "$K"/*.cpuprofile
echo "profil: $(ls "$K"/*.cpuprofile) (DevTools → Performance → Load profile; speedscope)"
if [ "$X" = 1 ]; then
  ( cd "$K" && 0x --output-dir 0x-wynik -- "$NODE" "$@" >/dev/null 2>&1 ) && echo "flame graph: $K/0x-wynik/flamegraph.html"
fi
