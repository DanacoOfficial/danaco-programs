---
skill: lnav
danaco-id: danaco-id-0296
program: lnav
plik: references/zapytania-polecenia-i-formaty.md
temat: "Tabele i kolumny SQL, polecenia w -c, eksport, własne formaty JSON, dziennik systemd i wydajność"
---

# Zapytania, polecenia i formaty lnav

## Kiedy czytać ten plik

Gdy budujesz zapytanie SQL po kolumnach konkretnego formatu, eksportujesz wynik, piszesz własny format JSON
dziennika aplikacji, analizujesz dziennik systemd albo bardzo duże pliki.

## Tabele i kolumny

Każdy rozpoznany format to tabela SQLite; `all_logs` łączy wszystkie. Kolumny wspólne: `log_line`, `log_time`,
`log_level`, `log_body`, `log_raw_text`, `log_format`. Pełną listę kolumn tabeli pokazuje
`;SELECT name FROM pragma_table_info('caddy_log')`.

| Tabela | Kolumny formatu |
|---|---|
| `syslog_log` | `log_hostname`, `log_procname`, `log_pid` |
| `access_log` (combined) | `c_ip`, `cs_method`, `cs_uri_stem`, `cs_user_agent`, `sc_status`, `sc_bytes` |
| `caddy_log` | `"request/uri"`, `"request/method"`, `"request/host"`, `"request/client_ip"`, `status`, `duration` (sekundy), `size`, `msg` |
| `journald_json_log` | wiersze z `journalctl -o json` |

Kolumny z ukośnikiem bierz w cudzysłów podwójny SQL. `logline` to bieżący wiersz, nie cały dziennik — zapytanie
`FROM logline` zwraca jeden wiersz.

Przydatne funkcje: `regexp_match('w (\d+)%', log_body)` (pierwsza grupa), `strftime('%H:%M', log_time)` do
grupowania w czasie, `sum(log_level = 'error')` do liczenia wierszy spełniających warunek.

## Polecenia w `-c` i `-f`

| Polecenie | Działanie |
|---|---|
| `;SELECT …` | zapytanie SQL; wynik na stdout |
| `:filter-in WZORZEC`, `:filter-out WZORZEC` | filtr wierszy (wyrażenie regularne, polskie znaki działają) |
| `:switch-to-view histogram` | zdarzenia co 5 minut: normal, errors, warnings |
| `:write-csv-to PLIK`, `:write-json-to PLIK` | wynik ostatniego zapytania |
| `:write-screen-to PLIK` | bieżący widok (np. po filtrach) |
| `:write-raw-to PLIK` | surowy tekst wyniku SQL (kolumna `log_raw_text`) |
| `:write-to PLIK` | tylko zaznaczone wiersze — w trybie `-n` nie ma zaznaczeń, plik nie powstaje |

Kilka poleceń: powtórz `-c` albo zapisz je w pliku (jedno na wiersz, `;` SQL, `:` polecenia) i podaj `-f plik`.
Ścieżki w `:write-…-to` podawaj bezwzględne. Plik poleceń to powtarzalny raport dzienny dla każdego dziennika.

## Własny format JSON

Dziennik aplikacji w JSON lnav rozpoznaje dopiero z definicją formatu. Wzór zapisuje skrypt
`scripts/generuj-dzienniki.sh` w `cfg/formats/installed/format-danaco-app.json`: pola `timestamp-field`,
`level-field`, `body-field` wskazują czas, poziom i treść, a `value` opisuje pozostałe kolumny.

```bash
bash "$SKILL_DIR/scripts/generuj-dzienniki.sh"
lnav -m -I "$PWD/cfg" format danaco_app_log get
lnav -I "$PWD/cfg" -n -c ';SELECT modul, log_level, count(*) FROM danaco_app_log GROUP BY modul, log_level' app.jsonl
```

- Format trzymaj w katalogu projektu albo `$TMPDIR` i wskazuj `-I`; `lnav -i plik.json` instaluje go na stałe
  w `~/.config/lnav/formats/installed` (dotyczy całego konta).
- JSON z polami `ts`, `level`, `msg` lnav rozpoznaje jako `caddy_log`, a własny format z tymi samymi polami
  przegrywa z wbudowanym. Nadaj polom inne nazwy albo analizuj przez `caddy_log` lub `jq`.

## Dziennik systemd

```bash
sudo journalctl -n 500 -o json --no-pager | lnav -n -t -c ';SELECT log_format, count(*) FROM all_logs GROUP BY log_format'
```

Z `journalctl` bierz `-o json`: tekst w polskim locale ma skróty miesięcy (`paź`), których format syslog nie
rozpoznaje (wiersze trafiają do `lnav_piper_log`). Bez `sudo` konto widzi tylko własne wpisy.

## Wydajność

- 29.09.2026: 500 tys. wierszy syslog (38 MB) w 1,12 s i 55 MB RAM przy load average ok. 100.
- Każde uruchomienie indeksuje pliki od nowa i trzyma indeks w pamięci; wiele zapytań do jednego dużego pliku
  podawaj w jednym wywołaniu (kilka `-c` albo `-f`).
- Pliki `.gz` lnav czyta bezpośrednio, a standardowe wejście z `-t`.
- `-S` albo `-U` skraca indeksowanie ogromnych plików, ale razem w 0.14.1 działa tylko `-U` (patrz `SKILL.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lnav` · danaco-id-0296 · plik `references/zapytania-polecenia-i-formaty.md`
