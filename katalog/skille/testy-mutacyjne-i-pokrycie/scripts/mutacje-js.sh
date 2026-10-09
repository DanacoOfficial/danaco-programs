#!/usr/bin/env bash
# Testy mutacyjne JS/TS (StrykerJS 10 + vitest) w IZOLOWANEJ kopii projektu.
# Dlaczego kopia: @stryker-mutator/vitest-runner 10.0.0 działa tylko z vitest 4.1.x – z vitest 5
# uruchamia 0 testów na mutanta i raportuje fałszywe 0 % (sprawdzone 01.10.2026). Skrypt nie
# zmienia projektu klienta: kopiuje źródła, instaluje zależności + vitest@4.1.10 + Stryker,
# uruchamia mutacje i oddaje raporty do KATALOG/wyniki/.
# Użycie: mutacje-js.sh KATALOG [--mutate 'src/**/*.ts;!src/**/*.test.ts']   (wzorce rozdzielane ;) [--prog 70] [--watki 4]
#                       [--tylko-zmienione REF_GIT]
# Kod wyjścia: 0 wynik >= próg, 1 wynik < próg, 3 błąd przygotowania/uruchomienia.
set -uo pipefail
KAT="$(cd "${1:?podaj katalog projektu}" && pwd)" || exit 3; shift
MUTATE='src/**/*.{ts,js,tsx,jsx};!src/**/*.{test,spec}.*;!src/**/*.d.ts'; PROG=70; WATKI=4; REF=""
while [ $# -gt 0 ]; do case "$1" in
  --mutate) MUTATE="$2"; shift 2;; --prog) PROG="$2"; shift 2;; --watki) WATKI="$2"; shift 2;;
  --tylko-zmienione) REF="$2"; shift 2;; *) echo "nieznana opcja $1"; exit 3;; esac; done
ROB="$(mktemp -d -p "${TMPDIR:-/danaco-nexus/danaco-cache/konta/$USER/tmp}" mutacje-js-XXXXXX)"
echo "kopia robocza: $ROB"
rsync -a --exclude node_modules --exclude wyniki --exclude .stryker-tmp --exclude coverage "$KAT/" "$ROB/"
cd "$ROB"
if [ -n "$REF" ]; then   # tylko pliki źródłowe zmienione względem REF (szybki tryb dla PR)
  ZM=$(git -C "$KAT" diff --name-only "$REF" -- '*.ts' '*.js' '*.tsx' '*.jsx' | grep -vE '\.(test|spec)\.' | paste -sd';' -)
  [ -z "$ZM" ] && { echo "brak zmienionych plików źródłowych względem $REF"; exit 0; }
  MUTATE="$ZM"
fi
[ -f package.json ] || printf '{"name":"mutacje","private":true,"type":"module"}\n' > package.json
rm -f pnpm-lock.yaml yarn.lock
if ! npm install --no-audit --no-fund --loglevel=error >/dev/null 2>npm.err ||
   ! npm install -D --no-audit --no-fund --loglevel=error vitest@4.1.10 @vitest/coverage-v8@4.1.10 \
       @stryker-mutator/core@10.0.0 @stryker-mutator/vitest-runner@10.0.0 >/dev/null 2>>npm.err; then
  echo "BŁĄD instalacji zależności:"; tail -5 npm.err; exit 3
fi
python3 - "$MUTATE" "$PROG" "$WATKI" <<'PY'
import json, sys
mut, prog, watki = sys.argv[1].split(";"), int(sys.argv[2]), int(sys.argv[3])
json.dump({"testRunner": "vitest", "mutate": mut, "coverageAnalysis": "perTest",
  "reporters": ["clear-text", "html", "json"], "clearTextReporter": {"allowColor": False, "logTests": False},
  "htmlReporter": {"fileName": "wyniki/mutacje.html"}, "jsonReporter": {"fileName": "wyniki/mutacje.json"},
  "thresholds": {"high": 90, "low": max(prog, 50), "break": prog}, "concurrency": watki,
  "timeoutMS": 10000, "tempDirName": ".stryker-tmp", "cleanTempDir": "always"},
  open("stryker.config.json", "w"), indent=2)
PY
nice -n 10 npx stryker run > wyniki-stryker.log 2>&1
KOD=$?
mkdir -p "$KAT/wyniki"; cp -f wyniki/mutacje.html wyniki/mutacje.json "$KAT/wyniki/" 2>/dev/null
cp -f wyniki-stryker.log "$KAT/wyniki/mutacje.log"
python3 - "$KAT/wyniki/mutacje.json" "$PROG" <<'PY'
import json, sys, collections
try: d = json.load(open(sys.argv[1]))
except Exception as e: print("BRAK raportu JSON – zobacz wyniki/mutacje.log:", e); sys.exit(3)
prog = float(sys.argv[2]); suma = collections.Counter(); przetrwale = []
for plik, f in d["files"].items():
    src = f["source"].splitlines()
    for m in f["mutants"]:
        suma[m["status"]] += 1
        if m["status"] in ("Survived", "NoCoverage"):
            l = m["location"]["start"]["line"]
            przetrwale.append((plik, l, m["mutatorName"], m["status"], src[l-1].strip()[:90], (m.get("replacement") or "")[:60]))
wykryte = suma["Killed"] + suma["Timeout"]
wszystkie = wykryte + suma["Survived"] + suma["NoCoverage"]
pokryte = wykryte + suma["Survived"]
wynik = 100 * wykryte / wszystkie if wszystkie else 0
print(f"MUTACJE: wynik={wynik:.2f}% (pokryte: {100*wykryte/pokryte if pokryte else 0:.2f}%) zabite={suma['Killed']} "
      f"timeout={suma['Timeout']} przetrwale={suma['Survived']} bez_pokrycia={suma['NoCoverage']} "
      f"bledy={suma['CompileError']+suma['RuntimeError']} ignorowane={suma['Ignored']} prog={prog:.0f}%")
if suma["Killed"] == 0 and suma["Survived"] > 0:
    print("  UWAGA: 0 zabitych – podejrzenie złej konfiguracji runnera (np. vitest 5), nie słabych testów")
for p, l, mn, st, kod, rep in sorted(przetrwale)[:40]:
    print(f"  [{st}] {p}:{l} {mn}: {kod}  →  {rep}")
if len(przetrwale) > 40: print(f"  … i {len(przetrwale)-40} kolejnych (raport HTML)")
sys.exit(0 if wynik >= prog else 1)
PY
WERDYKT=$?
echo "raporty: $KAT/wyniki/mutacje.html, mutacje.json, mutacje.log (stryker kod=$KOD)"
cd / && rm -r "$ROB"
exit $WERDYKT
