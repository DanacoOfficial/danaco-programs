---
skill: sqlfluff
danaco-id: danaco-id-0888
program: sqlfluff
plik: references/configuration-and-ci.md
temat: "Plik .sqlfluff, szablony Jinja, duże pliki, wpięcie w pre-commit i CI, przyjmowanie istniejącego kodu"
---

# Konfiguracja i CI

## Kiedy czytać ten plik

Czytaj, gdy zakładasz `.sqlfluff` dla projektu, pliki SQL zawierają szablony Jinja albo dbt,
wpinasz sqlfluff w hak lub CI, albo przejmujesz repozytorium z setkami naruszeń.
Wyniki sprawdzono na sqlfluff 4.3.0 (10.10.2026).

## Wzorzec .sqlfluff

```ini
[sqlfluff]
dialect = postgres
max_line_length = 100
exclude_rules = LT14
large_file_skip_byte_limit = 0

[sqlfluff:indentation]
tab_space_size = 4

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = upper

[sqlfluff:rules:capitalisation.identifiers]
extended_capitalisation_policy = lower
```

- Plik jest szukany od katalogu pliku SQL w górę; `--ignore-local-config` go pomija.
- `large_file_skip_byte_limit` domyślnie 20 000 bajtów: większy plik (np. zrzut schematu, długa
  migracja) jest pomijany z ostrzeżeniem `Skipping to avoid parser lock`, a kod wyjścia pozostaje 0.
  W kontroli ustaw 0 albo wyższy limit.
- `.sqlfluffignore` (składnia jak `.gitignore`) wyklucza katalogi, np. wygenerowane zrzuty.

## Szablony Jinja

```ini
[sqlfluff]
dialect = postgres
templater = jinja

[sqlfluff:templater:jinja:context]
tabela = zamowienia
```

`sqlfluff render plik.sql` pokazuje zapytanie po podstawieniu (`select a from zamowienia`).
Projekty dbt: `templater = dbt` wymaga pakietu `sqlfluff-templater-dbt` i działającego dbt — w
środowisku `python-jakosc` go nie ma, więc używaj `jinja` z makrami zastępczymi.

## Formaty raportu

`--format` przyjmuje `human`, `json`, `yaml`, `sarif`, `github-annotation`,
`github-annotation-native` i `none`; `--write-output plik` zapisuje raport do pliku, a
`--annotation-level` ustala poziom adnotacji GitHub.

## Wpięcie w hak i CI

```bash
sqlfluff lint migracje/ --processes 4 --format github-annotation-native
sqlfluff fix $(git diff --name-only --cached -- '*.sql')
```

W `pre-commit` i `lefthook`: lint zmienionych plików przy każdym commicie, `fix` tylko na żądanie
(nadpisuje pliki). Na serwerze współdzielonym nie podawaj `--processes` większego niż 4.

## Istniejący kod z setkami naruszeń

1. `sqlfluff lint . --format json > stan.json`, policz naruszenia według kodu:
   `jq -r '.[].violations[].code' stan.json | sort | uniq -c | sort -rn`.
2. Reguły odrzucone przez zespół wpisz do `exclude_rules`.
3. `sqlfluff format .` — tylko układ, osobny commit.
4. `sqlfluff fix .` reguła po regule (`--rules CP01`), każda osobnym commitem z przeglądem diffu.
5. Od tej chwili kontrola `sqlfluff lint` na zmienionych plikach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sqlfluff` · danaco-id-0888 · plik `references/configuration-and-ci.md`
