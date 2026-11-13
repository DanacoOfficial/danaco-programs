---
skill: lychee
danaco-id: danaco-id-1091
program: lychee
plik: references/options-and-ci.md
temat: "Pełna lista opcji lychee 0.24, plik lychee.toml, wyjątki, raporty dla CI, tempo i podmiana adresów"
---

# Opcje, konfiguracja i CI

Kiedy czytać ten plik: gdy konfigurujesz lychee dla projektu (plik `lychee.toml`, `.lycheeignore`),
wpinasz kontrolę linków w CI albo hak przed commitem, sprawdzasz wiele linków do jednej domeny
albo potrzebujesz opcji spoza tabeli w `SKILL.md`.

## Opcje według zadania

| Zadanie | Opcje |
|---|---|
| wybór wejść | `--files-from PLIK`, `--skip-missing`, `--hidden`, `--no-ignore`, `--glob-ignore-case`, `--default-extension` |
| pliki lokalne | `--root-dir`, `-b/--base-url`, `--index-files`, `--fallback-extensions html,htm` |
| zakres linków | `--include REGEX`, `-s/--scheme https`, `--include-mail`, `--include-wikilinks`, `--include-verbatim` |
| wykluczenia | `--exclude REGEX`, `--exclude-file`, `--exclude-path`, `-E/--exclude-all-private`, `--exclude-private`, `--exclude-loopback`, `--exclude-link-local` |
| ocena odpowiedzi | `-a/--accept`, `-m/--max-redirects`, `--require-https`, `--include-fragments[=anchor-only\|text-only\|full]` |
| czas | `-t/--timeout` (20 s), `--max-retries`, `-r/--retry-wait-time`, `--accept-timeouts` |
| tempo | `--max-concurrency`, `--host-concurrency`, `--host-request-interval`, `-T/--threads` |
| tożsamość | `-u/--user-agent`, `-H/--header`, `--basic-auth`, `--cookie-jar`, `--github-token` |
| raport | `-f/--format`, `-o/--output`, `--mode plain\|color\|emoji\|task`, `-n/--no-progress` |
| przetwarzanie | `-p/--preprocess POLECENIE` (np. tekst z PDF), `--remap 'WZORZEC ZAMIANA'`, `--suggest` |
| pamięć | `--cache`, `--max-cache-age 1d` |

## Plik lychee.toml

```toml
max_concurrency = 16
timeout = 10
max_retries = 1
accept = ["200..=299"]
exclude = ["^mailto:", "^https://www\\.linkedin\\.com/"]
include_fragments = "anchor-only"
no_progress = true
```

Uruchomienie: `lychee --config lychee.toml --root-dir dist 'dist/**/*.html'`. `.lycheeignore`
w bieżącym katalogu zawiera wzorce wyjątków, po jednym w wierszu. Oba pliki trzymaj w repozytorium,
a każdy wyjątek uzasadnij w opisie zmiany — lista wyjątków bez kontroli rośnie i ukrywa prawdziwe błędy.

## Raporty

- `--format json`: pola `total`, `successful`, `errors`, `excludes`, `redirects`, `timeouts`
  i `error_map` (wejście → lista błędów z `url` i `status`); do skryptów i porównań.
- `--format markdown -o linki.md`: podsumowanie i tabela dla człowieka albo komentarza w przeglądzie.
- `--format junit`: plik XML czytany przez większość systemów CI.

## CI i haki

- Hak przed commitem (szybki, bez sieci):
  `lychee --no-progress --offline --include-fragments 'docs/**/*.md'`.
- CI raz dziennie albo przed wydaniem (z siecią):
  `lychee --no-progress --root-dir dist --include-fragments --accept-timeouts --format junit -o linki.xml 'dist/**/*.html'`.
- Wolne serwery nie powinny blokować wydania: `--accept-timeouts` i osobny raport przekroczeń.

## Tempo wobec jednej domeny

Wiele linków do własnego serwisu albo API sprawdzaj z `--host-concurrency 2` do `4`
i `--host-request-interval 200ms`, żeby przebieg nie wyglądał jak atak i nie trafił na limit
zapytań (429). Do serwisów blokujących klientów automatycznych (403, 999) ustaw `-u` z nagłówkiem
przeglądarki albo zaakceptuj kod tylko dla tej domeny przez osobny przebieg z `--include`.

## Podmiana adresów

`--remap 'https://firma.pl https://staging.firma.pl'` sprawdza linki bezwzględne do własnej domeny
na wersji przedpremierowej, zanim trafi ona pod docelowy adres.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lychee` · danaco-id-1091 · plik `references/options-and-ci.md`
