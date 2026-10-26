#!/usr/bin/env bash
# skill: backstop
# danaco-id: danaco-id-1004
# program: backstop
# plik: scripts/trojpanel.sh
# Składa dla każdego nieudanego zrzutu jeden obraz: wzorzec | nowy | różnica, do obejrzenia narzędziem
# Read (raport HTML wymaga przeglądarki). Obrazy w katalogu docelowym: trojpanel-<zrzut>.png.
# Użycie: trojpanel.sh backstop.json [KATALOG_DOCELOWY=wyniki/trojpanele]
set -uo pipefail
CFG="${1:?podaj backstop.json}"; CEL="${2:-wyniki/trojpanele}"
BAZA="$(cd "$(dirname "$CFG")" && pwd)"
mkdir -p "$CEL"
python3 - "$CFG" "$BAZA" "$CEL" <<'PY'
import json, os, subprocess, sys
cfg, baza, cel = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(cfg)); sc = c["paths"]
jr = os.path.join(baza, sc.get("json_report", "backstop_data/json_report"), "jsonReport.json")
d = json.load(open(jr)); n = 0
for t in d.get("tests", []):
    if t["status"] == "pass": continue
    p = t["pair"]
    wz, nw, rz = (os.path.normpath(os.path.join(os.path.dirname(jr), p[k])) for k in ("reference", "test", "diffImage"))
    wyj = os.path.join(cel, "trojpanel-" + os.path.basename(p["test"]))
    subprocess.run(["magick", wz, nw, rz, "-background", "#888", "-gravity", "north", "-splice", "0x4", "+append", wyj], check=True)
    print(wyj); n += 1
print(f"trójpanele: {n}")
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `backstop` · danaco-id-1004 · plik `scripts/trojpanel.sh`
