# mutmut 3.8 (Python) na Nexusie

Sprawdzone 01.10.2026: `mutmut` 3.8.0 w `/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko` (tam też
pytest 9.1.1, pytest-cov 7.1.0, coverage 7.16, hypothesis 6.168); nakładka `/danaco-nexus/danaco-programs/bin/mutmut`.

## 1. Konfiguracja

```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests"]

[tool.mutmut]
source_paths = ["src/walidacja/"]                 # co mutować
pytest_add_cli_args_test_selection = ["tests/"]  # gdzie testy
# also_copy = ["dane/"]                          # pliki potrzebne testom poza src/tests
# do_not_mutate = ["src/walidacja/stale.py"]
```
- Bez sekcji: `FileNotFoundError: Could not figure out where the code to mutate is` (traceback już
  przy `mutmut --help`/`--version` w katalogu bez konfiguracji – to nie awaria instalacji).
- Stare klucze `paths_to_mutate`, `tests_dir` działają z ostrzeżeniem `deprecated` – używaj nowych.
- mutmut 3 kopiuje projekt do `mutants/` i tam uruchamia pytest z przełącznikiem mutantów
  (trampoliny `x_funkcja__mutmut_N`); `mutants/` dodaj do `.gitignore`, `scripts/mutacje-py.sh` sprząta.

## 2. Polecenia

```bash
mutmut run                         # 50 mutantów w 1,9 s (≈400 mutacji/s na prostym module)
mutmut results                     # lista: walidacja.nip.x_formatuj__mutmut_5: survived
mutmut show walidacja.nip.x_formatuj__mutmut_5     # diff mutanta
mutmut export-cicd-stats           # mutants/mutmut-cicd-stats.json: killed, survived, total, no_tests, timeout…
mutmut apply NAZWA                 # wstawia mutanta do kodu (do ręcznej analizy; potem git checkout!)
mutmut tests-for-mutant NAZWA      # które testy go pokrywają
mutmut browse                      # TUI – wymaga terminala, w agencie nie
```
Pasek postępu: 🎉 zabite, 🫥 bez testów, ⏰ timeout, 🤔 podejrzane, 🙁 przetrwałe, 🔇 pominięte.

## 3. Skrypt pakietu

`scripts/mutacje-py.sh KATALOG [--prog 80] [--diffy 15] [--szablon src/pakiet/]` – uruchamia,
liczy wynik `(killed+timeout)/(total−skipped)`, wypisuje przetrwałe z diffem (+/−), zapisuje
`wyniki/mutmut-stats.json` i `wyniki/mutmut-przetrwale.tsv`, sprząta `mutants/`. Kody: 0 ≥ próg,
1 < próg, 3 błąd. Uwaga: każde `mutmut show` to osobny proces (~0,8 s) – przy setkach mutantów
ogranicz `--diffy`.

## 4. Wyłączenia

`# pragma: no mutate` na końcu linii – z komentarzem, dlaczego (mutant równoważny, log). Całe
pliki: `do_not_mutate`.

## 5. Pokrycie Pythona (przed mutacjami)

```bash
P=/danaco-nexus/danaco-programs/kod/python-jakosc/srodowisko/bin
$P/pytest -q --cov=src/walidacja --cov-branch --cov-report=term-missing --cov-fail-under=85
```
`--cov-branch` obowiązkowo (gałęzie, nie tylko linie); kolumna `Missing` to numery linii (np. `22, 30`).
Kolejność: pokrycie (sekundy) → mutacje na modułach z regułami (sekundy–minuty).

## 6. Hypothesis zamiast kolejnych przykładów

Gdy przetrwałe mutanty dotyczą zakresów liczb/napisów, test własności zabija je hurtem:
```python
from hypothesis import given, strategies as st
@given(st.text(alphabet="0123456789", min_size=10, max_size=10))
def test_formatuj_odwracalny(nip):
    if czy_poprawny(nip):
        assert formatuj(nip).replace("-", "") == nip
```
