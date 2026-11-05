---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/configuration.md
temat: "Wybór testów dotkniętych zmianą, pamięć podręczna i konfiguracja .quality-check.toml"
---

# Wybór testów, konfiguracja i integracja

Kiedy czytać ten plik: przy pisaniu lub poprawianiu `.quality-check.toml`, gdy kontrola wybrała za mało
albo za dużo testów i przy sprzątaniu pamięci.

## Jak tryb szybki wybiera testy

Zbiór zmian to `git diff <base>` (zatwierdzone po `<base>`, indeks i drzewo robocze) plus pliki
nieśledzone, bez artefaktów narzędzi. Domyślne `<base>` to `HEAD`. Założenie: stan `<base>` przeszedł
kontrolę. Katalog bez repozytorium git przełącza kontrolę w tryb pełny.

- **Python.** Kontrola parsuje importy każdego pliku `*.py` (także względne i
  `importlib.import_module("stała")`) względem korzeni `.`, `src/`, `lib/`
  (`[python] source_roots`). Plik testów jest wybrany, gdy przechodnie domknięcie jego importów
  i `conftest.py` zawiera zmieniony plik. Zmiana `pyproject.toml`, `setup.cfg`, `pytest.ini`,
  `tox.ini` albo `setup.py` wybiera wszystko. Wynik pliku testów, którego wszystkie testy
  przeszły, jest pamiętany pod hashem domknięcia, konfiguracji, wersji Pythona i argumentów.
  pytest-xdist włącza się, gdy szacowany czas szeregowy przekracza `xdist_threshold_s` (2 s);
  `@pytest.mark.xdist_group` trzyma testy w jednym procesie. Lint: `ruff check --no-cache`
  zmienionych plików; `mypy` przy `QUALITY_CHECK_MYPY=1`. Interpreter: `[python] interpreter`,
  `QUALITY_CHECK_PYTHON`, `.venv/bin/python` projektu, na końcu środowisko kontroli.
- **JS/TS.** `vitest related --run <zmienione>` z konfiguracją kontroli (importuje konfigurację
  projektu, przenosi `cacheDir` poza projekt); `oxlint` (zapasowo `biome lint`);
  `tsc --noEmit --incremental`, gdy jest `tsconfig.json`.
- **Go.** `go list` daje mapę pakietów; wybierane są pakiety ze zmianą i ich odbiorcy;
  `go vet` i `go test -json` tylko na nich. Zmiana `go.mod` wybiera wszystko.
- **Rust.** `cargo metadata --no-deps`; pakiet ze zmianą i jego odbiorcy;
  `cargo nextest run -p …` (zapasowo `cargo test`).

Mapa importów nie widzi plików danych (JSON, CSV, szablony) ani importów z nazwą wyliczaną
w czasie wykonania. Po zmianie danych: `--no-cache` albo `--full`.

## Pamięć podręczna

Wszystko poza `.quality-check.toml` trafia do `$XDG_CACHE_HOME/quality-check/<hash>/` (plik `project.txt`
mówi, którego projektu dotyczy): wyniki i mapa importów Pythona, `pycache`, baza hypothesis,
konfiguracja vitest, `tsbuildinfo`, `target` Rusta, katalogi mutantów (usuwane po przebiegu).
pytest działa z `-p no:cacheprovider`, ruff z `--no-cache`. Mutanty nigdy nie trafiają do plików
projektu. Czyszczenie pamięci projektu:

```bash
grep -l "$(pwd)" "$XDG_CACHE_HOME"/quality-check/*/project.txt     # katalog <hash> tego projektu
rm -r "$XDG_CACHE_HOME/quality-check/<hash>"
```

## `.quality-check.toml`

Plik opcjonalny. Nieznana sekcja lub klucz kończy się kodem 2 — literówka nie wyłączy progu po
cichu. Wartości domyślne:

```toml
[check]
quality = false            # true: każde wywołanie działa jak --quality (wyłącza --no-quality)
base = "HEAD"
main_branch = ""         # dla --pre-merge; puste = origin/main, origin/master, main, master
languages = []               # puste = wykryj
ignore = []              # np. ["migrations/*", "*_pb2.py"]

[python]
interpreter = ""
pytest_args = []
source_roots = []               # puste = ".", "src", "lib"
xdist_threshold_s = 2.0
lint = true
mypy = false

[js]
lint = true
tsc = true
vitest_args = []

[go]
vet = true

[rust]
nextest = true

[quality]
coverage_min = 100.0
mutation_score_min = 80.0
mutants_max = 400
scope = "lines"          # "functions" mutuje całe funkcje ze zmianą
timeout_multiplier = 4.0
timeout_min_s = 5.0
constants_in_calls = true
strings = false
vacuous_tests = "error"        # "warning" | "disabled"
snapshots_max = 5
hypothesis_suggestions = false
```

Próg zmienia się w osobnym commicie z komentarzem, dlaczego (moduł generowany, kod testowany
w E2E). Pliki wyłączone z oceny idą do `ignore`, nie do progów. Agent nie obniża progów, żeby
przejść kontrolę. Gotowy plik z komentarzami: `assets/quality-check.toml`. Kod wygenerowany narzędziem (`ignore`):
`integrations.md`.

## Haki, watchexec i CI

Gotowe pliki: `assets/lefthook.yml` (szybka kontrola przy `pre-commit`, `--pre-merge` przy `pre-push`) i
`assets/ci-github.yml`. Zasady wpięcia, w tym sprawdzony przebieg zatrzymanego commitu i uwagi o `--full` w CI:
`integrations.md`. Nie przekazuj `{staged_files}`: kontrola sama czyta git i uwzględnia także drzewo robocze.
`danaco-quality-check --watch` uruchamia `watchexec -w <katalog> --restart --clear --debounce 200ms -e py,ts,tsx,js,jsx,mjs,go,rs,toml,json -- kontrola`;
w trakcie pracy wystarcza tryb szybki, `--quality` uruchamiaj przed commitem.

## Zmierzone czasy (projekt z 1200 testami po 10 ms, 32 rdzenie, 29.09.2026)

| Przebieg | Czas |
|---|---|
| `pytest -n0` bez kontroli | 14,1 s |
| `danaco-quality-check --full`, zimna / ciepła pamięć | 4,2 s / 2,6 s |
| `danaco-quality-check` po zmianie jednego modułu (200 testów z 1200) | 1,0 s |
| `danaco-quality-check` powtórnie bez zmian | 0,06 s |
| `danaco-quality-check --quality`, 2 moduły w całości zmienione (120 mutantów) | 3,1 s |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/configuration.md`
