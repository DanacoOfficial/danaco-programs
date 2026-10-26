---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/json-i-analiza.md
temat: "Wyjście -o json do analizy: liczenie błędów na usługę i godzinę w jq i duckdb, grupowanie komunikatów, pierwszy błąd w łańcuchu"
---

# JSON i analiza liczbowa

## Kiedy czytać ten plik

Gdy wynik liczy więcej niż kilkadziesiąt wierszy, gdy pytanie brzmi „ile", „od kiedy", „która usługa", „czy
rośnie", albo gdy trzeba oddzielić szum od awarii. Czytanie surowych wierszy tych pytań nie rozstrzygnie.

## 1. Co zwraca `-o json`

Jeden obiekt na wiersz (JSON Lines), wartości prawie zawsze jako **napisy**: `PRIORITY` to `"3"`,
`__REALTIME_TIMESTAMP` to mikrosekundy od 1970 jako tekst, `_PID` też tekst. `MESSAGE` bywa tablicą bajtów lub
`null` przy danych binarnych (na 67 774 wpisach `err` z rozruchu 4 miały `MESSAGE` nie będący tekstem), więc
zawsze czytaj go jako `VARCHAR` z `ignore_errors`. Pól jest dużo; ogranicz je `--output-fields=` (zmniejsza wynik
kilkukrotnie):

```bash
sudo journalctl -q --no-pager -b -p err -o json \
  --output-fields=__REALTIME_TIMESTAMP,PRIORITY,MESSAGE,_SYSTEMD_UNIT,UNIT,SYSLOG_IDENTIFIER,_COMM,_PID > $TMPDIR/err.ndjson
```

`--output-fields` zostawia zawsze pola specjalne (`__CURSOR`, `__REALTIME_TIMESTAMP`, `_BOOT_ID`). Plik zapisuj w `$TMPDIR`,
nigdy w `~`, a po pracy usuń; zawiera treści z dziennika (możliwe sekrety).

## 2. Szybko w jq

| Pytanie | Zapis |
|---|---|
| treść | `jq -r .MESSAGE` |
| godzina i źródło | `jq -r '[(.__REALTIME_TIMESTAMP\|tonumber/1000000\|strftime("%Y-%m-%dT%H")), (._SYSTEMD_UNIT // .SYSLOG_IDENTIFIER // "?")] \| @tsv'` |
| błędy na godzinę i źródło | to samo, potem `sort \| uniq -c \| sort -rn \| head` |
| tylko priorytet do 3 | `select(.PRIORITY\|tonumber <= 3)` |
| cały strumień jako tablica | `jq -s` (uwaga na pamięć przy setkach tysięcy wpisów) |

Na rozruchu z 67 774 wpisami wynik jq daje te same liczby co duckdb, ale wolniej; od dziesiątek tysięcy
wpisów używaj `duckdb`.

## 3. W duckdb: ranking, godziny, pierwszy błąd

Skrypt `scripts/statystyka-bledow.sh` robi dwie tabele (źródła, godziny) i sumę z jednego przebiegu:

```bash
sudo journalctl -q --no-pager -b -p err -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 8
```

Wynik na danaco-nexus od rozruchu 08.10.2026 (stan 11.10, UTC; 67 774 wpisów, 63 źródła):

| Źródło (UNIT, usługa, identyfikator) | Wpisy | Pierwszy | Ostatni |
|---|---:|---|---|
| `austin` (proces w sesji `session-412.scope`) | 61 514 | 10.10 03:08 | 10.10 03:23 |
| `danaco-nexus-valkey-przedsionek.service` | 3 068 | 10.10 21:47 | 10.10 23:16 |
| `danaco-diagnostic` | 1 071 | 08.10 14:24 | 10.10 04:42 |
| `user@1001.service` | 710 | 10.10 03:16 | 10.10 22:09 |
| `danaco-nexus-chmura-cron.service` | 442 | 08.10 03:29 | 09.10 16:07 |

Rozkład godzinowy pokazał skok 61 514 wpisów `austin` w godzinie 03:00 10.10 (jeden program,
jedna treść), a w 21:00 do 23:00 narastające wpisy `danaco-nexus-valkey-przedsionek.service` (437, 2074, 557).

Zapytania własne (wczytanie jawne, `SET TimeZone='UTC'`):

```sql
SET TimeZone='UTC';
CREATE TEMP TABLE w AS
SELECT to_timestamp(__REALTIME_TIMESTAMP::BIGINT / 1e6) AS t, PRIORITY::INT AS p,
       COALESCE(UNIT, _SYSTEMD_UNIT, SYSLOG_IDENTIFIER, _COMM, 'nieznane') AS zrodlo, MESSAGE
FROM read_json('err.ndjson', format='newline_delimited', ignore_errors=true,
  columns={__REALTIME_TIMESTAMP:'VARCHAR', PRIORITY:'VARCHAR', MESSAGE:'VARCHAR', UNIT:'VARCHAR',
           _SYSTEMD_UNIT:'VARCHAR', SYSLOG_IDENTIFIER:'VARCHAR', _COMM:'VARCHAR'});

-- błędy na usługę i godzinę
SELECT date_trunc('hour', t) AS godzina, zrodlo, count(*) AS n FROM w GROUP BY ALL ORDER BY godzina, n DESC;

-- pierwszy błąd każdego źródła w kolejności czasu (łańcuch zdarzeń)
SELECT t, zrodlo, left(MESSAGE, 100) FROM w WHERE p <= 3
QUALIFY row_number() OVER (PARTITION BY zrodlo ORDER BY t) = 1 ORDER BY t LIMIT 10;

-- seria: ile błędów w oknach 5 minut i czy rośnie
SELECT time_bucket(INTERVAL 5 MINUTE, t) AS okno, count(*) AS n FROM w WHERE zrodlo = 'X.service' GROUP BY 1 ORDER BY 1;
```

Rozliczenie z wejściem: `count(*)` w tabeli równa się `wc -l` pliku minus wiersze odrzucone (`ignore_errors`);
policz oba, jeśli wynik ma być w raporcie.

## 4. Grupowanie komunikatów: szum czy awaria

Zamień liczby na `N`, aby te same komunikaty różniące się numerem sekundy, PID lub adresem zlały się w jeden wzorzec:

```sql
SELECT COALESCE(_SYSTEMD_UNIT,'-') AS jednostka, count(*) AS n,
       left(regexp_replace(MESSAGE, '[0-9]+', 'N', 'g'), 80) AS wzorzec
FROM read_json('err.ndjson', format='newline_delimited', ignore_errors=true,
               columns={_SYSTEMD_UNIT:'VARCHAR', MESSAGE:'VARCHAR'})
GROUP BY jednostka, wzorzec ORDER BY n DESC LIMIT 10;
```

Na rozruchu z 08.10.2026 zwróciło to dla `session-412.scope` (program `austin`): 19 995 wierszy `Permission error: Remote memory read access
denied` oraz po 14 073 i 14 053 wiersze śladu `py_proc.c` i `py_proc.h` (ślad stosu narzędzia do podglądu
procesów Pythona). Wniosek: jeden proces w pętli, czyli szum jednego programu, a nie awaria usług.

Rozpoznanie szumu: (1) kilka wzorców o liczności tysięcy w jednej jednostce, (2) wąskie okno czasu, (3) brak
skutków w innych jednostkach, (4) treść zawiera ślad stosu lub tę samą linię z różnym numerem.

## 5. Dwa źródła w jednym zapytaniu

Rozmiar wkładu w dziennik na źródło (kib treści w godzinie) pomaga znaleźć najbardziej gadatliwych:

```sql
SELECT COALESCE(_SYSTEMD_UNIT, SYSLOG_IDENTIFIER, '-') AS zrodlo, count(*) AS wpisy, round(sum(length(MESSAGE)) / 1024) AS kib
FROM read_json('godzina.ndjson', format='newline_delimited', ignore_errors=true,
               columns={_SYSTEMD_UNIT:'VARCHAR', SYSLOG_IDENTIFIER:'VARCHAR', MESSAGE:'VARCHAR'})
GROUP BY ALL ORDER BY kib DESC LIMIT 5;
```

Przykład z godziny 23:20 do 00:20 (29 145 wpisów, 15 MB JSON): `session-412.scope` 2906 wpisów, 427 KiB treści;
`ssh.service` 3256 wpisów, 271 KiB.

## 6. Pułapki

| Pułapka | Naprawa |
|---|---|
| `PRIORITY`, `_PID`, znacznik jako napisy | rzutuj `::INT`, `::BIGINT`, `tonumber` |
| `MESSAGE` nie tekst | `columns={MESSAGE:'VARCHAR'}` i `ignore_errors=true`, policz rozbieżność |
| `UNIT` zamiast `_SYSTEMD_UNIT` w wierszach `systemd` | `COALESCE(UNIT, _SYSTEMD_UNIT, ...)` |
| strefa sesji duckdb nie jest UTC | `SET TimeZone='UTC'` |
| `-o json` zwraca dużo pól, plik ma setki MB | `--output-fields=`, wąskie okno, `-p` |
| plik w `~` | `$TMPDIR`, usuń po pracy |
| wynik jq/duckdb z sekretami w `MESSAGE` | `maskuj-sekrety.sh` przed wklejeniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/json-i-analiza.md`
