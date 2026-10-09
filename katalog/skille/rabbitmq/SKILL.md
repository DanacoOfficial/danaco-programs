---
name: rabbitmq
description: "RabbitMQ 4.3.6 (generic-unix, Erlang/OTP 27) na serwerze Danaco – broker AMQP 0-9-1/1.0, MQTT, STOMP uruchamiany per projekt w katalogu projektu (rabbitmq-server -detached z RABBITMQ_MNESIA_BASE/LOG_BASE/NODENAME, porty tylko na 127.0.0.1) i jego polecenia administracyjne: rabbitmqctl (vhosty, użytkownicy, uprawnienia, kolejki, polityki), rabbitmq-diagnostics (ping, kontrole zdrowia, nasłuch, pamięć), rabbitmq-plugins (panel i API zarządzania), rabbitmq-queues (kolejki kworum), rabbitmq-streams, rabbitmq-upgrade. Sprawdzone przepisy: izolowany węzeł z panelem na własnych portach, użytkownik z hasłem z pliku (bez ekranu), kolejka kworum, publikacja i odbiór przez HTTP API oraz klientem pika (potwierdzenia, ack), polityki limitów i DLX, wyjście JSON, zatrzymanie. Użyj, gdy aplikacja projektu potrzebuje kolejki zadań AMQP, trzeba założyć użytkownika i vhost, zdiagnozować kolejkę lub włączyć wtyczkę. Lżejsza szyna pub/sub – nats-server; kolejka w bazie – PostgreSQL (SKIP LOCKED)."
license: "RabbitMQ – Mozilla Public License 2.0 (serwer) i Apache 2.0/MPL (klienci); Erlang/OTP – Apache 2.0; pika – BSD. Bez ograniczeń użycia komercyjnego."
---

# rabbitmq – polecenia administracyjne brokera

## 1. Do czego służy i kiedy sięgać

Sześć poleceń w `/danaco-nexus/danaco-programs/bin/` (nakładki na `/danaco-nexus/danaco-programs/serwery/rabbitmq/program/sbin/`) łączy się z węzłem RabbitMQ przez Erlang (nazwa węzła i ciasteczko). Start i zatrzymanie brokera (`rabbitmq-server -detached`, izolacja zmiennymi `RABBITMQ_BASE`, `RABBITMQ_NODENAME`, `RABBITMQ_ENABLED_PLUGINS_FILE`) opisuje `uslugi-zaplecza-na-zadanie`; ten skill dotyczy poleceń do już działającego węzła.

| Polecenie | Zakres | Typowe podpolecenia |
|---|---|---|
| `rabbitmqctl` | węzeł i wszystko, co w nim jest | `status`, `list_users`, `add_user`, `set_permissions`, `list_vhosts`, `add_vhost`, `list_queues`, `list_connections`, `list_consumers`, `set_policy`, `purge_queue`, `delete_queue`, `environment`, `report`, `stop_app`, `start_app`, `stop`, `shutdown`, `version` |
| `rabbitmq-diagnostics` | diagnostyka i kontrole zdrowia (tylko odczyt) | `ping`, `status`, `is_running`, `check_running`, `alarms`, `check_alarms`, `listeners`, `memory_breakdown`, `server_version`, `maybe_stuck`, `environment` |
| `rabbitmq-plugins` | wtyczki | `list`, `enable`, `disable`, `set`, `is_enabled`, `directories` |
| `rabbitmq-queues` | kolejki replikowane (kworum) | `quorum_status`, `stream_status`, `peek`, `grow`, `shrink`, `add_member`, `delete_member`, `transfer_leadership`, `rebalance`, `reclaim_quorum_memory` |
| `rabbitmq-streams` | strumienie | `stream_status`, `coordinator_status`, `add_replica`, `delete_replica`, `restart_stream`, `transfer_leadership`, `grow`, `shrink` |
| `rabbitmq-upgrade` | aktualizacja węzła | `drain`, `revive`, `await_online_quorum_plus_one`, `post_upgrade`, `has_reached_target_cluster_size` |

Wszystkie przyjmują wspólne opcje: `--node WĘZEŁ`, `--timeout SEKUNDY`, `--longnames`, `--quiet`. Pomoc: `POLECENIE help` (lista) i `POLECENIE help PODPOLECENIE` (opcje).

## 2. Polecenia bez zmiany stanu (bezpieczne)

- `rabbitmqctl version` i `rabbitmq-diagnostics version` – wersja narzędzi (próba: `4.3.6`), działają bez węzła.
- `rabbitmq-diagnostics ping`, `status`, `is_running`, `listeners`, `alarms` – stan działającego węzła; `check_running` i `check_alarms` kończą się kodem różnym od zera, gdy węzeł nie działa lub są alarmy (nadają się do bramek).
- `rabbitmqctl list_queues name messages consumers`, `list_vhosts`, `list_users`, `list_connections`, `list_bindings`, `list_exchanges` – odczyt.
- `rabbitmq-queues quorum_status NAZWA`, `rabbitmq-streams stream_status NAZWA`, `rabbitmq-plugins list`, `directories` – odczyt.

Próba bez działającego węzła: `rabbitmqctl status` z nazwą węzła, którego nie ma, kończy się komunikatem „unable to perform an operation on node … Target node is not running” wraz z listą typowych przyczyn (węzeł niedostępny, niezgodne ciasteczko Erlanga, węzeł wyłączony) – to poprawny wynik diagnostyczny, nie awaria narzędzia.

## 3. Polecenia zmieniające stan – tylko dla własnego, izolowanego węzła

`add_user`, `add_vhost`, `set_permissions`, `set_policy`, `purge_queue`, `delete_queue`, `stop_app`, `stop`, `shutdown`, `reset`, `force_reset`, `rabbitmq-plugins enable|disable|set`, `rabbitmq-queues grow|shrink|rebalance`, `rabbitmq-streams restart_stream` i `rabbitmq-upgrade drain` zmieniają broker albo przerywają obsługę klientów. Nie uruchamia się ich na węźle, którego nie założył sam wykonujący zadanie, a `reset` i `force_reset` kasują wszystkie dane węzła.

Węzeł projektowy uruchamia się z własnym katalogiem i nazwą (`RABBITMQ_BASE`, `RABBITMQ_MNESIA_BASE`, `RABBITMQ_LOG_BASE`, `RABBITMQ_NODENAME=nazwa@localhost`), a każde polecenie administracyjne dostaje ten sam zestaw zmiennych albo `--node nazwa@localhost`. Wtyczki przed startem włącza się bez węzła: `RABBITMQ_ENABLED_PLUGINS_FILE=plik rabbitmq-plugins --offline enable rabbitmq_management`. Opcja `--offline` obowiązuje wyłącznie dla `enable`, `disable` i `set` – `rabbitmq-plugins list --offline` kończy się błędem „Invalid options for this command”.

## 4. Pułapki

- Nazwa węzła i `epmd` (port 4369) są wspólne dla całego hosta; dwa węzły o tej samej nazwie kolidują, więc nazwa musi być własna dla projektu.
- Nowy użytkownik nie ma uprawnień do żadnego vhosta, dopóki nie zostanie ustawione `set_permissions`; użytkownik `guest` łączy się tylko z `localhost`.
- `rabbitmqctl stop` wymaga pliku PID węzła lokalnego; `shutdown` go nie wymaga i pilnuje zakończenia maszyny wirtualnej.
- Hasła użytkowników podaje się z pliku lub zmiennej, nie w wierszu poleceń zapisywanym w historii.
- Każde polecenie administracyjne musi widzieć te same zmienne co serwer (`. ./rabbit.env` w nowej powłoce) – inaczej łączy się z domyślnym węzłem `rabbit@<host>`, którego nie ma, i zgłasza „Target node is not running”, choć węzeł projektu działa.
- Polecenie `rotate_logs` jest przestarzałe i nic nie robi, `check_local_alarms` – także (alarmy lokalne usunięto; służy `alarms`/`check_alarms`).

## 5. Przepisy (sprawdzone na serwerze 01.10.2026)

### Przepis 1. Izolowany węzeł projektu z panelem zarządzania

```bash
mkdir -p baza
cat > rabbit.env <<E
export RABBITMQ_BASE=$PWD/baza RABBITMQ_MNESIA_BASE=$PWD/baza/mnesia RABBITMQ_LOG_BASE=$PWD/baza/log
export RABBITMQ_NODENAME=projekt@localhost RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/baza/enabled_plugins
export RABBITMQ_CONFIG_FILE=$PWD/baza/rabbitmq RABBITMQ_DIST_PORT=25674
E
cat > baza/rabbitmq.conf <<'E'
listeners.tcp.default = 127.0.0.1:25673
management.tcp.port = 25675
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
E
. ./rabbit.env
rabbitmq-plugins --offline enable rabbitmq_management     # Set 3 plugins. Offline change; …
rabbitmq-server -detached                                  # wraca od razu (0,01 s)
until rabbitmq-diagnostics -q check_running >/dev/null 2>&1; do sleep 0.5; done   # gotowy po ok. 1,8–2 s
rabbitmq-diagnostics -q listeners
# Interface: 127.0.0.1, port: 25675, protocol: http, purpose: HTTP API
# Interface: 127.0.0.1, port: 25674, protocol: clustering, purpose: inter-node and CLI tool communication
# Interface: 127.0.0.1, port: 25673, protocol: amqp, purpose: AMQP 0-9-1 and AMQP 1.0
```

Dlaczego tak (z prób):

- **Samo `RABBITMQ_BASE` nie wystarcza** na Linuksie (to zmienna z Windows): węzeł padał z
  `failed_to_create_feature_flags_file_directory` i `Kernel pid terminated`, zapisując `erl_crash.dump`
  w katalogu bieżącym – brakowało `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE` (domyślnie wskazują
  katalog programu, tylko do odczytu). `rabbitmq-server -detached` nie zgłasza tego błędu – sprawdzaj
  `check_running`/`listeners`.
- Bez `distribution.listener.interface = 127.0.0.1` port dystrybucji Erlanga nasłuchiwał na **`[::]`**
  (wszystkie interfejsy) – z tym ustawieniem tylko na 127.0.0.1.
- Porty własne (25673 AMQP, 25674 dystrybucja, 25675 HTTP) nie kolidują z innymi projektami; `epmd`
  (4369) jest wspólny dla hosta i działa na 127.0.0.1.
- Nakładki ustawiają `HOME` dla ciasteczka Erlanga w `/danaco-nexus/danaco-cache/konta/<konto>/rabbitmq-dom`, gdy dom
  jest zamknięty – serwer i polecenia administracyjne tego samego konta używają tego samego ciasteczka.

### Przepis 2. Vhost, użytkownik z hasłem z pliku, uprawnienia (hasło nigdy na ekranie)

```sh
#!/bin/sh
# uzytkownik.sh
set -e
. ./rabbit.env
[ -f haslo.txt ] || python3 -c "import secrets,os; os.umask(0o077); open('haslo.txt','w').write(secrets.token_urlsafe(18))"
IFS= read -r HASLO < haslo.txt || [ -n "$HASLO" ]   # plik bez końca linii: samo read zwraca 1 (set -e przerwałby skrypt)
rabbitmqctl -q add_vhost sklep
rabbitmqctl -q add_user aplikacja "$HASLO" > /dev/null
rabbitmqctl -q set_permissions -p sklep aplikacja '.*' '.*' '.*'     # configure, write, read
rabbitmqctl -q set_user_tags aplikacja management                     # dostęp do panelu/API (bez administratora)
rabbitmqctl -q list_users; rabbitmqctl -q list_permissions -p sklep
```

Wynik: `aplikacja [management]`, `guest [administrator]`; uprawnienia `.*` w vhoście `sklep`. Pierwsza
wersja skryptu z samym `read -r HASLO < haslo.txt` kończyła się **po cichu** (plik bez znaku końca
linii → `read` zwraca 1 → `set -e`). Hasło w pliku 600 (ochrona przed wyświetleniem: straż sekretów
serwera blokuje polecenia typu `cat haslo.txt`). Uprawnienia zawężaj wzorcami, np. `'^faktury.*' '^faktury.*'
'^faktury.*'`. Użytkownik `guest` łączy się tylko z localhost – w aplikacjach używaj własnego.

### Przepis 3. Kolejka kworum, publikacja i odbiór przez HTTP API (curl)

```bash
python3 -c "import os; os.umask(0o077); h=open('haslo.txt').read().strip(); open('netrc','w').write(f'machine 127.0.0.1 login aplikacja password {h}\n')"
A=http://127.0.0.1:25675/api
curl -s --netrc-file netrc -X PUT $A/queues/sklep/faktury -H 'content-type: application/json' \
  -d '{"durable":true,"arguments":{"x-queue-type":"quorum"}}' -w '%{http_code}\n'          # 201
curl -s --netrc-file netrc -X POST $A/exchanges/sklep/amq.default/publish -H 'content-type: application/json' \
  -d '{"properties":{"content_type":"application/json","delivery_mode":2},"routing_key":"faktury","payload":"{\"numer\":\"FV/1/2026\"}","payload_encoding":"string"}'
# {"routed":true}
curl -s --netrc-file netrc -X POST $A/queues/sklep/faktury/get -H 'content-type: application/json' \
  -d '{"count":2,"ackmode":"ack_requeue_false","encoding":"auto"}' | jq -c '.[] | {payload, message_count}'
# {"payload":"{\"numer\":\"FV/1/2026\",…}","message_count":2}
```

`--netrc-file` trzyma hasło poza wierszem poleceń i historią. `ackmode: ack_requeue_false` pobiera i
usuwa komunikaty (do diagnostyki; w aplikacji używaj klienta AMQP – przepis 4). `{"routed":false}` =
brak kolejki o tej nazwie w vhoście. Pułapka: `rabbitmqctl list_queues` dla kolejek kworum pokazuje
liczbę komunikatów **z opóźnieniem** – zaraz po publikacji 3 komunikatów `messages 0`, po 6 s poprawne
`messages 1` (po pobraniu dwóch).

### Przepis 4. Producent i konsument AMQP w Pythonie (pika) – potwierdzenia i ack

```python
# konsument.py – producent i konsument AMQP 0-9-1 (pika) z potwierdzeniami
import json, os, pika
haslo = open("haslo.txt").read().strip()
par = pika.ConnectionParameters(host="127.0.0.1", port=25673, virtual_host="sklep",
                                credentials=pika.PlainCredentials("aplikacja", haslo))
pol = pika.BlockingConnection(par); kanal = pol.channel()
kanal.confirm_delivery()                                    # potwierdzenia wydawcy
for n in range(4, 9):
    kanal.basic_publish("", "faktury", json.dumps({"numer": f"FV/{n}/2026"}).encode(),
                        pika.BasicProperties(content_type="application/json", delivery_mode=2))
kanal.basic_qos(prefetch_count=10)
odebrane = []
for metoda, wl, cialo in kanal.consume("faktury", inactivity_timeout=1):
    if metoda is None: break
    odebrane.append(json.loads(cialo)["numer"]); kanal.basic_ack(metoda.delivery_tag)
kanal.cancel(); pol.close()
print(len(odebrane), odebrane)
```

```bash
uv run --no-project --quiet --with pika python konsument.py
# 6 ['FV/3/2026', 'FV/4/2026', 'FV/5/2026', 'FV/6/2026', 'FV/7/2026', 'FV/8/2026']        (1,15 s z uruchomieniem uv)
```

Konsument odebrał też komunikat pozostawiony wcześniej w kolejce (FV/3) – kolejka kworum jest trwała.
`confirm_delivery()` – broker potwierdza każdą publikację (bez tego komunikat może zginąć przy awarii),
`delivery_mode=2` – komunikat trwały, `basic_qos(prefetch_count=10)` – ile niepotwierdzonych naraz,
`basic_ack` po przetworzeniu (błąd przed ack = ponowne dostarczenie). `inactivity_timeout` kończy pętlę,
gdy kolejka jest pusta (do zadań wsadowych). Biblioteka `pika` z `uv run --with pika` trafia do
pamięci podręcznej uv (bez instalacji w systemie); w projekcie dopisz ją do zależności. Node.js:
`amqplib`; Go: `amqp091-go`; Java/Kotlin: `com.rabbitmq:amqp-client`.

### Przepis 5. Polityki: limit długości, odrzucanie, martwe komunikaty

```bash
. ./rabbit.env
rabbitmqctl -q set_policy -p sklep limity '^faktury$' \
  '{"max-length":1000,"overflow":"reject-publish","dead-letter-exchange":""}' --apply-to queues
rabbitmqctl -q list_queues -p sklep name policy effective_policy_definition --formatter json | jq -c .
# [{"name":"faktury","policy":"limity","effective_policy_definition":{"dead-letter-exchange":"","max-length":1000,"overflow":"reject-publish"}}]
```

Polityki zmienia się bez restartu i bez ponownego tworzenia kolejek (parametry `x-…` w deklaracji
kolejki są niezmienne). `overflow: reject-publish` – przy pełnej kolejce wydawca z potwierdzeniami dostaje
`nack` (zamiast cichego usuwania najstarszych). Typowe klucze: `message-ttl` (ms), `expires`,
`max-length-bytes`, `dead-letter-exchange` + `dead-letter-routing-key` (kolejka błędów),
`delivery-limit` (kolejki kworum – po N ponownych dostarczeniach komunikat idzie do DLX).

### Przepis 6. Monitoring i wyjście maszynowe

```bash
rabbitmq-diagnostics -q check_running && rabbitmq-diagnostics -q check_alarms && echo zdrowy
rabbitmq-queues quorum_status faktury --vhost sklep --formatter json | jq -c '.[0] | {"Node Name", "Raft State", "Commit Index"}'
# {"Node Name":"projekt@localhost","Raft State":"leader","Commit Index":13}
rabbitmq-diagnostics -q memory_breakdown --unit mb | head -5
rabbitmqctl -q list_queues -p sklep name type messages consumers --formatter json
```

Bez `--formatter json` część poleceń (np. `quorum_status`) rysuje tabelę znakami ramek i kodami
terminala – nieczytelne w dziennikach. `check_*` mają kody wyjścia do skryptów i bramek CI. Pamięć węzła
po starcie z panelem: ok. 200 MB RSS procesu `beam.smp` (z tego 110 MB zarezerwowane, nieprzydzielone).

### Przepis 7. Zatrzymanie i sprzątanie

```bash
. ./rabbit.env
rabbitmqctl -q shutdown          # czeka na zakończenie procesu: „… successfully shut down”
ss -ltn | grep -c ':2567[345]'   # 0 – porty zwolnione
# dane zostają w baza/mnesia (kolejki, użytkownicy, polityki) – kolejny start je odtwarza
```

Ponowny start z tymi samymi zmiennymi: kolejka `faktury` (kworum), użytkownik i polityka są na miejscu
(sprawdzone). Usunięcie węzła: zatrzymaj, potem `rm -r baza` (kosz). `rabbitmqctl stop` też działa
(0,3 s), `shutdown` dodatkowo czeka na koniec procesu – pewniejsze w skryptach.

## 6. Integracja z innymi programami serwera

- `uslugi-zaplecza-na-zadanie` – wspólny wzorzec usług per projekt (start, porty, zatrzymanie) dla
  RabbitMQ, NATS, Typesense, PostgREST, Jaeger, PHP-FPM.
- `nats-server` – lżejsza alternatywa (pub/sub, JetStream), gdy nie jest wymagany protokół AMQP.
- `postgresql` – kolejka zadań w bazie (`SELECT … FOR UPDATE SKIP LOCKED`), gdy projekt już ma bazę.
- `jaeger` – śledzenie przepływu komunikatów (OpenTelemetry w producencie i konsumencie).
- `caddy` – reverse proxy z TLS i hasłem przed panelem 25675, jeśli człowiek ma go oglądać z zewnątrz
  (tylko za zgodą właściciela; domyślnie tunel SSH na 127.0.0.1).
- `uv` (`uv run --with pika`), `node` (`amqplib`) – klienci w skryptach i testach.
- `k6`/`hyperfine` – testy obciążenia aplikacji korzystającej z kolejki (pomiar bazowy – sekcja 7).

## 7. Wydajność (pomiar na serwerze, pika, komunikat 200 B, trwały, potwierdzenia wydawcy)

| Kolejka | Publikacja (synchroniczne potwierdzenia) | Odbiór (prefetch 500, ack pojedynczy) |
|---|---|---|
| classic | ok. 16 000 /s | ok. 60 000 /s |
| quorum | ok. 6 500 /s | ok. 64 000 /s |

- Kolejki kworum są wolniejsze przy zapisie (log Raft na dysku), ale bezpieczniejsze – domyślny wybór dla
  danych biznesowych; classic dla danych tymczasowych.
- Szybsza publikacja: potwierdzenia asynchroniczne lub w paczkach (klient `SelectConnection`/`aio-pika`),
  większe komunikaty łączone w paczki.
- Start węzła 1,8–2 s; ok. 200 MB RSS w spoczynku z panelem.
- `prefetch_count` 10–500: mały dla długich zadań (równy podział między konsumentów), duży dla szybkich.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed_to_create_feature_flags_file_directory`, `Kernel pid terminated`, `erl_crash.dump` | brak `RABBITMQ_MNESIA_BASE`/`RABBITMQ_LOG_BASE` (samo `RABBITMQ_BASE`) | zmienne z przepisu 1; usuń `erl_crash.dump` (`rm`) |
| `rabbitmq-server -detached` „działa”, ale `listeners` zgłasza błąd | tryb `-detached` nie raportuje porażki startu | czekaj pętlą `check_running`, czytaj `baza/log/*.log` |
| `unable to perform an operation on node … Target node is not running` | węzeł zatrzymany albo inne zmienne w tej powłoce | `. ./rabbit.env` przed każdym poleceniem albo `--node projekt@localhost` |
| To samo przy działającym węźle | inne ciasteczko Erlanga (inne konto / `HOME`) | polecenia z tego samego konta i nakładek |
| Port dystrybucji na `[::]` | domyślne nasłuchiwanie Erlanga | `distribution.listener.interface = 127.0.0.1` |
| `{"routed":false}` | brak kolejki o tej nazwie w vhoście | utwórz kolejkę / sprawdź vhost |
| `ACCESS_REFUSED` w kliencie | brak `set_permissions` dla vhosta albo `guest` spoza localhost | przepis 2 |
| `messages 0` zaraz po publikacji (kworum) | statystyki odświeżane co kilka sekund | odczekaj ok. 5 s albo `quorum_status` |
| Tabela ze znakami ramek w dzienniku | formatowanie terminalowe | `--formatter json` |
| `rabbitmq-plugins list --offline` → `Invalid options` | `--offline` tylko dla `enable`/`disable`/`set` | `list` bez `--offline` przy działającym węźle |
| Skrypt z hasłem kończy się bez komunikatu | `read` na pliku bez końca linii + `set -e` | `IFS= read -r … || [ -n "$HASLO" ]` |
| Kolizja nazwy węzła | dwa projekty z tym samym `RABBITMQ_NODENAME` | unikalna nazwa per projekt |

## 9. Checklista

- [ ] Węzeł per projekt: `rabbit.env` (MNESIA_BASE, LOG_BASE, NODENAME, ENABLED_PLUGINS_FILE, CONFIG_FILE, DIST_PORT) i `rabbitmq.conf` z portami na 127.0.0.1.
- [ ] Start → pętla `check_running` → `listeners` (wszystko na 127.0.0.1).
- [ ] Własny vhost i użytkownik z hasłem w pliku 600; bez `guest` w aplikacji.
- [ ] Kolejki kworum dla danych biznesowych, polityki limitów i DLX.
- [ ] Klient z potwierdzeniami wydawcy, trwałymi komunikatami i ręcznym ack.
- [ ] Po pracy `rabbitmqctl shutdown`; porty zwolnione; dane w `baza/` (albo usunięte przez `rm`).

## 10. Ścieżka nauki i licencja

1. Przepis 1 – węzeł projektu (najwięcej pułapek środowiskowych).
2. Przepisy 2–3 – użytkownicy, uprawnienia, kolejka i komunikaty przez HTTP API.
3. Przepisy 4–5 – klient AMQP, polityki, odporność na błędy.
4. Przepisy 6–7 i sekcje 7–8 – monitoring, wydajność, zatrzymanie.

Zasada: broker tylko na czas zadania, tylko na 127.0.0.1, z danymi w katalogu projektu – i zawsze
potwierdzenia wydawcy + ack konsumenta, inaczej komunikaty mogą zginąć bez śladu.

Licencje: RabbitMQ – MPL 2.0 (od 4.x; wcześniej także Apache 2.0 dla części), biblioteki klienckie –
Apache 2.0/MPL/BSD (pika – BSD), Erlang/OTP – Apache 2.0. Użycie komercyjne bez ograniczeń; modyfikacje
samego kodu brokera rozpowszechniane dalej muszą zachować MPL dla zmienionych plików.
