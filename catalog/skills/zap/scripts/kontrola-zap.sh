#!/usr/bin/env bash
# skill: zap
# danaco-id: danaco-id-0091
# program: zap
# plik: scripts/kontrola-zap.sh
# Uruchamia plan Automation Framework na celu lokalnym albo uzgodnionym i wypisuje tabelę alertów.
# Użycie: kontrola-zap.sh PLAN.yaml ADRES_CELU KATALOG_WYNIKÓW [--openapi URL] [--schemat PLIK] [--limit SEKUNDY]
# Podstawia ADRES_CELU, ADRES_OPENAPI, SCHEMAT_GRAPHQL i KATALOG_RAPORTU, wybiera wolny port ZAP,
# kończy się kodem planu (0 czysto, 2 powyżej warnLevel, 1 powyżej errorLevel albo błąd planu).
# Raporty i dziennik zap.log lądują w KATALOG_WYNIKÓW; tabela alertów pochodzi z zap-raport.json.
set -u
SKRYPTY=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ $# -ge 3 ] || { sed -n 6,9p "$0"; exit 64; }
PLAN=$(readlink -f "$1"); ADRES=${2%/}; WYNIKI=$(mkdir -p "$3" && cd "$3" && pwd); shift 3
OPENAPI=""; SCHEMAT=""; LIMIT=1500
while [ $# -gt 0 ]; do
  case "$1" in
    --openapi) OPENAPI=$2; shift 2 ;;
    --schemat) SCHEMAT=$(readlink -f "$2"); shift 2 ;;
    --limit) LIMIT=$2; shift 2 ;;
    *) echo "nieznana opcja: $1" >&2; exit 64 ;;
  esac
done
case "$ADRES" in
  http://127.0.0.1:*|http://localhost:*) ;;
  *) [ "${ZAP_CEL_UZGODNIONY:-}" = tak ] || { echo "cel poza 127.0.0.1: ustaw ZAP_CEL_UZGODNIONY=tak po uzyskaniu zgody" >&2; exit 65; } ;;
esac
PORT_ZAP=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
sed "s|ADRES_CELU|$ADRES|g; s|ADRES_OPENAPI|${OPENAPI:-$ADRES/openapi.json}|g; s|SCHEMAT_GRAPHQL|$SCHEMAT|g; s|KATALOG_RAPORTU|$WYNIKI|g" "$PLAN" > "$WYNIKI/plan.yaml"
rm -f "$WYNIKI"/zap-raport.*
timeout "$LIMIT" zap -cmd -port "$PORT_ZAP" -autorun "$WYNIKI/plan.yaml" > "$WYNIKI/zap.log" 2>&1
KOD=$?
echo "kod planu: $KOD"
if [ -f "$WYNIKI/zap-raport.json" ]; then
  python3 -I "$SKRYPTY/alerty.py" "$WYNIKI/zap-raport.json"
else
  echo "brak zap-raport.json; koniec dziennika:"; tail -5 "$WYNIKI/zap.log"
fi
exit $KOD

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zap` · danaco-id-0091 · plik `scripts/kontrola-zap.sh`
