#!/usr/bin/env bash
# skill: playwright
# danaco-id: danaco-id-1046
# program: playwright
# plik: scripts/kontrola-e2e.sh
# Kontrola E2E: uruchamia `playwright test` lokalną binarką projektu, czyta raport JSON
# i zwraca werdykt. Kod wyjścia: 0 = zielono, 1 = testy nieudane, 2 = testy niestabilne (flaky)
# przy --flaky-blokuje, 3 = brak testów / błąd konfiguracji.
# Użycie: kontrola-e2e.sh KATALOG_PROJEKTU [--flaky-blokuje] [dodatkowe argumenty playwright test…]
set -uo pipefail
KAT="${1:?podaj katalog projektu}"; shift
FLAKY_BLOKUJE=0
if [ "${1:-}" = "--flaky-blokuje" ]; then FLAKY_BLOKUJE=1; shift; fi
cd "$KAT" || exit 3
[ -x node_modules/.bin/playwright ] || { echo "BRAK lokalnego @playwright/test – uruchom przygotuj-projekt.sh"; exit 3; }
export PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright   # pełny zestaw: chromium, firefox, webkit
export CI=1
mkdir -p wyniki; RAPORT="$PWD/wyniki/kontrola.json"
PLAYWRIGHT_JSON_OUTPUT_NAME="$RAPORT" nice -n 10 node_modules/.bin/playwright test \
  --reporter=dot,json --workers="${PW_WORKERS:-2}" "$@"
KOD=$?
python3 - "$RAPORT" "$KOD" "$FLAKY_BLOKUJE" <<'PY'
import json, re, sys
sciezka, kod, flaky_blokuje = sys.argv[1], int(sys.argv[2]), sys.argv[3] == "1"
try:
    d = json.load(open(sciezka))
except Exception as e:
    print(f"KONTROLA: brak raportu JSON ({e}); kod playwright={kod}"); sys.exit(3)
s = d.get("stats", {})
ok, bad, flaky, skip = s.get("expected", 0), s.get("unexpected", 0), s.get("flaky", 0), s.get("skipped", 0)
print(f"KONTROLA: zaliczone={ok} nieudane={bad} niestabilne={flaky} pominiete={skip} czas={s.get('duration',0)/1000:.1f}s")
def testy(suite, sciezka=()):
    for sp in suite.get("specs", []):
        for t in sp.get("tests", []):
            yield (*sciezka, sp["title"]), t.get("projectName"), t.get("status"), t.get("results", [])
    for sub in suite.get("suites", []):
        yield from testy(sub, sciezka + ((sub.get("title"),) if sub.get("title") else ()))
for s_ in d.get("suites", []):
    for tytul, proj, status, wyniki in testy(s_):
        if status in ("unexpected", "flaky"):
            blad = re.sub(r"\x1b\[[0-9;]*m", "", next((r.get("error", {}).get("message", "") for r in wyniki if r.get("error")), ""))
            print(f"  [{status}] [{proj}] {' › '.join(tytul)}\n      {blad.splitlines()[0][:160] if blad else ''}")
for e in d.get("errors", []):
    print("  [błąd globalny]", e.get("message", "")[:200])
if ok + bad + flaky == 0: sys.exit(3)
if bad: sys.exit(1)
if flaky and flaky_blokuje: sys.exit(2)
sys.exit(0)
PY
WERDYKT=$?
echo "raport JSON: $RAPORT"
exit $WERDYKT

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `playwright` · danaco-id-1046 · plik `scripts/kontrola-e2e.sh`
