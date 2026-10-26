---
skill: commitlint
danaco-id: danaco-id-0674
program: commitlint
plik: references/opcje-reguly-i-haki.md
temat: "Opcje wiersza poleceń, reguły, typy commitów, haki lefthook i pre-commit, tytuł PR, dziennik zmian"
---

# Opcje, reguły i haki commitlint

## Kiedy czytać ten plik

Sięgnij tu, gdy potrzebujesz opcji spoza przepisów `SKILL.md`, dobierasz reguły dla zespołu, wpinasz
commitlint w hak `commit-msg` (lefthook, pre-commit) albo w CI, sprawdzasz tytuł PR albo składasz
prosty dziennik zmian z historii zgodnej z konwencją.

## Opcje (`commitlint --help`, wersja 21.2.3)

| Opcja | Znaczenie |
|---|---|
| (stdin) | komunikat z wejścia, gdy brak `--edit`, `--env`, `--from`, `--to`, `--last` |
| `-e, --edit [PLIK]` | komunikat z pliku (domyślnie `./.git/COMMIT_EDITMSG`) |
| `-E, --env ZMIENNA` | komunikat z pliku wskazanego zmienną środowiskową |
| `-f, --from REV`, `-t, --to REV` | zakres historii |
| `--from-last-tag` | od ostatniego tagu |
| `-l, --last` | tylko ostatni commit |
| `--git-log-args "…"` | dodatkowe argumenty `git log` (np. `--first-parent --no-merges`) |
| `-g, --config PLIK` | plik konfiguracji |
| `--default-config` | wbudowany zestaw konwencjonalny, gdy brak reguł w projekcie |
| `-x, --extends LISTA` | konfiguracje dziedziczone (ścieżka do pliku modułu) |
| `-p, --parser-preset` | preset parsera |
| `--print-config [text\|json]` | rozwiązana konfiguracja |
| `-o, --format` | formater wyniku |
| `-s, --strict` | kod 2 przy ostrzeżeniach, 3 przy błędach |
| `-q, --quiet`, `-V, --verbose`, `-c, --color` | ilość i kolor wyjścia |
| `-H, --help-url URL` | własny adres pomocy w komunikacie (np. wiki zespołu) |
| `-d, --cwd KATALOG` | katalog roboczy |

Konfigurację w repozytorium commitlint szuka w `commitlint.config.mjs` (także `.js`, `.cjs`, `.json`,
`.yaml`, `.commitlintrc*`, pole `commitlint` w `package.json`). Program nie ma pamięci podręcznej.

## Reguły zestawu konwencjonalnego (z `--print-config json`)

```
type-enum:            [2, 'always', ['build','chore','ci','docs','feat','fix','perf','refactor','revert','style','test']]
header-max-length:    [2, 'always', 100]
subject-case:         [2, 'never', ['sentence-case','start-case','pascal-case','upper-case']]
body-max-line-length: [2, 'always', 100]
body-leading-blank:   [1, 'always']
```

Inne często używane: `scope-enum`, `scope-empty`, `subject-empty`, `subject-full-stop`,
`footer-leading-blank`, `references-empty` (wymagany numer zadania), `type-case`, `signed-off-by`.
Własna reguła to funkcja w `plugins[].rules`, która dostaje sparsowany commit (`type`, `scope`,
`subject`, `body`, `footer`, `references`) i zwraca `[czy_ok, komunikat]` — wzór w
`assets/commitlint.config.mjs`.

## Typy commitów

| Typ | Kiedy | Przykład |
|---|---|---|
| `feat` | nowa funkcja dla użytkownika | `feat(faktury): dodaj eksport KSeF` |
| `fix` | naprawa błędu | `fix(koszyk): popraw zaokrąglenie rabatu` |
| `perf` | szybciej, bez zmiany działania | `perf(api): buforuj listę produktów` |
| `refactor` | zmiana struktury bez zmiany działania | `refactor(koszyk): wydziel obliczanie VAT` |
| `docs`, `test` | tylko dokumentacja, tylko testy | `docs: opisz konfigurację haków` |
| `build`, `ci` | budowanie, zależności, potoki CI | `ci: dodaj commitlint do potoku PR` |
| `style` | formatowanie bez zmiany logiki | `style: sformatuj prettierem` |
| `chore` | prace porządkowe | `chore: aktualizuj zależności` |
| `revert` | wycofanie commitu | generuje `git revert` |

Wykrzyknik (`feat!:`, `fix(api)!:`) albo stopka `BREAKING CHANGE:` oznacza zmianę niezgodną wstecz.

## Hak `commit-msg`

lefthook (`lefthook.yml`, potem `lefthook install`):

```yaml
commit-msg:
  commands:
    commitlint:
      run: commitlint --default-config --edit {1}
```

`{1}` to ścieżka pliku z komunikatem. Hak kosztuje ok. 0,16 s na commit (start Node.js).

pre-commit (`.pre-commit-config.yaml`, potem `pre-commit install -t commit-msg`):

```yaml
  - repo: local
    hooks:
      - id: commitlint
        name: commitlint
        entry: commitlint --default-config --edit
        language: system
        stages: [commit-msg]
```

W CI dla PR: `commitlint --default-config --from origin/main --to HEAD --git-log-args "--no-merges"`
obok `danaco-quality-check --przed-scaleniem` (testy). `danaco-quality-check` komunikatów commitów nie sprawdza.

## Tytuł PR przy scalaniu „squash”

Tytuł PR staje się komunikatem commitu na gałęzi głównej, więc sprawdzaj go tak samo:

```bash
gh pr view 42 --json title -q .title | commitlint --default-config
```

## Prosty dziennik zmian z historii

Pełny dziennik z numerem wersji daje `git-cliff`. Szybkie zestawienie bez konfiguracji:

```bash
git log --format='%s' | grep -E '^(feat|fix|perf)(\([^)]*\))?!?: ' | sort
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `commitlint` · danaco-id-0674 · plik `references/opcje-reguly-i-haki.md`
