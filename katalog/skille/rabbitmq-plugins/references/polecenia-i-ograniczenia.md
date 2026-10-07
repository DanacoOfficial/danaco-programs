---
skill: rabbitmq-plugins
danaco-id: danaco-id-0324
program: rabbitmq-plugins
plik: references/polecenia-i-ograniczenia.md
temat: "Polecenia rabbitmq-plugins: list, enable, disable, set, is_enabled, directories; opcje wspólne; wtyczki MQTT i STOMP; ograniczenia"
---

# Polecenia rabbitmq-plugins i ich ograniczenia

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wybierasz podpolecenie `rabbitmq-plugins`, włączasz wtyczkę protokołu (MQTT, STOMP),
sprawdzasz stan wtyczek albo chcesz wiedzieć, czego to polecenie nie robi.

## Spis treści

1. Podpolecenia
2. Opcje wspólne
3. Stan wtyczek na działającym węźle
4. Wtyczki protokołów
5. Bezpieczeństwo włączania
6. Czego nie robi rabbitmq-plugins
7. Typowe błędy

## 1. Podpolecenia

| Podpolecenie | Działanie | `--offline` |
|---|---|---|
| `list` | wypisuje wtyczki i ich stan | nie |
| `enable NAZWA...` | włącza wtyczki (z zależnościami) | tak |
| `disable NAZWA...` | wyłącza wtyczki | tak |
| `set NAZWA...` | ustawia dokładnie podany zestaw wtyczek | tak |
| `is_enabled NAZWA...` | kod 0, gdy wtyczka jest włączona | nie |
| `directories` | katalogi wtyczek | nie |
| `help`, `help PODPOLECENIE` | lista poleceń i opcje | nie |

Wersja narzędzia: `rabbitmq-plugins version` (wypisuje `4.3.6`), działa bez węzła.

## 2. Opcje wspólne

| Opcja | Znaczenie |
|---|---|
| `-n WĘZEŁ`, `--node` | węzeł docelowy, np. `projekt@localhost` |
| `-t SEKUNDY`, `--timeout` | limit czasu połączenia |
| `-q`, `--quiet` | bez komunikatów pomocniczych |
| `--longnames` | długie nazwy węzłów |
| `--offline` | tylko `enable`, `disable`, `set`: zmiana pliku bez węzła |

Domyślny węzeł `rabbit@danaco-nexus` nie istnieje, więc przy pracy z działającym brokerem podawaj `-n` albo
ustaw `RABBITMQ_NODENAME` jak serwer.

## 3. Stan wtyczek na działającym węźle

`rabbitmq-plugins list -E` wypisuje włączone wtyczki. Znaczniki w pierwszej kolumnie: `E` oznacza wtyczkę
włączoną jawnie, gwiazdka że działa w węźle. Zmierzony wiersz: `[E*] rabbitmq_management 4.3.6`. Pełne opcje
filtrowania listy: `rabbitmq-plugins help list`.

## 4. Wtyczki protokołów

Broker obsługuje oprócz AMQP także MQTT i STOMP przez osobne wtyczki. Każda otwiera własny nasłuch. Zasady:

1. Przed włączeniem ustal port i adres nasłuchu w `rabbitmq.conf` i ustaw `127.0.0.1`.
2. Nazwy wtyczek sprawdź w `rabbitmq-plugins list` na działającym węźle.
3. Po włączeniu sprawdź nasłuch (`rabbitmq-diagnostics -q listeners`): nowy wiersz z protokołem wtyczki.
4. Wtyczki protokołów nie włączaj bez potrzeby zlecenia: zwiększają powierzchnię ataku i zużycie zasobów.

## 5. Bezpieczeństwo włączania

- Włączanie wtyczki przy działającym węźle zmienia pracę brokera od razu; rób to tylko na własnym węźle projektu.
- Wtyczka z domyślnym nasłuchem na wszystkich adresach wymaga ustawienia `127.0.0.1` przed startem.
- Zmiany w pliku `enabled_plugins` dokumentuj w raporcie: które wtyczki, po co, jakie porty.

## 6. Czego nie robi rabbitmq-plugins

| Potrzeba | Narzędzie |
|---|---|
| stan węzła, alarmy, nasłuch | `rabbitmq-diagnostics` |
| użytkownicy, vhosty, kolejki, polityki | `rabbitmqctl` |
| kolejki kworum | `rabbitmq-queues` |
| start i zatrzymanie brokera | `rabbitmq-server`, `rabbitmqctl shutdown` |
| konfiguracja portów | `rabbitmq.conf` |

Wtyczki to wyłącznie konfiguracja brokera. Tym poleceniem nie zbadasz ruchu ani kolejek.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES` | domyślny plik tylko do odczytu | `RABBITMQ_ENABLED_PLUGINS_FILE` |
| `Invalid options for this command` | `--offline` z `list` lub `is_enabled` | polecenie bez `--offline` na węźle |
| `Target node is not running` | zła nazwa węzła albo węzeł zatrzymany | `-n projekt@localhost` |
| wtyczka włączona w pliku, a nie działa | zmiana offline czeka na restart | restart węzła |
| nowy nasłuch na wszystkich adresach | brak ustawienia adresu | `rabbitmq.conf` z `127.0.0.1` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-plugins` · danaco-id-0324 · plik `references/polecenia-i-ograniczenia.md`
