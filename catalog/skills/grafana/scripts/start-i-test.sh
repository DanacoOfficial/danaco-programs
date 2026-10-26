#!/bin/bash
# skill: grafana
# danaco-id: danaco-id-0272
# program: grafana
# plik: scripts/start-i-test.sh
#
# Pełny cykl w katalogu bieżącym: provisioning z assets/, start tymczasowej instancji z bazą SQLite,
# sprawdzenie przez API, eksport pulpitu, zatrzymanie procesu po PID z $!.
# Użycie: start-i-test.sh [PORT] [KATALOG_INSTALACJI]

set -u
PORT="${1:-48211}"
INSTALACJA="${2:-/danaco-nexus/danaco-programs/servers/grafana/program/grafana-13.2.2}"
KATALOG_SKILLA=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
BAZA="$PWD"

rm -rf data provisioning dashboards-json grafana.ini grafana.log
mkdir -p data/log data/plugins provisioning/datasources provisioning/dashboards dashboards-json

cat > grafana.ini <<EOF
[paths]
data = $BAZA/data
logs = $BAZA/data/log
plugins = $BAZA/data/plugins
provisioning = $BAZA/provisioning
[server]
http_addr = 127.0.0.1
http_port = $PORT
[security]
admin_user = admin
admin_password = admin
[analytics]
reporting_enabled = false
check_for_updates = false
check_for_plugin_updates = false
[users]
default_language = pl-PL
[log]
mode = console
EOF

cp "$KATALOG_SKILLA/assets/testdata.yaml" provisioning/datasources/testdata.yaml
sed "s|/PODMIEN/NA/PELNA/SCIEZKE/dashboards-json|$BAZA/dashboards-json|" \
  "$KATALOG_SKILLA/assets/dashboards.yaml" > provisioning/dashboards/dashboards.yaml
cp "$KATALOG_SKILLA/assets/sklep-red.json" dashboards-json/sklep-red.json

echo "Start Grafany na porcie $PORT (preinstall wtyczek wyłączony)"
export GF_PLUGINS_PREINSTALL_DISABLED=true
grafana server --homepath "$INSTALACJA" --config "$BAZA/grafana.ini" > grafana.log 2>&1 &
PID=$!

ZDROWA=0
for sekundy in $(seq 1 30); do
  sleep 1
  KOD=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PORT/api/health" 2>/dev/null)
  if [ "$KOD" = "200" ]; then
    ZDROWA=1
    echo "Zdrowy po $sekundy s"
    break
  fi
done
if [ "$ZDROWA" != "1" ]; then
  echo "BŁĄD: Grafana nie odpowiedziała na czas. Koniec dziennika:" >&2
  tail -60 grafana.log >&2
  kill "$PID" 2>/dev/null
  exit 1
fi

echo "--- źródła danych ---"
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/datasources"
echo
echo "--- pulpity ---"
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/search?type=dash-db"
echo
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/dashboards/uid/sklep-red" -o eksport-pulpitu.json
python3 -c "
import json
pulpit = json.load(open('eksport-pulpitu.json'))['dashboard']
print('tytuł:', pulpit['title'])
print('liczba paneli:', len(pulpit['panels']))
"

echo "Zatrzymywanie"
kill "$PID" 2>/dev/null
for sekundy in $(seq 1 10); do
  kill -0 "$PID" 2>/dev/null || break
  sleep 1
done
if kill -0 "$PID" 2>/dev/null; then
  echo "OSTRZEŻENIE: proces nadal działa, wysyłam SIGKILL" >&2
  kill -9 "$PID"
fi
echo "Zatrzymano. Eksport pulpitu w eksport-pulpitu.json"

rm -rf data provisioning dashboards-json grafana.ini grafana.log

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `grafana` · danaco-id-0272 · plik `scripts/start-i-test.sh`
