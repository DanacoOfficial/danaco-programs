#!/usr/bin/env bash
# skill: backstop
# danaco-id: danaco-id-1004
# program: backstop
# plik: scripts/kontrola-backstop.sh
# Kontrola BackstopJS: `backstop test` bez DISPLAY, prawdziwy kod wyjścia (bez potoku) i podsumowanie
# z json_report: scenariusz, viewport, % różnicy vs próg, zmiana wymiarów, ścieżka obrazu różnicy.
# Wymaga w configu "report": [..., "json"] i "paths.json_report".
# Użycie: kontrola-backstop.sh backstop.json [--zatwierdz] [--filtr REGEX]
#   --zatwierdz: po przeglądzie różnic promuje ostatnie zrzuty do wzorców (backstop approve).
# Kody: 0 zgodne, 1 różnice, 3 błąd uruchomienia.
set -uo pipefail
CFG="${1:?podaj backstop.json}"; shift
ZATW=0; FILTR=()
while [ $# -gt 0 ]; do case "$1" in --zatwierdz) ZATW=1; shift;; --filtr) FILTR=(--filter="$2"); shift 2;; *) echo "nieznana opcja $1"; exit 3;; esac; done
if [ "$ZATW" = 1 ]; then env -u DISPLAY backstop approve --config="$CFG" "${FILTR[@]}" 2>&1 | grep -E 'promoted|Copying' | sed 's/\x1b\[[0-9;]*m//g'; exit 0; fi
LOG="$(mktemp -p "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}" backstop-XXXXXX.log)"
env -u DISPLAY nice -n 10 backstop test --config="$CFG" "${FILTR[@]}" > "$LOG" 2>&1
KOD=$?
python3 - "$CFG" "$KOD" "$LOG" <<'PY'
import json, os, sys
cfg, kod, log = sys.argv[1], int(sys.argv[2]), sys.argv[3]
c = json.load(open(cfg)); baza = os.path.dirname(os.path.abspath(cfg))
jr = os.path.join(baza, c["paths"].get("json_report", "backstop_data/json_report"), "jsonReport.json")
try:
    d = json.load(open(jr))
except Exception:
    print(f"KONTROLA BACKSTOP: brak json_report (kod {kod}) – dodaj \"json\" do report; log:"); print(open(log).read()[-1200:]); sys.exit(3)
testy = d.get("tests", [])
zle = [t for t in testy if t["status"] != "pass"]
print(f"KONTROLA BACKSTOP: zrzuty={len(testy)} zgodne={len(testy)-len(zle)} różne={len(zle)} (kod backstop {kod})")
for t in zle:
    p = t["pair"]; r = p.get("diff", {})
    wym = " WYMIARY INNE" if r.get("isSameDimensions") is False else ""
    print(f"  ✘ {p['label']} [{p['viewportLabel']}] {p.get('selector','')}: {r.get('misMatchPercentage','?')} % > próg {p.get('misMatchThreshold','?')} %{wym}")
    if p.get("diffImage"): print(f"      różnica: {os.path.normpath(os.path.join(os.path.dirname(jr), p['diffImage']))}")
sys.exit(1 if zle or kod == 1 else (0 if kod == 0 else 3))
PY
W=$?; rm -f "$LOG"; exit $W

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `backstop` · danaco-id-1004 · plik `scripts/kontrola-backstop.sh`
