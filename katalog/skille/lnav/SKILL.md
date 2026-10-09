---
name: lnav
description: "lnav 0.14.1 na serwerze Danaco — analiza dzienników z automatycznym rozpoznaniem formatu (syslog, logi dostępu WWW, Caddy JSON, journald JSON i wiele innych) i zapytaniami SQL (SQLite) po rozpoznanych kolumnach; scala wiele plików chronologicznie, czyta .gz, stdin (-t) i wynik poleceń (-e), filtruje (:filter-in/out), robi histogram w czasie, eksportuje CSV i JSON, przyjmuje własne formaty JSON (-I). Na serwerze zawsze w trybie bez interfejsu: -n. Sięgaj po ten skill przy „diagnoza awarii z kilku dzienników naraz”, „policz błędy w logu według poziomu (SQL)”, „logi z wybranego okresu (--since, --until)”, „przegląd logów dostępu Caddy w JSON”, „które adresy dają 404 albo 500”, „najwolniejsze żądania”, „log aplikacji w JSON do tabeli”."
---

# lnav 0.14.1 — dzienniki jako tabele SQL

lnav (Log File Navigator) wczytuje dzienniki, rozpoznaje ich format i udostępnia każdy format jako tabelę
SQLite (`syslog_log`, `access_log`, `caddy_log`, `journald_json_log`…) oraz wspólny widok `all_logs`.
Na serwerze Danaco używamy go wyłącznie w trybie wsadowym (`-n`) — polecenia i zapytania podaje się w `-c`.

## 1. Do czego służy i kiedy go używać

- **Liczby z dziennika bez pisania parsera**: błędy według poziomu, statusy HTTP, najczęstsze 404,
  najwolniejsze żądania, procesy zgłaszające błędy (przepisy 2–5).
- **Kilka plików naraz**: dzienniki różnych usług w jednej osi czasu, `all_logs` z kolumną `log_format`.
- **Wycinek czasu i filtry**: `-S`/`-U`, `WHERE log_time BETWEEN …`, `:filter-in`/`:filter-out`.
- **Eksport** wyników do CSV/JSON i przefiltrowanych wierszy do pliku (przepisy 8, 11).
- **Własne formaty JSON** aplikacji (przepis 13), wejście z `journalctl -o json` (przepis 14).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Szukanie napisu w wielu plikach | `rg` (ripgrep) — szybciej, bez indeksowania |
| Dowolny JSON (nie dziennik), przekształcenia | `jq` |
| Analiza CSV/Parquet, łączenie z innymi danymi | `duckdb` (SQL), `mlr` |
| Dzienniki w JSON z polami jak w Caddy, które mają być czytane jako inny format | jq albo własny format z innymi nazwami pól (przepis 13) |
| Podgląd na żywo w terminalu | lnav z interfejsem — tylko w prawdziwym terminalu; agent: `-n` |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `lnav` → `/danaco-nexus/danaco-programs/bin/lnav` (dowiązanie) → `/danaco-nexus/danaco-programs/kod/narzedzia/lnav` |
| Wersja | `lnav -V` → `lnav 0.14.1` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/devops.json`, wpis `lnav`; wywołanie: `lnav -n -c ';SELECT log_level, count(*) FROM all_logs GROUP BY log_level' app.log` |
| Konfiguracja użytkownika | `~/.config/lnav/` (`configs/`, `formats/default/*.json.sample`, `formats/installed/`, `crash/`, `staging/`) — katalog istnieje i jest zapisywalny |
| Dodatkowa konfiguracja | `-I KATALOG` (z podkatalogiem `formats/installed/*.json`) |
| Domyślny dziennik | bez plików lnav otwiera `/var/log/syslog` — nieczytelny dla konta (`default syslog file is not readable`); zawsze podawaj pliki albo `-N` |

## 3. Pliki tymczasowe i pamięć podręczna

- W trybie `-n` lnav indeksuje pliki w pamięci na czas procesu; nie zostawia indeksu na dysku. Z katalogu
  `~/.config/lnav` tylko czyta (w próbach czasy modyfikacji się nie zmieniły).
- Własne formaty do prób trzymaj w katalogu w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`) i wskazuj `-I`;
  formaty na stałe instaluje się `lnav -i plik.json` (trafiają do `~/.config/lnav/formats/installed`).
- Eksporty (`:write-csv-to`, `:write-json-to`, `:write-screen-to`) zapisuj do `$TMPDIR` albo katalogu raportów
  projektu, nie obok dzienników usług.
- Kopie dzienników do analizy (`journalctl … > plik`) też w `$TMPDIR` — dzienniki bywają duże i zawierają dane osobowe.

## 4. Przegląd opcji i podkomend

| Opcja | Działanie (z `lnav -h`) |
|---|---|
| `-n` | bez interfejsu (obowiązkowe na serwerze; bez niego: `unable to display interactive text UI … stdout is not a TTY`) |
| `-c POLECENIE` | polecenie po wczytaniu (`:komenda`, `;SQL`, `|skrypt`); można powtarzać |
| `-f PLIK` | polecenia z pliku |
| `-t` | stdin jako dziennik |
| `-e POLECENIE` | wynik polecenia powłoki jako dziennik |
| `-S/--since`, `-U/--until` | indeksuj tylko od/do chwili (uwaga na łączenie obu — przepis 7) |
| `-r`, `-R` | katalogi rekurencyjnie; starsze pliki rotowane |
| `-q` | cisza — **wycisza też wyniki zapytań** (przepis 12) |
| `-N` | nie otwieraj domyślnego syslogu |
| `-I KATALOG`, `-i PLIK`, `-W`, `-u` | dodatkowa konfiguracja, instalacja formatu, ostrzeżenia konfiguracji, aktualizacja formatów z git |
| `-m …` | tryb zarządzania: `lnav -m -I KATALOG format NAZWA get` |
| `-V`, `-h`, `-H` | wersja, pomoc, pomoc wewnętrzna |

| Polecenie w `-c` | Działanie |
|---|---|
| `;SELECT … FROM tabela` | SQL po tabeli formatu albo `all_logs`; kolumny: `log_line`, `log_time`, `log_level`, `log_body`, `log_raw_text` + pola formatu |
| `:filter-in WZORZEC`, `:filter-out WZORZEC` | filtry wierszy (regex) |
| `:switch-to-view histogram` | histogram w czasie (co 5 min: normal/errors/warnings) |
| `:write-csv-to PLIK`, `:write-json-to PLIK` | wynik ostatniego zapytania |
| `:write-screen-to PLIK` | bieżący widok (np. po filtrach) |
| `:write-raw-to PLIK` | surowy tekst wyniku SQL (np. kolumny `log_raw_text`) |
| `:write-to PLIK` | tylko **zaznaczone** wiersze (bez zaznaczeń — nic) |

Kolumny wybranych tabel (z `pragma_table_info`): `syslog_log`: `log_hostname`, `log_procname`, `log_pid`…;
`access_log`: `c_ip`, `cs_method`, `cs_uri_stem`, `cs_user_agent`, `sc_status`, `sc_bytes`…; `caddy_log`:
`request/uri`, `request/method`, `request/host`, `request/client_ip`, `request/headers/User-Agent#`, `status`,
`duration`, `size`, `msg`.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/lnav` na wygenerowanych dziennikach: `syslog.log` (60 wierszy), `caddy-access.log`
(80 wierszy JSON jak z Caddy), `access.log` (40 wierszy combined), `app2.jsonl` i `duzy.log` (500 tys. wierszy).

### Przepis 1. Jakie formaty rozpoznał lnav

```bash
lnav -n -c ';SELECT log_format, count(*) FROM all_logs GROUP BY log_format' logi/*.log
```

Wynik (0,45 s): `access_log 40`, `caddy_log 80`, `syslog_log 60` — wszystkie wiersze rozpoznane. Porównaj sumy z
`wc -l`: różnica oznacza wiersze bez formatu (np. wielolinijkowe wyjątki doklejone do poprzedniego wpisu).

### Przepis 2. Caddy: statusy i najczęstsze 404

```bash
lnav -n -c ';SELECT status, count(*) AS ile FROM caddy_log GROUP BY status ORDER BY ile DESC' logi/caddy-access.log
lnav -n -c ';SELECT "request/uri" AS uri, count(*) AS ile FROM caddy_log WHERE status = 404 GROUP BY uri ORDER BY ile DESC LIMIT 3' logi/caddy-access.log
```

Wynik: `200 55`, `304 15`, `500 5`, `404 5`; najczęstsze 404: `/cennik 2`, `/wp-login.php 1`, `/kontakt 1`. Kolumny
z ukośnikiem (`request/uri`) bierz w cudzysłów podwójny SQL.

### Przepis 3. Najwolniejsze żądania

```bash
lnav -n -c ';SELECT log_time, "request/uri", round(duration*1000) AS ms, status FROM caddy_log ORDER BY duration DESC LIMIT 3' logi/caddy-access.log
```

Wynik: `2026-09-29 10:08:49 / 894 ms 304`, `10:21:28 / 880 ms 200`, `10:09:58 / 840 ms 200`. `duration` w logach Caddy
jest w sekundach. lnav rozpoznaje `request/client_ip` (pole nowszych wersji Caddy) — w logach ze starszym
`remote_ip` kolumna adresu będzie pusta.

### Przepis 4. Syslog: poziomy i procesy z błędami

```bash
lnav -n -c ';SELECT log_level, count(*) FROM syslog_log GROUP BY log_level' logi/syslog.log
lnav -n -c ";SELECT log_procname, count(*) AS bledy FROM syslog_log WHERE log_level = 'error' GROUP BY log_procname" logi/syslog.log
```

Wynik: `info 38`, `warning 10`, `error 12`; błędy: `kernel 6`, `sshd 3`, `cron 2`, `danaco-api 1`. W syslogu poziom
lnav wywnioskował z treści (`ERROR …`, `WARNING …`) — zapisuj słowa poziomu w komunikatach aplikacji.

### Przepis 5. Log dostępu WWW (combined)

```bash
lnav -n -e 'cat logi/access.log' -c ';SELECT sc_status, count(*) FROM access_log GROUP BY sc_status'
```

Wynik: `200 18`, `404 14`, `500 8`. `-e` wczytuje wynik polecenia powłoki (np. `zcat`, `ssh … cat`, `journalctl`)
bez pliku pośredniego.

### Przepis 6. Filtry wierszy

```bash
lnav -n -c ':filter-in błąd|dysk' -c ':filter-out WARNING' logi/syslog.log | head -3
```

Wynik: 12 wierszy z `ERROR błąd połączenia z bazą: timeout` (polskie znaki w wzorcu działają). W trybie `-n` bez SQL
lnav wypisuje na stdout wiersze bieżącego widoku — po filtrach to gotowy wyciąg.

### Przepis 7. Wycinek czasu — pułapka `-S` z `-U`

```bash
lnav -n -S '2026-09-29 10:10:00' -c ';SELECT min(log_time), count(*) FROM syslog_log' logi/syslog.log       # od 10:10:29, 43
lnav -n -S '2026-09-29 10:10:00' -U '2026-09-29 10:20:00' -c ';SELECT min(log_time), max(log_time), count(*) FROM syslog_log' logi/syslog.log
# 2026-09-29 10:00:00 … 10:19:44, 33  ← -S został zignorowany
lnav -n -c ";SELECT min(log_time), max(log_time), count(*) FROM syslog_log WHERE log_time BETWEEN '2026-09-29 10:10:00' AND '2026-09-29 10:20:00'" logi/syslog.log
# 10:10:29 … 10:19:44, 16
```

Samo `-S` albo samo `-U` działa (formaty `2026-09-29 10:10:00` i `2026-09-29T10:10:00`), ale razem lnav 0.14.1
uwzględnił tylko `-U`. Zakres „od–do” rób warunkiem `WHERE log_time BETWEEN …`; `-S`/`-U` zostaw do przycinania
indeksowania bardzo dużych plików.

### Przepis 8. Eksport wyników do CSV i JSON

```bash
lnav -n -c ';SELECT status, count(*) AS ile FROM caddy_log GROUP BY status' -c ":write-csv-to $TMPDIR/statusy.csv" logi/caddy-access.log >/dev/null
lnav -n -c ';SELECT status, count(*) AS ile FROM caddy_log GROUP BY status' -c ":write-json-to $TMPDIR/statusy.json" logi/caddy-access.log >/dev/null
```

Wynik: CSV `304,15 / 404,5 / 500,5 …`, JSON `[{"status":200,"ile":55}, …]` — do raportu, `jq`, `duckdb` albo wykresu.

### Przepis 9. Histogram zdarzeń

```bash
lnav -n -c ':switch-to-view histogram' logi/syslog.log | head -6
```

Wynik: wiersze co 5 minut, np. `Tue Sep 29 10:25:00 2026   3 normal   4 errors   1 warnings   0 marks` —
szybko widać okno, w którym przybyło błędów. Szczegóły w SQL: `strftime('%H:%M', log_time)` w `GROUP BY`.

### Przepis 10. Wartości z treści komunikatu

```bash
lnav -n -c ";SELECT regexp_match('w (\d+)%', log_body) AS proc, count(*) FROM syslog_log WHERE log_body LIKE '%dysk%' GROUP BY proc" logi/syslog.log
```

Wynik: `91 10` — dziesięć ostrzeżeń o zapełnieniu dysku w 91%. `regexp_match` zwraca pierwszą grupę; kolumna
`log_body` to treść bez nagłówka syslogu.

### Przepis 11. Przefiltrowane wiersze do pliku

```bash
lnav -n -c ':filter-in ERROR' -c ":write-screen-to $TMPDIR/bledy.log" logi/syslog.log >/dev/null      # 12 wierszy
lnav -n -c ";SELECT log_raw_text FROM syslog_log WHERE log_level = 'error'" -c ":write-raw-to $TMPDIR/bledy.log" logi/syslog.log >/dev/null
lnav -n -c ':filter-in ERROR' logi/syslog.log > bledy.log                                            # najprościej
```

Wszystkie trzy dały 12 wierszy w oryginalnym brzmieniu. `:write-to` zapisuje tylko wiersze **zaznaczone**
(w trybie wsadowym nie ma zaznaczeń — plik nie powstał), a `:write-raw-to` po samym filtrze też nic nie zapisał.

### Przepis 12. `-q` wycisza także wynik

```bash
lnav -n -q -c ';SELECT count(*) FROM syslog_log' logi/syslog.log      # nic na stdout
lnav -n -c ';SELECT count(*) FROM syslog_log' logi/syslog.log 2>/dev/null   # wynik, bez komunikatów
```

W skryptach nie używaj `-q` do „czystego” wyniku — komunikaty idą na stderr, więc wystarczy je przekierować.

### Przepis 13. Własny format JSON dla dziennika aplikacji

```json
{
  "$schema": "https://lnav.org/schemas/format-v1.schema.json",
  "danaco_app_log": {
    "title": "Log aplikacji Danaco (JSON)",
    "description": "Wiersze JSON: czas, poziom, tresc, modul, czas_ms",
    "json": true,
    "timestamp-field": "czas",
    "level-field": "poziom",
    "body-field": "tresc",
    "value": {
      "modul": { "kind": "string", "identifier": true },
      "czas_ms": { "kind": "integer" },
      "poziom": { "kind": "string" },
      "tresc": { "kind": "string" }
    }
  }
}
```

```bash
mkdir -p cfg/formats/installed && cp danaco_app.json cfg/formats/installed/
lnav -m -I "$PWD/cfg" format danaco_app_log get          # danaco_app_log: Wiersze JSON: czas, poziom, …
lnav -I "$PWD/cfg" -n -c ';SELECT modul, log_level, count(*) AS ile, max(czas_ms) AS max_ms FROM danaco_app_log GROUP BY modul, log_level' logi/app2.jsonl
```

Wynik: `faktury info 5 119`, `faktury error 5 133`, `platnosci info 5 112`, `platnosci warning 5 126`. Bez `-I` ten plik
nie został rozpoznany wcale. Pułapka: JSON z polami `ts`/`level`/`msg` (jak w Caddy) lnav rozpoznał jako `caddy_log`
i własny format z tymi samymi polami przegrał z formatem wbudowanym (także po `UPDATE lnav_file SET format = …`) —
wtedy analizuj przez `caddy_log` albo `jq`.

### Przepis 14. Dziennik systemd

```bash
journalctl -n 200 -o json --no-pager | lnav -n -t -c ';SELECT log_format, count(*) FROM all_logs GROUP BY log_format'
# journald_json_log 200
journalctl -n 200 --no-pager | lnav -n -t -c ';SELECT log_format, count(*) FROM all_logs GROUP BY log_format'
# lnav_piper_log 200  ← tekst z polskimi skrótami miesięcy („wrz”) nie rozpoznany jako syslog
```

Z `journalctl` bierz `-o json` (albo `LC_ALL=C` dla tekstu) — w polskim locale daty `wrz 29 13:05:33` nie pasują do
formatu syslog. Konto może czytać tylko część dziennika systemowego (zależnie od uprawnień).

### Przepis 15. Duże pliki i pliki skompresowane

```bash
/usr/bin/time -f '%e s %M KB' lnav -n -c ';SELECT log_level, count(*) FROM syslog_log GROUP BY log_level' logi/duzy.log
gzip -k logi/syslog.log && lnav -n -c ';SELECT count(*) FROM syslog_log' logi/syslog.log.gz       # 60
cat logi/syslog.log | lnav -n -t -c ';SELECT count(*) FROM syslog_log'                           # 60
```

Wynik: 500 tys. wierszy (38 MB) w 1,12 s i 55 MB RAM przy load average ok. 100 (`info 300000`, `warning 100000`,
`error 100000`). Pliki `.gz` czyta bezpośrednio, stdin z `-t`.

### Przepis 16. Zestaw poleceń w pliku

```bash
cat > raport.lnav <<'EOF'
;SELECT status, count(*) AS ile FROM caddy_log GROUP BY status ORDER BY ile DESC
:write-csv-to /danaco-nexus/danaco-cache/konta/admin/tmp/raport-statusy.csv
;SELECT "request/uri" AS uri, count(*) AS ile FROM caddy_log WHERE status >= 500 GROUP BY uri ORDER BY ile DESC
EOF
lnav -n -f raport.lnav logi/caddy-access.log
```

Wynik: CSV z nagłówkiem `status,ile` i wierszem `200,55` oraz na stdout wynik ostatniego zapytania (adresy z błędami
5xx: `/cennik 2`, `/wp-login.php 1`, `/kontakt 1`, `/ 1`). Plik z poleceniami (jedno na linię, `;` SQL, `:` komendy)
to powtarzalny raport dzienny — ten sam dla każdego pliku dziennika. Ścieżki w `:write-…-to` podawaj bezwzględne.

### Przepis 17. Oś czasu incydentu z kilku dzienników

```bash
lnav -n -c ";SELECT log_time, log_format, substr(log_body, 1, 40) AS tresc FROM all_logs WHERE log_level IN ('error','warning') ORDER BY log_time LIMIT 5" logi/syslog.log logi/caddy-access.log
lnav -n -c ";SELECT strftime('%H:%M', log_time) AS minuta, 'http_5xx' AS co FROM caddy_log WHERE status >= 500
             UNION ALL SELECT strftime('%H:%M', log_time), 'blad_sys' FROM syslog_log WHERE log_level = 'error' ORDER BY minuta" \
  logi/syslog.log logi/caddy-access.log
```

Pierwsze zapytanie: jedna chronologiczna lista (`10:01:51 syslog_log ERROR błąd połączenia z bazą: timeout`,
`10:03:42 … WARNING dysk zapełniony w 91%`…). Drugie przeplata minuty z błędami 5xx serwera WWW i błędami systemu:
`10:00 http_5xx`, `10:01 blad_sys`, `10:08 blad_sys`, `10:10 http_5xx`… — gotowa oś do raportu z incydentu.
`JOIN` dwóch tabel po tej samej minucie działa, ale w próbie nie dał wierszy (żadna minuta nie miała obu zdarzeń
naraz) — przy korelacji lepiej patrzeć na przeplecioną listę niż wymagać dokładnego pokrycia.

### Przepis 18. Błędy w oknach 10-minutowych

```bash
lnav -n -c ";SELECT strftime('%H:', log_time) || (CAST(strftime('%M', log_time) AS INTEGER) / 10) || '0' AS okno,
             sum(log_level = 'error') AS bledy, count(*) AS wszystkie FROM syslog_log GROUP BY okno" logi/syslog.log
```

Wynik: `10:00 2/17`, `10:10 5/16`, `10:20 5/16`, `10:30 0/11` — to samo co histogram (przepis 9), ale w dowolnych
oknach i z liczbami do CSV. `sum(warunek)` liczy wiersze spełniające warunek (SQLite zamienia prawdę na 1).

## 6. Integracja z innymi programami serwera

- **`caddy`**: dzienniki dostępu w JSON — tabela `caddy_log` (przepisy 2–3).
- **`jq`**: dzienniki JSON, których lnav nie rozpoznaje lub rozpoznaje jako inny format.
- **`duckdb`**, **`mlr`**: dalsza analiza eksportów CSV/JSON (łączenie z danymi sprzedaży, statystyki).
- **`rg`**: wstępny przesiew bardzo dużych katalogów (`rg -l`), potem lnav na wybranych plikach.
- **`journalctl -o json`**: dziennik systemd do lnav (przepis 14).
- **`listmonk`**, aplikacje Go/Python: format JSON dzienników z nazwami pól zgodnymi z własnym formatem lnav (przepis 13).
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, load average ok. 100) | Wynik |
|---|---|
| 3 małe pliki, rozpoznanie + zapytanie | 0,2–0,45 s |
| 500 tys. wierszy syslog (38 MB) | 1,12 s, 55 MB RAM |
| `.gz`, stdin, `-e` | bez zauważalnego narzutu na małych plikach |

- Indeksowanie rośnie liniowo z rozmiarem; wiele zapytań do jednego dużego pliku podawaj w jednym wywołaniu
  (kilka `-c` albo `-f`), bo każde uruchomienie indeksuje od nowa.
- `-U`/`-S` skracają indeksowanie ogromnych plików (pamiętaj o przepisie 7).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unable to display interactive text UI … stdout is not a TTY` | brak `-n` | `lnav -n …` |
| `default syslog file is not readable -- /var/log/syslog` | brak plików na liście | podaj pliki albo `-N` |
| `no such table: …` / puste wyniki | format nierozpoznany, zła nazwa tabeli | przepis 1 (`all_logs`, `log_format`), własny format |
| Zakres `-S … -U …` ignoruje początek | ograniczenie 0.14.1 | `WHERE log_time BETWEEN …` |
| Brak wyniku zapytania na stdout | `-q` | usuń `-q`, przekieruj stderr |
| `:write-to` nie tworzy pliku | zapisuje tylko zaznaczone wiersze | `:write-screen-to` albo SQL + `:write-raw-to` |
| JSON aplikacji rozpoznany jako `caddy_log` | pola `ts`/`level`/`msg` | analizuj jako `caddy_log`, `jq` albo inne nazwy pól + własny format |
| Tekst z `journalctl` nierozpoznany | polskie skróty miesięcy | `journalctl -o json` lub `LC_ALL=C` |
| Kolumna `request/uri` daje błąd SQL | ukośnik w nazwie | cudzysłów podwójny: `"request/uri"` |
| `SELECT … FROM logline` zwraca 1 wiersz | `logline` to bieżący wiersz, nie cały dziennik | tabela formatu albo `all_logs` |

## 9. Checklista

- [ ] Zawsze `-n`; pliki podane jawnie; kopie dzienników w `$TMPDIR`.
- [ ] Najpierw przepis 1 — czy wszystkie wiersze rozpoznane i do jakiej tabeli.
- [ ] Zakres czasu warunkiem SQL (nie `-S` z `-U` razem).
- [ ] Wyniki do CSV/JSON (`:write-csv-to`, `:write-json-to`) ścieżką bezwzględną.
- [ ] Własne formaty w katalogu `-I`, sprawdzone `lnav -m -I … format NAZWA get`.
- [ ] Wiele zapytań do dużego pliku w jednym wywołaniu (`-f`).
- [ ] Dane osobowe z dzienników (IP, adresy e-mail) nie trafiają do raportów bez potrzeby.

## 10. Ścieżka nauki

1. **Rozpoznanie.** Przepis 1 na własnych dziennikach; `pragma_table_info` dla każdej tabeli.
2. **Pytania SQL.** Przepisy 2–5 i 10: statusy, 404, najwolniejsze żądania, procesy z błędami, wartości z treści.
3. **Czas.** Przepisy 7 i 9: wycinki czasu, histogram, `strftime` w grupowaniu.
4. **Wyciągi i raporty.** Przepisy 6, 8, 11, 16: filtry, eksport CSV/JSON, plik poleceń na raport dzienny.
5. **Źródła.** Przepisy 5, 14, 15: `-e`, `journalctl -o json`, `.gz`, stdin, duże pliki.
6. **Formaty własne.** Przepis 13: format JSON aplikacji, pułapka pól jak w Caddy; zaplanuj nazwy pól dziennika
   w nowych projektach tak, by lnav je rozpoznawał.

## 11. Licencja

lnav — licencja BSD-2-Clause (projekt tstack/lnav; plik licencji na serwerze niesprawdzany — w katalogu
`/danaco-nexus/danaco-programs/kod/narzedzia` jest tylko binarka).
