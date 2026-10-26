---
skill: danaco-quality-check
danaco-id: danaco-id-0643
program: danaco-quality-check
plik: references/konfiguracja.md
temat: "Wybór testów dotkniętych zmianą, pamięć podręczna i konfiguracja .quality-check.toml"
---

# Wybór testów, konfiguracja i integracja

Kiedy czytać ten plik: przy pisaniu lub poprawianiu `.quality-check.toml`, gdy kontrola wybrała za mało
albo za dużo testów i przy sprzątaniu pamięci.

## Jak tryb szybki wybiera testy

Zbiór zmian to `git diff <od>` (zatwierdzone po `<od>`, indeks i drzewo robocze) plus pliki
nieśledzone, bez artefaktów narzędzi. Domyślne `<od>` to `HEAD`. Założenie: stan `<od>` przeszedł
kontrolę. Katalog bez repozytorium git przełącza kontrolę w tryb pełny.

- **Python.** Kontrola parsuje importy każdego pliku `*.py` (także względne i
  `importlib.import_module("stała")`) względem korzeni `.`, `src/`, `lib/`
  (`[python] zrodla`). Plik testów jest wybrany, gdy przechodnie domknięcie jego importów
  i `conftest.py` zawiera zmieniony plik. Zmiana `pyproject.toml`, `setup.cfg`, `pytest.ini`,
  `tox.ini` albo `setup.py` wybiera wszystko. Wynik pliku testów, którego wszystkie testy
  przeszły, jest pamiętany pod hashem domknięcia, konfiguracji, wersji Pythona i argumentów.
  pytest-xdist włącza się, gdy szacowany czas szeregowy przekracza `xdist_od_s` (2 s);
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
w czasie wykonania. Po zmianie danych: `--bez-cache` albo `--pelna`.

## Pamięć podręczna

Wszystko poza `.quality-check.toml` trafia do `$XDG_CACHE_HOME/quality-check/<hash>/` (plik `projekt.txt`
mówi, którego projektu dotyczy): wyniki i mapa importów Pythona, `pycache`, baza hypothesis,
konfiguracja vitest, `tsbuildinfo`, `target` Rusta, katalogi mutantów (usuwane po przebiegu).
pytest działa z `-p no:cacheprovider`, ruff z `--no-cache`. Mutanty nigdy nie trafiają do plików
projektu. Czyszczenie pamięci projektu:

```bash
grep -l "$(pwd)" "$XDG_CACHE_HOME"/quality-check/*/projekt.txt     # katalog <hash> tego projektu
rm -r "$XDG_CACHE_HOME/quality-check/<hash>"
```

## `.quality-check.toml`

Plik opcjonalny. Nieznana sekcja lub klucz kończy się kodem 2 — literówka nie wyłączy progu po
cichu. Wartości domyślne:

```toml
[kontrola]
jakosc = false            # true: każde wywołanie działa jak --jakosc (wyłącza --bez-jakosci)
od = "HEAD"
galaz_glowna = ""         # dla --przed-scaleniem; puste = origin/main, origin/master, main, master
jezyki = []               # puste = wykryj
ignoruj = []              # np. ["migrations/*", "*_pb2.py"]

[python]
interpreter = ""
pytest_args = []
zrodla = []               # puste = ".", "src", "lib"
xdist_od_s = 2.0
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

[jakosc]
pokrycie_min = 100.0
mutacje_min = 80.0
mutacje_max = 400
zakres = "linie"          # "funkcje" mutuje całe funkcje ze zmianą
timeout_mnoznik = 4.0
timeout_min_s = 5.0
stale_w_wywolaniach = true
napisy = false
wydmuszki = "blad"        # "ostrzezenie" | "wylacz"
snapshoty_max = 5
hypothesis_propozycje = false
```

Próg zmienia się w osobnym commicie z komentarzem, dlaczego (moduł generowany, kod testowany
w E2E). Pliki wyłączone z oceny idą do `ignoruj`, nie do progów. Agent nie obniża progów, żeby
przejść kontrolę. Gotowy plik z komentarzami: `assets/quality-check.toml`. Kod wygenerowany narzędziem (`ignoruj`):
`integracje.md`.

## Haki, watchexec i CI

Gotowe pliki: `assets/lefthook.yml` (szybka kontrola przy `pre-commit`, `--przed-scaleniem` przy `pre-push`) i
`assets/ci-github.yml`. Zasady wpięcia, w tym sprawdzony przebieg zatrzymanego commitu i uwagi o `--pelna` w CI:
`integracje.md`. Nie przekazuj `{staged_files}`: kontrola sama czyta git i uwzględnia także drzewo robocze.
`danaco-quality-check --czuwaj` uruchamia `watchexec -w <katalog> --restart --clear --debounce 200ms -e py,ts,tsx,js,jsx,mjs,go,rs,toml,json -- kontrola`;
w trakcie pracy wystarcza tryb szybki, `--jakosc` uruchamiaj przed commitem.

## Zmierzone czasy (projekt z 1200 testami po 10 ms, 32 rdzenie, 29.09.2026)

| Przebieg | Czas |
|---|---|
| `pytest -n0` bez kontroli | 14,1 s |
| `danaco-quality-check --pelna`, zimna / ciepła pamięć | 4,2 s / 2,6 s |
| `danaco-quality-check` po zmianie jednego modułu (200 testów z 1200) | 1,0 s |
| `danaco-quality-check` powtórnie bez zmian | 0,06 s |
| `danaco-quality-check --jakosc`, 2 moduły w całości zmienione (120 mutantów) | 3,1 s |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-quality-check` · danaco-id-0643 · plik `references/konfiguracja.md`
