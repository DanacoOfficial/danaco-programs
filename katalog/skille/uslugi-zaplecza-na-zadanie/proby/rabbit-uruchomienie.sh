#!/bin/bash
# Wzorzec uruchomienia wezla RabbitMQ per-projekt na ns341156, z panelem
# zarzadzania dzialajacym (nie tylko surowym AMQP). Trzy zmienne PLUS jedna
# DODATKOWA (RABBITMQ_ENABLED_PLUGINS_FILE) sa niezbedne - sama trojka z
# wewnetrznego README (RABBITMQ_BASE/MNESIA_BASE/LOG_BASE/NODENAME) NIE
# wystarcza, gdy chce sie wlaczyc wtyczke PRZED pierwszym startem (--offline
# enable), patrz SKILL.md, sekcja pulapki.
set -e
KATALOG_PROJEKTU="$1"   # np. $PWD/rabbit
mkdir -p "$KATALOG_PROJEKTU"

export RABBITMQ_BASE="$KATALOG_PROJEKTU"
export RABBITMQ_MNESIA_BASE="$KATALOG_PROJEKTU/mnesia"
export RABBITMQ_LOG_BASE="$KATALOG_PROJEKTU/log"
export RABBITMQ_NODENAME="projekt@localhost"          # NIE hostname prawdziwy - patrz pulapki
export RABBITMQ_ENABLED_PLUGINS_FILE="$KATALOG_PROJEKTU/enabled_plugins"

rabbitmq-plugins --offline enable rabbitmq_management
rabbitmq-server -detached
sleep 5
rabbitmqctl status | head -5

echo "Panel zarzadzania (REST): http://127.0.0.1:15672/api/overview (guest/guest, tylko 127.0.0.1)"
echo "Zatrzymanie: rabbitmqctl stop"
