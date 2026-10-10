---
name: rabbitmq-server
description: "rabbitmq-server (RabbitMQ 4.3.6 na Erlang/OTP 27): uruchamia broker komunikatów AMQP 0-9-1 i 1.0, MQTT i STOMP jako izolowany węzeł projektu (dane, dzienniki, wtyczki i konfiguracja w katalogu projektu, nazwa węzła @localhost, porty tylko na 127.0.0.1) z panelem i API HTTP. Używaj zawsze, gdy aplikacja potrzebuje kolejki zadań AMQP (Celery, workery), integracja wymaga RabbitMQ albo MQTT, trzeba postawić broker z panelem dla projektu, sprawdzić trwałość kolejek po restarcie albo zdiagnozować start kończący się epmd error lub erl_crash.dump. Lżejszą szynę pub/sub daje nats-server, administrację węzła rabbitmqctl, kontrole zdrowia rabbitmq-diagnostics."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0326
  program: rabbitmq-server
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-server

`rabbitmq-server` startuje węzeł brokera. Na tym serwerze nie ma stałej usługi RabbitMQ: każdy
projekt stawia własny węzeł w swoim katalogu i zatrzymuje go po pracy. Domyślne ustawienia nie
nadają się do tego — węzeł próbuje rejestrować się pod nazwą hosta, pisać do katalogu programu i
nasłuchiwać na wszystkich interfejsach — dlatego zawsze startuj go skryptem z paczki.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `rabbitmq-server` → nakładka `bin/rabbitmq-server` → `serwery/rabbitmq/program/sbin/rabbitmq-server` |
| wersja | RabbitMQ 4.3.6 (`rabbitmqctl version`), Erlang/OTP 27 |
| nakładka | ustawia `HOME` z ciasteczkiem Erlanga w katalogu konta (dom zamknięty do zapisu) i `LC_ALL=C.UTF-8` |
| start w tle | `rabbitmq-server -detached` — sam się demonizuje, porażki startu nie zgłasza |
| czas startu | ok. 10 s z panelem na obciążonym serwerze |
| klient Pythona | `pika` nie jest zainstalowana w środowiskach serwera — testuj przez API HTTP panelu |

Kiedy co innego: zdarzenia pub/sub i lekka kolejka bez Erlanga — `nats-server`; pamięć podręczna —
`valkey-server`; użytkownicy, vhosty, polityki, zatrzymanie — `rabbitmqctl`; kontrola zdrowia —
`rabbitmq-diagnostics`; wtyczki — `rabbitmq-plugins`; kolejki kworum — `rabbitmq-queues`.

## Przepisy

### Start bez izolacji kończy się błędem epmd

```bash przepis
env -u RABBITMQ_NODENAME -u RABBITMQ_BASE timeout 90 rabbitmq-server 2>&1 | grep -m1 -o 'epmd error for host [a-z-]*' || true
ls erl_crash.dump
# limit: 120
# oczekiwane: epmd error for host danaco-nexus
# oczekiwane: erl_crash.dump
```

Domyślna nazwa `rabbit@danaco-nexus` nie rozwiązuje się w epmd. Węzeł potrzebuje
`RABBITMQ_NODENAME=nazwa@localhost` oraz katalogów `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE`
w projekcie — bez nich pada z `erl_crash.dump`, a `-detached` tego nie zgłasza.

### Izolowany węzeł i jego nasłuch

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel.sh" start b05a 28682
. ./rabbit.env
rabbitmq-diagnostics -q listeners | awk -F, '{print $1}' | sort -u
curl -s -u guest:guest "$PANEL/api/overview" | jq -r '"wersja " + .rabbitmq_version'
sh "$SKILL_DIR/scripts/wezel.sh" stop
# oczekiwane: wezel b05a@localhost gotowy
# oczekiwane: Interface: 127.0.0.1
# oczekiwane: wersja 4.3.6
# oczekiwane: wezel zatrzymany
```

`wezel.sh` zapisuje `rabbit.env` (wszystkie zmienne `RABBITMQ_*` i adres panelu), konfigurację z
`assets/rabbitmq.conf` z portami AMQP, AMQP+1 (dystrybucja Erlanga), AMQP+2 (panel) na
`127.0.0.1`, włącza `rabbitmq_management` w pliku wtyczek projektu i czeka w pętli na
`check_running`. Przed każdym `rabbitmqctl` lub `rabbitmq-diagnostics` wczytaj `. ./rabbit.env`.

### Kolejka kworum: publikacja i odbiór przez API HTTP

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel.sh" start b05b 28692 > /dev/null
. ./rabbit.env
J='content-type: application/json'
curl -s -o /dev/null -w '%{http_code}\n' -u guest:guest -X PUT -H "$J" \
  -d '{"durable":true,"arguments":{"x-queue-type":"quorum"}}' "$PANEL/api/queues/%2f/zamowienia"
curl -s -u guest:guest -X POST -H "$J" -d '{"properties":{"delivery_mode":2},"routing_key":"zamowienia","payload":"ZAM-2026-0042","payload_encoding":"string"}' \
  "$PANEL/api/exchanges/%2f/amq.default/publish"; echo
curl -s -u guest:guest -X POST -H "$J" -d '{"count":1,"ackmode":"ack_requeue_false","encoding":"auto"}' \
  "$PANEL/api/queues/%2f/zamowienia/get" | jq -r '.[0].payload'
sh "$SKILL_DIR/scripts/wezel.sh" stop > /dev/null
# oczekiwane: 201
# oczekiwane: {"routed":true}
# oczekiwane: ZAM-2026-0042
```

API panelu wystarcza do sprawdzenia brokera bez biblioteki AMQP. Aplikacja łączy się protokołem
AMQP na porcie z `rabbit.env` (`amqp://UŻYTKOWNIK:HASŁO@127.0.0.1:PORT/vhost`) — użytkownika i
vhost dla niej załóż `rabbitmqctl`, bo `guest` działa tylko z localhost.

### Trwałość kolejki po restarcie węzła

```bash przepis
# limit: 400
S="$SKILL_DIR/scripts"; J='content-type: application/json'
sh "$S/wezel.sh" start b05c 28702 > /dev/null
. ./rabbit.env
curl -s -o /dev/null -u guest:guest -X PUT -H "$J" -d '{"durable":true,"arguments":{"x-queue-type":"quorum"}}' "$PANEL/api/queues/%2f/faktury"
curl -s -o /dev/null -u guest:guest -X POST -H "$J" -d '{"properties":{"delivery_mode":2},"routing_key":"faktury","payload":"FV/7/2026","payload_encoding":"string"}' "$PANEL/api/exchanges/%2f/amq.default/publish"
sh "$S/wezel.sh" stop > /dev/null
sh "$S/wezel.sh" start b05c 28702 > /dev/null
curl -s -u guest:guest -X POST -H "$J" -d '{"count":1,"ackmode":"ack_requeue_false","encoding":"auto"}' "$PANEL/api/queues/%2f/faktury/get" | jq -r '"po restarcie: " + .[0].payload'
sh "$S/wezel.sh" stop > /dev/null
# oczekiwane: po restarcie: FV/7/2026
```

Kolejka przetrwa restart, gdy jest trwała (`durable`, kolejki kworum zawsze), a komunikat ma
`delivery_mode: 2`. Dane leżą w `rabbit/mnesia` — kolejny start z tymi samymi zmiennymi je odtwarza.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `epmd error for host danaco-nexus` | brak `RABBITMQ_NODENAME=…@localhost` | `wezel.sh` albo `. ./rabbit.env` |
| `erl_crash.dump`, `failed_to_create_feature_flags_file_directory` | samo `RABBITMQ_BASE` bez `MNESIA_BASE` i `LOG_BASE` | pełny zestaw zmiennych |
| `EACCES` przy włączaniu wtyczki | plik wtyczek w katalogu programu | `RABBITMQ_ENABLED_PLUGINS_FILE` w projekcie |
| panel nie odpowiada, AMQP działa | wtyczka `rabbitmq_management` niewłączona | `rabbitmq-plugins --offline enable rabbitmq_management` przed startem |
| nasłuch na `[::]` | domyślna dystrybucja Erlanga | `distribution.listener.interface = 127.0.0.1` |
| kolizja z innym projektem | ta sama nazwa węzła albo porty | unikalna nazwa i porty powyżej 20000 |
| `-detached` wraca, a węzła nie ma | porażka startu po demonizacji | pętla `check_running` z limitem, dziennik w `rabbit/log` |
| węzeł działa po końcu sesji | brak zatrzymania | `wezel.sh stop` (`rabbitmqctl shutdown`) |

Progi alarmów w `assets/rabbitmq.conf` (`vm_memory_high_watermark.relative = 0.2`,
`disk_free_limit.absolute = 2GB`) chronią współdzielony serwer: po przekroczeniu broker
wstrzymuje wydawców zamiast zająć całą pamięć.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/wezel.sh` | `start NAZWA PORT_AMQP` stawia izolowany węzeł z panelem i plikiem `rabbit.env`; `stop` go zatrzymuje |
| `assets/rabbitmq.conf` | wzór konfiguracji węzła projektu: nasłuch na 127.0.0.1, porty, progi alarmów, dziennik do pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-server` · danaco-id-0326 · plik `SKILL.md`
