#!/usr/bin/env bash
# skill: sonarqube
# danaco-id: danaco-id-0884
# program: sonarqube
# plik: scripts/cykl-analizy.sh
# Pełny cykl analizy w jednym skrypcie: start tymczasowej instancji SonarQube, czekanie na gotowość, token,
# analiza sonar-scannerem z kontrolą jakości, odczyt metryk przez API i zatrzymanie z posprzątaniem.
# Użycie: cykl-analizy.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU [POLECENIE_ZMIANY]
# POLECENIE_ZMIANY (opcjonalne) wykonuje się w katalogu projektu po pierwszej analizie, po czym następuje druga
# analiza na tej samej instancji; służy do pokazania kontroli nowego kodu w projekcie z historią git.
# Cały cykl trwa około minuty i zajmuje kilka GB pamięci; instancja słucha tylko na 127.0.0.1.
# Kody wyjścia: 0 kontrola przeszła, 3 kontrola niezaliczona, 1 błąd uruchomienia, 2 błąd użycia.
set -uo pipefail

projekt=${1:-}
klucz=${2:-}
zmiana=${3:-}
if [ ! -d "$projekt" ] || [ -z "$klucz" ]; then
  echo "BŁĄD: użycie: cykl-analizy.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU" >&2
  exit 2
fi
projekt=$(cd "$projekt" && pwd)

wolny_port() {
  python3 -I -c 'import socket; s = socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'
}
zapytanie() {
  python3 -I - "$@" <<'PY'
import base64, sys, urllib.request
adres, uzytkownik, haslo = sys.argv[1], sys.argv[2], sys.argv[3]
dane = sys.argv[4].encode() if len(sys.argv) > 4 else None
zadanie = urllib.request.Request(adres, data=dane)
zadanie.add_header("Authorization", "Basic " + base64.b64encode(f"{uzytkownik}:{haslo}".encode()).decode())
print(urllib.request.urlopen(zadanie, timeout=10).read().decode())
PY
}

instancja=$(mktemp -d)
port=$(wolny_port)
instancja_pid=""
trap '[ -n "$instancja_pid" ] && kill "$instancja_pid" 2>/dev/null; [ -n "$instancja_pid" ] && wait "$instancja_pid" 2>/dev/null; sleep 2; rm -r "$instancja"' EXIT

nice -n 10 sonarqube "$instancja/sq" "$port" > "$instancja/start.log" 2>&1 &
instancja_pid=$!
adres="http://127.0.0.1:$port"
gotowy=0
for _ in $(seq 1 180); do
  if zapytanie "$adres/api/system/status" x x 2> /dev/null | grep -q '"status":"UP"'; then gotowy=1; break; fi
  kill -0 "$instancja_pid" 2> /dev/null || { echo "BŁĄD: instancja zakończyła się przed startem" >&2; tail -n 10 "$instancja/start.log" >&2; exit 1; }
  sleep 1
done
[ "$gotowy" -eq 1 ] || { echo "BŁĄD: instancja nie osiągnęła stanu UP w 180 s" >&2; exit 1; }
echo "instancja: UP"

token=$(zapytanie "$adres/api/user_tokens/generate" admin admin "name=cykl" | python3 -I -c 'import json, sys; print(json.load(sys.stdin)["token"])')
echo "token: długość ${#token}"

analiza() {
  local opcje=(-Dsonar.host.url="$adres" -Dsonar.projectKey="$klucz" -Dsonar.sources=. -Dsonar.qualitygate.wait=true)
  [ -d "$projekt/.git" ] || opcje+=(-Dsonar.scm.disabled=true)
  (cd "$projekt" && SONAR_TOKEN=$token nice -n 10 sonar-scanner "${opcje[@]}") > "$instancja/skan.log" 2>&1
  kod_skanu=$?
  grep -E 'QUALITY GATE STATUS|EXECUTION' "$instancja/skan.log" | tail -n 2 | cut -c1-80
}
echo "analiza 1:"
analiza
if [ -n "$zmiana" ]; then
  (cd "$projekt" && bash -c "$zmiana") || { echo "BŁĄD: polecenie zmiany nie powiodło się" >&2; exit 1; }
  echo "analiza 2:"
  analiza
fi

zapytanie "$adres/api/measures/component?component=$klucz&metricKeys=ncloc,bugs,vulnerabilities,code_smells" "$token" "" \
  | python3 -I -c 'import json, sys; [print("metryka", m["metric"], m["value"]) for m in json.load(sys.stdin)["component"]["measures"]]'
exit "$kod_skanu"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sonarqube` · danaco-id-0884 · plik `scripts/cykl-analizy.sh`
