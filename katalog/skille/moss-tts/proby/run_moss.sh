#!/bin/bash
D=/danaco/nexus/skille-robocze/moss-tts/proby
LOCK=/danaco/nexus/skille-robocze/.ciezki.lock
PY=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python
CFG=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/program/konfiguracja/cpu.yaml
run() {
  local name="$1"; shift
  local S=$(date +%s.%N)
  flock "$LOCK" bash -c 'date +%s.%N > "'"$D"'/'"$name"'_lockacq.txt"; exec nice -n 19 ionice -c3 timeout 900 "$@"' _ "$@" \
    > "$D/${name}_out.txt" 2> "$D/${name}_log.txt"
  echo "rc=$? wall=$(echo "$(date +%s.%N) - $S" | bc) lockwait=$(echo "$(cat $D/${name}_lockacq.txt) - $S" | bc)" > "$D/${name}_time.txt"
  uptime >> "$D/${name}_time.txt"
}
mkdir -p "$D/home-m1"
run m1 env HOME="$D/home-m1" "$PY" -m moss_tts_delay.llama_cpp --config "$CFG" \
  --text "Dzień dobry, to jest test." --language pl --output "$D/m1.wav" --profile
echo done > "$D/m1_done.txt"
