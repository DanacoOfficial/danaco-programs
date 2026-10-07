#!/usr/bin/env bash
# Profil Go przez benchmark: go test -bench (z alokacjami) + profil CPU i pamięci → pprof -top.
# Użycie: profil-go.sh KATALOG_PAKIETU WZORZEC_BENCH [KATALOG_WYNIKOW]
#   np. profil-go.sh ./raport 'BenchmarkRaport$' $TMPDIR/pprof
# Porównanie wersji: zapisz wyjście benchmarków przed i po (-count 10) i użyj benchstat (jeśli jest)
# albo scripts/porownaj-czasy.sh na binarce testowej.
set -uo pipefail
P=${1:?pakiet}; B=${2:?benchmark}; WYN=${3:-${TMPDIR:-/tmp}/pprof}
mkdir -p "$WYN"; . /etc/profile.d/51-danaco-cache.sh 2>/dev/null
export GOMAXPROCS=${GOMAXPROCS:-8}   # serwer współdzielony; benchmark i GC nie biorą 32 rdzeni
( cd "$P" && go test -run '^$' -bench "$B" -benchmem -count 1 -cpuprofile "$WYN/cpu.prof" -memprofile "$WYN/mem.prof" -o "$WYN/test.bin" . ) \
  | /usr/bin/grep -E '^(Benchmark|ok|FAIL|goos|cpu)'
echo; echo "CPU (flat = czas własny, cum = z wywołaniami):"
go tool pprof -top -nodecount=12 "$WYN/test.bin" "$WYN/cpu.prof" 2>/dev/null | sed -n '1,4p;6,18p'
echo; echo "ALOKACJE (alloc_space):"
go tool pprof -sample_index=alloc_space -top -nodecount=8 "$WYN/test.bin" "$WYN/mem.prof" 2>/dev/null | sed -n '5,14p'
echo; echo "interaktywnie: go tool pprof -http=127.0.0.1:19060 $WYN/test.bin $WYN/cpu.prof (port z puli zadania)"
