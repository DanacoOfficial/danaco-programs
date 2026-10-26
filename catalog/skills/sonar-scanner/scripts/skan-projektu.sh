#!/usr/bin/env bash
# skill: sonar-scanner
# danaco-id: danaco-id-0883
# program: sonar-scanner
# plik: scripts/skan-projektu.sh
# Uruchamia sonar-scanner dla katalogu projektu wobec działającego serwera SonarQube, czeka na kontrolę jakości
# i wypisuje jej status. Token czyta ze zmiennej SONAR_TOKEN (nie z wiersza poleceń, bo widać go w ps).
# Bez katalogu .git w projekcie wyłącza wykrywanie SCM (inaczej skaner ostrzega).
# Użycie: SONAR_TOKEN=... skan-projektu.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU ADRES_SERWERA
# Kody wyjścia: 0 kontrola przeszła, 3 kontrola niezaliczona, 1 błąd skanera lub serwera, 2 błąd użycia.
set -uo pipefail

projekt=${1:-}
klucz=${2:-}
adres=${3:-}
if [ ! -d "$projekt" ] || [ -z "$klucz" ] || [ -z "$adres" ] || [ -z "${SONAR_TOKEN:-}" ]; then
  echo "BŁĄD: użycie: SONAR_TOKEN=... skan-projektu.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU ADRES_SERWERA" >&2
  exit 2
fi
projekt=$(cd "$projekt" && pwd)

opcje=(-Dsonar.host.url="$adres" -Dsonar.projectKey="$klucz" -Dsonar.sources=. -Dsonar.sourceEncoding=UTF-8 -Dsonar.qualitygate.wait=true)
[ -d "$projekt/.git" ] || opcje+=(-Dsonar.scm.disabled=true)

dziennik=$(mktemp)
trap 'rm -f "$dziennik"' EXIT
(cd "$projekt" && nice -n 10 sonar-scanner "${opcje[@]}") > "$dziennik" 2>&1
kod=$?
grep -E 'QUALITY GATE STATUS|EXECUTION|ERROR' "$dziennik" | cut -c1-200 | tail -n 4
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sonar-scanner` · danaco-id-0883 · plik `scripts/skan-projektu.sh`
