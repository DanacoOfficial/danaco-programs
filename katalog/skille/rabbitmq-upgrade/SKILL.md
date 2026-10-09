---
name: rabbitmq-upgrade
description: "rabbitmq-upgrade (RabbitMQ 4.3.6): bezpieczna aktualizacja węzła – tryb serwisowy (drain) i powrót do pracy (revive), czekanie na zapas kworum kolejek przed wyłączeniem (await_online_quorum_plus_one), zadania po aktualizacji (post_upgrade); węzeł podawaj przez -n projekt@localhost. Sięgaj po rabbitmq-upgrade przy „węzeł RabbitMQ w tryb serwisowy przed aktualizacją”, „powrót węzła do pracy po aktualizacji”, „czy wyłączenie węzła nie zerwie kworum kolejek”. Węzeł projektu na tym serwerze zwykle po prostu zatrzymaj (rabbitmqctl shutdown) i uruchom ponownie; rabbitmq-upgrade ma sens przy klastrze. Drain odcina klientów, więc tylko na własnym węźle."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rabbitmq-upgrade (RabbitMQ): MPL-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0328
  program: rabbitmq-upgrade
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.3.6"
---

# rabbitmq-upgrade — bezpieczna aktualizacja węzła RabbitMQ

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

`rabbitmq-upgrade` przygotowuje węzeł RabbitMQ 4.3.6 do bezpiecznej aktualizacji.
Łączy się z działającym węzłem przez Erlang, używając nazwy węzła i ciasteczka.

Co potrafi:

- przełączyć węzeł w tryb serwisowy (`drain`) i przywrócić go do pracy (`revive`);
- poczekać na zapas kworum kolejek przed wyłączeniem węzła (`await_online_quorum_plus_one`);
- wykonać zadania po aktualizacji (`post_upgrade`);
- sprawdzić osiągnięcie docelowej liczby węzłów (`has_reached_target_cluster_size`).

### Kiedy użyć `rabbitmq-upgrade`

- węzeł RabbitMQ w tryb serwisowy przed aktualizacją;
- powrót węzła do pracy po aktualizacji (`revive`);
- sprawdzenie, czy wyłączenie węzła nie zerwie kworum kolejek.

### Kiedy nie używać

- Węzeł projektu na tym serwerze zwykle po prostu zatrzymaj (`rabbitmqctl shutdown`) i uruchom ponownie; `rabbitmq-upgrade` ma sens przy klastrze.
- Cudzy broker: `drain` odcina klientów, więc tylko na własnym węźle projektu.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zatrzymanie i ponowny start węzła projektu | `rabbitmqctl shutdown`, `rabbitmq-server` | zwykła droga na pojedynczym węźle |
| kontrola zdrowia po aktualizacji | `rabbitmq-diagnostics` | `check_running`, `check_alarms` |
| kolejki kworum | `rabbitmq-queues` | `quorum_status` |
| strumienie | `rabbitmq-streams` | osobny skill |
| wtyczki | `rabbitmq-plugins` | `--offline` tylko dla `enable`, `disable`, `set` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/rabbitmq-upgrade` |
| Program | `/danaco-nexus/danaco-programs/serwery/rabbitmq/program/sbin/rabbitmq-upgrade` |
| Wersja | 4.3.6 (Erlang/OTP 27) |
| Opis w rejestrze | `danaco-id-0328`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.
- Węzeł jest per projekt, w katalogu projektu, z portami tylko na 127.0.0.1.
- Domyślny węzeł `rabbit@danaco-nexus` nie istnieje: zawsze `-n projekt@localhost`.
- Ciasteczko Erlanga musi być to samo co węzła; uruchamiaj polecenia z tego samego konta co serwer.

## 4. Podpolecenia i opcje

| Podpolecenie | Do czego |
|---|---|
| `drain` | tryb serwisowy: odcina klientów od węzła |
| `revive` | powrót węzła do pracy |
| `await_online_quorum_plus_one` | czeka na zapas kworum kolejek |
| `post_upgrade` | zadania po aktualizacji |
| `has_reached_target_cluster_size` | sprawdza docelową liczbę węzłów klastra |

### Wspólne opcje

| Opcja | Znaczenie |
|---|---|
| `-n`, `--node WĘZEŁ` | nazwa węzła, np. `projekt@localhost` |
| `-t`, `--timeout SEKUNDY` | limit czasu |
| `--longnames` | długie nazwy węzłów |
| `-q`, `--quiet` | mniej komunikatów |

Pomoc: `rabbitmq-upgrade help` (lista) i `rabbitmq-upgrade help PODPOLECENIE` (opcje).

### Wzorce wywołań

Tryb serwisowy na własnym węźle:

```
rabbitmq-upgrade -n projekt@localhost drain
```

Powrót do pracy:

```
rabbitmq-upgrade -n projekt@localhost revive
```

Czekanie na zapas kworum (z limitem 5 s):

```
rabbitmq-upgrade -n projekt@localhost await_online_quorum_plus_one -t 5
```

Szczegóły i kolejność dla klastra: `references/aktualizacja-wezla.md`.

## 5. Zasady pracy

- **Węzeł jawnie.** `-n projekt@localhost` albo `. ./rabbit.env`.
- **`drain` tylko na własnym węźle.** Odcina klientów od węzła.
- **Po `drain` zawsze `revive`.** Węzeł musi wrócić do pracy.
- **Pojedynczy węzeł.** `await_online_quorum_plus_one` odpowiada `the command does not apply`; zwykle wystarczy `shutdown` i ponowny start.
- **Zapas kworum przed wyłączeniem.** W klastrze najpierw `await_online_quorum_plus_one`.
- **Po aktualizacji sprawdź stan.** `rabbitmq-diagnostics -q check_running` i `check_alarms`.
- **To samo konto co serwer.** Inne konto ma inne ciasteczko Erlanga.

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

## 6. Przepisy

Przepisy uruchamiają własny węzeł skryptem `scripts/wezel-projektu.sh` (porty od 25710, tylko 127.0.0.1) i zatrzymują go na końcu.

### 6.1. Próba działania z rejestru

```bash przepis
rabbitmq-upgrade help drain 2>&1 | grep -q drain && echo pomoc-drain
# oczekiwane: pomoc-drain
```

### 6.2. Lista podpoleceń

```bash przepis
rabbitmq-upgrade help 2>&1 | awk '/drain|revive|await_online_quorum_plus_one|post_upgrade|has_reached_target_cluster_size/ {n++} END {if (n >= 5) print "podpolecenia-sa"}'
# oczekiwane: podpolecenia-sa
```

### 6.3. Pomoc podpoleceń

```bash przepis
rabbitmq-upgrade help revive 2>&1 | grep -q revive && echo pomoc-revive
rabbitmq-upgrade help post_upgrade 2>&1 | grep -q post_upgrade && echo pomoc-post-upgrade
# oczekiwane: pomoc-revive
# oczekiwane: pomoc-post-upgrade
```

### 6.4. Węzeł nie istnieje

```bash przepis
rabbitmq-upgrade -n brak@localhost await_online_quorum_plus_one -t 2 2>&1 | awk '/not running/ {print "wezel-nie-dziala"; exit}'
# oczekiwane: wezel-nie-dziala
```

### 6.5. Zapas kworum na pojedynczym węźle

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start aktualizacja1 25710
. ./rabbit.env
rabbitmq-upgrade await_online_quorum_plus_one -t 5 2>&1 | awk '/does not apply/ {print "nie-dotyczy"; exit}'
echo "kod: ${PIPESTATUS[0]:-0}"
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
# oczekiwane: wezel-gotowy
# oczekiwane: nie-dotyczy
# oczekiwane: successfully shut down
```

Na jednym węźle polecenie odpowiada, że nie ma zastosowania, i kończy się kodem 0.

### 6.6. Zatrzymanie zamiast aktualizacji klastra

```bash przepis
# limit: 300
sh "$SKILL_DIR/scripts/wezel-projektu.sh" start aktualizacja2 25713
. ./rabbit.env
rabbitmq-diagnostics -q check_running && echo wezel-dziala
sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop
echo "nasluchujace: $(ss -ltn | grep -c ':2571[345]' || true)"
# oczekiwane: wezel-dziala
# oczekiwane: nasluchujace: 0
```

Na pojedynczym węźle takie zatrzymanie i ponowny start zastępują `drain` i `revive`.

### 6.7. Pomoc pozostałych podpoleceń

```bash przepis
rabbitmq-upgrade help await_online_quorum_plus_one 2>&1 | grep -q await_online_quorum_plus_one && echo pomoc-kworum
rabbitmq-upgrade help has_reached_target_cluster_size 2>&1 | grep -q has_reached_target_cluster_size && echo pomoc-rozmiar
# oczekiwane: pomoc-kworum
# oczekiwane: pomoc-rozmiar
```

Pomoc podpolecenia działa bez łączenia się z węzłem.

### 6.8. Tryb serwisowy i powrót do pracy

```bash przepis-bez-uruchomienia
# powód: drain odcina klientów od węzła, a wynik na pojedynczym węźle nie jest potwierdzony w źródłach
rabbitmq-upgrade -n projekt@localhost drain
rabbitmq-upgrade -n projekt@localhost revive
```

### Scenariusze

#### Scenariusz A: pojedynczy węzeł projektu

- Sytuacja: broker w katalogu projektu, jeden węzeł, brak klastra.
- Decyzja: `rabbitmq-upgrade` nie jest potrzebne.
- Działanie: `rabbitmqctl shutdown`, aktualizacja, `rabbitmq-server -detached`, `await_startup`.
- Kontrola: `check_running`, `check_alarms`.

#### Scenariusz B: węzeł klastra przed wyłączeniem

- Sytuacja: kilka węzłów, kolejki kworum.
- Decyzja: najpierw zapas kworum, potem tryb serwisowy.
- Działanie: `await_online_quorum_plus_one`, `drain`, wyłączenie i aktualizacja.
- Kontrola: pozostałe węzły obsługują klientów.

#### Scenariusz C: węzeł po aktualizacji

- Sytuacja: węzeł uruchomiony po aktualizacji, nadal w trybie serwisowym.
- Decyzja: przywróć go do pracy.
- Działanie: `await_startup`, `revive`, `post_upgrade`.
- Kontrola: węzeł przyjmuje klientów, brak alarmów.

#### Scenariusz D: nie wiadomo, czy węzeł jest w klastrze

- Sytuacja: niepewna konfiguracja.
- Działanie: `await_online_quorum_plus_one -t 5`.
- Odpowiedź `the command does not apply` oznacza klaster jednowęzłowy.
- Wniosek: wystarczy `shutdown` i ponowny start.

### Wybór programu przy aktualizacji

| Pytanie | Program |
|---|---|
| czy węzeł działa | `rabbitmq-diagnostics` |
| czy kolejki kworum mają zapas | `rabbitmq-upgrade await_online_quorum_plus_one` |
| jak odciąć klientów od węzła | `rabbitmq-upgrade drain` |
| jak zatrzymać węzeł | `rabbitmqctl shutdown` |
| jak uruchomić węzeł | `rabbitmq-server -detached` |
| jak sprawdzić kolejki kworum | `rabbitmq-queues quorum_status` |

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł `rabbit@danaco-nexus` nie istnieje | `-n projekt@localhost` |
| `the command does not apply` | polecenie dla klastra na pojedynczym węźle | oczekiwane; zatrzymaj węzeł i uruchom ponownie |
| klienci odcięci od węzła | `drain` odcina klientów | `revive` po zakończeniu prac |
| `drain` na cudzym brokerze | brak kontroli nad węzłem | nigdy; tylko własny węzeł |
| wyłączenie węzła zrywa kworum | brak odczekania na zapas kworum | `await_online_quorum_plus_one` przed wyłączeniem |
| to samo przy działającym węźle | inne ciasteczko Erlanga | polecenia z tego samego konta |
| `failed_to_create_feature_flags_file_directory` | brak `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE` | pełny zestaw zmiennych |

## 8. Weryfikacja wyniku

- `rabbitmq-diagnostics -q check_running` kończy się kodem 0 przed poleceniami.
- Po `drain` węzeł nie przyjmuje klientów, po `revive` wraca do pracy.
- `await_online_quorum_plus_one` kończy się przed wyłączeniem węzła.
- Po aktualizacji `check_running` i `check_alarms` zwracają kod 0.
- Po zatrzymaniu własnego węzła porty są wolne.

## 9. Licencja programu

RabbitMQ jest udostępniany na licencji Mozilla Public License 2.0.
Erlang/OTP: Apache 2.0.

Użycie komercyjne bez ograniczeń.
Modyfikacje samego kodu brokera rozpowszechniane dalej muszą zachować MPL dla zmienionych plików.

## 10. Procedury krok po kroku

### 10.1. Węzeł do prób

1. Uruchom `sh "$SKILL_DIR/scripts/wezel-projektu.sh" start NAZWA PORT`.
2. Wczytaj środowisko: `. ./rabbit.env`.
3. Sprawdź nasłuch: `rabbitmq-diagnostics -q listeners` (127.0.0.1).
4. Po pracy: `sh "$SKILL_DIR/scripts/wezel-projektu.sh" stop`.

### 10.2. Aktualizacja pojedynczego węzła projektu

1. Poinformuj klientów o przerwie.
2. Zatrzymaj węzeł: `rabbitmqctl shutdown`.
3. Zainstaluj nową wersję i uruchom węzeł: `rabbitmq-server -detached`.
4. Poczekaj na start: `rabbitmqctl -q await_startup`.
5. Sprawdź `rabbitmq-diagnostics -q check_running` i `check_alarms`.

### 10.3. Przygotowanie węzła klastra do wyłączenia

1. Sprawdź stan: `rabbitmq-diagnostics -q check_running`.
2. Poczekaj na zapas kworum: `rabbitmq-upgrade -n WĘZEŁ await_online_quorum_plus_one -t SEKUNDY`.
3. Przełącz w tryb serwisowy: `rabbitmq-upgrade -n WĘZEŁ drain`.
4. Wyłącz i zaktualizuj węzeł.

### 10.4. Powrót węzła do pracy

1. Poczekaj na start węzła (`await_startup`).
2. Wykonaj `rabbitmq-upgrade -n WĘZEŁ revive`.
3. Wykonaj `post_upgrade`, jeśli aktualizacja tego wymaga.
4. Sprawdź `check_running` i `check_alarms`.

### 10.5. Sprawdzenie rozmiaru klastra

1. Uruchom `rabbitmq-upgrade -n WĘZEŁ has_reached_target_cluster_size`.
2. Odczytaj wynik i kod wyjścia.
3. Jeśli klaster nie osiągnął rozmiaru, poczekaj lub sprawdź dołączanie węzłów.

### 10.6. Porządki po pracy

1. Zatrzymaj własny węzeł: `rabbitmqctl shutdown`.
2. Sprawdź porty: `ss -ltn`.
3. Usuń dane próbne: `rm -r baza` (kosz).
4. Usuń `erl_crash.dump`, jeśli powstał.

### 10.7. Diagnoza „Target node is not running”

1. Sprawdź, czy podano `-n projekt@localhost` albo wczytano `rabbit.env`.
2. Sprawdź, czy węzeł działa: `rabbitmq-diagnostics -n projekt@localhost -q check_running`.
3. Sprawdź konto: ciasteczko Erlanga musi być to samo co serwera.
4. Przeczytaj dziennik węzła w `baza/log`.
5. Jeśli węzła nie ma, uruchom go (`rabbitmq-server -detached`) i poczekaj na `check_running`.

### 10.8. Bezpieczny test trybu serwisowego

1. Uruchom własny węzeł próbny (procedura 10.1).
2. Wykonaj `drain` i sprawdź, że klienci zostali odcięci.
3. Wykonaj `revive` i sprawdź, że węzeł wrócił do pracy.
4. Zatrzymaj węzeł i sprawdź porty.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| tryb serwisowy | stan węzła, w którym nie przyjmuje klientów (`drain`) |
| kworum | większość replik kolejki wymagana do jej pracy |
| kolejka kworum | trwała, replikowana kolejka z logiem Raft |
| klaster | kilka węzłów brokera działających razem |
| węzeł | pojedynczy proces brokera |
| ciasteczko Erlanga | wspólny sekret autoryzujący polecenia |
| `epmd` | demon nazw Erlanga, port 4369 |
| `post_upgrade` | zadania wykonywane po aktualizacji |
| vhost | wirtualny host: odrębna przestrzeń kolejek |
| panel zarządzania | wtyczka `rabbitmq_management` z API HTTP |
| writer | replika strumienia przyjmująca zapisy |
| zapas kworum | liczba replik ponad minimum potrzebne do pracy kolejki |
| sbin | katalog poleceń administracyjnych RabbitMQ |
| nakładka | skrypt w `/danaco-nexus/danaco-programs/bin` uruchamiający polecenie z `sbin` |
| `-detached` | start brokera w tle |
| `await_startup` | polecenie `rabbitmqctl` czekające na start węzła |

## 12. Najczęstsze pytania

**Czy muszę używać `rabbitmq-upgrade` na pojedynczym węźle?**
Nie. Zatrzymaj węzeł (`rabbitmqctl shutdown`) i uruchom ponownie.

**Co znaczy `the command does not apply`?**
Polecenie dotyczy klastra, a węzeł jest pojedynczy.

**Czy `drain` jest bezpieczny?**
Odcina klientów od węzła, więc tylko na własnym węźle projektu.

**Jak wrócić z trybu serwisowego?**
`rabbitmq-upgrade revive`.

**Po co `await_online_quorum_plus_one`?**
By wyłączenie węzła nie zerwało kworum kolejek.

**Dlaczego `Target node is not running`?**
Brakuje `-n projekt@localhost`; domyślny węzeł nie istnieje.

**Jak ograniczyć czas oczekiwania?**
Opcją `-t SEKUNDY`.

**Gdzie sprawdzę stan po aktualizacji?**
`rabbitmq-diagnostics -q check_running` i `check_alarms`.

**Czy `post_upgrade` jest zawsze potrzebne?**
Wykonuje zadania po aktualizacji; stosuj je według potrzeb wydania.

**Czy mogę użyć `drain` do prób na własnym węźle?**
Tak, ale odcina klientów od węzła; po próbie wykonaj `revive`.

**Co zrobić, gdy `revive` nie przywraca klientów?**
Sprawdź `check_running`, alarmy i dziennik w `baza/log`.

**Skąd wiem, że węzeł jest pojedynczy?**
`await_online_quorum_plus_one` odpowiada `the command does not apply`.

**Czy polecenia wymagają uprawnień roota?**
Nie. Wystarczy konto, z którego działa serwer, i to samo ciasteczko Erlanga.

**Czy dane węzła przetrwają zatrzymanie?**
Tak, w `baza/mnesia`.

**Czy mogę aktualizować węzeł bez zatrzymania klientów?**
W klastrze po `drain` i zapasie kworum; na pojedynczym węźle nie.

**Jak długo czeka `await_online_quorum_plus_one`?**
Do czasu ustalonego opcją `-t SEKUNDY`.

## 13. Lista kontrolna przed oddaniem

- [ ] Węzeł podany jawnie (`-n` lub `rabbit.env`).
- [ ] `drain` użyto tylko na własnym węźle.
- [ ] Po `drain` wykonano `revive`.
- [ ] Zapas kworum sprawdzono przed wyłączeniem węzła w klastrze.
- [ ] Na pojedynczym węźle użyto `shutdown` i ponownego startu.
- [ ] Po aktualizacji `check_running` i `check_alarms` zwracają kod 0.
- [ ] Węzeł próbny zatrzymany, porty wolne.
- [ ] Wiadomo, czy węzeł jest pojedynczy, czy w klastrze.
- [ ] Klienci poinformowani o przerwie przy aktualizacji pojedynczego węzła.
- [ ] Wynik `post_upgrade` sprawdzony, jeśli był wykonywany.
- [ ] Ciasteczko Erlanga pochodzi z tego samego konta co serwer.
- [ ] Dane węzła projektu zostały w `baza/` albo usunięte świadomie.
- [ ] Pliki próbne i `erl_crash.dump` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/aktualizacja-wezla.md](references/aktualizacja-wezla.md) | gdy planujesz aktualizację węzła w klastrze, używasz `drain` i `revive` albo sprawdzasz zapas kworum |
| [references/wezel-projektu-i-srodowisko.md](references/wezel-projektu-i-srodowisko.md) | gdy uruchamiasz własny węzeł, polecenie nie widzi węzła albo węzeł pada przy starcie |
| [scripts/wezel-projektu.sh](scripts/wezel-projektu.sh) | gdy trzeba uruchomić lub zatrzymać izolowany węzeł w bieżącym katalogu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-upgrade` · danaco-id-0328 · plik `SKILL.md`
