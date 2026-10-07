#!/usr/bin/env bash
# Bramka ESLint: lokalny eslint projektu (inaczej globalny), cache, raport JSON, podsumowanie
# per reguła i plik (ile naprawialnych --fix), próg ostrzeżeń, zbędne dyrektywy disable jako błąd.
# Użycie: bramka-eslint.sh KATALOG [--max-warnings 0] [--napraw] [--wyniki wyniki/eslint] [args eslint…]
#   --napraw: najpierw `eslint --fix` (zapisuje pliki! przejrzyj git diff), potem właściwy przebieg.
# Kody: 0 czysto (lub ostrzeżenia ≤ próg), 1 błędy/ostrzeżenia ponad próg, 2 błąd konfiguracji/uruchomienia
#       (także „suppressions left that do not occur anymore” – uruchom z --prune-suppressions).
set -uo pipefail
KAT="${1:?podaj katalog projektu}"; shift
MAXW=""; NAPRAW=0; WYN="wyniki/eslint"; EXTRA=()
while [ $# -gt 0 ]; do case "$1" in
  --max-warnings) MAXW="$2"; shift 2;; --napraw) NAPRAW=1; shift;; --wyniki) WYN="$2"; shift 2;;
  *) EXTRA+=("$1"); shift;; esac; done
mkdir -p "$WYN"; WYN="$(realpath "$WYN")"
cd "$KAT" || exit 2
if [ -x node_modules/.bin/eslint ]; then ES=(node_modules/.bin/eslint); else ES=(eslint); fi
ls eslint.config.* >/dev/null 2>&1 || { echo "BRAK eslint.config.* w $(pwd) – uruchom scripts/przygotuj-eslint.sh"; exit 2; }
WSP=(--cache --cache-location "$WYN/.eslintcache" --report-unused-disable-directives-severity error)
[ "$NAPRAW" = 1 ] && "${ES[@]}" . --fix "${WSP[@]}" "${EXTRA[@]}" > /dev/null 2>&1
ARGS=(. -f json -o "$WYN/eslint.json" "${WSP[@]}")
[ -n "$MAXW" ] && ARGS+=(--max-warnings "$MAXW")
nice -n 10 "${ES[@]}" "${ARGS[@]}" "${EXTRA[@]}" > "$WYN/eslint.log" 2>&1
KOD=$?
python3 - "$WYN/eslint.json" "$KOD" "$WYN/eslint.log" "$(pwd)" <<'PY'
import json, os, sys, collections
plik, kod, log, kat = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
try:
    d = json.load(open(plik))
except Exception:
    print(f"BRAMKA ESLINT: brak raportu (kod {kod}):"); print(open(log).read()[-1500:]); sys.exit(2)
bl = sum(f["errorCount"] for f in d); ost = sum(f["warningCount"] for f in d)
fix = sum(f["fixableErrorCount"] + f["fixableWarningCount"] for f in d)
fatal = [(f["filePath"], m["message"]) for f in d for m in f["messages"] if m.get("fatal")]
reg = collections.Counter(m["ruleId"] for f in d for m in f["messages"] if m["ruleId"])
naprawialne = collections.Counter(m["ruleId"] for f in d for m in f["messages"] if m.get("fix"))
pliki = sorted(((f["errorCount"] + f["warningCount"], os.path.relpath(f["filePath"], kat)) for f in d if f["messages"]), reverse=True)
print(f"BRAMKA ESLINT: pliki={len(d)} błędy={bl} ostrzeżenia={ost} naprawialne_--fix={fix} błędy_parsowania={len(fatal)} kod={kod}")
for r, n in reg.most_common(12):
    print(f"  {n:>4}× {r}{'  (--fix: ' + str(naprawialne[r]) + ')' if naprawialne[r] else ''}")
for n, p in pliki[:8]:
    print(f"  plik: {p} – {n}")
for p, m in fatal[:5]:
    print(f"  [parsowanie] {os.path.relpath(p, kat)}: {m}")
extra = open(log).read().strip()
if extra: print("  " + extra.splitlines()[-1][:200])
sys.exit(2 if fatal else kod)
PY
