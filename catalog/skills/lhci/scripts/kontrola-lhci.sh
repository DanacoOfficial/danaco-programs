#!/usr/bin/env bash
# skill: lhci
# danaco-id: danaco-id-1033
# program: lhci
# plik: scripts/kontrola-lhci.sh
# Kontrola Lighthouse CI: N przebiegów, mediana, progi (assert), raport filesystem + podsumowanie:
# kategorie, Core Web Vitals (LCP, CLS, TBT, FCP, SI), waga strony, nieudane asercje, główne okazje.
# Użycie: kontrola-lhci.sh (--dist KATALOG | --url URL [--url URL…]) [--config lighthouserc.json]
#         [--profil mobile|desktop] [--przebiegi 3] [--wyniki wyniki/lhci]
# Bez --config używa assets/lighthouserc-wzor.json. Kody: 0 progi spełnione, 1 asercje nieudane,
# 2 błąd uruchomienia/konfiguracji.
set -uo pipefail
TU="$(dirname "$(realpath "$0")")"
CONFIG="$TU/../assets/lighthouserc-wzor.json"; PROFIL=mobile; N=3; WYNIKI="wyniki/lhci"; DIST=""; URLS=()
while [ $# -gt 0 ]; do case "$1" in
  --dist) DIST="$2"; shift 2;; --url) URLS+=("$2"); shift 2;; --config) CONFIG="$2"; shift 2;;
  --profil) PROFIL="$2"; shift 2;; --przebiegi) N="$2"; shift 2;; --wyniki) WYNIKI="$2"; shift 2;;
  *) echo "nieznana opcja $1"; exit 2;; esac; done
[ -n "$DIST" ] || [ "${#URLS[@]}" -gt 0 ] || { echo "podaj --dist albo --url"; exit 2; }
ROB="$(mktemp -d -p "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}" lhci-XXXXXX)"
ARGS=(--config="$CONFIG" --collect.numberOfRuns="$N" --upload.outputDir="$(realpath -m "$WYNIKI")")
[ -n "$DIST" ] && ARGS+=(--collect.staticDistDir="$(realpath "$DIST")")
for u in "${URLS[@]}"; do ARGS+=(--collect.url="$u"); done
[ "$PROFIL" = desktop ] && ARGS+=(--collect.settings.preset=desktop)
mkdir -p "$WYNIKI"; rm -f "$WYNIKI"/*.report.* "$WYNIKI"/manifest.json 2>/dev/null
( cd "$ROB" && env -u DISPLAY nice -n 10 lhci autorun "${ARGS[@]}" ) > "$WYNIKI/lhci.log" 2>&1
KOD=$?
cp -f "$ROB/.lighthouseci/assertion-results.json" "$WYNIKI/" 2>/dev/null
python3 - "$WYNIKI" "$KOD" "$PROFIL" <<'PY'
import json, os, sys
wyn, kod, profil = sys.argv[1], int(sys.argv[2]), sys.argv[3]
try:
    man = json.load(open(f"{wyn}/manifest.json"))
except Exception:
    print(f"KONTROLA LHCI: brak manifest.json (kod lhci {kod}) – log:"); print(open(f"{wyn}/lhci.log").read()[-1500:]); sys.exit(2)
for wpis in [m for m in man if m["isRepresentativeRun"]]:
    lhr = json.load(open(wpis["jsonPath"])); a = lhr["audits"]
    kat = " ".join(f"{k}={round(v['score']*100) if v['score'] is not None else '–'}" for k, v in lhr["categories"].items())
    def w(i, j=1, f="{:.0f}"): return f.format(a[i]["numericValue"] / j) if a.get(i, {}).get("numericValue") is not None else "–"
    print(f"KONTROLA LHCI [{profil}] {wpis['url']}")
    print(f"  kategorie: {kat}")
    print(f"  LCP {w('largest-contentful-paint')} ms | CLS {w('cumulative-layout-shift', 1, '{:.3f}')} | TBT {w('total-blocking-time')} ms | "
          f"FCP {w('first-contentful-paint')} ms | SI {w('speed-index')} ms | waga {w('total-byte-weight', 1024)} KiB | żądania {len(a.get('network-requests', {}).get('details', {}).get('items', []))}")
    okazje = sorted([(v["details"].get("overallSavingsMs", 0), v["title"]) for v in a.values()
                     if v.get("details", {}).get("type") == "opportunity" and v["details"].get("overallSavingsMs", 0) > 50], reverse=True)[:5]
    for ms, t in okazje: print(f"  okazja: {t} (~{ms:.0f} ms)")
try:
    wyniki = json.load(open(f"{wyn}/assertion-results.json"))
except Exception:
    wyniki = []
zle = [r for r in wyniki if not r.get("passed")]
for r in zle:
    print(f"  [{r['level']}] {r['auditId'] if r.get('auditProperty') is None else r['auditId']+'.'+r['auditProperty']}: "
          f"{r['operator']} {r['expected']} – jest {r['actual'] if not isinstance(r['actual'], float) else round(r['actual'], 3)}")
bledy = [r for r in zle if r["level"] == "error"]
print(f"  asercje: błędy={len(bledy)} ostrzeżenia={len(zle)-len(bledy)}; raporty HTML: {wyn}/*.report.html")
sys.exit(1 if bledy or kod == 1 else (0 if kod == 0 else 2))
PY
WERDYKT=$?
rm -r "$ROB"
exit $WERDYKT

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lhci` · danaco-id-1033 · plik `scripts/kontrola-lhci.sh`
