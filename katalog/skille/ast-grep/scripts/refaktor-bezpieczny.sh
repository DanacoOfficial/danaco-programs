#!/usr/bin/env bash
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/refaktor-bezpieczny.sh
# Bezpieczny codemod ast-grep w repozytorium git: liczba trafień i plików → podgląd → zapis →
# formater/kompilator/testy → przy porażce cofnięcie TYLKO zmienionych plików. Raport na końcu.
# Użycie: refaktor-bezpieczny.sh -l JĘZYK -p 'WZORZEC' -r 'ZAMIENNIK' [-s "polecenie sprawdzające"] [ŚCIEŻKA=.]
#    albo: refaktor-bezpieczny.sh --regula plik.yml [-s "…"] [ŚCIEŻKA]   (reguła z polem fix)
#   -s: np. "npx tsc --noEmit && npx vitest run", "ruff check . && pytest -q", "go build ./... && go test ./..."
#   MAKS=200 – powyżej tylu trafień zatrzymaj się (za duża zmiana na jeden krok; podziel --globs).
set -uo pipefail
L=""; P=""; R=""; S=""; REG=""
while [ $# -gt 0 ]; do case $1 in
  -l) L=$2; shift 2;; -p) P=$2; shift 2;; -r) R=$2; shift 2;; -s) S=$2; shift 2;; --regula) REG=$2; shift 2;;
  *) break;; esac; done
CEL=${1:-.}
git -C "$CEL" rev-parse --git-dir >/dev/null 2>&1 || { echo "BŁĄD: $CEL nie jest w repozytorium git (brak możliwości cofnięcia)"; exit 2; }
if ! git -C "$CEL" diff --quiet; then echo "BŁĄD: niezatwierdzone zmiany – zatwierdź lub git stash przed codemodem"; exit 2; fi
if [ -n "$REG" ]; then szukaj=(ast-grep scan -r "$REG"); else szukaj=(ast-grep run -l "$L" -p "$P" -r "$R"); fi
"${szukaj[@]}" --json=stream "$CEL" > "${TMPDIR:-/tmp}/codemod.$$.json" 2>/dev/null
n=$(wc -l < "${TMPDIR:-/tmp}/codemod.$$.json"); pl=$(python3 -c "import json,sys;print(len({json.loads(l)['file'] for l in open(sys.argv[1])}))" "${TMPDIR:-/tmp}/codemod.$$.json")
echo "trafienia: $n w $pl plikach"
[ "$n" -eq 0 ] && { echo "nic do zmiany – sprawdź wzorzec (--debug-query=ast)"; rm -f "${TMPDIR:-/tmp}/codemod.$$.json"; exit 1; }
[ "$n" -gt "${MAKS:-200}" ] && { echo "STOP: więcej niż ${MAKS:-200} trafień – podziel zmianę (--globs) albo ustaw MAKS"; exit 3; }
echo "--- podgląd (pierwsze 3 trafienia) ---"
python3 - "${TMPDIR:-/tmp}/codemod.$$.json" <<'PY'
import json, sys
for i, l in enumerate(open(sys.argv[1])):
    if i == 3: break
    d = json.loads(l)
    print(f"{d['file']}:{d['range']['start']['line']+1}: {d['lines'].strip()[:90]}")
    if d.get('replacement') is not None: print(f"   → {d['replacement'][:90]}")
PY
"${szukaj[@]}" -U "$CEL" >/dev/null 2>&1
zmienione=$(git -C "$CEL" diff --name-only); ile=$(echo "$zmienione" | /usr/bin/grep -c .)
echo "zapisano: $ile plików, $(git -C "$CEL" diff --shortstat)"
if [ -n "$S" ]; then
  if (cd "$CEL" && bash -c "$S") > "${TMPDIR:-/tmp}/codemod-spr.$$.log" 2>&1; then
    echo "SPRAWDZENIE OK: $S"
  else
    echo "SPRAWDZENIE NIEUDANE – cofam zmienione pliki (log: ${TMPDIR:-/tmp}/codemod-spr.$$.log)"
    tail -5 "${TMPDIR:-/tmp}/codemod-spr.$$.log" | sed 's/^/   /'
    (cd "$(git -C "$CEL" rev-parse --show-toplevel)" && echo "$zmienione" | xargs git checkout --)
    rm -f "${TMPDIR:-/tmp}/codemod.$$.json"; exit 4
  fi
fi
echo "dalej: git diff, przegląd, commit „codemod: …” z poleceniem ast-grep w opisie"
rm -f "${TMPDIR:-/tmp}/codemod.$$.json"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/refaktor-bezpieczny.sh`
