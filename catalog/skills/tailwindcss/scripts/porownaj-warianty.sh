#!/usr/bin/env bash
# skill: tailwindcss
# danaco-id: danaco-id-1246
# program: tailwindcss
# plik: scripts/porownaj-warianty.sh
# Porównuje kilka wariantów tej samej sekcji (pliki HTML z bloki-ui albo własne): każdy trafia na
# stronę próbną, CSS powstaje jednym przebiegiem tailwindcss, a zrzuty i pomiary dają tabelę
# do wyboru. Opcjonalnie dołącza wyniki Lighthouse.
# Użycie: porownaj-warianty.sh [--wynik KATALOG] [--css WEJSCIE.CSS] [--lighthouse] WARIANT.html...
set -euo pipefail

wynik=porownanie
css_wejscie=""
lighthouse_wlaczony=0
warianty=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --wynik) wynik=$2; shift 2 ;;
    --css) css_wejscie=$2; shift 2 ;;
    --lighthouse) lighthouse_wlaczony=1; shift ;;
    *) warianty+=("$1"); shift ;;
  esac
done
if [ "${#warianty[@]}" -lt 2 ]; then
  echo "Podaj co najmniej dwa warianty (pliki HTML)." >&2
  exit 2
fi
katalog_skilla=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
mkdir -p "$wynik"
wynik=$(cd "$wynik" && pwd)

numer=0
for plik in "${warianty[@]}"; do
  numer=$((numer + 1))
  katalog_wariantu="$wynik/wariant-$numer"
  mkdir -p "$katalog_wariantu"
  python3 - "$plik" "$katalog_wariantu/index.html" <<'PY'
import re, sys
zrodlo = open(sys.argv[1], encoding="utf-8").read()
cialo = re.search(r"<body[^>]*>(.*)</body>", zrodlo, re.S)
sekcja = cialo.group(1) if cialo else zrodlo
sekcja = re.sub(r"<script[^>]*src=[^>]*></script>", "", sekcja)
strona = (
    '<!doctype html>\n<html lang="pl">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    '<title>Wariant</title>\n<link rel="stylesheet" href="../style.css">\n</head>\n<body>\n'
    '<main>\n' + sekcja + '\n</main>\n</body>\n</html>\n'
)
open(sys.argv[2], "w", encoding="utf-8").write(strona)
PY
done

if [ -n "$css_wejscie" ]; then
  cp "$css_wejscie" "$wynik/wejscie.css"
else
  printf '@import "tailwindcss" source(none);\n@source "./";\n' > "$wynik/wejscie.css"
fi
(cd "$wynik" && nice -n 10 timeout 120 tailwindcss -i wejscie.css -o style.css --minify 2>&1 | tail -n 1)

serwer_pid=""
if [ "$lighthouse_wlaczony" -eq 1 ]; then
  port=$((20000 + RANDOM % 20000))
  (cd "$wynik" && exec python3 -m http.server "$port" --bind 127.0.0.1 >/dev/null 2>&1) &
  serwer_pid=$!
  trap 'kill "$serwer_pid" 2>/dev/null || true' EXIT
  sleep 1
fi

printf '%-10s %7s %13s %12s %12s' "wariant" "bledy" "ostrzezenia" "min WCAG" "wysokosc375"
[ "$lighthouse_wlaczony" -eq 1 ] && printf ' %10s %10s' "LH dostep." "LH wydajn."
printf '\n'
for numer_wariantu in $(seq 1 "$numer"); do
  katalog_wariantu="$wynik/wariant-$numer_wariantu"
  nice -n 10 timeout 300 node "$katalog_skilla/scripts/zrzuty-i-pomiar.mjs" "file://$katalog_wariantu/index.html" \
    --katalog "$katalog_wariantu" --nazwa wariant --szerokosci 375,1280 --bez-fokusu --sekcja > "$katalog_wariantu/pomiar.txt" || true
  raport="$katalog_wariantu/wariant-raport.json"
  bledy=$(jq '[.szerokosci[].bledy | length] | add' "$raport")
  ostrzezenia=$(jq '[.szerokosci[].ostrzezenia | length] | add' "$raport")
  min_wcag=$(jq '[.szerokosci[].najslabszyKontrast[0].wcag] | map(select(. != null)) | min // 0' "$raport")
  wysokosc=$(jq '.szerokosci["375"].wysokoscStrony' "$raport")
  printf '%-10s %7s %13s %12s %12s' "wariant-$numer_wariantu" "$bledy" "$ostrzezenia" "$min_wcag" "$wysokosc"
  if [ "$lighthouse_wlaczony" -eq 1 ]; then
    timeout 180 lighthouse "http://127.0.0.1:$port/wariant-$numer_wariantu/index.html" --output=json --output-path="$katalog_wariantu/lighthouse.json" \
      --chrome-flags="--headless --no-sandbox" --only-categories=accessibility,performance --quiet >/dev/null 2>&1 || true
    printf ' %10s %10s' "$(jq '.categories.accessibility.score // "-"' "$katalog_wariantu/lighthouse.json")" \
      "$(jq '.categories.performance.score // "-"' "$katalog_wariantu/lighthouse.json")"
  fi
  printf '\n'
done
echo "Zrzuty i raporty: $wynik/wariant-N/ (wariant-375.png, wariant-1280.png, pomiar.txt)"

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tailwindcss` · danaco-id-1246 · plik `scripts/porownaj-warianty.sh`
