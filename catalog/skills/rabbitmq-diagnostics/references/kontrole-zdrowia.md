---
skill: rabbitmq-diagnostics
danaco-id: danaco-id-0323
program: rabbitmq-diagnostics
plik: references/kontrole-zdrowia.md
temat: "Kontrole zdrowia węzła RabbitMQ: ping, check_running, check_alarms, limit czasu, oczekiwanie po starcie, kody wyjścia, skrypt kontrola-zdrowia.sh"
---

# Kontrole zdrowia węzła RabbitMQ

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz kontrolę zdrowia dla skryptu wdrożenia albo monitoringu, gdy `check_running`
zwraca błąd tuż po starcie, gdy `ping` wisi minutę albo gdy ustalasz, czy węzeł działa i nie ma alarmów.

## Spis treści

1. Polecenia kontrolne
2. Kody wyjścia
3. Limit czasu
4. Oczekiwanie po starcie
5. Skrypt kontrola-zdrowia.sh
6. Węzeł projektu w poleceniach
7. Kontrola krok po kroku
8. Typowe błędy

## 1. Polecenia kontrolne

| Polecenie | Pytanie | Zmienia stan |
|---|---|---|
| `ping` | czy węzeł odpowiada | nie |
| `status` | pełny stan węzła (wersja, pamięć, nasłuch, wtyczki) | nie |
| `is_running` | czy aplikacja RabbitMQ działa | nie |
| `check_running` | to samo jako kontrola z kodem wyjścia | nie |
| `alarms` | lista alarmów pamięci i dysku | nie |
| `check_alarms` | kontrola braku alarmów z kodem wyjścia | nie |
| `listeners` | porty i protokoły, na których węzeł nasłuchuje | nie |
| `maybe_stuck` | podejrzane zawieszone procesy | nie |
| `version` | wersja narzędzia (działa bez węzła) | nie |

`rabbitmq-diagnostics` jest wyłącznie do odczytu. Zmiany (użytkownicy, vhosty, kolejki) wykonuje `rabbitmqctl`.

## 2. Kody wyjścia

`check_running` i `check_alarms` kończą się kodem różnym od zera, gdy węzeł nie działa albo są alarmy; nadają się
do kontroli skryptów i CI. Zaraz po `rabbitmq-server -detached` `check_running` zwraca błąd
`not running or has not fully booted`, więc odczekaj w pętli.

## 3. Limit czasu

Przy wyłączonym węźle `ping` czeka domyślnie 60 sekund. W skryptach zawsze dodawaj `-t 5` (limit w sekundach).
Zmierzone: `ping` po zatrzymaniu węzła z `-t 5` kończy się po 5 s błędem połączenia.

```
rabbitmq-diagnostics -q -n projekt@localhost -t 5 ping
```

## 4. Oczekiwanie po starcie

Węzeł startuje w około 2 sekundy, ale `rabbitmq-server -detached` wraca od razu i nie zgłasza porażki startu.
Czekaj pętlą na `check_running`:

```
until rabbitmq-diagnostics -q -t 5 check_running > /dev/null 2>&1; do sleep 0.5; done
```

Pętla powinna mieć limit prób; w razie niepowodzenia przeczytaj logi w `baza/log`. Skrypt
`wezel-projektu.sh uruchom` robi to samo z limitem około minuty.

## 5. Skrypt kontrola-zdrowia.sh

```
bash $SKILL_DIR/scripts/kontrola-zdrowia.sh projekt@localhost 30
```

| Argument | Znaczenie |
|---|---|
| 1. węzeł | nazwa w postaci `nazwa@localhost` |
| 2. sekundy oczekiwania | opcjonalnie; czas, przez który skrypt czeka na start węzła |

Wyniki: `zdrowy: <węzeł> działa, brak alarmów` (kod 0), `niezdrowy: węzeł ... nie działa albo nie dokończył
startu` (kod 1), `niezdrowy: ... są alarmy` (kod 1). Każde wywołanie `rabbitmq-diagnostics` ma limit 5 s.

## 6. Węzeł projektu w poleceniach

Domyślny węzeł `rabbit@danaco-nexus` nie istnieje. Podawaj węzeł projektu jawnie opcją `-n projekt@localhost`
albo ustaw zmienną `RABBITMQ_NODENAME` tak jak serwer. Opcje wspólne: `-n WĘZEŁ`, `-t SEKUNDY`, `--longnames`,
`-q` (bez komunikatów). Pomoc: `rabbitmq-diagnostics help` oraz `rabbitmq-diagnostics help PODPOLECENIE`.

## 7. Kontrola krok po kroku

1. `rabbitmq-diagnostics version`: narzędzie działa (wypisuje `4.3.6`).
2. `rabbitmq-diagnostics -q -n projekt@localhost -t 5 ping`: węzeł odpowiada.
3. `check_running`: aplikacja działa.
4. `check_alarms`: brak alarmów pamięci i dysku.
5. `listeners`: nasłuch tylko na `127.0.0.1`.
6. Wynik zapisz w raporcie z nazwą węzła i czasem kontroli.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Target node is not running` | węzeł zatrzymany albo zła nazwa węzła | `-n projekt@localhost`, sprawdź start |
| `ping` wisi minutę | brak `-t` przy wyłączonym węźle | `-t 5` |
| `check_running` błąd tuż po starcie | węzeł nie dokończył startu | pętla z oczekiwaniem |
| błąd mimo działającego węzła | inne ciasteczko Erlanga albo inne konto | to samo konto co serwer |
| `check_alarms` kod niezerowy | alarm pamięci lub dysku | `alarms`, zwolnij zasoby |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rabbitmq-diagnostics` · danaco-id-0323 · plik `references/kontrole-zdrowia.md`
