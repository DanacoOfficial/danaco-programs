#!/usr/bin/env bash
# skill: pa11y
# danaco-id: danaco-id-1042
# program: pa11y
# plik: scripts/audyt-a11y.sh
# Audyt WCAG wielu stron: pa11y z dwoma silnikami (htmlcs + axe), widok desktop i telefon,
# wyniki JSON per strona, potem raport po polsku (scripts/raport-a11y.py: deduplikacja, priorytety,
# problemy wspólne dla szablonu, Markdown + CSV).
# Użycie: audyt-a11y.sh [--lista plik.txt | --sitemap URL | URL…] [--wyniki wyniki/a11y] [--telefon]
#                       [--standard WCAG2AA] [--prog 0] [--korzen 'main'] [--czekaj 500]
# Kody: 0 brak problemów P1/P2 ponad próg, 1 są, 3 błąd uruchomienia.
set -uo pipefail
WYNIKI="wyniki/a11y"; STANDARD="WCAG2AA"; PROG=0; TELEFON=0; KORZEN=""; CZEKAJ=0; URLS=()
while [ $# -gt 0 ]; do case "$1" in
  --lista) mapfile -t -O "${#URLS[@]}" URLS < <(grep -v '^\s*#' "$2" | grep .); shift 2;;
  --sitemap) mapfile -t -O "${#URLS[@]}" URLS < <(curl -sf "$2" | grep -oP '(?<=<loc>)[^<]+'); shift 2;;
  --wyniki) WYNIKI="$2"; shift 2;; --standard) STANDARD="$2"; shift 2;; --prog) PROG="$2"; shift 2;;
  --telefon) TELEFON=1; shift;; --korzen) KORZEN="$2"; shift 2;; --czekaj) CZEKAJ="$2"; shift 2;;
  *) URLS+=("$1"); shift;; esac; done
[ "${#URLS[@]}" -gt 0 ] || { echo "podaj adresy, --lista albo --sitemap"; exit 3; }
mkdir -p "$WYNIKI"; rm -f "$WYNIKI"/*.json
TU="$(dirname "$(realpath "$0")")"
KONF="$(mktemp -p "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}" pa11y-XXXXXX.json)"
python3 - "$KONF" "$STANDARD" "$TELEFON" "$KORZEN" "$CZEKAJ" <<'PY'
import json, sys
p, std, tel, korzen, czekaj = sys.argv[1], sys.argv[2], sys.argv[3] == "1", sys.argv[4], int(sys.argv[5])
k = {"standard": std, "runners": ["htmlcs", "axe"], "timeout": 30000, "wait": czekaj,
     "chromeLaunchConfig": {"args": ["--no-sandbox", "--disable-dev-shm-usage"]}}
if tel: k["viewport"] = {"width": 390, "height": 844, "deviceScaleFactor": 3, "isMobile": True}
if korzen: k["rootElement"] = korzen
json.dump(k, open(p, "w"))
PY
BLEDY_URUCH=0
for u in "${URLS[@]}"; do
  nazwa=$(echo "$u" | sed -E 's#^(https?|file)://##; s#[/:?&=]+#_#g; s#^[._]+##; s#_$##')
  [ "$TELEFON" = 1 ] && nazwa="$nazwa.telefon"
  env -u DISPLAY nice -n 10 pa11y --config "$KONF" --reporter json "$u" > "$WYNIKI/$nazwa.json" 2> "$WYNIKI/$nazwa.err"
  k=$?
  if [ $k -ne 0 ] && [ $k -ne 2 ]; then echo "  BŁĄD pa11y ($k) dla $u: $(head -c 200 "$WYNIKI/$nazwa.err")"; BLEDY_URUCH=$((BLEDY_URUCH+1)); rm -f "$WYNIKI/$nazwa.json"; fi
  [ -s "$WYNIKI/$nazwa.err" ] || rm -f "$WYNIKI/$nazwa.err"
done
rm -f "$KONF"
ls "$WYNIKI"/*.json >/dev/null 2>&1 || { echo "brak wyników"; exit 3; }
python3 "$TU/raport-a11y.py" "$WYNIKI"/*.json --md "$WYNIKI/raport.md" --csv "$WYNIKI/zadania.csv" --prog "$PROG"
KOD=$?
echo "  raporty: $WYNIKI/raport.md, $WYNIKI/zadania.csv, JSON per strona"
[ "$BLEDY_URUCH" -gt 0 ] && exit 3
exit $KOD

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pa11y` · danaco-id-1042 · plik `scripts/audyt-a11y.sh`
