---
skill: rabbitmqctl
danaco-id: danaco-id-0329
program: rabbitmqctl
plik: references/wezel-projektu-i-srodowisko.md
temat: "Izolowany węzeł RabbitMQ per projekt: zmienne środowiska, konfiguracja portów, start, ciasteczko Erlanga, epmd, zatrzymanie shutdown i stop, pułapki startu"
---

# Węzeł RabbitMQ projektu i środowisko poleceń

**Kiedy czytać ten plik.** Sięgnij po niego, gdy polecenie `rabbitmqctl` zgłasza `Target node is not running`, gdy uruchamiasz własny węzeł do prób, gdy węzeł pada przy starcie z `failed_to_create_feature_flags_file_directory` albo gdy trzeba zatrzymać węzeł i zwolnić porty. Fakty z rejestru (RabbitMQ 4.3.6, zweryfikowano 2026-10-01) i prób z 01.10.2026.

## Skąd polecenia znają węzeł

- Sześć poleceń w `/danaco-nexus/danaco-programs/bin/` to nakładki na `/danaco-nexus/danaco-programs/servers/rabbitmq/program/sbin/`.
- Łączą się z węzłem przez Erlang, a do tego potrzebują nazwy węzła i ciasteczka.
- Domyślny węzeł `rabbit@danaco-nexus` nie istnieje. Zawsze podawaj `-n projekt@localhost` (to samo, co `RABBITMQ_NODENAME` serwera) albo wczytaj środowisko węzła.
- Ciasteczko Erlanga musi być to samo co węzła. Nakładki biorą `~/.erlang.cookie` albo `/danaco-nexus/danaco-cache/accounts/<konto>/rabbitmq-dom` (gdy dom jest zamknięty). Uruchamiaj polecenia z tego samego konta co serwer.
- Start i zatrzymanie brokera opisuje skill `uslugi-zaplecza-na-zadanie`; ten skill dotyczy poleceń do już działającego węzła.

## Zmienne środowiska węzła projektu

| Zmienna | Znaczenie |
|---|---|
| `RABBITMQ_BASE` | katalog bazowy węzła |
| `RABBITMQ_MNESIA_BASE` | dane węzła; domyślnie katalog programu, tylko do odczytu |
| `RABBITMQ_LOG_BASE` | dzienniki; jak wyżej |
| `RABBITMQ_NODENAME` | nazwa węzła, np. `projekt@localhost`; unikalna per projekt |
| `RABBITMQ_ENABLED_PLUGINS_FILE` | plik z włączonymi wtyczkami |
| `RABBITMQ_CONFIG_FILE` | ścieżka konfiguracji bez rozszerzenia |
| `RABBITMQ_DIST_PORT` | port dystrybucji Erlanga |

Samo `RABBITMQ_BASE` nie wystarcza na Linuksie. Węzeł pada wtedy z `failed_to_create_feature_flags_file_directory` i `Kernel pid terminated`, zapisując `erl_crash.dump` w katalogu bieżącym. Brakuje `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE`.

## Konfiguracja portów

Plik `rabbitmq.conf` węzła projektowego:

```
listeners.tcp.default = 127.0.0.1:25673
management.tcp.port = 25675
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
```

- Bez `distribution.listener.interface = 127.0.0.1` port dystrybucji Erlanga nasłuchuje na `[::]`, czyli na wszystkich interfejsach.
- Porty własne (AMQP, dystrybucja, panel HTTP) nie kolidują z innymi projektami.
- `epmd` (port 4369) jest wspólny dla hosta i działa na 127.0.0.1.
- Dwa węzły o tej samej nazwie kolidują, więc nazwa musi być własna dla projektu.

## Start izolowanego węzła

Skrypt `scripts/wezel-projektu.sh` wykonuje poniższe kroki:

1. Tworzy katalog `baza` i plik `rabbit.env` ze zmiennymi.
2. Zapisuje `baza/rabbitmq.conf` z portami na 127.0.0.1.
3. Włącza panel zarządzania bez węzła: `rabbitmq-plugins --offline enable rabbitmq_management`.
4. Uruchamia `rabbitmq-server -detached`, który wraca od razu (0,01 s).
5. Czeka pętlą na `rabbitmq-diagnostics -q check_running`; węzeł jest gotowy po około 1,8–2 s.

Po starcie wczytaj środowisko w swojej powłoce: `. ./rabbit.env`. Bez tego polecenia łączą się z domyślnym węzłem `rabbit@<host>`, którego nie ma.

Uwagi:

- Tryb `-detached` nie zgłasza porażki startu. Sprawdzaj `check_running` i `listeners`, a przyczyny czytaj w `baza/log/*.log`.
- Opcja `--offline` obowiązuje wyłącznie dla `enable`, `disable` i `set`. `rabbitmq-plugins list --offline` kończy się błędem `Invalid options for this command`.
- Pamięć węzła z panelem po starcie to około 200 MB RSS procesu `beam.smp`.

## Zatrzymanie

```
. ./rabbit.env
rabbitmqctl shutdown
ss -ltn | grep -c ':2567[345]'
```

- `shutdown` czeka na zakończenie procesu i wypisuje `… successfully shut down`.
- `rabbitmqctl stop` też działa (0,3 s), ale wymaga pliku PID węzła lokalnego i nie czeka na koniec maszyny wirtualnej. W skryptach pewniejszy jest `shutdown`.
- Po zatrzymaniu porty są zwolnione (ostatni wiersz wypisuje 0).
- Dane zostają w `baza/mnesia` (kolejki, użytkownicy, polityki); kolejny start z tymi samymi zmiennymi je odtwarza.
- Usunięcie węzła: zatrzymaj, potem `rm -r baza` (kosz).
- Zaraz po starcie polecenia zwracają `requires the rabbit app to be running`; poczekaj najpierw na `rabbitmq-diagnostics ping`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `failed_to_create_feature_flags_file_directory`, `Kernel pid terminated`, `erl_crash.dump` | brak `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE` | zmienne jak wyżej; usuń `erl_crash.dump` poleceniem `rm` |
| `-detached` „działa”, ale `listeners` zgłasza błąd | tryb `-detached` nie raportuje porażki startu | pętla `check_running`, dziennik w `baza/log` |
| `unable to perform an operation on node … Target node is not running` | węzeł zatrzymany albo inne zmienne w tej powłoce | `. ./rabbit.env` albo `-n projekt@localhost` |
| to samo przy działającym węźle | inne ciasteczko Erlanga (inne konto lub `HOME`) | polecenia z tego samego konta |
| port dystrybucji na `[::]` | domyślne nasłuchiwanie Erlanga | `distribution.listener.interface = 127.0.0.1` |
| kolizja nazwy węzła | dwa projekty z tym samym `RABBITMQ_NODENAME` | unikalna nazwa per projekt |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmqctl` · danaco-id-0329 · plik `references/wezel-projektu-i-srodowisko.md`
