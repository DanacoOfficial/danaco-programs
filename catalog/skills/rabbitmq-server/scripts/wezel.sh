#!/bin/sh
# skill: rabbitmq-server
# danaco-id: danaco-id-0326
# program: rabbitmq-server
# plik: scripts/wezel.sh
# Izolowany węzeł RabbitMQ w bieżącym katalogu: dane, dzienniki, plik wtyczek i konfiguracja w ./rabbit,
# nazwa węzła NAZWA@localhost, porty AMQP, AMQP+1 (dystrybucja Erlanga), AMQP+2 (panel HTTP) na 127.0.0.1.
# Użycie: wezel.sh start NAZWA PORT_AMQP | stop
# Po starcie: . ./rabbit.env ustawia te same zmienne dla rabbitmqctl i rabbitmq-diagnostics.
set -eu
ASSETS="$(cd "$(dirname "$0")/../assets" && pwd)"
case "${1:-}" in
  start)
    nazwa="${2:?podaj nazwę węzła}"
    amqp="${3:?podaj port AMQP}"
    mkdir -p rabbit
    cat > rabbit.env <<KONIEC
export RABBITMQ_BASE=$PWD/rabbit
export RABBITMQ_MNESIA_BASE=$PWD/rabbit/mnesia
export RABBITMQ_LOG_BASE=$PWD/rabbit/log
export RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins
export RABBITMQ_CONFIG_FILE=$PWD/rabbit/rabbitmq
export RABBITMQ_NODENAME=$nazwa@localhost
export RABBITMQ_DIST_PORT=$((amqp + 1))
export PANEL=http://127.0.0.1:$((amqp + 2))
KONIEC
    sed -e "s/PORT_AMQP/$amqp/" -e "s/PORT_PANEL/$((amqp + 2))/" "$ASSETS/rabbitmq.conf" > rabbit/rabbitmq.conf
    . ./rabbit.env
    rabbitmq-plugins --offline enable rabbitmq_management > /dev/null
    rabbitmq-server -detached
    proby=0
    until rabbitmq-diagnostics -q -t 2 check_running > /dev/null 2>&1; do
      proby=$((proby + 1))
      if [ "$proby" -gt 40 ]; then
        echo "węzeł $nazwa nie wstał w ok. 2 min; dziennik: rabbit/log" >&2
        exit 1
      fi
      sleep 0.5
    done
    echo "wezel $nazwa@localhost gotowy, AMQP 127.0.0.1:$amqp, panel $PANEL"
    ;;
  stop)
    . ./rabbit.env
    rabbitmqctl -q shutdown
    echo "wezel zatrzymany"
    ;;
  *)
    echo "użycie: wezel.sh start NAZWA PORT_AMQP | stop" >&2
    exit 2
    ;;
esac
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-server` · danaco-id-0326 · plik `scripts/wezel.sh`
