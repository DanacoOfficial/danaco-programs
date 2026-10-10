#!/bin/bash
# skill: dss-webapp
# danaco-id: danaco-id-0395
# program: dss-webapp
# plik: scripts/uruchom-i-czekaj.sh
# Uruchamia instancję EU DSS i czeka, aż strona główna i listy zaufania odpowiedzą.
# Użycie: uruchom-i-czekaj.sh KATALOG_INSTANCJI PORT [LIMIT_S]
# Kod 0: aplikacja gotowa (wypisuje liczbę list zaufania TOTAL_PASSED); 1: brak odpowiedzi w limicie.
set -u
katalog=${1:?podaj katalog instancji}
port=${2:?podaj port}
limit=${3:-300}
if ss -ltn | grep -q "127.0.0.1:$port "; then
  echo "port $port jest zajęty; wybierz inny albo zatrzymaj instancję" >&2
  exit 1
fi
nice -n 10 dss-webapp "$katalog" start "$port" >/dev/null
for ((i = 0; i < limit; i += 3)); do
  kod=$(curl -s -m 3 -o /dev/null -w '%{http_code}' "http://127.0.0.1:$port/" || true)
  [ "$kod" = 200 ] && break
  sleep 3
done
if [ "$kod" != 200 ]; then
  echo "DSS nie odpowiada na porcie $port po $limit s; log: $katalog/logs/catalina.out" >&2
  exit 1
fi
listy=$(curl -s -m 30 "http://127.0.0.1:$port/tl-info" | grep -c TOTAL_PASSED || true)
echo "DSS gotowy na 127.0.0.1:$port po ${i} s; listy zaufania TOTAL_PASSED: $listy"

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dss-webapp` · danaco-id-0395 · plik `scripts/uruchom-i-czekaj.sh`
