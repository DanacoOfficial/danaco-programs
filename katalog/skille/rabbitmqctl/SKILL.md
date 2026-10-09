---
name: rabbitmqctl
description: "rabbitmqctl (RabbitMQ 4.3.6): główne narzędzie administracyjne węzła brokera – status, zatrzymanie (stop, shutdown), użytkownicy i uprawnienia (add_user, set_permissions), vhosty, kolejki (list_queues), polityki (set_policy), await_startup. Węzeł projektu podawaj jawnie (-n projekt@localhost); po pracy zatrzymaj go. Sięgaj po rabbitmqctl przy „zatrzymaj węzeł RabbitMQ projektu”, „użytkownik i uprawnienia dla aplikacji”, „lista kolejek z liczbą komunikatów”, „poczekaj na start węzła w skrypcie”, „Target node is not running”. Samą kontrolę stanu bez zmian wykonuje rabbitmq-diagnostics, start węzła rabbitmq-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmqctl (RabbitMQ): MPL-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0329
  program: rabbitmqctl
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmqctl — administracja węzłem RabbitMQ

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Polecenia i opcje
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

`rabbitmqctl` to główne narzędzie administracyjne węzła RabbitMQ 4.3.6 (broker AMQP 0-9-1 i 1.0, MQTT, STOMP).
Łączy się z działającym węzłem przez Erlang, używając nazwy węzła i ciasteczka.

Co obejmuje:

- stan i zatrzymanie węzła (`status`, `stop`, `shutdown`, `stop_app`, `start_app`);
- użytkowników i uprawnienia (`add_user`, `set_permissions`, `set_user_tags`);
- vhosty (`add_vhost`, `list_vhosts`);
- kolejki, połączenia i konsumentów (`list_queues`, `list_connections`, `list_consumers`);
- polityki (`set_policy`);
- czyszczenie i usuwanie (`purge_queue`, `delete_queue`);
- oczekiwanie na start (`await_startup`).

### Kiedy użyć `rabbitmqctl`

- zatrzymanie węzła RabbitMQ projektu po pracy;
- użytkownik i uprawnienia dla aplikacji (`add_user`, `set_permissions`);
- lista kolejek z liczbą komunikatów;
- poczekanie na start węzła w skrypcie (`await_startup`).

### Kiedy nie używać

- Sama kontrola stanu bez zmian: `rabbitmq-diagnostics`.
- Start węzła: `rabbitmq-server`.
- Kolejki kworum: `rabbitmq-queues`; strumienie: `rabbitmq-streams`; aktualizacja węzła: `rabbitmq-upgrade`; wtyczki: `rabbitmq-plugins`.
- Cudzy broker: nigdy nie uruchamiaj poleceń zmieniających stan na węźle, którego nie założyłeś.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| kontrola stanu, kontrole zdrowia | `rabbitmq-diagnostics` | `ping`, `check_running`, `check_alarms`, `listeners` |
| start węzła | `rabbitmq-server` | `-detached` |
| wtyczki, panel zarządzania | `rabbitmq-plugins` | `--offline` tylko dla `enable`, `disable`, `set` |
| kolejki kworum | `rabbitmq-queues` | `quorum_status`, `grow`, `shrink` |
| strumienie | `rabbitmq-streams` | osobny skill |
| aktualizacja węzła | `rabbitmq-upgrade` | osobny skill; ma sens przy klastrze |
| lżejsza szyna pub/sub | `nats-server` | bez protokołu AMQP |
| kolejka zadań w bazie | `postgresql` | `SELECT … FOR UPDATE SKIP LOCKED` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/rabbitmqctl` |
| Program | `/danaco-nexus/danaco-programs/serwery/rabbitmq/program/sbin/rabbitmqctl` |
| Wersja | 4.3.6 (Erlang/OTP 27) |
| Opis w rejestrze | `danaco-id-0329`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.
- Węzeł jest per projekt, w katalogu projektu, z portami tylko na 127.0.0.1.
- Domyślny węzeł `rabbit@danaco-nexus` nie istnieje: zawsze `-n projekt@localhost`.
- Ciasteczko Erlanga musi być to samo co węzła; uruchamiaj polecenia z tego samego konta co serwer.

## 4. Polecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `version` | wersja narzędzia; działa bez węzła |
| `status`, `environment`, `report` | stan i konfiguracja węzła |
| `add_vhost`, `list_vhosts` | vhosty |
| `add_user`, `list_users`, `set_user_tags` | użytkownicy |
| `set_permissions`, `list_permissions` | uprawnienia użytkownika w vhoście |
| `list_queues`, `list_connections`, `list_consumers`, `list_bindings`, `list_exchanges` | odczyt stanu |
| `set_policy` | polityka limitów i DLX |
| `purge_queue`, `delete_queue` | czyszczenie i usuwanie kolejki |
| `stop_app`, `start_app` | zatrzymanie i uruchomienie aplikacji RabbitMQ w węźle |
| `stop`, `shutdown` | zatrzymanie węzła |
| `await_startup` | czeka na start węzła |
| `reset`, `force_reset` | kasują wszystkie dane węzła |

### Wspólne opcje

| Opcja | Znaczenie |
|---|---|
| `-n`, `--node WĘZEŁ` | nazwa węzła, np. `projekt@localhost` |
| `--timeout SEKUNDY` | limit czasu |
| `--longnames` | długie nazwy węzłów |
| `-q`, `--quiet` | mniej komunikatów |
| `--formatter json` | wyjście JSON (nie każde podpolecenie je obsługuje) |

Pomoc: `rabbitmqctl help` (lista) i `rabbitmqctl help PODPOLECENIE` (opcje).

### Wzorce wywołań

Lista kolejek z liczbą komunikatów i konsumentów:

```
rabbitmqctl -n projekt@localhost list_queues name messages consumers
```

Użytkownik z hasłem z pliku:

```
rabbitmqctl -q add_user aplikacja "$HASLO" > /dev/null
```

Uprawnienia w vhoście (configure, write, read):

```
rabbitmqctl -q set_permissions -p sklep aplikacja '.*' '.*' '.*'
```

Zatrzymanie węzła z oczekiwaniem na koniec procesu:

```
rabbitmqctl -n projekt@localhost shutdown
```

Szczegóły: `references/uzytkownicy-kolejki-i-polityki.md` i `references/wezel-projektu-i-srodowisko.md`.

## 5. Zasady pracy

- **Węzeł jawnie.** `-n projekt@localhost` albo `. ./rabbit.env` przed każdym poleceniem.
- **Tylko własny węzeł dla poleceń zmieniających stan.** `reset` i `force_reset` kasują dane.
- **Hasła z pliku 600.** Nigdy w argumentach wpisanych ręcznie ani na ekranie.
- **Czekaj na gotowość.** Zaraz po starcie polecenia zwracają `requires the rabbit app to be running`; wcześniej `rabbitmq-diagnostics ping`.
- **Uprawnienia zawężaj wzorcami.** Nowy użytkownik bez `set_permissions` nie ma dostępu do żadnego vhosta.
- **Po pracy zatrzymaj węzeł.** `shutdown` czeka na koniec procesu; sprawdź, że porty są wolne.
- **JSON w skryptach.** `-q --formatter json`, jeśli podpolecenie go obsługuje.

### Polecenia bez zmiany stanu

- `rabbitmqctl version` i `rabbitmq-diagnostics version` pokazują wersję (`4.3.6`) i działają bez węzła.
- `rabbitmqctl list_queues name messages consumers`, `list_vhosts`, `list_users`, `list_connections`, `list_bindings`, `list_exchanges` to odczyt.
- `rabbitmq-diagnostics ping`, `status`, `is_running`, `listeners`, `alarms` pokazują stan węzła.
- `check_running` i `check_alarms` kończą się kodem niezerowym, gdy węzeł nie działa lub są alarmy, więc nadają się do bramek.
- Próba bez działającego węzła: `rabbitmqctl status` z nazwą nieistniejącego węzła kończy się komunikatem `unable to perform an operation on node … Target node is not running` z listą przyczyn.
- To poprawny wynik diagnostyczny, a nie awaria narzędzia.

### Polecenia zmieniające stan: tylko własny węzeł

Zmieniają broker albo przerywają obsługę klientów:

`add_user`, `add_vhost`, `set_permissions`, `set_policy`, `purge_queue`, `delete_queue`, `stop_app`, `stop`, `shutdown`, `reset`, `force_reset`.

- Nie uruchamia się ich na węźle, którego nie założył sam wykonujący zadanie.
- `reset` i `force_reset` kasują wszystkie dane węzła.
- Po pracy zatrzymaj własny węzeł poleceniem `stop` albo `shutdown`.

### Wydajność brokera (komunikat 200 B, trwały, potwierdzenia wydawcy)

| Kolejka | Publikacja (synchroniczne potwierdzenia) | Odbiór (prefetch 500, ack pojedynczy) |
|---|---|---|
| classic | około 16 000 na sekundę | około 60 000 na sekundę |
| quorum | około 6 500 na sekundę | około 64 000 na sekundę |

- Kolejki kworum są wolniejsze przy zapisie (log Raft na dysku), ale bezpieczniejsze: domyślny wybór dla danych biznesowych.
- Kolejki classic nadają się do danych tymczasowych.
- Szybsza publikacja: potwierdzenia asynchroniczne lub w paczkach, większe komunikaty łączone w paczki.

## 6. Przepisy

Przepisy uruchamiają własny węzeł skryptem `scripts/wezel-projektu.sh` (porty 25720–25722, tylko 127.0.0.1) i zatrzymują go na końcu.

### 6.1. Wersja

```bash przepis
rabbitmqctl version
# oczekiwane: 4.3.6
```

### 6.2. Próba działania z rejestru

```bash przepis
rabbitmqctl version > /dev/null 2>&1 && echo ctl-dziala
# oczekiwane: ctl-dziala
```

### 6.3. Brak węzła: domyślny węzeł nie istnieje

```bash przepis
rabbitmqctl status 2>&1 | awk '/Target node is not running/ {print "wezel-nie-dziala"; exit}'
# oczekiwane: wezel-nie-dziala
```

To poprawny wynik diagnostyczny: narzędzie działa, a węzła o domyślnej nazwie nie ma.

### 6.4. Vhost, użytkownik z hasłem z pliku i uprawnienia

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start ctl1 25720
. ./rabbit.env
umask 077
python3 -c "import secrets; print(secrets.token_urlsafe(18), end='')" > haslo.txt
IFS= read -r HASLO < haslo.txt || [ -n "$HASLO" ]
rabbitmqctl -q add_vhost sklep
rabbitmqctl -q add_user aplikacja "$HASLO" > /dev/null
rabbitmqctl -q set_permissions -p sklep aplikacja '.*' '.*' '.*'
rabbitmqctl -q set_user_tags aplikacja management
rabbitmqctl -q list_users
rabbitmqctl -q list_permissions -p sklep
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: wezel-gotowy
# oczekiwane: aplikacja
# oczekiwane: successfully shut down
```

Hasło trafia z pliku do zmiennej i nie pojawia się na ekranie.

### 6.5. Kolejka i polityka limitu

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start ctl2 25723
. ./rabbit.env
curl -s -u guest:guest -X PUT "$PANEL_HTTP/api/queues/%2F/zadania" -H 'content-type: application/json' -d '{"durable":true}' -w '%{http_code}\n'
# opcja-spoza-pomocy: --apply-to — źródło: przepis polityk w skillu rabbitmq z 01.10.2026
rabbitmqctl -q set_policy limity '^zadania$' '{"max-length":1000,"overflow":"reject-publish"}' --apply-to queues
rabbitmqctl -q list_queues name policy
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: 201
# oczekiwane: limity
# oczekiwane: successfully shut down
```

### 6.6. Porty zwolnione po zatrzymaniu

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start ctl3 25726
. ./rabbit.env
rabbitmq-diagnostics -q check_running && echo wezel-dziala
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
echo "nasluchujace: $(ss -ltn | grep -c ':2572[678]' || true)"
# oczekiwane: wezel-dziala
# oczekiwane: nasluchujace: 0
```

### 6.7. Start na istniejących danych

```bash przepis-bez-uruchomienia
# powód: wymaga wcześniej utworzonego węzła projektu z danymi; ponowny start odtwarza użytkowników, kolejki i polityki
. ./rabbit.env
rabbitmq-server -detached
rabbitmqctl -q await_startup
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł albo inne zmienne w powłoce | `-n projekt@localhost` lub `. ./rabbit.env` |
| to samo przy działającym węźle | inne ciasteczko Erlanga | polecenia z tego samego konta |
| `requires the rabbit app to be running` | tuż po starcie | `rabbitmq-diagnostics ping`, `await_startup` |
| `ACCESS_REFUSED` w kliencie | brak `set_permissions` albo `guest` spoza localhost | uprawnienia w vhoście |
| hasło w historii poleceń | hasło wpisane w argumentach | hasło z pliku 600 do zmiennej |
| skrypt z `read` kończy się po cichu | plik bez końca wiersza i `set -e` | `IFS= read -r … || [ -n "$HASLO" ]` |
| tabela ze znakami ramek w dzienniku | formatowanie terminalowe | `-q --formatter json` |
| kolizja nazwy węzła | ten sam `RABBITMQ_NODENAME` w dwóch projektach | unikalna nazwa per projekt |
| `messages 0` zaraz po publikacji (kworum) | statystyki odświeżane co kilka sekund | odczekaj około 5 s |

## 8. Weryfikacja wyniku

- `rabbitmqctl version` zwraca `4.3.6`.
- `rabbitmq-diagnostics -q check_running` kończy się kodem 0 przed poleceniami administracyjnymi.
- `list_users` i `list_permissions -p VHOST` pokazują założonego użytkownika z uprawnieniami.
- `list_queues` pokazuje kolejkę i przypisaną politykę.
- Po `shutdown` porty węzła są wolne (`ss -ltn`).
- Pliki z hasłem mają prawa 600 i nie zostały wypisane na ekran.

## 9. Licencja programu

RabbitMQ jest udostępniany na licencji Mozilla Public License 2.0 (od 4.x; wcześniej także Apache 2.0 dla części).
Biblioteki klienckie: Apache 2.0, MPL lub BSD.
Erlang/OTP: Apache 2.0.

Użycie komercyjne bez ograniczeń.
Modyfikacje samego kodu brokera rozpowszechniane dalej muszą zachować MPL dla zmienionych plików.

## 10. Procedury krok po kroku

### 10.1. Węzeł do prób

1. W katalogu zadania uruchom `sh "$SKILL_DIR/scripts/wezel-projektu.sh" start NAZWA PORT`.
2. Wczytaj środowisko: `. ./rabbit.env`.
3. Sprawdź nasłuch: `rabbitmq-diagnostics -q listeners`; wszystkie adresy powinny być na 127.0.0.1.
4. Po pracy: `sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop`.

### 10.2. Użytkownik dla aplikacji

1. Wygeneruj hasło do pliku 600 (`umask 077`).
2. Wczytaj je do zmiennej przez `read`.
3. `add_vhost`, `add_user`, `set_permissions` z wzorcami zawężonymi do potrzeb aplikacji.
4. Dla dostępu do panelu: `set_user_tags UZYTKOWNIK management`.
5. Sprawdź `list_users` i `list_permissions`.

### 10.3. Diagnoza kolejki

1. `rabbitmq-diagnostics -q check_running` – czy węzeł działa.
2. `rabbitmqctl list_queues name messages consumers` – stan kolejek.
3. Dla kolejki kworum odczekaj kilka sekund na odświeżenie statystyk.
4. Dla szczegółów kworum użyj `rabbitmq-queues quorum_status`.

### 10.4. Polityka limitu

1. `set_policy NAZWA 'WZORZEC' 'DEFINICJA_JSON' --apply-to queues`.
2. Sprawdź `list_queues name policy`.
3. Polityka działa bez restartu i bez ponownego tworzenia kolejek.

### 10.5. Zatrzymanie

1. Wczytaj środowisko węzła.
2. `rabbitmqctl shutdown` i poczekaj na `successfully shut down`.
3. Sprawdź, że porty są zwolnione.
4. Dane zostają w `baza/`; usunięcie węzła to `rm -r baza` (kosz).

### 10.6. Odczyt stanu bez zmian

1. Sprawdź, czy węzeł działa: `rabbitmq-diagnostics -q check_running`.
2. Sprawdź alarmy: `rabbitmq-diagnostics -q check_alarms`.
3. Wypisz kolejki: `rabbitmqctl -q list_queues name messages consumers`.
4. Wypisz vhosty i użytkowników: `list_vhosts`, `list_users`.
5. Nie wykonuj żadnego polecenia zmieniającego stan.

### 10.7. Zakładanie vhosta dla nowej aplikacji

1. `rabbitmqctl -q add_vhost NAZWA`.
2. Utwórz użytkownika (procedura 10.2).
3. Nadaj uprawnienia tylko w tym vhoście.
4. Sprawdź `list_permissions -p NAZWA`.
5. Zapisz nazwę vhosta i użytkownika w konfiguracji aplikacji; hasło trzymaj w pliku 600.

### 10.8. Poczekanie na start w skrypcie

1. Uruchom węzeł: `rabbitmq-server -detached`.
2. Poczekaj pętlą na `rabbitmq-diagnostics -q check_running` z limitem prób.
3. Alternatywnie `rabbitmqctl -q await_startup`.
4. Dopiero potem wykonuj polecenia administracyjne.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| węzeł | pojedynczy proces brokera RabbitMQ |
| vhost | wirtualny host: odrębna przestrzeń kolejek i uprawnień |
| uprawnienia | trzy wzorce: configure, write, read |
| polityka | zestaw ustawień nakładany na kolejki dopasowane wzorcem |
| DLX | wymiana martwych komunikatów |
| ciasteczko Erlanga | wspólny sekret autoryzujący polecenia w węźle |
| `epmd` | demon nazw Erlanga, port 4369, wspólny dla hosta |
| kolejka kworum | trwała, replikowana kolejka z logiem Raft |
| `guest` | domyślny użytkownik, tylko z localhost |

## 12. Najczęstsze pytania

**Dlaczego `Target node is not running`?**
Łączysz się z domyślnym węzłem, którego nie ma. Podaj `-n projekt@localhost`.

**Jak zatrzymać węzeł?**
`rabbitmqctl shutdown`; czeka na koniec procesu.

**Czym różni się `stop` od `shutdown`?**
`stop` wymaga pliku PID węzła lokalnego, `shutdown` go nie wymaga i pilnuje zakończenia maszyny wirtualnej.

**Jak dodać użytkownika bez ujawniania hasła?**
Hasło w pliku 600, odczyt przez `read` do zmiennej.

**Dlaczego nowy użytkownik nie może się połączyć?**
Brak `set_permissions` dla vhosta.

**Czy `guest` zadziała z innego hosta?**
Nie, tylko z localhost.

**Jak uzyskać wynik w JSON?**
`-q --formatter json`, jeśli podpolecenie go obsługuje.

**Co po zatrzymaniu zostaje na dysku?**
Dane w `baza/mnesia`; kolejny start je odtwarza.

**Czy `reset` jest bezpieczny?**
Nie. Kasuje wszystkie dane węzła; używaj tylko na własnym węźle do prób.

**Jak sprawdzić uprawnienia użytkownika?**
`rabbitmqctl list_permissions -p VHOST`.

**Jak zmienić politykę kolejki?**
Ponownie `set_policy` z tą samą nazwą; bez restartu i bez tworzenia kolejki od nowa.

**Czy `list_queues` jest zawsze aktualne?**
Dla kolejek kworum liczba komunikatów odświeża się z opóźnieniem kilku sekund.

**Czy mogę użyć `rabbitmqctl` na cudzym brokerze?**
Do odczytu tak, jeśli masz dostęp; polecenia zmieniające stan tylko na własnym węźle.

**Co oznacza kod wyjścia niezerowy z `check_running`?**
Węzeł nie działa albo polecenie nie widzi węzła (zła nazwa lub ciasteczko).

## 13. Lista kontrolna przed oddaniem

- [ ] Węzeł podany jawnie (`-n` lub `rabbit.env`).
- [ ] Polecenia zmieniające stan tylko na własnym węźle.
- [ ] Hasła z pliku 600, nie na ekranie.
- [ ] Uprawnienia zawężone wzorcami.
- [ ] Kolejki i polityki sprawdzone `list_queues`.
- [ ] Węzeł zatrzymany `shutdown`, porty wolne.
- [ ] Wynik JSON z `--formatter json` tam, gdzie jest czytany maszynowo.
- [ ] Przed poleceniami administracyjnymi węzeł odpowiada na `check_running`.
- [ ] Dane węzła projektu zostały w `baza/` albo usunięte świadomie.
- [ ] Ciasteczko Erlanga pochodzi z tego samego konta co serwer.
- [ ] Pliki próbne i `erl_crash.dump` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/wezel-projektu-i-srodowisko.md](references/wezel-projektu-i-srodowisko.md) | gdy uruchamiasz własny węzeł, polecenia nie widzą węzła albo węzeł pada przy starcie |
| [references/uzytkownicy-kolejki-i-polityki.md](references/uzytkownicy-kolejki-i-polityki.md) | gdy zakładasz użytkowników i vhosty, odczytujesz kolejki albo ustawiasz polityki |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy trzeba uruchomić lub zatrzymać izolowany węzeł w bieżącym katalogu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmqctl` · danaco-id-0329 · plik `SKILL.md`
