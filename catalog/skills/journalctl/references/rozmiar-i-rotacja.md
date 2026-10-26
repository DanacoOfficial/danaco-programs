---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/rozmiar-i-rotacja.md
temat: "Rozmiar, tempo przyrostu i rotacja dziennika: pomiar bez czyszczenia, opis opcji --vacuum-* i limitów journald"
---

# Rozmiar i rotacja dziennika

## Kiedy czytać ten plik

Gdy pytanie brzmi „ile miejsca zajmują logi", „od kiedy sięga dziennik", „dlaczego brakuje starych wpisów",
„kto produkuje najwięcej logów". Agent **mierzy i opisuje**; czyszczenia, rotacji i zmian konfiguracji nie
wykonuje (decyzja właściciela, `SKILL.md` sekcja 6).

## 1. Pomiary tylko do odczytu

| Pytanie | Polecenie | Stan danaco-nexus 11.10.2026 |
|---|---|---|
| ile zajmuje dziennik | `sudo journalctl --disk-usage` | 1007M (bez `sudo` widać tylko pliki konta) |
| od kiedy sięga | `sudo journalctl -q --list-boots \| head -n 1` | pierwszy rozruch 28.09.2026 03:21 |
| ile rozruchów | `sudo journalctl -q --list-boots \| wc -l` | 3 |
| limity | `cat /etc/systemd/journald.conf.d/*.conf` | `SystemMaxUse=1G`, `SystemKeepFree=5G` |
| pliki dziennika | `sudo ls -l /var/log/journal/*/` | pliki `system@...journal` (archiwalne) i `system.journal` (aktywny) |
| tempo przyrostu | wpisy i rozmiar w oknie godziny (niżej) | 29 145 wpisów w godzinie, 15 MB w JSON |
| kto produkuje najwięcej | ranking po źródle w oknie (niżej) | `session-412.scope`, `ssh.service` |

Pomiar tempa:

```bash
sudo journalctl -q --no-pager --since -1h -o json --output-fields=_SYSTEMD_UNIT,SYSLOG_IDENTIFIER,MESSAGE > $TMPDIR/godzina.ndjson
wc -l < $TMPDIR/godzina.ndjson
duckdb -markdown -c "SELECT COALESCE(_SYSTEMD_UNIT,SYSLOG_IDENTIFIER,'-') AS zrodlo, count(*) AS wpisy, round(sum(length(MESSAGE))/1024) AS kib FROM read_json('$TMPDIR/godzina.ndjson',format='newline_delimited',columns={_SYSTEMD_UNIT:'VARCHAR',SYSLOG_IDENTIFIER:'VARCHAR',MESSAGE:'VARCHAR'},ignore_errors=true) GROUP BY ALL ORDER BY kib DESC LIMIT 5"
```

Plik JSON (15 MB na godzinę) jest wielokrotnie większy od zajętości binarnej; to tylko miara względna
źródeł, nie rozmiar dziennika na dysku. Po pomiarze usuń plik.

## 2. Jak rotacja wypiera stare wpisy

Dziennik rośnie do `SystemMaxUse` (tu 1G), potem `systemd-journald` usuwa **najstarsze pliki archiwalne**; rozruch
sprzed kilkunastu dni znika po jednym dniu intensywnych logów. Dowód z danaco-nexus: dziennik zajmuje 1007M, czyli
całe 1G limitu, a sięga rozruchu z 28.09.2026; przy tempie rzędu 77 MB na dobę (1007M w ok. 13 dni) ma pojemność około
dwóch tygodni. Zdarzenie starsze niż najstarszy wiersz `--list-boots` jest nieodwracalnie poza dziennikiem; szukaj w
plikach tekstowych (`/var/log/syslog*`, `/var/log/apt/history.log`) albo w pamięci narzędzi monitorujących.

`SystemKeepFree=5G` dodatkowo ogranicza dziennik, gdy wolne miejsce na dysku spada poniżej 5G; dziennik jest
wtedy zmniejszany bez udziału `SystemMaxUse`. Dziennik leży na dysku systemowym `/` (30 GB, 13 GB wolnego 11.10.2026), więc wolne miejsce jest
tu realnym ograniczeniem (`df -h /var/log/journal`).

## 3. Opcje, które zmieniają dziennik (tylko opis)

| Polecenie | Skutek | Kto |
|---|---|---|
| `journalctl --vacuum-size=500M` | usuwa najstarsze pliki archiwalne, aż rozmiar spadnie do 500M | właściciel |
| `journalctl --vacuum-time=14d` | usuwa pliki starsze niż 14 dni | właściciel |
| `journalctl --vacuum-files=5` | zostawia 5 plików archiwalnych | właściciel |
| `journalctl --rotate` | zamyka aktywny plik i zakłada nowy | właściciel |
| `journalctl --flush` | przenosi dziennik z `/run` do `/var` | właściciel |
| edycja `/etc/systemd/journald.conf.d/` + restart `systemd-journald` | zmiana limitów trwale | właściciel |

`--vacuum-*` kasuje trwale i z pominięciem kosza serwera. Przed każdym użyciem właściciel dostaje od agenta:
ile zajmuje dziennik, od kiedy sięga, co dokładnie zostanie usunięte (które rozruchy i okresy) oraz propozycję
trwałego limitu zamiast jednorazowego czyszczenia. Agent nie wykonuje tych poleceń, także na własnych
jednostkach próbnych (dotyczą całego dziennika).

## 4. Co robić, gdy dziennik jest za duży albo za krótki

| Objaw | Przyczyna do sprawdzenia | Propozycja dla właściciela |
|---|---|---|
| dziennik 1G, sięga tylko kilku dni | jeden gadatliwy proces (ranking źródeł) | napraw źródło (poziom logowania, pętla błędu), nie czyść dziennika |
| 60 tysięcy wierszy błędu w kwadrans z jednego programu | pętla programu | zatrzymanie procesu przez jego właściciela |
| za mało historii na analizę | limit 1G przy dużym ruchu | wyższy `SystemMaxUse` albo osobne przechowywanie wybranych usług |
| `Suppressed N messages` w dzienniku | limit szybkości journald (`RateLimitBurst`) | zmiana limitu szybkości albo naprawa źródła |
| dysk zapełniony | dziennik rzadko jest przyczyną; sprawdź `du` katalogów | analiza miejsca (`dust`, `du`, `ncdu`), nie czyszczenie dziennika |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/rozmiar-i-rotacja.md`
