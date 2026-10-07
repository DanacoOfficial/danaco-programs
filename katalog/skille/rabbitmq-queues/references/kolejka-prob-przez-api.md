---
skill: rabbitmq-queues
danaco-id: danaco-id-0325
program: rabbitmq-queues
plik: references/kolejka-prob-przez-api.md
temat: "Kolejka kworum do prób: założenie i publikacja przez API HTTP panelu, wait vs statystyki, skrypt kolejka-kworum.sh, sprzątanie"
---

# Kolejka kworum do prób przez API HTTP

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz kolejki kworum z komunikatami, żeby sprawdzić `quorum_status` albo przećwiczyć
operacje, i masz izolowany węzeł prób z włączonym panelem zarządzania.

## Spis treści

1. Wymagania
2. Założenie kolejki
3. Publikacja komunikatów
4. Skrypt kolejka-kworum.sh
5. Odczyt stanu
6. Pobranie komunikatów
7. Sprzątanie
8. Typowe błędy

## 1. Wymagania

Kolejkę przez API zakładasz na węźle z wtyczką `rabbitmq_management`. Izolowany węzeł prób z panelem:

```
bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom wezel 28673 kolejki z-panelem
. wezel/rabbit.env
```

Porty: AMQP 28673, dystrybucja 28674, panel 28675. Wszystko na `127.0.0.1`. Użytkownik `guest` jest dozwolony tylko
lokalnie i do prób wystarcza; aplikacje używają własnych użytkowników.

## 2. Założenie kolejki

```
curl -s -u guest:guest -X PUT http://127.0.0.1:28675/api/queues/%2F/faktury \
  -H 'content-type: application/json' \
  -d '{"durable":true,"arguments":{"x-queue-type":"quorum"}}' -w '%{http_code}\n'
```

Kod 201 oznacza utworzenie kolejki. Vhost `/` zapisuje się w adresie jako `%2F`. Typ kworum wybiera argument
`x-queue-type`. Parametry `x-` w deklaracji są niezmienne; limity i martwe komunikaty ustawia się politykami
(`rabbitmqctl set_policy`).

## 3. Publikacja komunikatów

```
curl -s -u guest:guest -X POST http://127.0.0.1:28675/api/exchanges/%2F/amq.default/publish \
  -H 'content-type: application/json' \
  -d '{"properties":{"delivery_mode":2},"routing_key":"faktury","payload":"komunikat 1","payload_encoding":"string"}'
```

Odpowiedź `{"routed":true}` oznacza, że komunikat trafił do kolejki. `{"routed":false}` oznacza brak kolejki o tej
nazwie w vhoście. `delivery_mode: 2` czyni komunikat trwałym.

## 4. Skrypt kolejka-kworum.sh

```
bash $SKILL_DIR/scripts/kolejka-kworum.sh 28675 faktury 3
```

Skrypt zakłada kolejkę kworum w vhoście `/` i publikuje podaną liczbę komunikatów (domyślnie 3). Wypisuje
`kolejka faktury: kod HTTP 201` i wiersze `publikacja N: {"routed":true}`. Gdy kolejki nie da się założyć,
kończy się kodem 1. Pierwszy argument to port panelu, czyli port AMQP + 2.

## 5. Odczyt stanu

```
rabbitmq-queues quorum_status faktury
```

Na jednym węźle tabela pokazuje jednego członka z rolą `leader` i nazwę `kolejki@localhost`. Szczegóły pól:
`references/stan-kolejek-kworum.md`.

## 6. Pobranie komunikatów

API HTTP pozwala pobrać komunikaty do diagnostyki:

```
curl -s -u guest:guest -X POST http://127.0.0.1:28675/api/queues/%2F/faktury/get \
  -H 'content-type: application/json' -d '{"count":2,"ackmode":"ack_requeue_false","encoding":"auto"}'
```

`ack_requeue_false` pobiera i usuwa komunikaty, więc używaj go tylko na kolejce prób. W aplikacjach używaj klienta
AMQP z potwierdzeniami i ręcznym ack.

## 7. Sprzątanie

1. Zatrzymaj węzeł prób: `bash $SKILL_DIR/scripts/wezel-projektu.sh zatrzymaj wezel`.
2. Sprawdź, że porty są wolne: `ss -ltn | grep ':2867'`.
3. Katalog węzła usuń przez `rm -r` (trafia do kosza), jeśli nie jest częścią wyniku.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod HTTP 000 albo brak odpowiedzi | węzeł bez panelu lub zły port | `z-panelem`, port AMQP + 2 |
| kod 401 | zły użytkownik | `guest:guest` lokalnie |
| `{"routed":false}` | brak kolejki o tej nazwie | utwórz kolejkę |
| kolejka w złym typie | brak `x-queue-type: quorum` | utwórz od nowa z argumentem |
| `messages 0` zaraz po publikacji | opóźnienie statystyk | odczekaj kilka sekund |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-queues` · danaco-id-0325 · plik `references/kolejka-prob-przez-api.md`
