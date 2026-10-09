---
name: rabbitmq-diagnostics
description: "rabbitmq-diagnostics: diagnostyka i kontrole zdrowia węzła RabbitMQ 4.3.6, tylko odczyt: status, ping, check_running, alarmy, porty nasłuchu, pamięć, wersja Erlanga. Węzeł projektu podaj jawnie (-n projekt@localhost), bo domyślny rabbit@danaco-nexus się nie połączy. Sięgaj po ten skill przy zleceniach: czy węzeł RabbitMQ projektu działa, alarmy pamięci albo dysku brokera, na jakich portach nasłuchuje broker, kontrola zdrowia w skrypcie wdrożenia, Target node is not running, ping wisi minutę, check_running zaraz po starcie. Zmiany (użytkownicy, vhosty, kolejki) wykonuje rabbitmqctl, wtyczki rabbitmq-plugins, kolejki kworum rabbitmq-queues."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmq-diagnostics (RabbitMQ): MPL-2.0; Erlang/OTP: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie rabbitmq-diagnostics; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0323
  program: rabbitmq-diagnostics
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-diagnostics — kontrole zdrowia węzła RabbitMQ

Polecenie `rabbitmq-diagnostics` łączy się z działającym węzłem RabbitMQ i odczytuje jego stan: czy węzeł
odpowiada, czy działa aplikacja, czy są alarmy pamięci lub dysku, na jakich portach nasłuchuje, na co idzie pamięć.
Jest wyłącznie do odczytu: nie zmienia stanu węzła.

Najważniejsza wiedza: domyślny węzeł `rabbit@danaco-nexus` nie istnieje, więc zawsze podawaj węzeł projektu
(`-n projekt@localhost`); przy wyłączonym węźle `ping` czeka domyślnie 60 sekund, więc w skryptach dodawaj
`-t 5`; zaraz po `rabbitmq-server -detached` `check_running` zwraca błąd, więc czekaj w pętli.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `rabbitmq-diagnostics`, jak go uruchamiać, jakie są pułapki i gdzie
szukać szczegółów. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `rabbitmq-diagnostics`

- Czy węzeł RabbitMQ projektu działa (`ping`, `check_running`).
- Alarmy pamięci lub dysku brokera (`alarms`, `check_alarms`).
- Porty i protokoły nasłuchu (`listeners`).
- Podział pamięci węzła (`memory_breakdown`).
- Pełny stan węzła do raportu (`status`).
- Kontrola zdrowia (health check) w skrypcie wdrożenia.

## 2. Kiedy inny program zamiast `rabbitmq-diagnostics`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Użytkownicy, vhosty, uprawnienia, polityki, kolejki | `rabbitmqctl` | zmiany stanu |
| Wtyczki (panel, MQTT, STOMP) | `rabbitmq-plugins` | konfiguracja wtyczek |
| Kolejki kworum (stan replik, peek) | `rabbitmq-queues` | operacje na kolejkach replikowanych |
| Start i zatrzymanie brokera | `rabbitmq-server`, `rabbitmqctl shutdown` | cykl życia |
| Lżejsza szyna pub/sub | `nats-server` | inny protokół |
| Kolejka w bazie | PostgreSQL (`SKIP LOCKED`) | bez brokera |

Wybierz `rabbitmq-diagnostics`, gdy pytanie dotyczy stanu węzła, nie jego konfiguracji.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `rabbitmq-diagnostics`, plik `/danaco-nexus/danaco-programs/bin/rabbitmq-diagnostics` |
| Wersja | RabbitMQ 4.3.6 (`rabbitmq-diagnostics version`, działa bez węzła) |
| Dział | devops |
| Wywołanie | `rabbitmq-diagnostics -n projekt@localhost check_running` |
| Sprawdzenie działania | `rabbitmq-diagnostics version` |
| Powiązane | `rabbitmqctl`, `rabbitmq-server`, `rabbitmq-queues`, `rabbitmq-plugins` |
| Serwer | tylko danaco-nexus |

Polecenia administracyjne są nakładkami na `/danaco-nexus/danaco-programs/serwery/rabbitmq/program/sbin/`. Dane węzła i pliki
konfiguracyjne trzymaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
rabbitmq-diagnostics version
bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom wezel 26673 diag
. wezel/rabbit.env
rabbitmq-diagnostics -q listeners
bash $SKILL_DIR/scripts/wezel-projektu.sh zatrzymaj wezel
```

Pierwsze polecenie działa bez węzła. Kolejne uruchamiają izolowany węzeł `diag@localhost`, wczytują zmienne,
pokazują nasłuch i zatrzymują węzeł.

## 5. Polecenia i opcje

| Podpolecenie | Działanie |
|---|---|
| `version` | wersja narzędzia, bez węzła |
| `ping` | czy węzeł odpowiada |
| `status` | pełny stan węzła |
| `is_running`, `check_running` | czy aplikacja działa (druga z kodem wyjścia) |
| `alarms`, `check_alarms` | alarmy pamięci i dysku (druga z kodem wyjścia) |
| `listeners` | porty i protokoły nasłuchu |
| `memory_breakdown --unit mb` | podział pamięci |
| `maybe_stuck` | podejrzane zawieszone procesy |
| `environment` | środowisko aplikacji |
| `help`, `help PODPOLECENIE` | lista poleceń i opcje |

| Opcja wspólna | Znaczenie |
|---|---|
| `-n WĘZEŁ`, `--node` | węzeł docelowy, np. `projekt@localhost` |
| `-t SEKUNDY`, `--timeout` | limit czasu połączenia |
| `-q`, `--quiet` | bez komunikatów pomocniczych |
| `--longnames` | długie nazwy węzłów |

Szczegóły kontroli, kodów wyjścia i oczekiwania po starcie: `references/kontrole-zdrowia.md`.

## 6. Cztery pułapki

1. **Domyślny węzeł nie istnieje.** `rabbit@danaco-nexus` się nie połączy. Zawsze `-n projekt@localhost` (to samo
   co `RABBITMQ_NODENAME` serwera).
2. **`ping` czeka 60 s przy wyłączonym węźle.** W skryptach `-t 5`.
3. **`check_running` tuż po starcie zgłasza błąd** (`not running or has not fully booted`). Czekaj pętlą.
4. **Ciasteczko Erlanga musi być to samo.** Uruchamiaj narzędzie z tego samego konta co serwer.

Szczegóły węzła, nazw i zmiennych: `references/wezel-i-ciasteczko.md`.

## 7. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/wezel-projektu.sh` | `uruchom KATALOG PORT [NAZWA] [z-panelem]`, `zatrzymaj KATALOG` | izolowany węzeł `NAZWA@localhost`, porty na `127.0.0.1` (AMQP PORT, dystrybucja PORT+1, panel PORT+2), plik `rabbit.env` |
| `scripts/kontrola-zdrowia.sh` | `WĘZEŁ [SEKUNDY]` | `check_running` i `check_alarms` z limitem 5 s, opcjonalne oczekiwanie na start; kod 0 zdrowy, 1 niezdrowy |

Węzeł z `wezel-projektu.sh` ma dane w `KATALOG/baza`. Zmienne dla narzędzi: `. KATALOG/rabbit.env`.

## 8. Przepisy

Przepisy uruchamiają własny, izolowany węzeł i zatrzymują go na końcu. Wszystkie działają w pustym katalogu.
Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Start węzła trwa około 2 sekund.

### Przepis 1: wersja narzędzia

```bash przepis
rabbitmq-diagnostics version
# oczekiwane: 4.3.6
```

### Przepis 2: nasłuch izolowanego węzła

Wszystkie porty są na `127.0.0.1`; AMQP na 26673.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag
. wezel/rabbit.env
rabbitmq-diagnostics -q listeners
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: gotowy
# oczekiwane: port: 26673, protocol: amqp
# oczekiwane: Interface: 127.0.0.1
# limit: 300
```

### Przepis 3: ping i check_running

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
. wezel/rabbit.env
rabbitmq-diagnostics -q -n diag@localhost -t 5 ping && echo ping-ok
rabbitmq-diagnostics -q -n diag@localhost -t 5 check_running && echo dziala
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: ping-ok
# oczekiwane: dziala
# limit: 300
```

### Przepis 4: brak alarmów

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
. wezel/rabbit.env
rabbitmq-diagnostics -q -n diag@localhost -t 5 check_alarms && echo brak-alarmow
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: brak-alarmow
# limit: 300
```

### Przepis 5: bramka zdrowia skryptem

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
. wezel/rabbit.env
bash $S/kontrola-zdrowia.sh diag@localhost 30
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: zdrowy: diag@localhost działa, brak alarmów
# limit: 300
```

### Przepis 6: zatrzymany węzeł jest niezdrowy

Po zatrzymaniu bramka kończy się kodem 1, a `ping` z `-t 5` nie wisi minuty.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
bash $S/wezel-projektu.sh zatrzymaj wezel > /dev/null
. wezel/rabbit.env
bash $S/kontrola-zdrowia.sh diag@localhost 0 || echo "kod-$?"
rabbitmq-diagnostics -q -n diag@localhost -t 5 ping > /dev/null 2>&1 || echo ping-nieudany
# oczekiwane: niezdrowy: węzeł diag@localhost nie działa
# oczekiwane: kod-1
# oczekiwane: ping-nieudany
# limit: 300
```

### Przepis 7: domyślny węzeł nie istnieje

Bez nazwy węzła projektu narzędzie próbuje połączyć się z `rabbit@danaco-nexus` i kończy się błędem.

```bash przepis
env -u RABBITMQ_NODENAME rabbitmq-diagnostics -q -t 5 ping > /dev/null 2>&1 || echo "kod-niezerowy"
# oczekiwane: kod-niezerowy
# limit: 300
```

### Przepis 8: pamięć i status

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
. wezel/rabbit.env
test -n "$(rabbitmq-diagnostics -q memory_breakdown --unit mb)" && echo pamiec-opisana
rabbitmq-diagnostics -q status | grep -m1 '4.3.6'
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: pamiec-opisana
# oczekiwane: 4.3.6
# limit: 300
```

### Przepis 9: alarmy i nasłuch jako dane

Odczyt alarmów kończy się kodem 0, a wiersze nasłuchu łatwo policzyć: izolowany węzeł ma jeden nasłuch AMQP.

```bash przepis
S=$SKILL_DIR/scripts
bash $S/wezel-projektu.sh uruchom wezel 26673 diag > /dev/null
. wezel/rabbit.env
rabbitmq-diagnostics -q alarms > /dev/null && echo alarmy-odczytane
echo "nasluch-amqp: $(rabbitmq-diagnostics -q listeners | grep -c 'protocol: amqp')"
bash $S/wezel-projektu.sh zatrzymaj wezel
# oczekiwane: alarmy-odczytane
# oczekiwane: nasluch-amqp: 1
# limit: 300
```

### Przepis 10: lista poleceń

```bash przepis
rabbitmq-diagnostics help
# oczekiwane: check_running
# oczekiwane: listeners
# limit: 300
```

### Przepis 11: bramka zdrowia istniejącego węzła projektu

```bash przepis-bez-uruchomienia
# powód: wymaga istniejącego węzła projektu o podanej nazwie
rabbitmq-diagnostics -q -n projekt@localhost -t 5 check_running && rabbitmq-diagnostics -q -n projekt@localhost -t 5 check_alarms
```

## 9. Wzorce użycia

| Chcę | Zapis |
|---|---|
| sprawdzić, czy węzeł żyje | `rabbitmq-diagnostics -q -n projekt@localhost -t 5 ping` |
| bramka w skrypcie | `check_running && check_alarms` |
| czekać na start | pętla `until ... check_running; do sleep 0.5; done` z limitem |
| porty nasłuchu | `rabbitmq-diagnostics -q listeners` |
| alarmy | `rabbitmq-diagnostics alarms` |
| podział pamięci | `rabbitmq-diagnostics -q memory_breakdown --unit mb` |
| pełny stan do raportu | `rabbitmq-diagnostics -q status` |
| wynik maszynowy | kody wyjścia `check_*` i `-q` do parsowania tekstu |
| bramka paczki | `bash $SKILL_DIR/scripts/kontrola-zdrowia.sh projekt@localhost 30` |

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | węzeł zatrzymany albo zła nazwa | `-n projekt@localhost` |
| `ping` wisi minutę | brak `-t` | `-t 5` |
| `check_running` błąd tuż po starcie | węzeł nie dokończył startu | pętla z oczekiwaniem |
| błąd mimo działającego węzła | inne konto lub inny `HOME` (ciasteczko) | to samo konto co serwer |
| nasłuch na `[::]` | brak `distribution.listener.interface` | konfiguracja `127.0.0.1` |
| `check_local_alarms` nic nie robi | przestarzałe | `check_alarms` |
| `erl_crash.dump` w katalogu | brak MNESIA_BASE i LOG_BASE | pełny zestaw zmiennych |
| zmiana stanu nie działa | `rabbitmq-diagnostics` tylko czyta | `rabbitmqctl` |
| kolizja nazw węzłów | ta sama nazwa w dwóch projektach | unikalna nazwa |

## 11. Weryfikacja wyniku

1. `ping` i `check_running` kończą się kodem 0, a `check_alarms` nie zgłasza alarmów.
2. `listeners` pokazuje tylko `127.0.0.1`.
3. W skryptach użyto `-n projekt@localhost` i `-t 5`.
4. Węzeł pracuje na koncie, z którego uruchomiono narzędzie.
5. Wynik zapisano w raporcie razem z nazwą węzła i czasem kontroli.
6. Własny węzeł prób zatrzymano (`wezel-projektu.sh zatrzymaj`) i sprawdzono wolne porty.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy RabbitMQ projektu działa?” | `ping` i `check_running` z `-n` i `-t 5` |
| „Są alarmy pamięci?” | `check_alarms`, potem `alarms` i `memory_breakdown` |
| „Na jakich portach nasłuchuje broker?” | `listeners`; interfejsy tylko `127.0.0.1` |
| „Dodaj bramkę do wdrożenia” | `kontrola-zdrowia.sh projekt@localhost 30` |
| „Co zjada pamięć?” | `memory_breakdown --unit mb` |
| „Po starcie `check_running` daje błąd” | pętla z oczekiwaniem |
| „Narzędzie nie łączy się z węzłem” | nazwa węzła, konto, ciasteczko |
| „Zbierz stan do zgłoszenia” | `version`, `status`, `listeners`, `alarms` |

## 13. Raport z diagnozy

Raport dla właściciela zawiera: nazwę węzła i konto, wersję (4.3.6), wyniki `ping`, `check_running`,
`check_alarms`, nasłuch (porty i interfejsy), pamięć, czas kontroli, zastrzeżenia (węzeł startował przed chwilą,
alarmy) i następny krok.

## 14. Mapa poleceń administracyjnych RabbitMQ

| Polecenie | Zakres | Zmienia stan |
|---|---|---|
| `rabbitmqctl` | węzeł i wszystko, co w nim jest: użytkownicy, vhosty, uprawnienia, kolejki, polityki | tak |
| `rabbitmq-diagnostics` | diagnostyka i kontrole zdrowia | nie |
| `rabbitmq-plugins` | wtyczki (panel, MQTT, STOMP) | tak |
| `rabbitmq-queues` | kolejki kworum i strumienie | część poleceń tak |
| `rabbitmq-streams` | strumienie | część poleceń tak |
| `rabbitmq-upgrade` | aktualizacja węzła | tak |

Wszystkie przyjmują wspólne opcje `--node`, `--timeout`, `--longnames`, `--quiet`. Pomoc: `POLECENIE help` i
`POLECENIE help PODPOLECENIE`. Start i zatrzymanie brokera (`rabbitmq-server -detached`, `rabbitmqctl shutdown`)
opisuje skill o usługach zaplecza uruchamianych na zadanie.

## 15. Scenariusze krok po kroku

### 15.1. Bramka po wdrożeniu aplikacji

1. Po starcie brokera uruchom `bash $SKILL_DIR/scripts/kontrola-zdrowia.sh projekt@localhost 30`.
2. Kod 0: broker działa i nie ma alarmów, wdrożenie może iść dalej.
3. Kod 1: odczytaj komunikat; przy braku odpowiedzi sprawdź logi w `baza/log`, przy alarmach użyj `alarms`.
4. Zapisz wynik bramki w raporcie wdrożenia.

### 15.2. „Aplikacja nie łączy się z brokerem”

1. `rabbitmq-diagnostics -q -n projekt@localhost -t 5 ping`: czy węzeł odpowiada.
2. `listeners`: na jakim porcie i interfejsie nasłuchuje AMQP; porównaj z konfiguracją aplikacji.
3. `check_alarms`: alarm blokuje wydawców.
4. Jeśli narzędzie nie łączy się z węzłem, sprawdź nazwę węzła i konto (ciasteczko).
5. Użytkownicy i uprawnienia sprawdza `rabbitmqctl`, nie diagnostyka.

### 15.3. „Broker zużywa dużo pamięci”

1. `check_alarms` i `alarms`: czy przekroczono próg.
2. `memory_breakdown --unit mb`: która kategoria jest największa.
3. Opróżnij zbędne kolejki albo ogranicz je politykami (`rabbitmqctl set_policy`).
4. Po zmianie powtórz pomiar i zapisz oba wyniki w raporcie.

### 15.4. Zbieranie stanu do zgłoszenia

1. `version`, `status`, `listeners`, `alarms`.
2. Zapisz wyniki do pliku w katalogu projektu.
3. Nie dołączaj haseł ani zawartości kolejek.

## 16. Pytania i odpowiedzi

**Czy `rabbitmq-diagnostics` zmienia stan węzła?** Nie. Jest tylko do odczytu.

**Dlaczego narzędzie mówi, że węzeł nie działa, choć działa?** Najczęściej podano złą nazwę węzła albo
uruchomiono narzędzie z innego konta (inne ciasteczko Erlanga).

**Jak długo czekać na start węzła?** Około 2 sekund; skrypt `wezel-projektu.sh` czeka do około minuty.

**Czy `check_running` wystarcza jako bramka?** Sprawdza działanie aplikacji; do pełnej bramki dodaj
`check_alarms`.

**Czy mogę użyć `rabbitmq-diagnostics` na węźle innego projektu?** Odczyt nie zmienia stanu, ale węzły
innych projektów traktuj jako cudze: nie łącz się bez zlecenia.

**Czy mogę zmienić nasłuch przez `rabbitmq-diagnostics`?** Nie. Nasłuch ustawia `rabbitmq.conf` przed
startem.

**Ile pamięci zajmuje węzeł prób?** Około 200 MB RSS procesu `beam.smp` po starcie z panelem zarządzania.

**Czy można sprawdzić węzeł z innego serwera?** Narzędzia na danaco-nexus łączą się z węzłami lokalnymi;
broker projektu nasłuchuje tylko na `127.0.0.1`, więc diagnostykę zdalną wykonuj przez sesję na tym serwerze.

**Co oznacza wiersz `protocol: clustering`?** Port dystrybucji Erlanga używany przez narzędzia i inne węzły;
musi być wolny i nasłuchiwać na `127.0.0.1`.

## 17. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| węzeł | uruchomiona instancja brokera, identyfikowana nazwą `nazwa@host` |
| ciasteczko Erlanga | wspólny sekret pozwalający narzędziu połączyć się z węzłem |
| `epmd` | demon nazw Erlanga, port 4369, wspólny dla hosta |
| vhost | wirtualny host RabbitMQ izolujący kolejki i uprawnienia |
| alarm | stan blokujący wydawców po przekroczeniu progu pamięci lub dysku |
| AMQP | protokół komunikatów używany przez aplikacje |
| dystrybucja Erlanga | kanał komunikacji między węzłami i narzędziami |

## 18. Czego nie robić

- Nie łącz się z węzłami, których nie uruchomiłeś, bez zlecenia.
- Nie używaj domyślnej nazwy węzła; podawaj `-n`.
- Nie uruchamiaj `ping` bez `-t` w skryptach.
- Nie zakładaj, że `-detached` zgłosi porażkę startu.
- Nie wystawiaj portów brokera poza `127.0.0.1`.
- Nie zapisuj w `~` ani w `/danaco-nexus/danaco-programs`; dane węzła trzymaj w katalogu projektu.
- Nie zostawiaj uruchomionych węzłów prób po pracy.
- Nie wklejaj do raportu haseł ani wartości ciasteczka Erlanga.
- Nie traktuj braku alarmów jako dowodu, że aplikacja się łączy; sprawdź nasłuch i uprawnienia.
- Nie uruchamiaj kontroli co sekundę na stałe; bramka przy wdrożeniu i okresowy monitoring wystarczą.
- Nie pomijaj kodów wyjścia: sama obecność tekstu na ekranie nie mówi, czy kontrola się powiodła.
- Nie uznawaj węzła za zdrowy po jednym udanym `ping`, jeśli `check_alarms` zgłasza alarm.
- Nie kopiuj `rabbit.env` do repozytorium; zawiera ścieżki konta i nazwę węzła.
- Nie zmieniaj portów węzła w trakcie pracy; zatrzymaj węzeł i uruchom go z nową konfiguracją.

## 19. Kolejność działań przy każdym zleceniu

1. Ustal nazwę węzła projektu i konto, z którego działa.
2. Sprawdź wersję narzędzia (`version`).
3. `ping` z `-n` i `-t 5`.
4. `check_running`, `check_alarms`.
5. W razie problemu: `listeners`, `status`, `memory_breakdown`, logi.
6. Zapisz wyniki w raporcie z nazwą węzła i czasem.

## 20. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| dane i logi węzła prób | `KATALOG/baza` w katalogu projektu lub `$TMPDIR` |
| plik zmiennych węzła | `KATALOG/rabbit.env` |
| wyniki diagnostyki | katalog projektu |
| katalog domowy konta `~` | zamknięty do zapisu; ciasteczko w `/danaco-nexus/danaco-cache/konta/<konto>/rabbitmq-dom` |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 21. Licencja programu

- RabbitMQ (w tym `rabbitmq-diagnostics`): Mozilla Public License 2.0; Erlang/OTP: Apache 2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/kontrole-zdrowia.md](references/kontrole-zdrowia.md) | gdy piszesz bramkę zdrowia, `ping` wisi albo `check_running` zawodzi po starcie |
| [references/wezel-i-ciasteczko.md](references/wezel-i-ciasteczko.md) | gdy narzędzie nie łączy się z węzłem albo uruchamiasz własny węzeł prób |
| [references/zasoby-i-nasluch.md](references/zasoby-i-nasluch.md) | gdy sprawdzasz nasłuch, alarmy, pamięć lub zbierasz stan do raportu |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy uruchamiasz lub zatrzymujesz izolowany węzeł prób |
| [scripts/kontrola-zdrowia.sh](scripts/kontrola-zdrowia.sh) | gdy potrzebujesz bramki zdrowia węzła z kodem wyjścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `SKILL.md`
