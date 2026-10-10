#!/usr/bin/env bash
# skill: ast-grep | danaco-id: danaco-id-0631 | program: ast-grep | plik: scripts/raport-wzorca.sh
# Mapa występowania wzorca w kodzie przed migracją/refaktorem: trafienia na katalog i plik,
# rozkład wartości meta-zmiennej (np. które metody, które argumenty) – do planowania i wyceny pracy.
# Użycie: raport-wzorca.sh -l JĘZYK -p 'WZORZEC' [-m META (bez $)] [ŚCIEŻKA=.]
#   np. raport-wzorca.sh -l ts -p 'api.$M($$$A)' -m M src
set -uo pipefail
L=""; P=""; M=""
while [ $# -gt 0 ]; do case $1 in -l) L=$2; shift 2;; -p) P=$2; shift 2;; -m) M=$2; shift 2;; *) break;; esac; done
J=${TMPDIR:-/tmp}/raport-wzorca.$$.json
ast-grep run -l "$L" -p "$P" --json=stream "${1:-.}" > "$J" 2>/dev/null
python3 - "$J" "$M" <<'PY'
import json, sys, collections, os
d = [json.loads(l) for l in open(sys.argv[1])]
m = sys.argv[2]
pliki = {x["file"] for x in d}
print(f"trafienia: {len(d)}, pliki: {len(pliki)}")
if not d:
    sys.exit(1)
kat = collections.Counter(os.path.dirname(x["file"]) or "." for x in d)
pl = collections.Counter(x["file"] for x in d)
print("\nkatalogi:")
for k, n in kat.most_common(10): print(f"  {n:5d}  {k}")
print("\npliki (top 10):")
for k, n in pl.most_common(10): print(f"  {n:5d}  {k}")
if m:
    w = collections.Counter(x["metaVariables"]["single"].get(m, {}).get("text", "?") for x in d)
    print(f"\nwartości ${m}:")
    for k, n in w.most_common(15): print(f"  {n:5d}  {k}")
PY
rm -f "$J"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ast-grep` · danaco-id-0631 · plik `scripts/raport-wzorca.sh`
