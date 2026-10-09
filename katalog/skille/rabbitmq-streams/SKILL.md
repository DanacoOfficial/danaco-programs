---
name: rabbitmq-streams
description: "rabbitmq-streams (RabbitMQ 4.3.6): zarządzanie strumieniami (stream queues) – stan strumienia i offsety konsumentów (stream_status --tracking), dodawanie i usuwanie replik, restart zawieszonego strumienia, status koordynatora Raft; węzeł podawaj przez -n projekt@localhost. Sięgaj po rabbitmq-streams przy „stan strumienia RabbitMQ i jego replik”, „offsety konsumentów strumienia”, „restart zawieszonego strumienia”, „Target node is not running”. Strumienia samo polecenie nie tworzy: zakłada się go jako kolejkę x-queue-type=stream. Kolejki kworum obsługuje rabbitmq-queues, ogólną listę kolejek rabbitmqctl list_queues."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmq-streams (RabbitMQ): MPL-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0327
  program: rabbitmq-streams
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-streams — zarządzanie strumieniami RabbitMQ

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Podpolecenia i opcje
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`rabbitmq-streams` zarządza strumieniami (stream queues) w brokerze RabbitMQ 4.3.6.
Łączy się z działającym węzłem przez Erlang, używając nazwy węzła i ciasteczka.

Co potrafi:

- pokazać stan strumienia i jego replik (`stream_status`);
- pokazać offsety konsumentów (`stream_status --tracking`);
- dodać lub usunąć replikę (`add_replica`, `delete_replica`);
- zrestartować strumień (`restart_stream`);
- pokazać status koordynatora Raft (`coordinator_status`).

### Kiedy użyć `rabbitmq-streams`

- stan strumienia RabbitMQ i jego replik;
- offsety konsumentów strumienia (`--tracking`);
- restart zawieszonego strumienia.

### Kiedy nie używać

- Kolejki kworum: `rabbitmq-queues`.
- Ogólna lista kolejek i komunikatów: `rabbitmqctl list_queues`.
- Tworzenie strumienia: kolejka z `x-queue-type=stream` przez klienta lub API panelu; samo `rabbitmq-streams` go nie tworzy.
- Kontrola zdrowia węzła: `rabbitmq-diagnostics`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| kolejki kworum | `rabbitmq-queues` | `quorum_status`, `grow`, `shrink` |
| lista kolejek i komunikatów | `rabbitmqctl` | `list_queues name type messages consumers` |
| kontrola zdrowia | `rabbitmq-diagnostics` | `ping`, `check_running`, `check_alarms` |
| start węzła | `rabbitmq-server` | `-detached` |
| wtyczki | `rabbitmq-plugins` | `--offline` tylko dla `enable`, `disable`, `set` |
| aktualizacja węzła | `rabbitmq-upgrade` | osobny skill |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/rabbitmq-streams` |
| Program | `/danaco-nexus/danaco-programs/serwery/rabbitmq/program/sbin/rabbitmq-streams` |
| Wersja | 4.3.6 (Erlang/OTP 27) |
| Opis w rejestrze | `danaco-id-0327`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.
- Węzeł jest per projekt, w katalogu projektu, z portami tylko na 127.0.0.1.
- Domyślny węzeł `rabbit@danaco-nexus` nie istnieje: zawsze `-n projekt@localhost`.
- Ciasteczko Erlanga musi być to samo co węzła; uruchamiaj polecenia z tego samego konta co serwer.

## 4. Podpolecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `stream_status NAZWA` | stan strumienia i replik; z `--tracking` offsety konsumentów |
| `coordinator_status` | status koordynatora Raft |
| `add_replica` | dodaje replikę strumienia |
| `delete_replica` | usuwa replikę strumienia |
| `restart_stream` | restartuje strumień |
| `transfer_leadership` | przenosi przywództwo |
| `grow`, `shrink` | zmienia liczbę replik |

### Wspólne opcje

| Opcja | Znaczenie |
|---|---|
| `-n`, `--node WĘZEŁ` | nazwa węzła, np. `projekt@localhost` |
| `--timeout SEKUNDY` | limit czasu |
| `--longnames` | długie nazwy węzłów |
| `-q`, `--quiet` | mniej komunikatów |
| `--formatter json` | wyjście JSON (nie każde podpolecenie je obsługuje) |

Pomoc: `rabbitmq-streams help` (lista) i `rabbitmq-streams help PODPOLECENIE` (opcje).

### Wzorce wywołań

Stan strumienia:

```
rabbitmq-streams -n projekt@localhost stream_status zdarzenia
```

Stan strumienia z offsetami konsumentów:

```
rabbitmq-streams -n projekt@localhost stream_status zdarzenia --tracking
```

Wyjście dla skryptu:

```
rabbitmq-streams -q -n projekt@localhost --formatter json stream_status zdarzenia
```

Opis każdego podpolecenia i różnice względem kolejek kworum: `references/strumienie-polecenia-i-stan.md`.

### Zmienne środowiska węzła projektu

| Zmienna | Znaczenie |
|---|---|
| `RABBITMQ_BASE` | katalog bazowy węzła |
| `RABBITMQ_MNESIA_BASE` | dane węzła; domyślnie katalog programu, tylko do odczytu |
| `RABBITMQ_LOG_BASE` | dzienniki; jak wyżej |
| `RABBITMQ_NODENAME` | nazwa węzła, np. `projekt@localhost`; unikalna per projekt |
| `RABBITMQ_ENABLED_PLUGINS_FILE` | plik z włączonymi wtyczkami |
| `RABBITMQ_CONFIG_FILE` | ścieżka konfiguracji bez rozszerzenia |
| `RABBITMQ_DIST_PORT` | port dystrybucji Erlanga |

### Strumień a kolejka kworum

| Potrzeba | Narzędzie |
|---|---|
| stan strumienia, offsety, repliki strumienia | `rabbitmq-streams` |
| kolejki kworum (`quorum_status`, `grow`, `shrink`) | `rabbitmq-queues` |
| ogólna lista kolejek i komunikatów | `rabbitmqctl list_queues` |
| kontrola zdrowia węzła | `rabbitmq-diagnostics` |

### Zasady bezpieczeństwa

- Polecenia zmieniające stan (`restart_stream`, `add_replica`, `delete_replica`, `grow`, `shrink`) uruchamiaj wyłącznie na własnym węźle projektu.
- Nie uruchamiaj ich na cudzym brokerze.
- Po pracy zatrzymaj własny węzeł (`rabbitmqctl shutdown`).
- Polecenie `stream_status` występuje także w `rabbitmq-queues`.

## 5. Zasady pracy

- **Węzeł jawnie.** `-n projekt@localhost` albo `. ./rabbit.env`.
- **Strumień zakładasz osobno.** Kolejka z `x-queue-type=stream` (klient lub API panelu).
- **Tylko własny węzeł dla zmian.** `restart_stream`, `add_replica`, `delete_replica`, `grow` i `shrink` zmieniają broker albo przerywają obsługę klientów.
- **Wynik dla człowieka kontra dla skryptu.** Domyślnie tabela z ramkami; w skrypcie `-q --formatter json`.
- **To samo konto co serwer.** Inne konto ma inne ciasteczko Erlanga.
- **Po pracy zatrzymaj węzeł.** `rabbitmqctl shutdown`, potem sprawdź porty.
- **Hasła z pliku 600.** Użytkownik `guest` łączy się tylko z localhost.

## 6. Przepisy

Przepisy uruchamiają własny węzeł skryptem `scripts/wezel-projektu.sh` (porty od 25700, tylko 127.0.0.1) i zatrzymują go na końcu.

### 6.1. Próba działania z rejestru

```bash przepis
rabbitmq-streams help stream_status 2>&1 | grep -q stream_status && echo pomoc-jest
# oczekiwane: pomoc-jest
```

### 6.2. Lista podpoleceń

```bash przepis
rabbitmq-streams help 2>&1 | awk '/stream_status|coordinator_status|add_replica|delete_replica|restart_stream/ {n++} END {if (n >= 5) print "podpolecenia-sa"}'
# oczekiwane: podpolecenia-sa
```

### 6.3. Domyślny węzeł nie istnieje

```bash przepis
rabbitmq-streams stream_status zdarzenia 2>&1 | awk '/not running/ {print "wezel-nie-dziala"; exit}'
# oczekiwane: wezel-nie-dziala
```

Bez `-n` polecenie łączy się z węzłem `rabbit@danaco-nexus`, którego nie ma.

### 6.4. Nieistniejący węzeł projektu

```bash przepis
rabbitmq-streams -n brak@localhost stream_status zdarzenia 2>&1 | awk '/not running/ {print "wezel-nie-dziala"; exit}'
# oczekiwane: wezel-nie-dziala
```

### 6.5. Strumień i jego stan

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start strumienie1 25700
. ./rabbit.env
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zdarzenia" -H 'content-type: application/json' -d '{"durable":true,"arguments":{"x-queue-type":"stream"}}' -w '%{http_code}\n'
rabbitmq-streams stream_status zdarzenia | awk '/writer/ {print "jest-writer"; exit}'
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: wezel-gotowy
# oczekiwane: 201
# oczekiwane: jest-writer
# oczekiwane: successfully shut down
```

Na pojedynczym węźle strumień ma jednego writera.

### 6.6. Offsety konsumentów

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start strumienie2 25703
. ./rabbit.env
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zdarzenia" -H 'content-type: application/json' -d '{"durable":true,"arguments":{"x-queue-type":"stream"}}' > /dev/null
# opcja-spoza-pomocy: --tracking — źródło: opis programu w rejestrze (stream_status --tracking)
rabbitmq-streams stream_status zdarzenia --tracking > /dev/null && echo tracking-ok
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: tracking-ok
# oczekiwane: successfully shut down
```

### 6.7. Typ kolejki widoczny w `rabbitmqctl`

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start strumienie3 25706
. ./rabbit.env
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zdarzenia" -H 'content-type: application/json' -d '{"durable":true,"arguments":{"x-queue-type":"stream"}}' > /dev/null
rabbitmqctl -q list_queues name type
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: stream
# oczekiwane: successfully shut down
```

### 6.8. Pomoc podpoleceń restartu i replik

```bash przepis
rabbitmq-streams help restart_stream 2>&1 | grep -q restart_stream && echo pomoc-restart
rabbitmq-streams help add_replica 2>&1 | grep -q add_replica && echo pomoc-repliki
rabbitmq-streams help coordinator_status 2>&1 | grep -q coordinator_status && echo pomoc-koordynator
# oczekiwane: pomoc-restart
# oczekiwane: pomoc-repliki
# oczekiwane: pomoc-koordynator
```

Pomoc podpolecenia pokazuje jego opcje bez łączenia się z węzłem.

### 6.9. Restart strumienia

```bash przepis-bez-uruchomienia
# powód: restart przerywa obsługę klientów strumienia; wynik na zdrowym strumieniu nie jest potwierdzony w źródłach
rabbitmq-streams -n projekt@localhost restart_stream zdarzenia
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł `rabbit@danaco-nexus` nie istnieje | `-n projekt@localhost` |
| to samo przy działającym węźle | inne ciasteczko Erlanga | polecenia z tego samego konta |
| strumienia nie ma po użyciu `rabbitmq-streams` | polecenie go nie tworzy | kolejka `x-queue-type=stream` przez klienta lub API |
| tabela ze znakami ramek w dzienniku | formatowanie terminalowe | `-q --formatter json` |
| `restart_stream` przerwał klientów | restart przerywa obsługę | tylko na własnym węźle projektu |
| `failed_to_create_feature_flags_file_directory` | brak `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE` | pełny zestaw zmiennych węzła |
| kolizja nazwy węzła | ta sama nazwa w dwóch projektach | unikalny `RABBITMQ_NODENAME` |

## 8. Weryfikacja wyniku

- `rabbitmq-diagnostics -q check_running` kończy się kodem 0 przed poleceniami.
- `rabbitmqctl list_queues name type` pokazuje strumień z typem `stream`.
- `stream_status NAZWA` pokazuje writera (a w klastrze repliki).
- Po `restart_stream` ponownie sprawdź `stream_status`.
- Po pracy `shutdown` i porty wolne.

## 9. Licencja programu

RabbitMQ jest udostępniany na licencji Mozilla Public License 2.0.
Biblioteki klienckie: Apache 2.0, MPL lub BSD.
Erlang/OTP: Apache 2.0.

Użycie komercyjne bez ograniczeń.
Modyfikacje samego kodu brokera rozpowszechniane dalej muszą zachować MPL dla zmienionych plików.

## 10. Procedury krok po kroku

### 10.1. Węzeł do prób

1. Uruchom `sh "$SKILL_DIR/scripts/wezel-projektu.sh" start NAZWA PORT`.
2. Wczytaj środowisko: `. ./rabbit.env`.
3. Sprawdź nasłuch: `rabbitmq-diagnostics -q listeners` (127.0.0.1).
4. Po pracy: `sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop`.

### 10.2. Założenie strumienia

1. Utwórz kolejkę z argumentem `x-queue-type=stream` przez klienta AMQP albo API panelu.
2. Przez API: `PUT /api/queues/WHOST/NAZWA` z `{"durable":true,"arguments":{"x-queue-type":"stream"}}`; sukces to kod 201.
3. Sprawdź typ: `rabbitmqctl -q list_queues name type`.
4. Sprawdź stan: `rabbitmq-streams stream_status NAZWA`.

### 10.3. Diagnoza strumienia

1. `rabbitmq-diagnostics -q check_running` – czy węzeł działa.
2. `rabbitmq-streams stream_status NAZWA` – stan i repliki.
3. `rabbitmq-streams stream_status NAZWA --tracking` – offsety konsumentów.
4. `rabbitmq-streams coordinator_status` – stan koordynatora Raft.
5. Jeśli strumień się zawiesił, rozważ `restart_stream` na własnym węźle.

### 10.4. Offsety konsumentów

1. Uruchom `stream_status NAZWA --tracking`.
2. Odczytaj offsety konsumentów i porównaj z końcem strumienia.
3. Dla skryptu dodaj `-q --formatter json`, jeśli podpolecenie go obsługuje.

### 10.5. Restart zawieszonego strumienia

1. Upewnij się, że to własny węzeł projektu.
2. Zapisz stan: `stream_status NAZWA`.
3. Wykonaj `restart_stream NAZWA`.
4. Sprawdź stan ponownie i potwierdź, że klienci wrócili.

### 10.6. Zatrzymanie

1. Wczytaj środowisko węzła.
2. `rabbitmqctl shutdown` i poczekaj na `successfully shut down`.
3. Sprawdź, że porty są zwolnione.

### 10.7. Dodanie lub usunięcie repliki

1. Upewnij się, że pracujesz w klastrze; na pojedynczym węźle jest tylko writer.
2. Sprawdź pomoc: `rabbitmq-streams help add_replica`.
3. Wykonaj `add_replica` albo `delete_replica` z nazwą strumienia i węzła.
4. Sprawdź `stream_status NAZWA` i potwierdź nową liczbę replik.

### 10.8. Odczyt stanu koordynatora

1. Uruchom `rabbitmq-streams -n projekt@localhost coordinator_status`.
2. Odczytaj stan Raft.
3. W razie wątpliwości sprawdź dziennik w `baza/log`.

### 10.9. Skrypt monitorujący strumień

1. Sprawdź węzeł: `rabbitmq-diagnostics -q check_running`.
2. Pobierz stan w JSON: `rabbitmq-streams -q -n projekt@localhost --formatter json stream_status NAZWA`.
3. Przetwórz wynik narzędziem `jq`.
4. Przy błędzie połączenia sprawdź nazwę węzła i ciasteczko.

### 10.10. Porządki po pracy

1. Zatrzymaj węzeł: `rabbitmqctl shutdown`.
2. Sprawdź porty: `ss -ltn`.
3. Usuń dane próbne: `rm -r baza` (kosz).
4. Usuń `erl_crash.dump`, jeśli powstał.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| strumień (stream queue) | trwała, replikowana kolejka typu `stream` |
| `x-queue-type` | argument kolejki wskazujący jej typ |
| writer | replika przyjmująca zapisy do strumienia |
| replika | kopia strumienia na innym węźle |
| offset | pozycja konsumenta w strumieniu |
| koordynator Raft | składnik zarządzający strumieniami w węźle |
| węzeł | pojedynczy proces brokera |
| ciasteczko Erlanga | wspólny sekret autoryzujący polecenia |
| `epmd` | demon nazw Erlanga, port 4369, wspólny dla hosta |
| panel zarządzania | wtyczka `rabbitmq_management` z API HTTP |
| vhost | wirtualny host: odrębna przestrzeń kolejek |
| klaster | kilka węzłów brokera działających razem |

## 12. Najczęstsze pytania

**Czy `rabbitmq-streams` tworzy strumienie?**
Nie. Strumień zakładasz jako kolejkę z `x-queue-type=stream`.

**Jak sprawdzić offsety konsumentów?**
`stream_status NAZWA --tracking`.

**Dlaczego `Target node is not running`?**
Brakuje `-n projekt@localhost`, a domyślny węzeł nie istnieje.

**Czy `restart_stream` jest bezpieczny?**
Przerywa obsługę klientów strumienia; tylko na własnym węźle.

**Jak uzyskać wynik w JSON?**
`-q --formatter json`; nie każde podpolecenie go obsługuje.

**Czym strumień różni się od kolejki kworum?**
Jest osobnym typem kolejki zarządzanym `rabbitmq-streams`; kolejki kworum obsługuje `rabbitmq-queues`.

**Gdzie zobaczę typ kolejki?**
`rabbitmqctl list_queues name type`.

**Czy na jednym węźle strumień ma repliki?**
Ma jednego writera; repliki mają sens w klastrze.

**Jak zdobyć listę podpoleceń?**
`rabbitmq-streams help`.

**Jak poznać opcje podpolecenia?**
`rabbitmq-streams help PODPOLECENIE`.

**Czy polecenie wymaga działającego węzła?**
Tak, poza `help`, które działa bez węzła.

**Co zrobić, gdy strumień się zawiesił?**
Sprawdź `stream_status`, a potem rozważ `restart_stream` na własnym węźle.

**Czy mogę użyć `guest` w aplikacji?**
Nie. `guest` łączy się tylko z localhost; załóż własnego użytkownika.

**Gdzie zapisane są dane strumienia?**
W katalogu danych węzła (`baza/mnesia`).

**Czy `rabbitmq-streams` zadziała z innego konta?**
Tylko z tym samym ciasteczkiem Erlanga co serwer.

## 13. Lista kontrolna przed oddaniem

- [ ] Węzeł podany jawnie (`-n` lub `rabbit.env`).
- [ ] Strumień założony jako kolejka `x-queue-type=stream`.
- [ ] Polecenia zmieniające stan tylko na własnym węźle.
- [ ] Stan strumienia sprawdzony po zmianie.
- [ ] Dla skryptów użyto `-q --formatter json`.
- [ ] Węzeł zatrzymany `shutdown`, porty wolne.
- [ ] Pliki próbne i `erl_crash.dump` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/strumienie-polecenia-i-stan.md](references/strumienie-polecenia-i-stan.md) | gdy sprawdzasz stan i offsety strumienia, zarządzasz replikami albo odróżniasz strumień od kolejki kworum |
| [references/wezel-projektu-i-srodowisko.md](references/wezel-projektu-i-srodowisko.md) | gdy uruchamiasz własny węzeł, polecenie nie widzi węzła albo węzeł pada przy starcie |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy trzeba uruchomić lub zatrzymać izolowany węzeł w bieżącym katalogu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-streams` · danaco-id-0327 · plik `SKILL.md`
