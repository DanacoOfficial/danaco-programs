#!/bin/bash
D=/danaco/nexus/skille-robocze/moss-tts/proby
LOCK=/danaco/nexus/skille-robocze/.ciezki.lock
PY=/danaco-nexus/danaco-programs/dzwiek/lektor/moss/srodowisko/bin/python
run() {
  local name="$1"; shift
  local S=$(date +%s.%N)
  flock "$LOCK" bash -c 'date +%s.%N > "'"$D"'/'"$name"'_lockacq.txt"; exec nice -n 19 ionice -c3 timeout 900 "$@"' _ "$@" \
    > "$D/${name}_out.txt" 2> "$D/${name}_log.txt"
  echo "rc=$? wall=$(echo "$(date +%s.%N) - $S" | bc) lockwait=$(echo "$(cat $D/${name}_lockacq.txt) - $S" | bc)" > "$D/${name}_time.txt"
}
mkdir -p "$D/home-m12" "$D/tmp-test"
run m12 env HOME="$D/home-m12" TMPDIR="$D/tmp-test" "$PY" -m moss_tts_delay.llama_cpp --config "$D/cpu-8watkow.yaml" --profile \
  --text "Dzień dobry, to jest test." --language pl --output "$D/m12.wav"
run asr env HOME="$D/home-m12" TMPDIR="$D/tmp-test" /danaco-nexus/danaco-programs/dzwiek/mowa/srodowisko/bin/python \
  /danaco/nexus/skille-robocze/moss-tts/scripts/sprawdz-mowe.py $D/m1.wav $D/m2.wav $D/m3.wav $D/m4.wav $D/m5.wav $D/m6.wav $D/m7.wav $D/m8.wav $D/m9.wav $D/m10.wav $D/m12.wav $D/ref_pl.wav
echo done > "$D/batch3_done.txt"
