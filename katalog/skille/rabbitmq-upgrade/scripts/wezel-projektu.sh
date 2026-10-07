#!/bin/sh
# skill: rabbitmq-upgrade
# danaco-id: danaco-id-0328
# program: rabbitmq-upgrade
# plik: scripts/wezel-projektu.sh
#
# Uruchamia i zatrzymuje izolowany węzeł RabbitMQ w bieżącym katalogu (dane w ./baza).
# Użycie:
#   wezel-projektu.sh start NAZWA PORT_AMQP   tworzy rabbit.env, uruchamia węzeł NAZWA@localhost
#                                              i czeka na gotowość; porty: AMQP, AMQP+1 (rozproszenie),
#                                              AMQP+2 (panel HTTP); wszystkie tylko na 127.0.0.1
#   wezel-projektu.sh stop                     zatrzymuje węzeł z ./rabbit.env
# Po "start" wczytaj środowisko w powłoce wywołującej: . ./rabbit.env
set -eu

komenda=${1:-}

case $komenda in
  start)
    nazwa=${2:?podaj nazwę węzła}
    port_amqp=${3:?podaj port AMQP}
    port_rozproszenia=$((port_amqp + 1))
    port_http=$((port_amqp + 2))
    mkdir -p baza
    cat > rabbit.env <<EOF
export RABBITMQ_BASE=$PWD/baza
export RABBITMQ_MNESIA_BASE=$PWD/baza/mnesia
export RABBITMQ_LOG_BASE=$PWD/baza/log
export RABBITMQ_NODENAME=$nazwa@localhost
export RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/baza/enabled_plugins
export RABBITMQ_CONFIG_FILE=$PWD/baza/rabbitmq
export RABBITMQ_DIST_PORT=$port_rozproszenia
export PANEL_HTTP=http://127.0.0.1:$port_http
EOF
    cat > baza/rabbitmq.conf <<EOF
listeners.tcp.default = 127.0.0.1:$port_amqp
management.tcp.port = $port_http
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
EOF
    . ./rabbit.env
    rabbitmq-plugins --offline enable rabbitmq_management > /dev/null
    rabbitmq-server -detached
    proby=0
    until rabbitmq-diagnostics -q check_running > /dev/null 2>&1; do
      proby=$((proby + 1))
      if [ "$proby" -gt 120 ]; then
        echo "węzeł $nazwa nie wstał w 60 s; sprawdź baza/log" >&2
        exit 1
      fi
      sleep 0.5
    done
    echo "wezel-gotowy"
    ;;
  stop)
    . ./rabbit.env
    rabbitmqctl shutdown
    ;;
  *)
    echo "użycie: wezel-projektu.sh start NAZWA PORT_AMQP | stop" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-upgrade` · danaco-id-0328 · plik `scripts/wezel-projektu.sh`
