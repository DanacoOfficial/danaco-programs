---
skill: rabbitmq-diagnostics
danaco-id: danaco-id-0323
program: rabbitmq-diagnostics
plik: references/wezel-i-ciasteczko.md
temat: "Węzeł RabbitMQ projektu: nazwa, ciasteczko Erlanga, zmienne RABBITMQ_*, porty, epmd, start i zatrzymanie skryptem wezel-projektu.sh"
---

# Węzeł projektu, nazwa i ciasteczko Erlanga

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `rabbitmq-diagnostics` nie łączy się z węzłem, gdy uruchamiasz własny izolowany
węzeł do prób, gdy widzisz błąd o ciasteczku albo gdy nazwy węzłów dwóch projektów kolidują.

## Spis treści

1. Jak narzędzie łączy się z węzłem
2. Nazwa węzła
3. Ciasteczko Erlanga
4. Zmienne węzła projektu
5. Porty i epmd
6. Skrypt wezel-projektu.sh
7. Zatrzymanie
8. Typowe błędy

## 1. Jak narzędzie łączy się z węzłem

`rabbitmq-diagnostics` (i pozostałe polecenia administracyjne) łączy się z węzłem przez Erlanga: potrzebuje nazwy
węzła i ciasteczka (wspólnego sekretu). Bez zgodności obu połączenie się nie uda.

## 2. Nazwa węzła

Domyślna nazwa to `rabbit@danaco-nexus`; taki węzeł nie istnieje. Węzeł projektu ma własną nazwę, np.
`projekt@localhost`, ustawianą zmienną `RABBITMQ_NODENAME` przy starcie serwera. Narzędzia dostają tę samą nazwę
przez `-n projekt@localhost` albo przez tę samą zmienną. Nazwa musi być unikalna w obrębie hosta: dwa węzły o tej
samej nazwie kolidują.

## 3. Ciasteczko Erlanga

Ciasteczko musi być takie samo u serwera i u narzędzia. Nakładki poleceń biorą je z `~/.erlang.cookie` albo z
`/danaco-nexus/danaco-cache/accounts/<konto>/rabbitmq-dom`, gdy katalog domowy jest zamknięty do zapisu. Wniosek: uruchamiaj
narzędzia z tego samego konta co serwer. Inne konto lub inny `HOME` daje błąd połączenia mimo działającego węzła.

## 4. Zmienne węzła projektu

| Zmienna | Znaczenie |
|---|---|
| `RABBITMQ_BASE` | katalog bazowy (samo to nie wystarcza na Linuksie) |
| `RABBITMQ_MNESIA_BASE` | katalog danych |
| `RABBITMQ_LOG_BASE` | katalog logów |
| `RABBITMQ_NODENAME` | nazwa węzła, `projekt@localhost` |
| `RABBITMQ_ENABLED_PLUGINS_FILE` | plik z listą włączonych wtyczek |
| `RABBITMQ_CONFIG_FILE` | plik konfiguracji (bez rozszerzenia) |
| `RABBITMQ_DIST_PORT` | port dystrybucji Erlanga |

Samo `RABBITMQ_BASE` nie wystarcza: węzeł padał z `failed_to_create_feature_flags_file_directory` i
`Kernel pid terminated`, zapisując `erl_crash.dump` w katalogu bieżącym, bo brakowało `RABBITMQ_MNESIA_BASE`
i `RABBITMQ_LOG_BASE` (domyślnie wskazują katalog programu, tylko do odczytu). Tryb `-detached` nie zgłasza tej
porażki, więc sprawdzaj `check_running` i logi.

## 5. Porty i epmd

W `rabbitmq.conf` ustaw nasłuch wyłącznie na `127.0.0.1`: `listeners.tcp.default = 127.0.0.1:PORT`. Bez
`distribution.listener.interface = 127.0.0.1` port dystrybucji nasłuchuje na `[::]` (wszystkie interfejsy).
Demon `epmd` (port 4369) jest wspólny dla całego hosta i działa na `127.0.0.1`. Porty własne projektu nie
mogą kolidować z innymi zleceniami.

## 6. Skrypt wezel-projektu.sh

```
bash $SKILL_DIR/scripts/wezel-projektu.sh uruchom wezel 26673 diag
. wezel/rabbit.env
rabbitmq-diagnostics -q listeners
bash $SKILL_DIR/scripts/wezel-projektu.sh zatrzymaj wezel
```

`uruchom KATALOG PORT [NAZWA] [z-panelem]` tworzy `baza/rabbitmq.conf` i `rabbit.env`, startuje węzeł
`NAZWA@localhost` w tle i czeka do około minuty na `check_running`. Porty: AMQP `PORT`, dystrybucja `PORT+1`,
panel HTTP `PORT+2`. Argument `z-panelem` włącza wtyczkę `rabbitmq_management` offline przed startem. Zmienne dla
narzędzi ustawia `. KATALOG/rabbit.env`.

## 7. Zatrzymanie

`wezel-projektu.sh zatrzymaj KATALOG` wykonuje `rabbitmqctl -q shutdown`. Polecenie czeka na zakończenie procesu.
Dane zostają w `baza/mnesia`; kolejny start je odtwarza. Usunięcie węzła: zatrzymaj, potem `rm -r` katalogu
(trafia do kosza). Po zatrzymaniu sprawdź, że porty są wolne (`ss -ltn`).

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` przy działającym węźle | domyślna nazwa albo inne konto | `-n projekt@localhost`, to samo konto |
| `erl_crash.dump` w katalogu | brak MNESIA_BASE i LOG_BASE | pełny zestaw zmiennych |
| dystrybucja na `[::]` | domyślne nasłuchiwanie | `distribution.listener.interface = 127.0.0.1` |
| kolizja nazw | dwa węzły o tej samej nazwie | unikalna nazwa |
| `-detached` „działa”, ale nic nie odpowiada | start nie powiódł się cicho | pętla `check_running`, logi |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `references/wezel-i-ciasteczko.md`
