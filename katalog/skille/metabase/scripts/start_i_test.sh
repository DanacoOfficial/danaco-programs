#!/bin/bash
# Metabase - jeden pelny cykl w piaskownicy agenta Nexusa: start tymczasowej instancji z baza H2,
# dokonczenie konfiguracji przez API, podlaczenie malej bazy SQLite, zapytanie, eksport CSV,
# zamkniecie procesu. Pomyslane jako TRESC POJEDYNCZEGO wywolania run_program (jeden proces,
# poczatek i koniec w tym samym skrypcie) - bez flock/nice/ionice, bo to konwencja wspoldzielonej
# maszyny testowej autorow skilli, nie piaskownicy produkcyjnej.
#
# Uzycie: bash start_i_test.sh [port]
set -u
PORT="${1:-17085}"

rm -f metabase.log metabase-app-db.mv.db metabase-app-db.trace.db przyklad.sqlite wynik.csv
rm -rf plugins

export MB_JETTY_PORT="$PORT"
export MB_JETTY_HOST=127.0.0.1
export MB_JAVA_OPTS="-Xmx1200m"
export MB_DB_FILE="$PWD/metabase-app-db"
export MB_ANON_TRACKING_ENABLED=false
export MB_CHECK_FOR_UPDATES=false
export MB_EMOJI_IN_LOGS=false
export MB_COLORIZE_LOGS=false

echo "Start Metabase na porcie $PORT..."
metabase > metabase.log 2>&1 &
MB_START_PID=$!

OK=0
for i in $(seq 1 60); do
  sleep 3
  CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:$PORT/api/health" 2>/dev/null)
  if [ "$CODE" = "200" ]; then
    OK=1
    echo "Zdrowy po $((i*3)) s (najwyzej)."
    break
  fi
done
if [ "$OK" != "1" ]; then
  echo "BLAD: Metabase nie odpowiedzial na czas. Log:" >&2
  tail -60 metabase.log >&2
  exit 1
fi

TOKEN=$(curl -s "http://127.0.0.1:$PORT/api/session/properties" \
  | python3 -c "import json,sys;print(json.load(sys.stdin).get('setup-token') or '')")

if [ -z "$TOKEN" ]; then
  echo "BLAD: brak setup-token (instancja moze byc juz skonfigurowana)." >&2
  exit 1
fi

SETUP_RESP=$(curl -s -X POST "http://127.0.0.1:$PORT/api/setup" \
  -H "Content-Type: application/json" \
  -d "{\"token\":\"$TOKEN\",\"user\":{\"first_name\":\"Nexus\",\"last_name\":\"Agent\",
       \"email\":\"nexus-agent@example.com\",\"password\":\"NexusProba-2026!\"},
       \"prefs\":{\"site_name\":\"Nexus\",\"site_locale\":\"pl\",\"allow_tracking\":false}}")
SESSION=$(echo "$SETUP_RESP" | python3 -c "import json,sys;print(json.load(sys.stdin).get('id') or '')")

if [ -z "$SESSION" ]; then
  echo "BLAD setupu: $SETUP_RESP" >&2
  exit 1
fi
echo "Setup OK (sesja uzyskana, ${#SESSION} znakow)"

sqlite3 przyklad.sqlite "CREATE TABLE sprzedaz (produkt TEXT, kwota REAL, data TEXT);
INSERT INTO sprzedaz VALUES
 ('Pakiet Start',199.0,'2026-09-01'),
 ('Pakiet Pro',499.0,'2026-09-05'),
 ('Pakiet Enterprise',1499.0,'2026-09-12');"

DB_RESP=$(curl -s -X POST "http://127.0.0.1:$PORT/api/database" \
  -H "Content-Type: application/json" -H "X-Metabase-Session: $SESSION" \
  -d "{\"engine\":\"sqlite\",\"name\":\"Przyklad sprzedazy\",\"details\":{\"db\":\"$PWD/przyklad.sqlite\"}}")
DBID=$(echo "$DB_RESP" | python3 -c "import json,sys;print(json.load(sys.stdin).get('id') or '')")
echo "Baza dodana, id=$DBID"

QUERY='SELECT produkt, COUNT(*) AS liczba, SUM(kwota) AS suma FROM sprzedaz GROUP BY produkt ORDER BY suma DESC'

CARD_RESP=$(curl -s -X POST "http://127.0.0.1:$PORT/api/card" \
  -H "Content-Type: application/json" -H "X-Metabase-Session: $SESSION" \
  -d "{\"name\":\"Sprzedaz wg produktu\",\"display\":\"table\",\"visualization_settings\":{},
       \"dataset_query\":{\"database\":$DBID,\"type\":\"native\",\"native\":{\"query\":\"$QUERY\"}}}")
CARDID=$(echo "$CARD_RESP" | python3 -c "import json,sys;print(json.load(sys.stdin).get('id') or '')")
echo "Karta utworzona, id=$CARDID"

curl -s -X POST "http://127.0.0.1:$PORT/api/card/$CARDID/query/csv" \
  -H "X-Metabase-Session: $SESSION" -o wynik.csv
echo "--- wynik.csv ---"
cat wynik.csv

echo "Zamykanie..."
# Zatrzymanie WYŁĄCZNIE własnej instancji: PID z uruchomienia (nakładka robi exec java, więc $! to JVM).
# Nie używaj pgrep/pkill -f metabase.jar — trafi w cudze instancje i we własną powłokę.
if kill -0 "$MB_START_PID" 2>/dev/null; then
  kill "$MB_START_PID"
  for i in $(seq 1 20); do kill -0 "$MB_START_PID" 2>/dev/null || break; sleep 0.5; done
  if kill -0 "$MB_START_PID" 2>/dev/null; then
    echo "OSTRZEZENIE: proces nadal dziala, wysylam SIGKILL" >&2
    kill -9 "$MB_START_PID"
  fi
fi
echo "Zatrzymano. Wynik zapytania w wynik.csv."

# Sprzatanie duzych plikow pomocniczych, zeby nie trafily do wynikow zadania niepotrzebnie:
rm -rf plugins metabase-app-db.mv.db metabase-app-db.trace.db przyklad.sqlite metabase.log
