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
M="-m moss_tts_delay.llama_cpp --config $CFG --profile"
T="Dzień dobry, to jest test."
# m2: bez --language, bez sieci, HOME tylko do odczytu
mkdir -p "$D/home-ro"; chmod 555 "$D/home-ro"
run m2 unshare -rn env HOME="$D/home-ro" "$PY" $M --text "$T" --output "$D/m2.wav"
chmod 755 "$D/home-ro"
# m3: klon glosu z probki PL (piper gosia)
run m3 "$PY" $M --text "$T" --language pl --reference "$D/ref_pl.wav" --output "$D/m3.wav"
# m4: pauza w tekscie
run m4 "$PY" $M --text "Dzień dobry.[pause 1.5s] To jest test." --language pl --output "$D/m4.wav"
# m5: sterowanie dlugoscia (50 tokenow ~ 4 s)
run m5 "$PY" $M --text "$T" --language pl --tokens 50 --output "$D/m5.wav"
# m6: instrukcja stylu
run m6 "$PY" $M --text "$T" --language pl --instruction "Mów powoli, spokojnym, ciepłym głosem." --output "$D/m6.wav"
# m7: nizsza temperatura audio
run m7 "$PY" $M --text "$T" --language pl --audio-temp 1.0 --output "$D/m7.wav"
# m8: low-memory
run m8 "$PY" $M --text "$T" --language pl --low-memory --output "$D/m8.wav"
# m9: dluzszy tekst (dwa zdania) - skalowanie RTF
run m9 "$PY" $M --text "Witamy w Danaco Nexus. Nasz asystent pomoże Ci przygotować materiały reklamowe w kilka minut." --language pl --output "$D/m9.wav"
# m10: drugi glos do dialogu (piper darkman)
run m10 "$PY" $M --text "A ja odpowiadam drugim głosem." --language pl --reference "$D/ref_pl2.wav" --output "$D/m10.wav"
# m11: pulapka max-tokens za maly
run m11 "$PY" $M --text "$T" --language pl --max-tokens 15 --output "$D/m11.wav"
echo done > "$D/batch2_done.txt"
