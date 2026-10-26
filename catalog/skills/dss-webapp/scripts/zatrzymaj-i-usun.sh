#!/bin/bash
# skill: dss-webapp
# danaco-id: danaco-id-0395
# program: dss-webapp
# plik: scripts/zatrzymaj-i-usun.sh
# Zatrzymuje instancję EU DSS, sprawdza zwolnienie portu i usuwa katalog instancji (1,3 GB).
# Użycie: zatrzymaj-i-usun.sh KATALOG_INSTANCJI PORT
set -u
katalog=${1:?podaj katalog instancji}
port=${2:?podaj port}
dss-webapp "$katalog" stop "$port" >/dev/null 2>&1 || true
for _ in 1 2 3 4 5 6 7 8 9 10; do
  ss -ltn | grep -q "127.0.0.1:$port " || break
  sleep 1
done
if ss -ltn | grep -q "127.0.0.1:$port "; then
  pid=$(cat "$katalog/tomcat.pid" 2>/dev/null)
  [ -n "$pid" ] && kill "$pid"
  sleep 2
fi
if ss -ltn | grep -q "127.0.0.1:$port "; then
  echo "port $port nadal zajęty; instancja nie została zatrzymana" >&2
  exit 1
fi
rm -r "$katalog"
echo "DSS zatrzymany, port $port wolny, katalog instancji usunięty"

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dss-webapp` · danaco-id-0395 · plik `scripts/zatrzymaj-i-usun.sh`
