#!/bin/bash
# skill: jhsdb
# danaco-id: danaco-id-0747
# program: jhsdb
# plik: scripts/jvm-testowa.sh
# Kompiluje assets/Magazyn.java do ./klasy, uruchamia ją w tle z -Xmx64m i wypisuje PID.
# Użycie: jvm-testowa.sh [praca|wyciek|zakleszczenie] [SEKUNDY] [OPCJE_JVM...]
# Proces kończy się sam po SEKUNDACH (domyślnie 120); wyjście aplikacji trafia do ./magazyn.log.
set -eu
paczka=$(cd "$(dirname "$0")/.." && pwd)
tryb=${1:-praca}
sekundy=${2:-120}
shift $(( $# > 2 ? 2 : $# ))
javac -d klasy "$paczka/assets/Magazyn.java"
# PR_SET_PTRACER_ANY (prctl Yama) zezwala jhsdb tego samego konta na ptrace mimo ptrace_scope=1.
python3 -c 'import ctypes, os, sys; ctypes.CDLL(None).prctl(0x59616d61, ctypes.c_ulong(-1), 0, 0, 0) == 0 or sys.exit("prctl"); os.execvp(sys.argv[1], sys.argv[1:])' \
  java -Xmx64m "$@" -cp klasy pl.danaco.Magazyn "$tryb" "$sekundy" > magazyn.log 2>&1 &
pid=$!
for _ in $(seq 100); do
  grep -q '^gotowe' magazyn.log 2>/dev/null && break
  kill -0 "$pid" 2>/dev/null || { cat magazyn.log >&2; exit 1; }
  sleep 0.2
done
grep -q '^gotowe' magazyn.log || { echo "aplikacja nie wystartowała w 20 s" >&2; kill "$pid"; exit 1; }
echo "$pid"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jhsdb` · danaco-id-0747 · plik `scripts/jvm-testowa.sh`
