#!/usr/bin/env bash
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/raport-wzorca.sh
# Mapa występowania wzorca przed migracją: liczba trafień, rozkład po katalogach i plikach, rozkład wartości
# metazmiennej oraz porównanie z wyszukiwaniem tekstowym (ile trafień regex wskazałby błędnie).
# Użycie: raport-wzorca.sh -l JĘZYK -p 'WZORZEC' [-m META bez $] [-t REGEX_TEKSTOWY] [ŚCIEŻKA=.]
#   np. raport-wzorca.sh -l go -p 'interface{}' -t 'interface\{\}' .
# Kod wyjścia: 0 są trafienia, 1 brak trafień, 3 błędne wywołanie.
set -uo pipefail
L=""; P=""; M=""; T=""
while [ $# -gt 0 ]; do case $1 in -l) L=$2; shift 2;; -p) P=$2; shift 2;; -m) M=$2; shift 2;; -t) T=$2; shift 2;; *) break;; esac; done
[ -n "$L" ] && [ -n "$P" ] || { sed -n 5,9p "$0"; exit 3; }
CEL=${1:-.}
J=$(mktemp "${TMPDIR:-/tmp}/raport-wzorca.XXXXXX")
trap 'rm -f "$J"' EXIT
start=$(date +%s.%N)
ast-grep run -l "$L" -p "$P" --json=stream "$CEL" > "$J" 2>/dev/null
czas=$(python3 -c "import sys; print(round($(date +%s.%N) - float(sys.argv[1]), 2))" "$start")
python3 -I - "$J" "$M" "$czas" <<'PY'
import collections, json, os, sys
dane = [json.loads(w) for w in open(sys.argv[1])]
meta, czas = sys.argv[2], sys.argv[3]
pliki = {x["file"] for x in dane}
print(f"trafienia: {len(dane)}, pliki: {len(pliki)}, czas ast-grep: {czas} s")
if not dane:
    sys.exit(1)
for nazwa, licznik in (("katalogi", collections.Counter(os.path.dirname(x["file"]) or "." for x in dane)),
                       ("pliki (10 największych)", collections.Counter(x["file"] for x in dane))):
    print(f"\n{nazwa}:")
    for klucz, n in licznik.most_common(10):
        print(f"  {n:5d}  {klucz}")
if meta:
    wartosci = collections.Counter(x["metaVariables"]["single"].get(meta, {}).get("text", "?") for x in dane)
    print(f"\nwartości ${meta}:")
    for klucz, n in wartosci.most_common(15):
        print(f"  {n:5d}  {klucz}")
PY
status=$?
if [ -n "$T" ]; then
  tekst=$(rg --count-matches -e "$T" "$CEL" 2>/dev/null | awk -F: '{s += $NF} END {print s + 0}')
  ast=$(wc -l < "$J")
  echo
  echo "wyszukiwanie tekstowe rg: $tekst trafień, składniowe ast-grep: $ast, różnica (komentarze, napisy, inne konstrukcje): $((tekst - ast))"
fi
exit $status

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/raport-wzorca.sh`
