#!/usr/bin/env bash
# Pomiar błędu niedeterministycznego: N uruchomień polecenia (opcjonalnie równolegle), liczba porażek,
# przedział ufności częstości (Wilson 95%) i ile przebiegów bez porażki potrzeba, by uznać poprawkę.
# Użycie: powtarzaj.sh N [-j RÓWNOLEGLE] -- polecenie args…
#   Zapisuje log PIERWSZEJ porażki do $TMPDIR/powtarzaj-porazka.log (wyjście + kod).
#   Zmienna SEED_ENV=NAZWA: każdemu przebiegowi ustawia NAZWA=<nr przebiegu> (powtarzalne ziarno losowe).
set -uo pipefail; export LC_ALL=C
N=${1:?liczba przebiegów}; shift; J=1
[ "${1:-}" = "-j" ] && { J=$2; shift 2; }
[ "${1:-}" = "--" ] && shift
LOG=${TMPDIR:-/tmp}/powtarzaj-porazka.log; : > "$LOG"
D=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/konta/$USER/tmp}/powt.XXXX")
jeden() { # nr
  local i=$1
  if [ -n "${SEED_ENV:-}" ]; then env "$SEED_ENV=$i" "${@:2}" > "$D/$i.out" 2>&1; else "${@:2}" > "$D/$i.out" 2>&1; fi
  echo $? > "$D/$i.kod"
}
export -f jeden; export D SEED_ENV
t0=$(date +%s.%N)
seq 1 "$N" | xargs -P "$J" -I{} bash -c 'jeden {} "$@"' _ "$@"
t1=$(date +%s.%N)
p=0; pierwsza=""
for i in $(seq 1 "$N"); do
  k=$(cat "$D/$i.kod"); if [ "$k" != 0 ]; then p=$((p+1)); [ -z "$pierwsza" ] && pierwsza=$i; fi
done
if [ -n "$pierwsza" ]; then { echo "przebieg $pierwsza, kod $(cat "$D/$pierwsza.kod")${SEED_ENV:+, $SEED_ENV=$pierwsza}"; cat "$D/$pierwsza.out"; } > "$LOG"; fi
awk -v p="$p" -v n="$N" -v t="$(echo "$t1 - $t0" | bc)" -v pierw="$pierwsza" -v plik="$LOG" 'BEGIN{
  f=p/n; z=1.96; d=1+z*z/n; c=(f+z*z/(2*n))/d; h=z*sqrt(f*(1-f)/n+z*z/(4*n*n))/d;
  lo=c-h; if(lo<0)lo=0; hi=c+h;
  printf "porażki: %d/%d (%.1f%%), 95%% przedział: %.1f–%.1f%%, czas %.1f s\n", p, n, 100*f, 100*lo, 100*hi, t;
  if (p>0) {
    # ile czystych przebiegów, by przy częstości = dolnej granicy przedziału P(0 porażek) < 5%
    q=(lo>0?lo:f/2); k=log(0.05)/log(1-q);
    printf "pierwsza porażka: przebieg %s (log: %s)\n", pierw, plik;
    printf "po poprawce uruchom ≥ %d przebiegów bez porażki (95%% pewności, że częstość spadła poniżej %.1f%%)\n", k+0.999, 100*q }
  else printf "brak porażek; górna granica częstości %.1f%% (reguła trzech: 3/n = %.1f%%)\n", 100*hi, 300/n }'
rm -r "$D" >/dev/null 2>&1
[ "$p" -eq 0 ]
