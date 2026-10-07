#!/usr/bin/env bash
# Testy mutacyjne Pythona (mutmut 3.8 + pytest ze środowiska python-jakosc) z podsumowaniem:
# wynik, przetrwałe mutanty z diffem, kod wyjścia wg progu. Katalog `mutants/` jest sprzątany.
# Wymaga w pyproject.toml/setup.cfg sekcji [tool.mutmut] z source_paths (szablon: --szablon).
# Użycie: mutacje-py.sh KATALOG [--prog 80] [--diffy 15] [--szablon src/pakiet/]
# Kod wyjścia: 0 wynik >= próg, 1 wynik < próg, 3 błąd konfiguracji/uruchomienia.
set -uo pipefail
KAT="${1:?podaj katalog projektu}"; shift
PROG=80; DIFFY=15; SZABLON=""
while [ $# -gt 0 ]; do case "$1" in
  --prog) PROG="$2"; shift 2;; --diffy) DIFFY="$2"; shift 2;; --szablon) SZABLON="$2"; shift 2;;
  *) echo "nieznana opcja $1"; exit 3;; esac; done
cd "$KAT" || exit 3
if [ -n "$SZABLON" ] && ! grep -q '^\[tool.mutmut\]' pyproject.toml 2>/dev/null; then
  printf '\n[tool.mutmut]\nsource_paths = ["%s"]\npytest_add_cli_args_test_selection = ["tests/"]\n' "$SZABLON" >> pyproject.toml
  echo "dopisano [tool.mutmut] do pyproject.toml (source_paths = $SZABLON)"
fi
grep -qs '^\[tool.mutmut\]\|^\[mutmut\]' pyproject.toml setup.cfg || { echo "BRAK sekcji [tool.mutmut] – użyj --szablon src/pakiet/"; exit 3; }
[ -d mutants ] && rm -r mutants
nice -n 10 mutmut run > .mutmut-run.log 2>&1
KOD=$?
mutmut export-cicd-stats >/dev/null 2>&1
if [ ! -f mutants/mutmut-cicd-stats.json ]; then
  echo "BŁĄD mutmut (kod $KOD):"; tr '\r' '\n' < .mutmut-run.log | grep -v '^⠀\|⠋\|⠙\|⠹' | tail -15; exit 3
fi
mkdir -p wyniki; cp mutants/mutmut-cicd-stats.json wyniki/mutmut-stats.json
mutmut results 2>/dev/null | awk -F': ' '/survived|no tests|timeout|suspicious/ {gsub(/^ +/,"",$1); print $1"\t"$2}' > wyniki/mutmut-przetrwale.tsv
python3 - "$PROG" <<'PY'
import json, sys
s = json.load(open("wyniki/mutmut-stats.json")); prog = float(sys.argv[1])
wykryte = s["killed"] + s["timeout"] + s.get("segfault", 0)
oceniane = s["total"] - s["skipped"]
wynik = 100 * wykryte / oceniane if oceniane else 0
print(f"MUTMUT: wynik={wynik:.2f}% zabite={s['killed']} przetrwale={s['survived']} bez_testow={s['no_tests']} "
      f"timeout={s['timeout']} podejrzane={s['suspicious']} razem={s['total']} prog={prog:.0f}%")
if s["killed"] == 0 and s["total"]: print("  UWAGA: 0 zabitych – sprawdź, czy pytest w ogóle importuje kod z source_paths")
open("wyniki/.werdykt", "w").write("0" if wynik >= prog else "1")
PY
WERDYKT=$(cat wyniki/.werdykt); rm -f wyniki/.werdykt
N=0
while IFS=$'\t' read -r nazwa status; do
  N=$((N+1)); [ "$N" -gt "$DIFFY" ] && { echo "  … pozostałe w wyniki/mutmut-przetrwale.tsv"; break; }
  echo "  [$status] $nazwa"
  mutmut show "$nazwa" 2>/dev/null | grep -E '^[-+][^-+]' | sed 's/^/      /'
done < wyniki/mutmut-przetrwale.tsv
rm -r mutants .mutmut-run.log
exit "$WERDYKT"
