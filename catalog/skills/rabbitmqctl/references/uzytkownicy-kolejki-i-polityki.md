---
skill: rabbitmqctl
danaco-id: danaco-id-0329
program: rabbitmqctl
plik: references/uzytkownicy-kolejki-i-polityki.md
temat: "rabbitmqctl: vhosty, użytkownicy z hasłem z pliku, uprawnienia, lista kolejek, polityki limitów i DLX, polecenia bezpieczne i zmieniające stan, wyjście JSON"
---

# Użytkownicy, vhosty, kolejki i polityki w rabbitmqctl

**Kiedy czytać ten plik.** Sięgnij po niego, gdy zakładasz vhost i użytkownika dla aplikacji, ustawiasz uprawnienia, odczytujesz stan kolejek, ustawiasz politykę limitów albo musisz odróżnić polecenia tylko do odczytu od zmieniających stan. Wyniki sprawdzono na serwerze 01.10.2026 (RabbitMQ 4.3.6).

Podział poleceń na bezpieczne (odczyt) i zmieniające stan opisuje `SKILL.md`, w rozdziale 5.

## Vhost, użytkownik i uprawnienia

Hasło nigdy nie trafia na ekran ani do historii poleceń. Zapisz je w pliku o prawach 600 i czytaj do zmiennej:

```
IFS= read -r HASLO < haslo.txt || [ -n "$HASLO" ]
rabbitmqctl -q add_vhost sklep
rabbitmqctl -q add_user aplikacja "$HASLO" > /dev/null
rabbitmqctl -q set_permissions -p sklep aplikacja '.*' '.*' '.*'
rabbitmqctl -q set_user_tags aplikacja management
rabbitmqctl -q list_users
rabbitmqctl -q list_permissions -p sklep
```

Wynik: `aplikacja [management]` i `guest [administrator]`; uprawnienia `.*` w vhoście `sklep`.

Zasady:

- Konstrukcja `|| [ -n "$HASLO" ]` jest potrzebna, bo `read` na pliku bez znaku końca wiersza zwraca 1, a `set -e` przerwałby skrypt po cichu.
- Nowy użytkownik nie ma uprawnień do żadnego vhosta, dopóki nie ustawisz `set_permissions` (trzy wzorce: configure, write, read).
- Użytkownik `guest` łączy się tylko z `localhost`. W aplikacjach używaj własnego użytkownika.
- Uprawnienia zawężaj wzorcami, na przykład `'^faktury.*' '^faktury.*' '^faktury.*'`.
- Tag `management` daje dostęp do panelu i API bez roli administratora.
- Hasło w `add_user` trafia do historii poleceń; nie wpisuj go wprost w argumentach.
- Straż sekretów serwera blokuje polecenia typu `cat haslo.txt`; czytaj plik przez `read` i przekierowanie.

## Kolejka kworum i komunikaty przez API panelu

```
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zadania" -H 'content-type: application/json' -d '{"durable":true}' -w '%{http_code}\n'
rabbitmqctl -q list_queues name messages consumers
```

- Utworzenie kolejki przez API zwraca kod `201`.
- Dla kolejki kworum dodaj `"arguments":{"x-queue-type":"quorum"}`.
- Do uwierzytelniania w skryptach użyj `--netrc-file`, żeby hasło nie trafiło do wiersza poleceń.
- Odpowiedź `{"routed":false}` przy publikacji oznacza brak kolejki o tej nazwie w vhoście.
- `rabbitmqctl list_queues` dla kolejek kworum pokazuje liczbę komunikatów z opóźnieniem: zaraz po publikacji trzech komunikatów `messages 0`, po około 6 s poprawna wartość.

## Polityki: limity, odrzucanie, martwe komunikaty

```
rabbitmqctl -q set_policy -p sklep limity '^faktury$' '{"max-length":1000,"overflow":"reject-publish","dead-letter-exchange":""}' --apply-to queues
rabbitmqctl -q list_queues -p sklep name policy effective_policy_definition --formatter json
```

- Politykę zmienia się bez restartu i bez ponownego tworzenia kolejek; parametry `x-…` w deklaracji kolejki są niezmienne.
- `overflow: reject-publish` sprawia, że przy pełnej kolejce wydawca z potwierdzeniami dostaje `nack` zamiast cichego usuwania najstarszych komunikatów.
- Typowe klucze: `message-ttl` (ms), `expires`, `max-length-bytes`, `dead-letter-exchange` z `dead-letter-routing-key`, `delivery-limit` (kolejki kworum: po N ponownych dostarczeniach komunikat trafia do DLX).

## Wyjście maszynowe i monitoring

- Bez `--formatter json` część poleceń rysuje tabelę znakami ramek i kodami terminala, nieczytelną w dziennikach. W skryptach dodaj `-q --formatter json` (nie każde podpolecenie go obsługuje).
- Wspólne opcje poleceń: `--node WĘZEŁ`, `--timeout SEKUNDY`, `--longnames`, `--quiet`.
- Pomoc: `rabbitmqctl help` (lista) i `rabbitmqctl help PODPOLECENIE` (opcje).
- Polecenie `rotate_logs` jest przestarzałe i nic nie robi.

Pomiary wydajności brokera leżą w `SKILL.md`, w rozdziale 5.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmqctl` · danaco-id-0329 · plik `references/uzytkownicy-kolejki-i-polityki.md`
