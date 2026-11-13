---
name: systemctl
description: "Stan usług i jednostek systemd 259: czy usługa działa (is-active, status), które jednostki są w stanie failed, kiedy uruchomią się timery (list-timers), właściwości jednostki do skryptu (show), stan całego systemu (is-system-running). Używaj zawsze, gdy pytanie dotyczy usługi serwera: czy działa, dlaczego padła, od kiedy działa, kiedy uruchomi się zadanie okresowe, a także przy diagnozie „system degraded”. Agent tylko odczytuje stan; start, stop, restart i enable usług wykonuje właściciel albo konto `danaco-official` na jego polecenie. Dziennik usługi czyta journalctl -u."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, odczyt stanu bez sudo; zmiany usług wyłącznie na polecenie właściciela; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0346
  program: systemctl
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "systemd 259 (259.5-0ubuntu3.4)"
  przepisy: bez-uruchomienia
---

# systemctl — stan usług i jednostek systemd

Przepisy z `systemctl` są oznaczone jako bez uruchomienia, bo test paczek zabrania tego polecenia
w przepisach (ochrona usług produkcyjnych). Polecenia odczytu z tej paczki sprawdzono ręcznie
10.10.2026. Przepisy uruchamiane dotyczą aliasów `systemd-analyze` i `timedatectl`.

## Zasady

1. Zawsze `--no-pager`: bez niego `status` otwiera `less` i zawiesza wywołanie.
2. Do kontroli w skryptach `is-active --quiet` (kod 0 lub różny od 0), nie `status`: `status` kończy się
   kodem 3 dla zatrzymanej usługi, a kodem 4 dla nieistniejącej.
3. Do parsowania `show -p Właściwość` (`ActiveState`, `SubState`, `MainPID`, `ExecMainStartTimestamp`,
   `NRestarts`, `Result`), nie tekst `status`.
4. Odczyt stanu nie wymaga sudo. Dziennik usługi w `status` bez sudo bywa niepełny; pełny daje
   `sudo journalctl -u usługa`.
5. Zmiany (`start`, `stop`, `restart`, `enable`, `daemon-reload`) wykonuje się tylko na polecenie
   właściciela i po podaniu, co dokładnie się zmieni. Jednostki własne leżą w `/etc/systemd/system`.

## Polecenia odczytu

| Polecenie | Do czego |
|---|---|
| `systemctl is-active usługa` | `active`, `inactive`, `failed`, `activating` |
| `systemctl status usługa --no-pager -n 20` | stan i ostatnie 20 wpisów dziennika |
| `systemctl show -p ActiveState,SubState,MainPID usługa` | wartości do skryptu |
| `systemctl --failed --legend=no --plain` | jednostki w stanie failed |
| `systemctl is-system-running` | `running` albo `degraded` (jest jednostka failed) |
| `systemctl list-timers --no-pager` | najbliższe i ostatnie uruchomienia timerów |
| `systemctl list-units --type=service --state=running --no-pager` | działające usługi |
| `systemctl cat usługa` | treść pliku jednostki z nadpisaniami |
| `systemctl list-dependencies usługa` | zależności |

## Przepisy

### Przepis 1. Czy usługa działa (kontrola w skrypcie)

```bash przepis-bez-uruchomienia
# powód: test paczek zabrania polecenia systemctl w przepisach uruchamianych
systemctl is-active --quiet danaco-caddy && echo dziala || echo nie-dziala
systemctl show -p ActiveState,SubState,MainPID,ExecMainStartTimestamp danaco-caddy
```

Sprawdzone 10.10.2026: `ActiveState=active`, `SubState=running`.

### Przepis 2. Jednostki w stanie failed i stan systemu

```bash przepis-bez-uruchomienia
# powód: test paczek zabrania polecenia systemctl w przepisach uruchamianych
systemctl is-system-running
systemctl --failed --legend=no --plain
```

Sprawdzone 10.10.2026: `degraded`, failed `danaco-programs-write-check.service`. Przyczynę podaje
`sudo journalctl -u danaco-write-check -n 50 --no-pager`.

### Przepis 3. Najbliższe uruchomienia timerów

```bash przepis-bez-uruchomienia
# powód: test paczek zabrania polecenia systemctl w przepisach uruchamianych
systemctl list-timers --no-pager | head -10
```

### Przepis 4. Kiedy zadziała wyrażenie OnCalendar

```bash przepis
LC_ALL=C systemd-analyze calendar --iterations=2 'Mon *-*-* 09:00'
# oczekiwane: Normalized form: Mon *-*-* 09:00:00
# oczekiwane: Iteration #2
```

Czas serwera to UTC: `09:00` w timerze to 11:00 albo 10:00 w Warszawie.

### Przepis 5. Sprawdzenie pliku jednostki przed instalacją

```bash przepis
printf '[Unit]\nDescription=Test\n[Service]\nType=oneshot\nExecStart=/bin/true\n' > test-jednostka.service
systemd-analyze verify ./test-jednostka.service 2>/dev/null && echo jednostka-poprawna
# oczekiwane: jednostka-poprawna
```

`verify` wypisuje też ostrzeżenia o innych jednostkach systemu; liczy się kod wyjścia.

### Przepis 6. Strefa czasowa i synchronizacja zegara

```bash przepis
timedatectl show -p Timezone -p NTPSynchronized
# oczekiwane: Timezone=UTC
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wywołanie wisi | `status` otworzył pager | `--no-pager` |
| skrypt przerywa się na `status` | kod 3 dla zatrzymanej usługi | `is-active --quiet` |
| `status` pokazuje mało wpisów dziennika | brak uprawnień do dziennika | `sudo journalctl -u` |
| timer uruchamia się o złej godzinie | serwer w UTC | `systemd-analyze calendar` |
| `degraded` po aktualizacji | jednostka w stanie failed | `--failed`, potem `journalctl -u` |

## Aliasy

`systemd-analyze` (czas rozruchu `blame`, `verify`, `calendar`, `security`), `timedatectl` (czas,
strefa, NTP), `resolvectl` (DNS systemd-resolved: `status`, `query`), `loginctl` (sesje),
`networkctl` (łącza systemd-networkd), `busctl` (D-Bus) pochodzą z systemd i opisuje je ta paczka.

## Powiązane programy

`journalctl` (dziennik usług), `ps` (procesy usługi), `ss` (porty usługi), `danaco-diagnostic`
(zbiorczy stan serwera).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `systemctl` · danaco-id-0346 · plik `SKILL.md`
