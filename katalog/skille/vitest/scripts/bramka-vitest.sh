#!/usr/bin/env bash
# Bramka testów jednostkowych: vitest run (+ pokrycie, jeśli dostępne lokalnie), podsumowanie
# z raportu JSON: nieudane testy z pierwszą linią błędu, 5 najwolniejszych testów, pokrycie.
# Kody wyjścia: 0 zielono, 1 testy nieudane, 2 próg pokrycia niespełniony, 3 brak testów/błąd uruchomienia.
# Użycie: bramka-vitest.sh KATALOG [--bez-pokrycia] [dodatkowe argumenty vitest run…]
set -uo pipefail
KAT="${1:?podaj katalog projektu}"; shift
POKRYCIE=1; [ "${1:-}" = "--bez-pokrycia" ] && { POKRYCIE=0; shift; }
cd "$KAT" || exit 3
if [ -x node_modules/.bin/vitest ]; then VT=(node_modules/.bin/vitest); else VT=(vitest); fi
[ "$POKRYCIE" = 1 ] && [ ! -d node_modules/@vitest/coverage-v8 ] && { echo "UWAGA: brak lokalnego @vitest/coverage-v8 – bez pokrycia"; POKRYCIE=0; }
mkdir -p wyniki
ARGS=(run --reporter=dot --reporter=json --outputFile.json=wyniki/vitest.json)
[ "$POKRYCIE" = 1 ] && ARGS+=(--coverage --coverage.reporter=json-summary --coverage.reporter=text-summary --coverage.reportsDirectory=wyniki/pokrycie)
CI=true nice -n 10 "${VT[@]}" "${ARGS[@]}" "$@" > wyniki/vitest.log 2>&1
KOD=$?
python3 - "$KOD" "$POKRYCIE" <<'PY'
import json, re, sys, os
kod, pokrycie = int(sys.argv[1]), sys.argv[2] == "1"
log = open("wyniki/vitest.log", encoding="utf-8", errors="replace").read()
try:
    d = json.load(open("wyniki/vitest.json"))
except Exception:
    print("BRAMKA: brak raportu JSON – błąd uruchomienia:"); print(log[-1500:]); sys.exit(3)
print(f"BRAMKA: testy={d['numTotalTests']} zaliczone={d['numPassedTests']} nieudane={d['numFailedTests']} "
      f"pominiete={d['numPendingTests']+d.get('numTodoTests',0)} zestawy_nieudane={d['numFailedTestSuites']}")
czasy = []
for plik in d["testResults"]:
    rel = os.path.relpath(plik["name"])
    if plik.get("status") == "failed" and not plik["assertionResults"]:
        print(f"  [plik nieudany] {rel}: {re.sub(chr(27)+r'\[[0-9;]*m','',plik.get('message',''))[:300]}")
    for t in plik["assertionResults"]:
        czasy.append((t.get("duration") or 0, rel, t["fullName"]))
        if t["status"] == "failed":
            msg = re.sub(chr(27) + r"\[[0-9;]*m", "", (t.get("failureMessages") or [""])[0]).strip().splitlines()
            print(f"  [nieudany] {rel} › {t['fullName']}\n      {msg[0][:200] if msg else ''}")
czasy.sort(reverse=True)
print("  najwolniejsze:", "; ".join(f"{c:.0f} ms {n}" for c, _, n in czasy[:5]))
prog = False
if pokrycie and os.path.exists("wyniki/pokrycie/coverage-summary.json"):
    t = json.load(open("wyniki/pokrycie/coverage-summary.json"))["total"]
    print("  pokrycie: " + ", ".join(f"{k}={t[k]['pct']}%" for k in ("lines", "branches", "functions", "statements")))
prog = "does not meet" in log and "threshold" in log
for l in log.splitlines():
    if "does not meet" in l: print("  " + re.sub(chr(27) + r"\[[0-9;]*m", "", l.strip()))
if d["numTotalTests"] == 0: sys.exit(3)
if d["numFailedTests"] or d["numFailedTestSuites"]: sys.exit(1)
if prog: sys.exit(2)
sys.exit(0 if kod == 0 else 3)
PY
