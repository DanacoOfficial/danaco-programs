#!/usr/bin/env bash
# skill: codeql | danaco-id: danaco-id-0059 | program: codeql | plik: scripts/kontrola-codeql.sh
# Kontrola bezpieczenstwa: baza, analiza, SARIF, kod wyjscia wedlug wagi wynikow.
set -euo pipefail

uzycie() {
  cat >&2 <<'TEKST'
uzycie: kontrola-codeql.sh JEZYK KATALOG [--polecenie 'BUDOWA'] [--zestaw security-extended|code-scanning|security-and-quality|PLIK.qls]
        [--blokuj error|warning] [--model-packs PAKIET@WERSJA --pakiety KATALOG] [--threat-model all]
        [--sarif PLIK] [--katalog-roboczy KAT]
kody: 0 brak wynikow o wadze >= --blokuj, 1 sa takie wyniki, 3 blad uruchomienia
TEKST
  exit 3
}

[ $# -ge 2 ] || uzycie
jezyk=$1
zrodla=$2
shift 2
polecenie=""
zestaw=security-extended
blokuj=error
modele=""
pakiety=""
model_zagrozen=""
sarif=""
roboczy=""
while [ $# -gt 0 ]; do
  case $1 in
    --polecenie) polecenie=$2; shift 2 ;;
    --zestaw) zestaw=$2; shift 2 ;;
    --blokuj) blokuj=$2; shift 2 ;;
    --model-packs) modele=$2; shift 2 ;;
    --pakiety) pakiety=$2; shift 2 ;;
    --threat-model) model_zagrozen=$2; shift 2 ;;
    --sarif) sarif=$2; shift 2 ;;
    --katalog-roboczy) roboczy=$2; shift 2 ;;
    *) uzycie ;;
  esac
done

skrypty=$(cd "$(dirname "$0")" && pwd)
posprzataj=0
if [ -z "$roboczy" ]; then
  roboczy=$(mktemp -d "${TMPDIR:?TMPDIR nie ustawiony}/kontrola-codeql-XXXXXX")
  posprzataj=1
fi
mkdir -p "$roboczy"
baza="$roboczy/baza"
if [ -z "$sarif" ]; then
  sarif="$roboczy/wyniki.sarif"
  posprzataj=0
fi
# Katalog roboczy zalozony przez skrypt jest usuwany po pracy, gdy SARIF zapisano poza nim.
[ "$posprzataj" -eq 1 ] && trap '/usr/bin/rm -rf "$roboczy"' EXIT

opcje_bazy=(--language="$jezyk" --source-root="$zrodla" --threads=4 --overwrite)
[ -n "$polecenie" ] && opcje_bazy+=(--command="$polecenie")
nice -n 10 codeql database create "$baza" "${opcje_bazy[@]}" >"$roboczy/baza.log" 2>&1 \
  || { echo "kontrola-codeql: blad budowy bazy" >&2; tail -15 "$roboczy/baza.log" >&2; exit 3; }

case $zestaw in
  *.qls) cel=$zestaw ;;
  *) cel="codeql/$jezyk-queries:codeql-suites/$jezyk-$zestaw.qls" ;;
esac
opcje_analizy=(--threads=4 --format=sarif-latest --output="$sarif" --rerun)
[ -n "$model_zagrozen" ] && opcje_analizy+=(--threat-model="$model_zagrozen")
[ -n "$modele" ] && opcje_analizy+=(--model-packs="$modele" --additional-packs="$pakiety")
nice -n 10 codeql database analyze "$baza" "$cel" "${opcje_analizy[@]}" >"$roboczy/analiza.log" 2>&1 \
  || { echo "kontrola-codeql: blad analizy" >&2; tail -15 "$roboczy/analiza.log" >&2; exit 3; }

python3 -I "$skrypty/sarif-miejsca.py" "$sarif" --min-waga warning --json >"$roboczy/miejsca.json"
python3 -I - "$roboczy/miejsca.json" "$blokuj" <<'PY'
import collections
import json
import sys

miejsca = json.load(open(sys.argv[1]))
prog = {"warning": 1, "error": 2}[sys.argv[2]]
wagi = {"warning": 1, "error": 2, "recommendation": 0, "note": 0}
licznik = collections.Counter(m["waga"] for m in miejsca)
print(f"KONTROLA CODEQL: miejsca={len(miejsca)} (error {licznik['error']}, warning {licznik['warning']})")
blokujace = [m for m in miejsca if wagi.get(m["waga"], 1) >= prog]
for m in blokujace:
    print(f"  [{m['waga']}] {m['ujscie']}  {m['regula']}  zrodlo {m['zrodlo']}")
sys.exit(1 if blokujace else 0)
PY

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `codeql` · danaco-id-0059 · plik `scripts/kontrola-codeql.sh`
