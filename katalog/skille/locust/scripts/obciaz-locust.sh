#!/usr/bin/env bash
# skill: locust
# danaco-id: danaco-id-1036
# program: locust
# plik: scripts/obciaz-locust.sh
# Uruchamia locustfile w trybie headless i zapisuje raporty CSV i HTML w katalogu wyników.
# Użycie: obciaz-locust.sh locustfile.py [--users N] [--rate R] [--czas 30s] [--host URL] [--wyniki KATALOG]
#   Bez --host skrypt startuje lokalny serwer próbny na 127.0.0.1 i zatrzymuje go po teście.
# Kod wyjścia: 0 brak błędów żądań, 1 były błędy żądań, 2 błąd użycia.
set -uo pipefail

if [ "$#" -lt 1 ] || [ ! -f "$1" ]; then
  echo "BŁĄD: podaj plik locustfile.py" >&2
  exit 2
fi

plik=$1
shift
uzytkownicy=5
tempo=5
czas=30s
host=""
wyniki=wyniki

while [ "$#" -gt 0 ]; do
  case "$1" in
    --users) uzytkownicy=$2; shift 2 ;;
    --rate) tempo=$2; shift 2 ;;
    --czas) czas=$2; shift 2 ;;
    --host) host=$2; shift 2 ;;
    --wyniki) wyniki=$2; shift 2 ;;
    *) echo "BŁĄD: nieznana opcja $1" >&2; exit 2 ;;
  esac
done

serwer=""
if [ -z "$host" ]; then
  port=$((20000 + RANDOM % 20000))
  python3 -m http.server "$port" --bind 127.0.0.1 > /dev/null 2>&1 &
  serwer=$!
  trap 'kill $serwer 2> /dev/null || true' EXIT
  host="http://127.0.0.1:$port"
  for _ in $(seq 1 40); do
    curl -sf -o /dev/null "$host/" && break
    sleep 0.2
  done
fi

mkdir -p "$wyniki"
nice -n 10 locust -f "$plik" --headless -u "$uzytkownicy" -r "$tempo" -t "$czas" -H "$host" \
  --only-summary --csv "$wyniki/locust" --html "$wyniki/report.html" --exit-code-on-error 1
exit $?

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `locust` · danaco-id-1036 · plik `scripts/obciaz-locust.sh`
