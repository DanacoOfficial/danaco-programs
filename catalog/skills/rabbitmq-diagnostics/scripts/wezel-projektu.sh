#!/usr/bin/env bash
# skill: rabbitmq-diagnostics
# danaco-id: danaco-id-0323
# program: rabbitmq-diagnostics
# plik: scripts/wezel-projektu.sh
# Uruchamia albo zatrzymuje izolowany węzeł RabbitMQ projektu: dane w KATALOG/baza, nazwa NAZWA@localhost, wszystkie porty
# tylko na 127.0.0.1 (AMQP = PORT, dystrybucja Erlanga = PORT+1, panel HTTP = PORT+2). Plik KATALOG/rabbit.env ustawia zmienne.
# Użycie: wezel-projektu.sh uruchom KATALOG PORT [NAZWA] [z-panelem] ; wezel-projektu.sh zatrzymaj KATALOG
akcja="${1:?podaj akcję: uruchom albo zatrzymaj}"
katalog="${2:?podaj katalog węzła}"
mkdir -p "$katalog/baza"
katalog="$(cd "$katalog" && pwd)"
case "$akcja" in
  uruchom)
    port="${3:?podaj port AMQP}"
    nazwa="${4:-projekt}"
    panel="${5-}"
    cat > "$katalog/baza/rabbitmq.conf" <<KONFIGURACJA
listeners.tcp.default = 127.0.0.1:${port}
management.tcp.port = $((port + 2))
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
KONFIGURACJA
    cat > "$katalog/rabbit.env" <<ZMIENNE
export RABBITMQ_BASE=${katalog}/baza RABBITMQ_MNESIA_BASE=${katalog}/baza/mnesia RABBITMQ_LOG_BASE=${katalog}/baza/log
export RABBITMQ_NODENAME=${nazwa}@localhost RABBITMQ_ENABLED_PLUGINS_FILE=${katalog}/baza/enabled_plugins
export RABBITMQ_CONFIG_FILE=${katalog}/baza/rabbitmq RABBITMQ_DIST_PORT=$((port + 1))
ZMIENNE
    . "$katalog/rabbit.env"
    if [ "$panel" = "z-panelem" ]; then
      rabbitmq-plugins --offline enable rabbitmq_management > /dev/null
    fi
    rabbitmq-server -detached
    for _ in $(seq 1 120); do
      if rabbitmq-diagnostics -q -t 5 check_running > /dev/null 2>&1; then
        echo "węzeł ${nazwa}@localhost gotowy (AMQP ${port}, dystrybucja $((port + 1)), panel $((port + 2)))"
        exit 0
      fi
      sleep 0.5
    done
    echo "BŁĄD: węzeł nie wstał; sprawdź ${katalog}/baza/log" >&2
    exit 1
    ;;
  zatrzymaj)
    [ -r "$katalog/rabbit.env" ] || { echo "BŁĄD: brak $katalog/rabbit.env" >&2; exit 1; }
    . "$katalog/rabbit.env"
    rabbitmqctl -q shutdown
    echo "węzeł zatrzymany"
    ;;
  *)
    echo "BŁĄD: nieznana akcja ${akcja}" >&2
    exit 2
    ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `scripts/wezel-projektu.sh`
