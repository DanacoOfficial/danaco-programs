---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/integracje.md
temat: "Wpięcie ast-grep w kontrolę, lefthook, pre-commit, CI, formatery i kompilatory; wydajność skanu i dobór liczby wątków"
---

# Integracje: kontrola, haki gita, CI, formatery, wydajność

Kiedy czytać ten plik: gdy wpinasz skan reguł w proces zespołu, gdy po `-U` trzeba uruchomić
formatery, albo gdy skan jest wolny.

## Podział ról z kontrolą

`danaco-quality-check` (kontrola jakości zmiany: testy dotknięte zmianą, lint, typy, pokrycie, mutanty) woła ast-grep
sama, ale tylko do jednego celu: w trybie `--jakosc` i `--przed-scaleniem` dla JS i TS szuka w
zmienionych plikach testów-wydmuszek (test bez asercji, tautologia, test pominięty, oczekiwanie bez
dopasowania) regułami przekazanymi przez `--inline-rules`. Własnych reguł projektu `danaco-quality-check` nie
uruchamia, a `.quality-check.toml` nie przyjmuje dodatkowych poleceń. Dlatego wpinasz oba narzędzia obok siebie:

| Etap | Co uruchomić |
|---|---|
| po każdej zmianie kodu | `danaco-quality-check` (szybkie testy i lint dotknięte zmianą) |
| po napisaniu testów | `danaco-quality-check --jakosc` |
| masowa zmiana ast-grep | `scripts/refaktor-bezpieczny.sh` z `-s` kompilatorem i testami, potem `danaco-quality-check --od <początek zadania>` |
| przed commitem | hak (`lefthook` lub `pre-commit`) z `ast-grep scan --error` na plikach ze zmiany |
| przed scaleniem i w CI | `danaco-quality-check --przed-scaleniem` oraz `ast-grep test` i `ast-grep scan` całego repozytorium |

Reguły wydmuszek (`assets/przyklady/wydmuszki-testow.yml`) możesz uruchomić samodzielnie:
`ast-grep scan -r assets/przyklady/wydmuszki-testow.yml testy/`.

## lefthook (sprawdzone)

`assets/przyklady/lefthook.yml` (zapis w projekcie jako `lefthook.yml`, zestaw reguł w `.ast-grep/`):

```yaml
pre-commit:
  commands:
    ast-grep:
      glob: "*.{go,ts,tsx,py,rs}"
      run: ast-grep scan -c .ast-grep/sgconfig.yml --error {staged_files}
```

Próba: commit pliku z `if x == None:` zatrzymany (`exit status 1`, wiersz `ast-grep` oznaczony jako nieudany), po poprawce na
`is None` commit przeszedł. `--error` podnosi wagę wszystkich reguł do `error`, więc hak blokuje także
ostrzeżenia; bez tej flagi blokują tylko reguły `error`. Hak działa tylko po `lefthook install`
w danym klonie (`lefthook check-install`).

## pre-commit (sprawdzone)

`assets/przyklady/pre-commit-config.yaml` używa haka `repo: local` z `language: system`, więc działa
bez sieci i bez instalowania środowiska. `pre-commit validate-config` zwraca 0, a `pre-commit run --files b.py` na
pliku z `== None` kończy się kodem 1 z diffem z `fix`, po poprawce `Passed`.

## CI

`assets/przyklady/ci-github.yml`: krok testów reguł (`ast-grep test … --skip-snapshot-tests`) i krok skanu z
`--format github`, który wypisuje wiersze `::warning file=…,line=…,title=ID::komunikat`; GitHub zamienia
je w adnotacje przy zmianach w pull requeście. Format wyjścia sprawdzono lokalnie; sam przebieg w
GitHub Actions nie był uruchamiany.

`--format sarif` zapisuje raport dla narzędzi bezpieczeństwa. W wersji 0.45.3 pole najwyższego poziomu
`version` zawiera wersję programu (`0.45.3`), a nie `2.1.0` wymagane przez specyfikację, i nie ma
pola `$schema`; importer może raport odrzucić, wtedy `jq '.version="2.1.0"'` (poprawka nie była
sprawdzona z żadnym importerem).

Kody wyjścia w CI: `scan` zwraca 1 tylko przy diagnostyce `error`; `test` zwraca 4 przy nieudanym teście.
Zasada wdrożenia reguły do starego projektu: `przepisy-reguly-bledow.md`, sekcja o wadze reguły.

## Formatery i kompilatory po zapisie

ast-grep nie formatuje i nie zarządza importami. Po `-U`:

| Język | Importy | Format | Kontrola |
|---|---|---|---|
| Go | `goimports -w $(git diff --name-only)` | `gofmt -l .` | `go build ./... && go vet ./... && go test ./...` |
| TypeScript, Tsx | `eslint --fix` (reguła importów projektu) | `prettier --write` na zmienionych plikach | `tsc --noEmit`, testy |
| Python | `ruff check --select F401,I --fix` | `ruff format` | `python -m compileall`, `pytest` |
| Rust | `cargo fix --allow-dirty` (nieużywane importy) | `cargo fmt` | `cargo check`, `cargo test` |

W `refaktor-bezpieczny.sh` formater to `-F` ze zmienną `FILES`, kontrola to `-s`:

```
refaktor-bezpieczny.sh -c .ast-grep/sgconfig.yml --filter '^go-ioutil' -F 'goimports -w $FILES' -s 'go build ./... && go test ./...' .
```

## Wydajność

| Pomiar (10.10.2026, 78 reguł, katalog z 590 plikami) | Czas |
|---|---|
| `-j 1` | 0,61 s |
| `-j 2` | 0,32 s |
| `-j 4` | 0,17 s |
| `-j 8` | 0,10 s |
| całe drzewo serwera, 164 689 plików, `-j 4` | 46 s (19 s przy powtórzeniu) |

Na współdzielonym serwerze ustaw `-j 4` i `nice -n 10`. Przyspieszenia: zawęź ścieżkę (`src/`), wyklucz
zależności (`--globs '!**/node_modules/**'`; w repozytorium git `.gitignore` działa, poza nim nie), użyj
`--filter ID` do jednej reguły, `--max-results N` do pytania „czy w ogóle występuje”. `--inspect summary` na
stderr podaje `scannedFileCount` i `skippedFileCount`: kontrola, czy skan objął to, co trzeba.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/integracje.md`
