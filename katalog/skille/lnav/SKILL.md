---
name: lnav
description: "Analizuje dzienniki jako tabele SQL (lnav 0.14.1): rozpoznaje format sam (syslog, logi dostępu WWW combined, Caddy JSON, journald JSON), scala wiele plików w jednej osi czasu, czyta pliki .gz i standardowe wejście, filtruje wiersze, robi histogram zdarzeń, eksportuje wyniki do CSV i JSON i przyjmuje własne formaty JSON aplikacji. Na serwerze zawsze w trybie bez interfejsu (-n). Używaj zawsze, gdy zadanie brzmi: policz błędy w logu według poziomu, które adresy dają 404 albo 500, najwolniejsze żądania z logu Caddy, oś czasu incydentu z kilku dzienników, błędy w oknach czasu, log aplikacji w JSON do tabeli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, wyłącznie z -n; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0296
  program: lnav
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.14.1"
---

# lnav — dzienniki jako tabele SQL

lnav (Log File Navigator) wczytuje dzienniki, rozpoznaje format i udostępnia każdy format jako tabelę SQLite
(`syslog_log`, `access_log`, `caddy_log`, `journald_json_log`) oraz wspólny widok `all_logs`. Na serwerze działa
wyłącznie w trybie wsadowym: `-n`, a polecenia i zapytania podaje się w `-c` albo w pliku `-f`. Bez `-n` program
kończy się `unable to display interactive text UI … stdout is not a TTY`.

Polecenie: `/danaco-nexus/danaco-programs/bin/lnav` (binarka w `kod/narzedzia`), wersja `lnav -V` → `lnav 0.14.1`.

## Kiedy lnav, a kiedy inny program

| Zadanie | Program |
|---|---|
| liczby z dziennika bez pisania parsera (poziomy, statusy, 404, czasy) | `lnav -n -c ';SELECT …'` |
| kilka dzienników w jednej osi czasu | `lnav` z `all_logs` |
| raport ruchu witryny w HTML | `goaccess` |
| szukanie napisu w wielu plikach | `rg` |
| dowolny JSON, który nie jest dziennikiem | `jq` |
| łączenie z innymi danymi, CSV, Parquet | `duckdb`, `mlr` |
| dziennik systemd z filtrami po usłudze i rozruchu | `journalctl` (wynik `-o json` można podać do lnav) |

## Wywołanie

```
lnav -n [-c POLECENIE]… [-f PLIK_POLECEŃ] [-I KATALOG_KONFIGURACJI] [-S OD] [-U DO] [-t] [-r] PLIKI…
```

| Opcja | Działanie |
|---|---|
| `-n` | bez interfejsu (obowiązkowo) |
| `-c` | polecenie po wczytaniu: `;SQL`, `:polecenie`; można powtarzać |
| `-f` | polecenia z pliku |
| `-t` | standardowe wejście jako dziennik |
| `-S`, `-U` | indeksuj od chwili, do chwili |
| `-r` | katalogi rekurencyjnie |
| `-I` | dodatkowy katalog konfiguracji z `formats/installed/*.json` |
| `-q` | cisza — wycisza też wyniki zapytań |
| `-N` | nie otwieraj domyślnego `/var/log/syslog` |

Tabele, kolumny, polecenia eksportu i własne formaty: `references/zapytania-polecenia-i-formaty.md`.

## Przepisy

Każdy przepis tworzy dzienniki próbne skryptem `scripts/generuj-dzienniki.sh`: `syslog.log` (60 wierszy),
`caddy-access.log` (40 wierszy JSON jak z Caddy), `access.log` (30 wierszy combined), `app.jsonl` (20 wierszy JSON
aplikacji) oraz wzorcowy własny format w `cfg/formats/installed/`.

### Jakie formaty rozpoznał lnav

Zacznij od tego zapytania: suma wierszy porównana z `wc -l` pokazuje, czy coś zostało nierozpoznane. `app.jsonl`
nie trafia do żadnej tabeli bez własnego formatu.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ';SELECT log_format, count(*) FROM all_logs GROUP BY log_format' syslog.log caddy-access.log access.log app.jsonl
# oczekiwane: access_log         30
# oczekiwane: caddy_log          40
# oczekiwane: syslog_log         60
```

### Statusy i adresy 404 z logu Caddy

Kolumny z ukośnikiem (`request/uri`) bierz w cudzysłów podwójny SQL.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ';SELECT status, count(*) AS ile FROM caddy_log GROUP BY status ORDER BY ile DESC' caddy-access.log
lnav -n -c ';SELECT "request/uri" AS uri, count(*) AS ile FROM caddy_log WHERE status = 404 GROUP BY uri' caddy-access.log
# oczekiwane: 200         25
# oczekiwane: /cennik          5
```

### Najwolniejsze żądania

`duration` w logach Caddy jest w sekundach.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ';SELECT "request/uri" AS uri, round(duration*1000) AS ms, status FROM caddy_log ORDER BY duration DESC LIMIT 1' caddy-access.log
# oczekiwane: 898
```

### Poziomy w syslogu

Poziom lnav wywnioskował z treści (`ERROR`, `WARNING`); zapisuj słowa poziomu w komunikatach aplikacji.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ';SELECT log_level, count(*) FROM syslog_log GROUP BY log_level' syslog.log
# oczekiwane: error             12
# oczekiwane: warning           12
```

### Zakres czasu warunkiem SQL

`-S` razem z `-U` w 0.14.1 uwzględnia tylko `-U` (wynik od 10:00, nie od 10:10). Zakres „od–do” rób warunkiem
`WHERE log_time BETWEEN`.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -S '2026-09-29 10:10:00' -U '2026-09-29 10:20:00' -c ';SELECT min(log_time) AS od, count(*) AS ile FROM syslog_log' syslog.log
lnav -n -c ";SELECT count(*) AS w_oknie FROM syslog_log WHERE log_time BETWEEN '2026-09-29 10:10:00' AND '2026-09-29 10:20:00'" syslog.log
# oczekiwane: 2026-09-29 10:00:05
# oczekiwane: 20
```

### Filtr wierszy i wyciąg do pliku

W trybie `-n` bez SQL lnav wypisuje wiersze bieżącego widoku; po filtrach to gotowy wyciąg.

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ':filter-in ERROR' -c ':filter-out sdb' syslog.log > bledy.log
echo "wierszy: $(wc -l < bledy.log)"; head -n 1 bledy.log
# oczekiwane: wierszy: 12
# oczekiwane: ERROR błąd dysku sda
```

### Eksport wyniku do CSV

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ';SELECT status, count(*) AS ile FROM caddy_log GROUP BY status' -c ":write-csv-to $PWD/statusy.csv" caddy-access.log > /dev/null
head -n 1 statusy.csv; grep -c . statusy.csv
# oczekiwane: status,ile
# oczekiwane: 5
```

### Histogram zdarzeń

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -n -c ':switch-to-view histogram' syslog.log | head -n 1
# oczekiwane: 2 errors
```

### Własny format JSON aplikacji

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
lnav -I "$PWD/cfg" -n -c ';SELECT modul, log_level, count(*) AS ile FROM danaco_app_log GROUP BY modul, log_level' app.jsonl
# oczekiwane: faktury   error              5
```

### Standardowe wejście i bez -n

```bash przepis
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh" > /dev/null
cat syslog.log | lnav -n -t -c ';SELECT count(*) AS ze_stdin FROM syslog_log'
lnav syslog.log < /dev/null 2>&1 | head -n 1 || true
# oczekiwane: 60
# oczekiwane: unable to display interactive text UI
```

## Pułapki

1. **Bez `-n`** program nie startuje w sesji agenta; zawsze `-n`.
2. **Bez plików** lnav otwiera `/var/log/syslog`, nieczytelny dla konta (`default syslog file is not readable`);
   podawaj pliki jawnie.
3. **`-S` z `-U`** — działa tylko `-U`; zakres warunkiem SQL.
4. **`-q` wycisza wynik zapytania**; komunikaty idą na stderr, więc wystarczy `2>/dev/null`.
5. **`-e POLECENIE` w trybie `-n`** nie dał wyniku (10.10.2026); wynik polecenia podawaj potokiem z `-t`.
6. **`:write-to`** zapisuje tylko zaznaczone wiersze, w trybie `-n` żadnych; użyj `:write-screen-to` albo
   przekierowania.
7. **Tekst z `journalctl` po polsku** nie pasuje do formatu syslog; bierz `journalctl -o json`.
8. **JSON z polami `ts`, `level`, `msg`** lnav czyta jako `caddy_log`, także gdy to dziennik aplikacji.
9. **Rok w syslogu**: wiersze bez roku dostają rok bieżący; stare dzienniki z przełomu roku sprawdzaj.
10. **Dane osobowe**: dzienniki zawierają adresy IP i e-mail; kopie trzymaj w `$TMPDIR`, a do raportów dawaj
    liczby, nie surowe wiersze.

## Raport z użycia

Podaj: pliki i ich zakres czasu (`min(log_time)`, `max(log_time)`), liczbę wierszy rozpoznanych w każdej tabeli,
zapytania, które dały wynik, wynik w tabeli (albo ścieżkę CSV) i wniosek z następnym krokiem.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/zapytania-polecenia-i-formaty.md](references/zapytania-polecenia-i-formaty.md) | gdy potrzebujesz kolumn konkretnej tabeli, poleceń eksportu, pliku poleceń `-f`, własnego formatu JSON, dziennika systemd albo dużych plików |
| [scripts/generuj-dzienniki.sh](scripts/generuj-dzienniki.sh) | gdy chcesz sprawdzić zapytanie na powtarzalnych dziennikach próbnych przed użyciem na prawdziwych albo potrzebujesz wzoru własnego formatu JSON (`cfg/formats/installed/format-danaco-app.json`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lnav` · danaco-id-0296 · plik `SKILL.md`
