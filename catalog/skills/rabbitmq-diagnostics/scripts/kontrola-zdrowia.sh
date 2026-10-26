#!/usr/bin/env bash
# skill: rabbitmq-diagnostics
# danaco-id: danaco-id-0323
# program: rabbitmq-diagnostics
# plik: scripts/kontrola-zdrowia.sh
# Kontrola zdrowia węzła RabbitMQ: check_running i check_alarms z krótkim limitem czasu, opcjonalnie z oczekiwaniem na start.
# Użycie: kontrola-zdrowia.sh WĘZEŁ [SEKUNDY_OCZEKIWANIA] ; WĘZEŁ w postaci nazwa@localhost ; kod 0 = zdrowy, 1 = niezdrowy
wezel="${1:?podaj węzeł, np. projekt@localhost}"
czekaj="${2:-0}"
limit=5
koniec=$((SECONDS + czekaj))
while true; do
  if rabbitmq-diagnostics -q -n "$wezel" -t "$limit" check_running > /dev/null 2>&1; then
    break
  fi
  if [ "$SECONDS" -ge "$koniec" ]; then
    echo "niezdrowy: węzeł ${wezel} nie działa albo nie dokończył startu"
    exit 1
  fi
  sleep 0.5
done
if rabbitmq-diagnostics -q -n "$wezel" -t "$limit" check_alarms > /dev/null 2>&1; then
  echo "zdrowy: ${wezel} działa, brak alarmów"
else
  echo "niezdrowy: ${wezel} działa, ale są alarmy (rabbitmq-diagnostics alarms)"
  exit 1
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `scripts/kontrola-zdrowia.sh`
