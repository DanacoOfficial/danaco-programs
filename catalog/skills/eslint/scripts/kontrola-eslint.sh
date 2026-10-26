#!/usr/bin/env bash
# skill: eslint
# danaco-id: danaco-id-0701
# program: eslint
# plik: scripts/kontrola-eslint.sh
# Użycie: kontrola-eslint.sh KATALOG [--max-warnings N] [--napraw] [--wyniki KATALOG_WYNIKOW] [opcje eslint]
# Uruchamia lokalny eslint projektu (inaczej globalny) z cache i raportem JSON, wypisuje podsumowanie
# według reguł i plików. Kody: 0 czysto, 1 problemy ponad próg, 2 błąd konfiguracji, parsowania lub tłumień.
#   --napraw: najpierw eslint --fix (zapisuje pliki, przejrzyj git diff).
set -uo pipefail
KAT="${1:?podaj katalog projektu}"; shift
MAXW=""; NAPRAW=0; WYN="${TMPDIR:-/tmp}/kontrola-eslint"; EXTRA=()
while [ $# -gt 0 ]; do case "$1" in
  --max-warnings) MAXW="$2"; shift 2;; --napraw) NAPRAW=1; shift;; --wyniki) WYN="$2"; shift 2;;
  *) EXTRA+=("$1"); shift;; esac; done
mkdir -p "$WYN"; WYN="$(realpath "$WYN")"
cd "$KAT" || exit 2
if [ -x node_modules/.bin/eslint ]; then ES=(node_modules/.bin/eslint); else ES=(eslint); fi
ls eslint.config.* >/dev/null 2>&1 || { echo "BRAK eslint.config.* w $(pwd)"; exit 2; }
WSP=(--cache --cache-location "$WYN/.eslintcache" --report-unused-disable-directives-severity error)
[ "$NAPRAW" = 1 ] && "${ES[@]}" . --fix "${WSP[@]}" "${EXTRA[@]}" > /dev/null 2>&1
ARGS=(. -f json -o "$WYN/eslint.json" "${WSP[@]}")
[ -n "$MAXW" ] && ARGS+=(--max-warnings "$MAXW")
"${ES[@]}" "${ARGS[@]}" "${EXTRA[@]}" > "$WYN/eslint.log" 2>&1
KOD=$?
python3 - "$WYN/eslint.json" "$KOD" "$WYN/eslint.log" "$(pwd)" <<'PY'
import collections
import json
import os
import sys

plik, kod, log, kat = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
try:
    with open(plik, encoding="utf-8") as f:
        d = json.load(f)
except (OSError, ValueError):
    print(f"KONTROLA ESLINT: brak raportu (kod {kod})")
    print(open(log, encoding="utf-8").read()[-1500:])
    sys.exit(2)
bl = sum(f["errorCount"] for f in d)
ost = sum(f["warningCount"] for f in d)
fix = sum(f["fixableErrorCount"] + f["fixableWarningCount"] for f in d)
fatal = [(f["filePath"], m["message"]) for f in d for m in f["messages"] if m.get("fatal")]
reg = collections.Counter(m["ruleId"] for f in d for m in f["messages"] if m["ruleId"])
napr = collections.Counter(m["ruleId"] for f in d for m in f["messages"] if m.get("fix"))
pliki = sorted(((f["errorCount"] + f["warningCount"], os.path.relpath(f["filePath"], kat))
                for f in d if f["messages"]), reverse=True)
print(f"KONTROLA ESLINT: pliki={len(d)} błędy={bl} ostrzeżenia={ost} naprawialne={fix} "
      f"błędy_parsowania={len(fatal)} kod={kod}")
for r, n in reg.most_common(12):
    dop = f"  (--fix: {napr[r]})" if napr[r] else ""
    print(f"  {n:>4} x {r}{dop}")
for n, p in pliki[:8]:
    print(f"  plik: {p} - {n}")
for p, m in fatal[:5]:
    print(f"  [parsowanie] {os.path.relpath(p, kat)}: {m}")
reszta = open(log, encoding="utf-8").read().strip()
if reszta:
    print("  " + reszta.splitlines()[-1][:200])
sys.exit(2 if fatal else kod)
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `eslint` · danaco-id-0701 · plik `scripts/kontrola-eslint.sh`
