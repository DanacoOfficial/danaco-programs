---
skill: linkinator
danaco-id: danaco-id-1090
program: linkinator
plik: references/opcje.md
temat: "Opcje linkinatora 8.1.0, pola wyniku JSON i CSV, kody wyjścia"
---

# Opcje linkinatora

## Kiedy czytać ten plik

Gdy potrzebujesz opcji spoza przepisów w `SKILL.md` albo przetwarzasz wynik w skrypcie.

## Opcje (z `linkinator --help`)

| Opcja | Znaczenie |
|---|---|
| `LOCATION` | adres URL albo ścieżka na dysku; można podać kilka |
| `-r, --recurse` | schodzi do podstron tej samej domeny |
| `--concurrency N` | liczba równoległych połączeń, domyślnie 100 |
| `--timeout MS` | limit żądania, domyślnie 0 (bez limitu); dla cudzych serwisów ustaw 10000 |
| `-s, --skip WZORZEC` | wyrażenie regularne adresów do pominięcia; opcję można powtarzać |
| `-f, --format csv\|json` | format wyniku; domyślnie tekst |
| `--config PLIK` | plik konfiguracji, domyślnie `linkinator.config.json` |
| `--markdown` | parsuj także pliki Markdown z dysku |
| `--directory-listing` | dla linku do katalogu bez indeksu użyj automatycznego spisu |
| `--clean-urls` | dopasuj `/o-nas` do `o-nas.html` (jak hosting statyczny) |
| `--server-root KAT` | katalog, od którego startuje serwer lokalny |
| `--sitemap`, `--sitemap-url URL` | kontrola wszystkich adresów z mapy witryny; indeksy map są śledzone |
| `--check-css` | adresy w `url()`, `@import`, stylach inline i plikach CSS |
| `--check-fragments` | sprawdza kotwice `#sekcja` w HTML z serwera |
| `--skip-fragment WZORZEC` | pomija sprawdzanie wskazanych kotwic |
| `--redirects allow\|warn\|error` | obsługa przekierowań; `error` uznaje 3xx za błąd |
| `--require-https off\|warn\|error` | wymuszenie HTTPS; `error` uznaje HTTP za błąd |
| `--allow-insecure-certs` | akceptuj niezaufane certyfikaty (środowiska testowe) |
| `--status-code "KOD:AKCJA"` | `ok`, `warn`, `skip`, `error` dla kodu (`403`) albo wzorca (`4xx`, `5xx`); opcję można powtarzać |
| `--retry` | ponawia 429 z nagłówkiem `retry-after` |
| `--retry-errors`, `--retry-errors-count N`, `--retry-errors-jitter MS` | ponawianie odpowiedzi 5xx i nieznanych błędów |
| `-h, --header klucz:wartość` | nagłówek żądań (np. autoryzacja do strony za logowaniem) |
| `--user-agent TEKST` | własny User-Agent |
| `--url-rewrite-search`, `--url-rewrite-replace` | przepisanie adresów przed sprawdzeniem (np. produkcja na środowisko testowe) |
| `--verbosity debug\|info\|warning\|error\|none` | poziom logu, domyślnie `warning` |

## Wynik JSON

`{"links": [...], "passed": true|false}`. Element `links`: `url`, `status` (kod HTTP albo 0 przy błędzie połączenia), `state` (`OK`, `BROKEN`, `SKIPPED`), `parent` (strona zawierająca link), `displayText` (tekst kotwicy, gdy jest). Pole `passed` jest gotową kontrolą. Stan `BROKEN` przy statusie 200 oznacza zepsutą kotwicę.

## Wynik CSV

Nagłówek `url,status,state,parent,failureDetails` i wiersz na każdy sprawdzony link; nadaje się do arkusza i `duckdb`.

## Kody wyjścia

0 — brak zepsutych linków; 1 — co najmniej jeden zepsuty link (podsumowanie `ERROR: Detected N broken links. Scanned M links`). Oba wyniki nie mówią nic o awarii programu: awarię pokazuje brak poprawnego JSON na stdout i komunikat na stderr.

## Liczenie

Link występujący na dwóch stronach liczy się dwa razy, bo każdy ma inny `parent`. Raport „zepsute: 8” oznacza 8 wystąpień, nie 8 unikalnych adresów: unikalne policzysz `jq '[.links[]|select(.state=="BROKEN")|.url]|unique|length'`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkinator` · danaco-id-1090 · plik `references/opcje.md`
