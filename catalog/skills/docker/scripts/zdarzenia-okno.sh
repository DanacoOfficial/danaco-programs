#!/usr/bin/env bash
# skill: docker
# danaco-id: danaco-id-1211
# program: docker
# plik: scripts/zdarzenia-okno.sh
# Zlicza zdarzenia kontenerów z zamkniętego okna czasu (docker events --since --until), tylko odczyt.
# Demon trzyma w pamięci tylko ostatnie ok. 256 zdarzeń, więc skrypt podaje też faktyczny początek danych.
# Użycie: zdarzenia-okno.sh OD [DO] ; OD i DO jak w docker events, np. 2h, 30m, 2026-10-09T08:00:00
set -euo pipefail

od="${1:?podaj początek okna, np. 2h}"
do_czasu="${2:-0s}"

zdarzenia=$(docker events --since "$od" --until "$do_czasu" --filter type=container \
  --format '{{.Time}}|{{.Action}}|{{.Actor.Attributes.name}}|{{.Actor.Attributes.exitCode}}')

if [ -z "$zdarzenia" ]; then
  echo "zdarzeń kontenerów w oknie: 0"
  exit 0
fi

pierwszy_wiersz=${zdarzenia%%$'\n'*}
najstarsze=${pierwszy_wiersz%%|*}
echo "zdarzeń kontenerów w oknie: $(printf '%s\n' "$zdarzenia" | wc -l)"
echo "najstarsze dostępne zdarzenie (czas uniksowy): $najstarsze"
echo "zdarzeń exec (np. kontrole zdrowia): $(printf '%s\n' "$zdarzenia" | cut -d'|' -f2 | grep -c '^exec_' || true)"
echo "-- pozostałe według akcji:"
printf '%s\n' "$zdarzenia" | cut -d'|' -f2 | sed 's/:.*//' | grep -v '^exec_' | sort | uniq -c | sort -rn || true
echo "-- zakończenia (die) z kodem różnym od 0:"
printf '%s\n' "$zdarzenia" | awk -F'|' '$2 == "die" && $4 != "0" { print "  " $3 " kod=" $4 }' | sort | uniq -c
echo "-- oom i przejścia w stan unhealthy:"
printf '%s\n' "$zdarzenia" | awk -F'|' '$2 == "oom" || $2 ~ /^health_status: unhealthy/ { print "  " $2 " " $3 }' | sort | uniq -c

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `docker` · danaco-id-1211 · plik `scripts/zdarzenia-okno.sh`
