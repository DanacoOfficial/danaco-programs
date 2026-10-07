#!/usr/bin/env bash
# Bramka wydajności: sprawdza dostępność celu, uruchamia scenariusz k6 (domyślnie scripts/scenariusz.js)
# z blokadą obcych adresów, tłumaczy kod wyjścia i wypisuje podsumowanie.
# Użycie: bramka-k6.sh BAZA [--skrypt plik.js] [--wyniki KATALOG] [-e K=W …] [inne opcje k6 run]
#   np. bramka-k6.sh http://127.0.0.1:19020 -e TYP=obciazenie -e RPS=100 -e P95=200
# Kody: 0 progi spełnione, 1 progi przekroczone (k6: 99), 2 błąd skryptu (k6: 107), 3 cel nieosiągalny, 4 inny błąd k6.
set -uo pipefail
BAZA="${1:?podaj adres bazowy usługi}"; shift
SKRYPT="$(dirname "$(realpath "$0")")/scenariusz.js"; WYNIKI="wyniki"; ARGS=()
while [ $# -gt 0 ]; do case "$1" in
  --skrypt) SKRYPT="$2"; shift 2;; --wyniki) WYNIKI="$2"; shift 2;; *) ARGS+=("$1"); shift;; esac; done
mkdir -p "$WYNIKI"
KOD_HTTP=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$BAZA/" || true)
if [ "$KOD_HTTP" = "000" ]; then echo "BRAMKA K6: cel $BAZA nieosiągalny – nie uruchamiam testu"; exit 3; fi
HOST=$(python3 -c "import sys,urllib.parse as u;print(u.urlparse(sys.argv[1]).hostname)" "$BAZA")
export K6_NO_USAGE_REPORT=true
# blokada: wszystko poza celem testu (szablony i biblioteki potrafią wołać zewnętrzne serwisy)
BLOKADA=(--block-hostnames '*.grafana.com,*.k6.io,*.google-analytics.com')
case "$HOST" in 127.*|localhost) BLOKADA+=(--blacklist-ip '10.0.0.0/8,172.16.0.0/12,192.168.0.0/16');; esac
nice -n 10 k6 run --quiet --no-color "${BLOKADA[@]}" -e BAZA="$BAZA" -e WYNIK="$WYNIKI/k6" \
  --summary-export "$WYNIKI/k6-export.json" "${ARGS[@]}" "$SKRYPT" > "$WYNIKI/k6.log" 2>&1
KOD=$?
grep -v '^time=' "$WYNIKI/k6.log" | sed 's/^/  /'
grep -o 'msg="[^"]*"' "$WYNIKI/k6.log" | sed 's/^/  k6: /' | sort -u | head -5
case $KOD in
  0)   echo "BRAMKA K6: progi spełnione"; exit 0;;
  99)  echo "BRAMKA K6: PROGI PRZEKROCZONE (k6 kod 99)"; exit 1;;
  107) echo "BRAMKA K6: błąd skryptu (k6 kod 107) – zobacz $WYNIKI/k6.log"; exit 2;;
  *)   echo "BRAMKA K6: k6 zakończył się kodem $KOD – zobacz $WYNIKI/k6.log"; exit 4;;
esac
