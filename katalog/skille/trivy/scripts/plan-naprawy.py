#!/usr/bin/env python3
# skill: trivy
# danaco-id: danaco-id-0089
# program: trivy
# plik: scripts/plan-naprawy.py
"""Plan naprawy z raportu trivy JSON: jedna minimalna wersja docelowa na pakiet.

Użycie: python3 plan-naprawy.py wynik.json [--min HIGH]
Dla każdej podatności wybiera najmniejszą wersję z FixedVersion nie niższą od zainstalowanej
(najpierw z tej samej gałęzi głównej), a dla pakietu najwyższą z tych wersji.
"""
import json
import re
import sys
from collections import defaultdict

RANGI = {"UNKNOWN": 0, "LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

def klucz(w):
    return tuple(int(x) for x in re.findall(r"\d+", w.split("+")[0])) or (0,)

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    prog = sys.argv[sys.argv.index("--min") + 1] if "--min" in sys.argv else "LOW"
    d = json.load(open(sys.argv[1]))
    plan = defaultdict(lambda: {"cel": None, "cve": [], "max": "LOW", "bez_poprawki": []})
    for r in d.get("Results", []):
        for v in r.get("Vulnerabilities", []) or []:
            if RANGI.get(v["Severity"], 0) < RANGI[prog]:
                continue
            k = (r["Target"], v["PkgName"], v["InstalledVersion"])
            p = plan[k]
            if RANGI[v["Severity"]] > RANGI[p["max"]]:
                p["max"] = v["Severity"]
            fv = [x.strip() for x in (v.get("FixedVersion") or "").split(",") if x.strip()]
            inst = klucz(v["InstalledVersion"])
            wyzsze = sorted((x for x in fv if klucz(x) >= inst), key=klucz)
            if not wyzsze:
                p["bez_poprawki"].append(v["VulnerabilityID"])
                continue
            # najpierw ta sama gałąź główna (pierwsza liczba), potem dowolna wyższa
            ta_sama = [x for x in wyzsze if klucz(x)[:1] == inst[:1]]
            wybor = (ta_sama or wyzsze)[0]
            p["cve"].append(v["VulnerabilityID"])
            if p["cel"] is None or klucz(wybor) > klucz(p["cel"]):
                p["cel"] = wybor
    for (cel, pkg, inst), p in sorted(plan.items(), key=lambda kv: -RANGI[kv[1]["max"]]):
        bp = f"  bez poprawki: {','.join(p['bez_poprawki'])}" if p["bez_poprawki"] else ""
        print(f"{p['max']:8} {cel}: {pkg} {inst} -> {p['cel'] or '-'}  ({len(p['cve'])} CVE){bp}")

main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `trivy` · danaco-id-0089 · plik `scripts/plan-naprawy.py`
