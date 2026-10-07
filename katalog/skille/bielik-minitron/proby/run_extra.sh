#!/bin/bash
D=/danaco/nexus/skille-robocze/bielik-minitron/proby
LOCK=/danaco/nexus/skille-robocze/.ciezki.lock

run() {
  local name="$1"; shift
  local S=$(date +%s.%N)
  flock "$LOCK" bash -c 'date +%s.%N > "'"$D"'/'"$name"'_lockacq.txt"; exec nice -n 19 ionice -c3 timeout 900 "$@"' _ "$@" \
    > "$D/${name}_out.txt" 2> "$D/${name}_log.txt"
  echo "$(date +%s.%N) - $S" | bc > "$D/${name}_time.txt"
  uptime >> "$D/${name}_time.txt"
}

mkdir -p "$D/home-test1"
run r8 env HOME="$D/home-test1" BIELIK_LOG=1 BIELIK_TOKENY=40 bielik-minitron "Podaj jedno słowo: stolica Polski."

run r12_minitron env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik-minitron "Napisz jedno zdanie o zaletach pracy zdalnej."
run r12_bielik11b env BIELIK_LOG=1 BIELIK_TOKENY=60 bielik "Napisz jedno zdanie o zaletach pracy zdalnej."

echo BATCH2_DONE > "$D/batch2_done.txt"
