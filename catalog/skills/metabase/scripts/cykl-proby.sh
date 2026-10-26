#!/bin/bash
# skill: metabase · danaco-id: danaco-id-0151 · program: metabase · plik: scripts/cykl-proby.sh
# Jeden pełny cykl tymczasowej instancji w bieżącym katalogu: start z bazą H2, setup przez API,
# podłączenie bazy SQLite, zapytanie ad hoc, zapis karty, eksport CSV, zatrzymanie po PID i sprzątanie.
# Użycie: cykl-proby.sh [PORT]   (domyślnie 17085; wynik: wynik.csv)
set -euo pipefail
port=${1:-17085}
adres="http://127.0.0.1:$port"
export MB_JETTY_PORT=$port MB_JETTY_HOST=127.0.0.1 MB_JAVA_OPTS=${MB_JAVA_OPTS:--Xmx1200m}
export MB_DB_FILE="$PWD/metabase-app-db" MB_PLUGINS_DIR="$PWD/plugins"
export MB_ANON_TRACKING_ENABLED=false MB_CHECK_FOR_UPDATES=false MB_EMOJI_IN_LOGS=false MB_COLORIZE_LOGS=false
nice -n 10 metabase > metabase.log 2>&1 &
pid=$!
sprzatanie() {
  kill -TERM "$pid" 2>/dev/null || true
  for _ in $(seq 1 40); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
  kill -KILL "$pid" 2>/dev/null || true
  rm -rf -- plugins metabase-app-db.mv.db metabase-app-db.trace.db przyklad.sqlite haslo.txt
}
trap sprzatanie EXIT
start=$SECONDS
until curl -sf "$adres/api/health" > /dev/null; do
  kill -0 "$pid" 2>/dev/null || { tail -20 metabase.log >&2; exit 1; }
  [ $((SECONDS - start)) -lt 240 ] || { echo "brak odpowiedzi po 240 s" >&2; exit 1; }
  sleep 2
done
echo "zdrowy po $((SECONDS - start)) s"
api() { curl -sf -X "$1" "$adres$2" -H 'Content-Type: application/json' ${sesja:+-H "X-Metabase-Session: $sesja"} ${3:+-d "$3"}; }
token=$(api GET /api/session/properties | jq -r '."setup-token"')
( umask 077; python3 -c 'import secrets; print("Mb-" + secrets.token_urlsafe(18) + "9a")' > haslo.txt )
sesja=$(api POST /api/setup "$(jq -nc --arg t "$token" --rawfile h haslo.txt \
  '{token: $t, user: {first_name: "Agent", last_name: "Danaco", email: "proba@example.com", password: ($h | rtrimstr("\n"))},
    prefs: {site_name: "Proba", site_locale: "pl", allow_tracking: false}}')" | jq -r .id)
python3 -c "
import sqlite3; c = sqlite3.connect('przyklad.sqlite')
c.execute('create table sprzedaz (miasto text, kwota real)')
c.executemany('insert into sprzedaz values (?, ?)', [('Łódź', 100), ('Łódź', 50), ('Kraków', 70), ('Gdańsk', 30)]); c.commit()"
baza=$(api POST /api/database "$(jq -nc --arg p "$PWD/przyklad.sqlite" '{engine: "sqlite", name: "Przyklad", details: {db: $p}}')" | jq -r .id)
zapytanie='SELECT miasto, SUM(kwota) AS suma FROM sprzedaz GROUP BY miasto ORDER BY suma DESC'
api POST /api/dataset "$(jq -nc --argjson b "$baza" --arg q "$zapytanie" '{database: $b, type: "native", native: {query: $q}}')" \
  | jq -r '"dataset: \(.status), wierszy \(.row_count)"'
karta=$(api POST /api/card "$(jq -nc --argjson b "$baza" --arg q "$zapytanie" \
  '{name: "Suma wg miasta", display: "table", visualization_settings: {}, dataset_query: {database: $b, type: "native", native: {query: $q}}}')" | jq -r .id)
api POST "/api/card/$karta/query/csv" > wynik.csv
echo "karta=$karta, csv: $(wc -l < wynik.csv) wierszy"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `metabase` · danaco-id-0151 · plik `scripts/cykl-proby.sh`
