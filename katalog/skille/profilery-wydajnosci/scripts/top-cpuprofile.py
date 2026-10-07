#!/usr/bin/env python3
"""Tabela SELF/TOTAL z pliku .cpuprofile V8 (node --cpu-prof, Chrome DevTools).
Użycie: top-cpuprofile.py PLIK.cpuprofile [--n 10]"""
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("plik"); ap.add_argument("--n", type=int, default=10)
a = ap.parse_args()
import json, sys, collections
p = json.load(open(a.plik))
wezly = {n["id"]: n for n in p["nodes"]}
rodzic = {}
for n in p["nodes"]:
    for c in n.get("children", []): rodzic[c] = n["id"]
def nazwa(n):
    f = n["callFrame"]; u = f["url"].split("/")[-1] or "(wbudowane)"
    return f"{f['functionName'] or '(anonimowa)'} {u}:{f['lineNumber']+1}"
dt = collections.Counter()
for s, d in zip(p["samples"], p["timeDeltas"]): dt[s] += d
razem = sum(dt.values()) or 1
self_c, tot_c = collections.Counter(), collections.Counter()
for nid, czas in dt.items():
    self_c[nazwa(wezly[nid])] += czas
    widziane, x = set(), nid
    while x is not None:
        nm = nazwa(wezly[x])
        if nm not in widziane: tot_c[nm] += czas; widziane.add(nm)
        x = rodzic.get(x)
print(f"czas próbkowany: {razem/1000:.0f} ms, próbek: {len(p['samples'])}")
for tyt, c in (("SELF", self_c), ("TOTAL", tot_c)):
    print(f"\n{tyt}:")
    for nm, v in [x for x in c.most_common(30) if not x[0].startswith(("(root)", "(program)"))][:a.n]:
        print(f"  {100*v/razem:5.1f}%  {nm[:100]}")
