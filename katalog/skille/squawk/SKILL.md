---
name: squawk
description: "Sprawdza migracje PostgreSQL (pliki .sql) pod kątem długich blokad tabel i niebezpiecznych zmian schematu (squawk 2.66.0): ADD COLUMN NOT NULL bez wartości domyślnej, CREATE INDEX bez CONCURRENTLY, zmiana typu kolumny, klucz obcy i ograniczenie bez NOT VALID, DROP TABLE, brak lock_timeout i statement_timeout, polecenia nieodporne na ponowne uruchomienie; raporty tty, gcc, json, gitlab, konfiguracja .squawk.toml. Używaj zawsze przed wdrożeniem migracji bazy, przy przeglądzie PR z plikami migracji i w CI, także gdy użytkownik pyta tylko, czy migracja zablokuje tabelę."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/squawk), offline, bez okna, bez połączenia z bazą; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0889
  program: squawk
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.66.0"
---

# squawk — bezpieczeństwo migracji PostgreSQL

Parsuje tekst migracji SQL (własny parser PostgreSQL w Rust) i zgłasza operacje, które na
produkcji biorą długie blokady albo psują klientów: `ACCESS EXCLUSIVE` przy zmianie typu kolumny,
blokada zapisów przy zwykłym `CREATE INDEX`, skan tabeli przy dodaniu klucza obcego, kolumna
`NOT NULL` bez wartości domyślnej, brak limitów czasu. Nigdy nie łączy się z bazą; milisekundy na plik.

## Kiedy sięgać, a kiedy po inny program

- Każdy nowy plik migracji przed wdrożeniem i w PR; kontrola w CI dla katalogu migracji.
- Pytanie „czy ta zmiana schematu zablokuje tabelę” — squawk odpowiada z opisem blokady.
- Styl i formatowanie SQL — `sqlfluff`; generowanie kodu z zapytań — `sqlc`.
- Ostateczna weryfikacja to próba migracji na kopii bazy (`psql`, `pg_dump`/`pg_restore`) — squawk
  nie wie, ile wierszy ma tabela, ani czy dane spełnią nowe ograniczenie.
- Inne bazy (MySQL, SQLite) — squawk ich nie obsługuje.

## Sposób użycia

Format `tty` jest kolorowy i zawiera hiperłącza terminala także w potoku — do skryptów, CI i agenta
używaj `--reporter gcc` albo `json`.

```bash przepis
printf 'ALTER TABLE users ADD COLUMN wiek INT NOT NULL;\nCREATE INDEX idx_u ON users(email);\n' > m.sql
squawk --reporter gcc m.sql || echo "kod=$?"
# oczekiwane: warning: require-lock-timeout
# oczekiwane: warning: adding-required-field
# oczekiwane: warning: require-concurrent-index-creation
# oczekiwane: kod=1
```

Kod wyjścia: 0 — brak zgłoszeń, 1 — są zgłoszenia albo żaden plik nie pasuje do wzorca. Numery
wierszy i kolumn w `gcc` i `json` liczone są **od zera** (`m.sql:1:0` to drugi wiersz pliku).

Wzorcowa migracja bez zgłoszeń: najpierw limity czasu (migracja czekająca na blokadę zatrzymuje
też wszystkie zapytania stojące za nią w kolejce), kolumna dopuszczająca `NULL`, indeks
`CONCURRENTLY`, `IF NOT EXISTS` dla ponownego uruchomienia.

```bash przepis
cp "$SKILL_DIR/assets/migracja-wzorcowa.sql" 001.sql
squawk --reporter gcc 001.sql && echo "wzorcowa: czysto"
# oczekiwane: wzorcowa: czysto
```

### Raport JSON i stdin

Pola obiektu: `file`, `line`, `column`, `line_end`, `column_end`, `level`, `message`, `help`,
`rule_name`. Grupuj po `rule_name`, nie po treści. Bez ścieżek squawk czyta stdin;
`--stdin-filepath` nadaje nazwę w raporcie.

```bash przepis
printf 'ALTER TABLE t ALTER COLUMN c TYPE varchar(10);\nALTER TABLE t ADD CONSTRAINT fk FOREIGN KEY (a) REFERENCES b(id);\n' | squawk --reporter json --stdin-filepath mig/002.sql > raport.json || true
python3 -c "import json; d=json.load(open('raport.json')); print(sorted({x['rule_name'] for x in d})); print(d[0]['file'])"
# oczekiwane: 'changing-column-type'
# oczekiwane: 'constraint-missing-not-valid'
# oczekiwane: 'adding-foreign-key-constraint'
# oczekiwane: mig/002.sql
```

### Konfiguracja projektu

`.squawk.toml` w katalogu bieżącym albo `-c plik` (wzór w `assets/squawk.toml`): `excluded_rules`,
`pg_version` (reguły zależne od wersji), `assume_in_transaction` (narzędzie migracji owija plik
w transakcję — wtedy `prefer-robust-stmts` nie wymaga `IF NOT EXISTS` w każdej instrukcji).
Jednorazowo: `--exclude=reguła,reguła`, `--include=reguła` (reguły opcjonalne, np.
`require-table-schema`), `--pg-version=16.0`, `--assume-in-transaction`.

```bash przepis
cp "$SKILL_DIR/assets/squawk.toml" .squawk.toml
printf 'ALTER TABLE users ADD COLUMN wiek INT NOT NULL;\n' > m.sql
squawk --reporter gcc m.sql || true
# oczekiwane: adding-required-field
```

Wynik zawiera `require-lock-timeout`, ale już nie `prefer-bigint-over-int` (wyłączona w pliku)
ani `prefer-robust-stmts` (transakcja zakładana).

## Pułapki

- Wzorzec bez dopasowań (`brak/*.sql`) kończy się kodem 1 i komunikatem `Failed to find files`;
  w skrypcie przechodzącym po wielu katalogach dodaj `--no-error-on-unmatched-pattern`.
- Reguły `require-lock-timeout` i `require-statement-timeout` zgłaszają każdą migrację bez `SET` —
  jeśli limity ustawia narzędzie migracji, wyłącz je w `.squawk.toml`, nie w każdym wywołaniu.
- `CREATE INDEX CONCURRENTLY` nie zadziała w transakcji — w narzędziach owijających plik
  w transakcję umieść go w osobnej migracji bez transakcji.
- `upload-to-github` wymaga tokenu GitHub — na serwerze używaj raportu `gcc` albo `json` i `gh`.
- Raporty zapisuj w `$TMPDIR` albo katalogu CI; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/reguly.md` — czytaj, gdy trzeba zrozumieć regułę (jaka blokada, co blokuje)
  i przepisać migrację bezpiecznie: kolumny, indeksy, ograniczenia, zmiany typu, usuwanie.
- `assets/migracja-wzorcowa.sql` — migracja bez zgłoszeń, punkt odniesienia przy poprawianiu.
- `assets/squawk.toml` — konfiguracja projektu (skopiuj jako `.squawk.toml`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `squawk` · danaco-id-0889 · plik `SKILL.md`
