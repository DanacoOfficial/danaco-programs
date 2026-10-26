#!/usr/bin/env bash
# skill: rabbitmq-queues
# danaco-id: danaco-id-0325
# program: rabbitmq-queues
# plik: scripts/kolejka-kworum.sh
# Zakłada trwałą kolejkę kworum w domyślnym vhoście przez API HTTP panelu (użytkownik guest, tylko 127.0.0.1)
# i publikuje do niej komunikaty. Węzeł musi mieć włączony panel (wezel-projektu.sh ... z-panelem).
# Użycie: kolejka-kworum.sh PORT_PANELU NAZWA_KOLEJKI [LICZBA_KOMUNIKATOW] ; domyślnie 3 komunikaty
port="${1:?podaj port panelu (port AMQP + 2)}"
nazwa="${2:?podaj nazwę kolejki}"
liczba="${3:-3}"
adres="http://127.0.0.1:${port}/api"
kod="$(curl -s -o /dev/null -w '%{http_code}' -u guest:guest -X PUT "${adres}/queues/%2F/${nazwa}" \
  -H 'content-type: application/json' -d '{"durable":true,"arguments":{"x-queue-type":"quorum"}}')"
echo "kolejka ${nazwa}: kod HTTP ${kod}"
if [ "$kod" != "201" ] && [ "$kod" != "204" ]; then
  echo "BŁĄD: nie udało się założyć kolejki" >&2
  exit 1
fi
for numer in $(seq 1 "$liczba"); do
  odpowiedz="$(curl -s -u guest:guest -X POST "${adres}/exchanges/%2F/amq.default/publish" -H 'content-type: application/json' \
    -d "{\"properties\":{\"delivery_mode\":2},\"routing_key\":\"${nazwa}\",\"payload\":\"komunikat ${numer}\",\"payload_encoding\":\"string\"}")"
  echo "publikacja ${numer}: ${odpowiedz}"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rabbitmq-queues` · danaco-id-0325 · plik `scripts/kolejka-kworum.sh`
