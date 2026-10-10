#!/bin/bash
# skill: tauri
# danaco-id: danaco-id-0897
# program: tauri
# plik: scripts/projekt-probny.sh
# Zakłada minimalny frontend (package.json, src/index.html) i szkielet src-tauri przez tauri init --ci.
# Użycie: projekt-probny.sh KATALOG [identyfikator]
set -euo pipefail
katalog=${1:?podaj katalog}
identyfikator=${2:-}
mkdir -p "$katalog/src"
cd "$katalog"
printf '{"name":"proba","version":"0.1.0","private":true}\n' > package.json
printf '<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><title>Próba</title></head>\n<body><h1>Faktury</h1></body></html>\n' > src/index.html
tauri init --ci -A proba -W "Faktury" -D ../src -P http://localhost:1420 --before-dev-command "" --before-build-command "" > /dev/null
if [ -n "$identyfikator" ]; then
  python3 - "$identyfikator" <<'PY'
import json, sys
p = "src-tauri/tauri.conf.json"
d = json.load(open(p))
d["identifier"] = sys.argv[1]
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
PY
fi
echo "projekt Tauri: $katalog"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tauri` · danaco-id-0897 · plik `scripts/projekt-probny.sh`
