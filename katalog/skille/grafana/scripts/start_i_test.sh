#!/bin/bash
# Grafana - jeden pelny cykl w piaskownicy agenta Nexusa: przygotowanie provisioning (zrodlo TestData
# + pulpit JSON), start tymczasowej instancji z baza SQLite, sprawdzenie przez API, eksport JSON
# pulpitu, zamkniecie procesu. Pomyslane jako TRESC POJEDYNCZEGO wywolania run_program.
#
# WAZNE: GF_PLUGINS_PREINSTALL_DISABLED=true jest tu celowo - bez tego Grafana probuje przy starcie
# pobrac z sieci kilkanascie wtyczek (patrz SKILL.md sekcja 3) - w piaskownicy to niepotrzebne ryzyko
# i strata czasu w oknie limit_s.
#
# Uzycie: bash start_i_test.sh [port] [sciezka-instalacji]  (port z puli zadania)
set -u
PORT="${1:-48211}"
INSTALL="${2:-/danaco/programy/serwery/grafana/program/grafana-13.2.2}"
BASE="$PWD"

rm -rf data provisioning dashboards-json grafana.ini grafana.log
mkdir -p data/log data/plugins provisioning/datasources provisioning/dashboards dashboards-json

cat > grafana.ini <<EOF
[paths]
data = $BASE/data
logs = $BASE/data/log
plugins = $BASE/data/plugins
provisioning = $BASE/provisioning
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

cat > provisioning/datasources/testdata.yaml <<'EOF'
apiVersion: 1
datasources:
  - name: TestData
    type: grafana-testdata-datasource
    access: proxy
    isDefault: true
    uid: testdata_nexus
EOF

cat > provisioning/dashboards/dashboards.yaml <<EOF
apiVersion: 1
providers:
  - name: 'nexus-provisioning'
    orgId: 1
    folder: ''
    type: file
    updateIntervalSeconds: 10
    allowUiUpdates: true
    options:
      path: $BASE/dashboards-json
EOF

cat > dashboards-json/nexus-demo.json <<'EOF'
{
  "uid": "nexus-demo-1",
  "title": "Nexus - demo TestData",
  "schemaVersion": 39,
  "version": 1,
  "panels": [
    {"id":1,"type":"timeseries","title":"Losowy ruch (random walk)",
     "gridPos":{"h":8,"w":12,"x":0,"y":0},
     "datasource":{"type":"grafana-testdata-datasource","uid":"testdata_nexus"},
     "targets":[{"scenarioId":"random_walk","refId":"A"}]},
    {"id":2,"type":"stat","title":"Wartosc chwilowa",
     "gridPos":{"h":8,"w":6,"x":12,"y":0},
     "datasource":{"type":"grafana-testdata-datasource","uid":"testdata_nexus"},
     "targets":[{"scenarioId":"random_walk","refId":"A"}]}
  ]
}
EOF

echo "Start Grafany na porcie $PORT (preinstall wtyczek wylaczony)..."
export GF_PLUGINS_PREINSTALL_DISABLED=true
grafana server --homepath "$INSTALL" --config "$BASE/grafana.ini" > grafana.log 2>&1 &
GPID=$!   # PID z $! - nigdy pgrep -f (na wspolnym serwerze trafi w cudza instancje)

OK=0
for i in $(seq 1 30); do
  sleep 1
  CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PORT/api/health" 2>/dev/null)
  if [ "$CODE" = "200" ]; then
    OK=1
    echo "Zdrowy po $i s."
    break
  fi
done
if [ "$OK" != "1" ]; then
  echo "BLAD: Grafana nie odpowiedziala na czas. Log:" >&2
  tail -60 grafana.log >&2
  exit 1
fi

echo "--- zrodla danych ---"
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/datasources"
echo
echo "--- pulpity ---"
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/search?type=dash-db"
echo
echo "--- eksport JSON pulpitu ---"
curl -s -u admin:admin "http://127.0.0.1:$PORT/api/dashboards/uid/nexus-demo-1" -o dash_export.json
python3 -c "
import json
d = json.load(open('dash_export.json'))
print('tytul:', d['dashboard']['title'])
print('liczba paneli:', len(d['dashboard']['panels']))
"

echo "Zamykanie..."
kill "$GPID" 2>/dev/null
for i in $(seq 1 10); do kill -0 "$GPID" 2>/dev/null || break; sleep 1; done
if kill -0 "$GPID" 2>/dev/null; then
  echo "OSTRZEZENIE: proces nadal dziala, wysylam SIGKILL" >&2
  kill -9 "$GPID"
fi
echo "Zatrzymano. Eksport pulpitu w dash_export.json."

rm -rf data provisioning dashboards-json grafana.ini grafana.log
