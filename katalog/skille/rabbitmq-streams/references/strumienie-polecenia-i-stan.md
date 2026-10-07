---
skill: rabbitmq-streams
danaco-id: danaco-id-0327
program: rabbitmq-streams
plik: references/strumienie-polecenia-i-stan.md
temat: "Strumienie RabbitMQ: tworzenie strumienia jako kolejki x-queue-type=stream, stream_status i offsety konsumentów, repliki, restart strumienia, koordynator Raft, różnica względem kolejek kworum"
---

# Strumienie RabbitMQ: polecenia i stan

**Kiedy czytać ten plik.** Sięgnij po niego, gdy musisz sprawdzić stan strumienia i jego replik, odczytać offsety konsumentów, dodać lub usunąć replikę, zrestartować zawieszony strumień albo odróżnić strumień od kolejki kworum. Fakty z rejestru (RabbitMQ 4.3.6, zweryfikowano 2026-10-01).

## Czym jest strumień i jak go założyć

- Strumień (stream queue) zakłada się jako kolejkę z argumentem `x-queue-type=stream`, przez klienta AMQP albo API panelu zarządzania.
- Samo polecenie `rabbitmq-streams` strumienia nie tworzy; służy do zarządzania istniejącym.
- Utworzenie przez API panelu zwraca kod `201`:

```
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zdarzenia" -H 'content-type: application/json' -d '{"durable":true,"arguments":{"x-queue-type":"stream"}}' -w '%{http_code}\n'
```

- Użytkownik `guest` łączy się tylko z localhost; w aplikacjach używaj własnego użytkownika.
- Dla odczytu stanu przez inne polecenia: `rabbitmqctl list_queues name type messages consumers`.

## Podpolecenia

| Podpolecenie | Do czego |
|---|---|
| `stream_status NAZWA` | stan strumienia i jego replik; z `--tracking` także offsety konsumentów |
| `coordinator_status` | status koordynatora Raft strumieni |
| `add_replica NAZWA WĘZEŁ` | dodaje replikę strumienia na węźle |
| `delete_replica NAZWA WĘZEŁ` | usuwa replikę strumienia z węzła |
| `restart_stream NAZWA` | restartuje strumień, na przykład zawieszony |
| `transfer_leadership` | przenosi przywództwo |
| `grow`, `shrink` | zwiększa lub zmniejsza liczbę replik na węzłach |

Wspólne opcje poleceń RabbitMQ: `--node WĘZEŁ` (`-n`), `--timeout SEKUNDY`, `--longnames`, `--quiet`.
Pomoc: `rabbitmq-streams help` (lista) i `rabbitmq-streams help PODPOLECENIE` (opcje).

## Stan strumienia: `stream_status`

```
rabbitmq-streams -n projekt@localhost stream_status zdarzenia
rabbitmq-streams -n projekt@localhost stream_status zdarzenia --tracking
```

- Po utworzeniu strumienia `zdarzenia` (kod 201 z API panelu) polecenie pokazało writera na węźle.
- Opcja `--tracking` pokazuje offsety konsumentów strumienia.
- Wynik to tabela z ramkami w kodach terminala. W skrypcie dodaj `-q --formatter json`; nie każde podpolecenie obsługuje ten formatter.
- Polecenie `stream_status` występuje także w `rabbitmq-queues`.

## Repliki i restart

- Repliki dodajesz i usuwasz poleceniami `add_replica` i `delete_replica`; ma to sens w klastrze, na pojedynczym węźle jest tylko writer.
- `restart_stream` jest przeznaczony dla strumienia, który się zawiesił. Przerywa obsługę klientów tego strumienia, więc wykonuj go tylko na własnym węźle projektu.
- `coordinator_status` pokazuje stan koordynatora Raft strumieni.

Podział zadań między `rabbitmq-streams`, `rabbitmq-queues`, `rabbitmqctl` i `rabbitmq-diagnostics` oraz zasady bezpieczeństwa dla poleceń zmieniających stan leżą w `SKILL.md`, w rozdziałach 2 i 5.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł `rabbit@danaco-nexus` nie istnieje | `-n projekt@localhost` |
| strumień nie istnieje po `rabbitmq-streams` | polecenie nie tworzy strumieni | kolejka z `x-queue-type=stream` przez klienta lub API |
| tabela ze znakami ramek w dzienniku | formatowanie terminalowe | `-q --formatter json` |
| puste offsety | brak konsumentów ze śledzeniem | sprawdź konsumentów strumienia i opcję `--tracking` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-streams` · danaco-id-0327 · plik `references/strumienie-polecenia-i-stan.md`
