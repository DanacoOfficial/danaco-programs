#!/usr/bin/env bash
# skill: semgrep
# danaco-id: danaco-id-0086
# program: semgrep
# plik: scripts/kontrola-sast.sh
# Kontrola SAST (semgrep, lokalne reguły, offline): sam dobiera zestawy reguł do języków i frameworków
# wykrytych w katalogu, dokłada generic/secrets i reguły własne Danaco, skanuje także pliki
# nieśledzone przez git, scala trafienia wielu reguł w tej samej linii, wypisuje podsumowanie.
# Użycie: kontrola-sast.sh KATALOG [--blokuj ERROR|WARNING|INFO] [--wlasne KATALOG_REGUŁ|--bez-wlasnych]
#                        [--wyklucz-reguly a,b] [--baseline REF_GIT] [--sarif plik.sarif] [--wyniki wyniki/semgrep] [--pokaz]
#   --wyklucz-reguly a,b: usuń z wyniku (JSON, SARIF, kod wyjścia) reguły o tych sufiksach identyfikatora (strojenie po pomiarze: references/falszywe-trafienia.md)
#   --baseline REF: tylko NOWE trafienia względem rewizji (tryb PR; wymaga repozytorium git)
#   --pokaz: wypisz zestawy reguł i zakończ
# Kody: 0 brak trafień o wadze >= --blokuj (domyślnie ERROR), 1 są, 3 błąd uruchomienia.
set -uo pipefail
KAT="${1:?podaj katalog}"; shift
R=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/reguly
TU="$(dirname "$(realpath "$0")")"
BLOKUJ=ERROR; WLASNE="$TU/../assets/reguly-danaco"; BASE=""; WYKLR=""; SARIF=""; WYN="wyniki/semgrep"; POKAZ=0
while [ $# -gt 0 ]; do case "$1" in
  --blokuj) BLOKUJ="$2"; shift 2;; --wlasne) WLASNE="$2"; shift 2;; --bez-wlasnych) WLASNE=""; shift;;
  --baseline) BASE="$2"; shift 2;; --sarif) SARIF="$2"; shift 2;; --wyniki) WYN="$2"; shift 2;;
  --wyklucz-reguly) WYKLR="$2"; shift 2;; --pokaz) POKAZ=1; shift;; *) echo "nieznana opcja $1"; exit 3;; esac; done
[ -d "$KAT" ] || { echo "brak katalogu $KAT"; exit 3; }
WYKL=(--exclude node_modules --exclude .venv --exclude venv --exclude dist --exclude build --exclude vendor --exclude '*.min.js')
ma() { find "$KAT" \( -name node_modules -o -name .venv -o -name venv -o -name vendor -o -name .git -o -name dist \) -prune -o -type f \( "$@" \) -print -quit | grep -q .; }
zawiera() { grep -rqsE --include="$1" "$2" "$KAT" --exclude-dir=node_modules --exclude-dir=.venv --exclude-dir=vendor; }
CFG=("$R/generic/secrets")
if ma -name '*.py'; then CFG+=("$R/python/lang" "$R/python/requests" "$R/python/jwt" "$R/python/cryptography")
  zawiera '*.py' '^\s*(from|import) flask' && CFG+=("$R/python/flask" "$R/python/jinja2")
  zawiera '*.py' '^\s*(from|import) django' && CFG+=("$R/python/django")
  zawiera '*.py' '^\s*(from|import) fastapi' && CFG+=("$R/python/fastapi")
  zawiera '*.py' '^\s*(from|import) sqlalchemy' && CFG+=("$R/python/sqlalchemy"); fi
if ma -name '*.js' -o -name '*.mjs' -o -name '*.cjs' -o -name '*.jsx'; then CFG+=("$R/javascript/lang" "$R/javascript/browser")
  zawiera '*.js' "require\(['\"]express|from ['\"]express" && CFG+=("$R/javascript/express"); fi
if ma -name '*.ts' -o -name '*.tsx'; then CFG+=("$R/typescript/lang" "$R/javascript/lang")
  zawiera '*.ts' "from ['\"]express|require\(['\"]express" && CFG+=("$R/javascript/express")
  ma -name '*.tsx' -o -name '*.jsx' && CFG+=("$R/typescript/react"); fi
ma -name '*.php' && CFG+=("$R/php/lang") && { zawiera '*.php' 'Illuminate\\' && CFG+=("$R/php/laravel"); zawiera '*.php' 'Symfony\\' && CFG+=("$R/php/symfony"); true; }
ma -name '*.go' && CFG+=("$R/go/lang")
ma -name '*.java' && CFG+=("$R/java/lang") && { zawiera '*.java' 'org\.springframework' && CFG+=("$R/java/spring"); true; }
ma -name '*.rb' && CFG+=("$R/ruby/lang")
ma -name '*.rs' && CFG+=("$R/rust/lang")
ma -name '*.cs' && CFG+=("$R/csharp/lang")
ma -name '*.sh' -o -name '*.bash' && CFG+=("$R/bash/lang")
ma -name 'Dockerfile*' -o -name '*.dockerfile' && CFG+=("$R/dockerfile/security" "$R/dockerfile/correctness")
ma -name '*.tf' && CFG+=("$R/terraform/lang")
ma -name '*.html' && CFG+=("$R/html/security")
[ -n "$WLASNE" ] && [ -d "$WLASNE" ] && CFG+=("$WLASNE")
if [ "$POKAZ" = 1 ]; then printf '%s\n' "${CFG[@]}"; exit 0; fi
mkdir -p "$WYN"; WYN="$(realpath "$WYN")"
ARGS=(scan --metrics off --json -o "$WYN/semgrep.json" --timeout 30 --jobs 4 "${WYKL[@]}")
for c in "${CFG[@]}"; do ARGS+=(--config "$c"); done
[ -n "$SARIF" ] && ARGS+=(--sarif-output="$SARIF")
if [ -n "$BASE" ]; then ARGS+=(--baseline-commit "$BASE"); else ARGS+=(--no-git-ignore); fi
( cd "$KAT" && nice -n 10 semgrep "${ARGS[@]}" . ) > "$WYN/semgrep.log" 2>&1
KOD=$?
[ "$KOD" -le 1 ] || { echo "BŁĄD semgrep (kod $KOD):"; grep -vE '^\s*$' "$WYN/semgrep.log" | tail -8; exit 3; }
WYKLR="$WYKLR" SARIF="$SARIF" python3 - "$WYN/semgrep.json" "$BLOKUJ" "${#CFG[@]}" <<'PY'
import json, sys, collections
plik, blokuj, nzest = sys.argv[1], sys.argv[2], sys.argv[3]
WAGA = {"INFO": 0, "WARNING": 1, "ERROR": 2}
import os
d = json.load(open(plik))
wykl = {r for r in os.environ.get("WYKLR", "").split(",") if r}
if wykl:
    d["results"] = [r for r in d["results"] if r["check_id"].split(".")[-1] not in wykl]
    json.dump(d, open(plik, "w"))
    sarif = os.environ.get("SARIF")
    if sarif and os.path.exists(sarif):
        sa = json.load(open(sarif))
        for run in sa["runs"]:
            run["results"] = [x for x in run["results"] if x["ruleId"].split(".")[-1] not in wykl]
            run["tool"]["driver"]["rules"] = [x for x in run["tool"]["driver"]["rules"] if x["id"].split(".")[-1] not in wykl]
        json.dump(sa, open(sarif, "w"))
miejsca = collections.OrderedDict()
for r in sorted(d["results"], key=lambda r: (r["path"], r["start"]["line"])):
    k = (r["path"], r["start"]["line"])
    m = miejsca.setdefault(k, {"waga": "INFO", "reguly": [], "cwe": set(), "msg": r["extra"]["message"]})
    if WAGA[r["extra"]["severity"]] > WAGA[m["waga"]]: m["waga"] = r["extra"]["severity"]; m["msg"] = r["extra"]["message"]
    m["reguly"].append(r["check_id"].split(".")[-1])
    m["cwe"].update(c.split(":")[0] for c in r["extra"].get("metadata", {}).get("cwe", []))
licz = collections.Counter(m["waga"] for m in miejsca.values())
print(f"KONTROLA SAST: zestawy reguł={nzest} plików={len(d['paths']['scanned'])} trafienia={len(d['results'])} "
      f"miejsca={len(miejsca)} (ERROR {licz['ERROR']}, WARNING {licz['WARNING']}, INFO {licz['INFO']}) błędy_parsowania={len(d['errors'])}")
for (p, l), m in miejsca.items():
    print(f"  [{m['waga']:<7}] {p}:{l}  {', '.join(sorted(m['cwe'])) or '-'}  {' | '.join(dict.fromkeys(m['reguly']))[:110]}")
    print(f"            {m['msg'].strip().splitlines()[0][:150]}")
for e in d["errors"][:5]:
    print(f"  [błąd] {e.get('type')}: {str(e.get('message'))[:150]}")
sys.exit(1 if any(WAGA[m["waga"]] >= WAGA[blokuj] for m in miejsca.values()) else 0)
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `semgrep` · danaco-id-0086 · plik `scripts/kontrola-sast.sh`
