---
skill: rabbitmq-streams
danaco-id: danaco-id-0327
program: rabbitmq-streams
plik: references/wezel-projektu-i-srodowisko.md
temat: "Izolowany węzeł RabbitMQ per projekt dla poleceń rabbitmq-streams: zmienne środowiska, porty, ciasteczko Erlanga, start i zatrzymanie, pułapki startu"
---

# Węzeł RabbitMQ projektu i środowisko poleceń

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `rabbitmq-streams` zgłasza `Target node is not running`, gdy uruchamiasz własny węzeł do prób albo gdy węzeł pada przy starcie. Fakty z rejestru (RabbitMQ 4.3.6, zweryfikowano 2026-10-01) i prób z 01.10.2026.

## Skąd polecenie zna węzeł

- Polecenie `/danaco-nexus/danaco-programs/bin/rabbitmq-streams` to nakładka na `/danaco-nexus/danaco-programs/servers/rabbitmq/program/sbin/rabbitmq-streams`.
- Łączy się z węzłem przez Erlang, używając nazwy węzła i ciasteczka.
- Domyślny węzeł `rabbit@danaco-nexus` nie istnieje. Zawsze podawaj `-n projekt@localhost` (to samo, co `RABBITMQ_NODENAME` serwera) albo wczytaj środowisko węzła.
- Ciasteczko Erlanga musi być to samo co węzła. Nakładka bierze `~/.erlang.cookie` albo `/danaco-nexus/danaco-cache/accounts/<konto>/rabbitmq-dom`. Uruchamiaj polecenia z tego samego konta co serwer.

Tabela zmiennych środowiska węzła projektu leży w `SKILL.md`, w rozdziale 4.

Samo `RABBITMQ_BASE` nie wystarcza na Linuksie: węzeł pada z `failed_to_create_feature_flags_file_directory` i `Kernel pid terminated`, zapisując `erl_crash.dump` w katalogu bieżącym.

## Konfiguracja portów

```
listeners.tcp.default = 127.0.0.1:25700
management.tcp.port = 25702
management.tcp.ip = 127.0.0.1
distribution.listener.interface = 127.0.0.1
```

- Bez `distribution.listener.interface = 127.0.0.1` port dystrybucji Erlanga nasłuchuje na `[::]`, czyli na wszystkich interfejsach.
- `epmd` (port 4369) jest wspólny dla hosta i działa na 127.0.0.1.
- Dwa węzły o tej samej nazwie kolidują.

## Start i zatrzymanie

Skrypt `scripts/wezel-projektu.sh`:

1. `start NAZWA PORT` tworzy `rabbit.env` i `baza/rabbitmq.conf`, włącza panel zarządzania (`rabbitmq-plugins --offline enable rabbitmq_management`), uruchamia `rabbitmq-server -detached` i czeka na `check_running` (około 1,8–2 s).
2. Po starcie wczytaj środowisko: `. ./rabbit.env`.
3. `stop` wykonuje `rabbitmqctl shutdown`, które czeka na koniec procesu i wypisuje `… successfully shut down`.

Uwagi:

- Tryb `-detached` nie zgłasza porażki startu; sprawdzaj `check_running`, a przyczyny czytaj w `baza/log/*.log`.
- Panel zarządzania służy tu do utworzenia strumienia przez API; `rabbitmq-streams` sam strumienia nie tworzy.
- Dane zostają w `baza/mnesia`; kolejny start je odtwarza (strumienie, użytkownicy, polityki).
- Usunięcie węzła: zatrzymaj, potem `rm -r baza` (kosz).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | domyślny węzeł albo inne zmienne w powłoce | `-n projekt@localhost` lub `. ./rabbit.env` |
| to samo przy działającym węźle | inne ciasteczko Erlanga | polecenia z tego samego konta |
| `failed_to_create_feature_flags_file_directory` | brak `RABBITMQ_MNESIA_BASE` i `RABBITMQ_LOG_BASE` | pełny zestaw zmiennych |
| `-detached` „działa”, ale węzła nie ma | tryb `-detached` nie raportuje porażki startu | pętla `check_running`, dziennik |
| port dystrybucji na `[::]` | domyślne nasłuchiwanie | `distribution.listener.interface = 127.0.0.1` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-streams` · danaco-id-0327 · plik `references/wezel-projektu-i-srodowisko.md`
