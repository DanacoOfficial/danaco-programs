---
skill: rabbitmq-plugins
danaco-id: danaco-id-0324
program: rabbitmq-plugins
plik: references/plik-enabled-plugins.md
temat: "Plik enabled_plugins: zmienna RABBITMQ_ENABLED_PLUGINS_FILE, tryb --offline, zależności wtyczek, odczyt pliku bez węzła"
---

# Plik enabled_plugins i tryb offline

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy włączasz wtyczki przed startem brokera, gdy `rabbitmq-plugins` kończy się błędem
`EACCES`, gdy musisz sprawdzić, jakie wtyczki są włączone, nie mając działającego węzła, albo gdy chcesz wiedzieć,
dlaczego włączenie jednej wtyczki dodaje kilka.

## Spis treści

1. Czym jest plik enabled_plugins
2. Miejsce pliku i zmienna
3. Tryb --offline
4. Zależności wtyczek
5. Odczyt pliku bez węzła
6. Skrypty paczki
7. Włączanie przy działającym węźle
8. Typowe błędy

## 1. Czym jest plik enabled_plugins

Plik `enabled_plugins` zawiera listę wtyczek, które broker uruchamia przy starcie. Ma postać listy Erlanga, na
przykład `[rabbitmq_management,rabbitmq_management_agent,rabbitmq_web_dispatch].`. Polecenie `rabbitmq-plugins`
zmienia ten plik, a przy działającym węźle także samą pracę brokera.

## 2. Miejsce pliku i zmienna

Domyślny plik leży w katalogu programu, który jest tylko do odczytu. Bez zmiennej `RABBITMQ_ENABLED_PLUGINS_FILE`
polecenie `--offline enable` próbuje tam pisać i kończy się błędem `EACCES`. Zawsze ustaw plik w katalogu
projektu:

```
RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins rabbitmq-plugins --offline enable rabbitmq_management
```

Tę samą zmienną musi mieć serwer przy starcie (`rabbitmq-server -detached`), inaczej broker odczyta domyślny
plik, w którym panelu nie ma. Katalog `rabbit/` musi istnieć.

## 3. Tryb --offline

`--offline` zmienia plik `enabled_plugins` bez działającego węzła. Obowiązuje wyłącznie dla trzech poleceń:

| Polecenie | Z `--offline` |
|---|---|
| `enable` | tak |
| `disable` | tak |
| `set` | tak |
| `list` | nie: kończy się komunikatem `Invalid options for this command` |

Zmiana w trybie offline zaczyna działać po (ponownym) starcie brokera. Wynik polecenia zawiera informację o
liczbie wtyczek, na przykład `Set 3 plugins`, oraz o tym, że zmiana jest offline.

## 4. Zależności wtyczek

Włączenie `rabbitmq_management` dodaje do pliku także wtyczki zależne: `rabbitmq_management_agent` i
`rabbitmq_web_dispatch`, razem 3 wtyczki. Nie usuwaj ich ręcznie: `disable rabbitmq_management` wyłącza panel, a
wtyczki zależne zostają usunięte z listy automatycznie, o ile nic innego ich nie wymaga.

## 5. Odczyt pliku bez węzła

Ponieważ `list --offline` nie działa, listę wtyczek z pliku odczytasz skryptem paczki:

```
bash $SKILL_DIR/scripts/lista-wlaczonych.sh rabbit/enabled_plugins
```

Skrypt usuwa nawiasy, kropkę i spacje z pliku i wypisuje nazwy po jednej w wierszu. Plik nieczytelny kończy się
kodem 1. Dla działającego węzła użyj `rabbitmq-plugins list -E`.

## 6. Skrypty paczki

| Skrypt | Działanie |
|---|---|
| `scripts/wlacz-wtyczki.sh PLIK WTYCZKA...` | `--offline enable` z plikiem projektu; odmawia pliku w `/danaco-nexus/danaco-programs`; wypisuje zawartość pliku |
| `scripts/lista-wlaczonych.sh PLIK` | nazwy wtyczek z pliku, po jednej w wierszu |
| `scripts/wezel-projektu.sh` | izolowany węzeł prób, opcjonalnie z panelem |

## 7. Włączanie przy działającym węźle

`rabbitmq-plugins enable NAZWA` bez `--offline` zmienia plik i uruchamia wtyczkę w działającym węźle. Węzeł
wskazujesz opcją `-n projekt@localhost` albo zmienną `RABBITMQ_NODENAME`. Wtyczki z własnymi portami (panel,
MQTT, STOMP) otwierają nowe nasłuchy, więc przed włączeniem ustal adres i port w `rabbitmq.conf`.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EACCES` przy `--offline enable` | domyślny plik w katalogu programu (tylko odczyt) | `RABBITMQ_ENABLED_PLUGINS_FILE` w projekcie |
| `Invalid options for this command` | `--offline` z `list` | `lista-wlaczonych.sh` albo `list -E` na węźle |
| panel nie działa po starcie | serwer startował bez tej samej zmiennej pliku | ta sama zmienna u serwera i narzędzia |
| brak katalogu pliku | katalog `rabbit/` nie istnieje | `mkdir -p` (robi to skrypt) |
| wtyczka włączona, ale nieaktywna | zmiana offline czeka na restart | zatrzymaj i uruchom węzeł |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-plugins` · danaco-id-0324 · plik `references/plik-enabled-plugins.md`
