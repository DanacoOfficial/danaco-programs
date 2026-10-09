---
name: narzedzia
description: "Narzędzia programistyczne domeny „narzędzia”: testy Pythona (pytest 9.1 z pytest-cov, pytest-xdist, Hypothesis), pokrycie (coverage 7.16 z gałęziami i progiem), typy (mypy 2.3) oraz wyszukiwarki zasobów Danaco (danaco-ikona — ikony Iconify offline, danaco-zasoby — biblioteki, szablony, kroje, 3D). Uczy pisać testy, które coś sprawdzają (parametryzacja z identyfikatorami, przypadki brzegowe, pytest.raises z match, Decimal zamiast float), mierzyć pokrycie gałęzi zamiast linii, ustawić bramkę --fail-under, znać kody wyjścia (0/1/2/4/5), przyspieszać testy (-n, --durations) i obejść globalne wyłączenie cache pytest (--lf nie działa). Sięgaj, gdy pada: pytest, testy jednostkowe Pythona, pokrycie kodu, coverage, mypy, sprawdzanie typów, ikona SVG, gotowa biblioteka JS."
license: "pytest, pytest-xdist, pytest-cov — MIT; coverage — Apache-2.0; mypy — MIT; Hypothesis — MPL-2.0; zestawy ikon Iconify — licencje zestawów (MIT, ISC, Apache-2.0, CC-BY-4.0 — sprawdzaj przy użyciu)."
---

# narzedzia — testy, pokrycie, typy i zasoby Danaco

## 1. Do czego służy i kiedy sięgać

| Zadanie | Polecenie |
|---|---|
| testy jednostkowe i integracyjne kodu Pythona | `pytest` |
| ile kodu i których gałęzi dotykają testy | `coverage run -m pytest`, `coverage report` |
| błędy typów przed uruchomieniem | `mypy` |
| czy testy wykrywają błędy (nie tylko wykonują kod) | skill `testy-mutacyjne-i-wlasciwosciowe` |
| ikona SVG do strony/dokumentu | `danaco-ikona` |
| gotowa biblioteka JS, szablon, krój, model 3D | `danaco-zasoby` |

## 2. Na serwerze (sprawdzone 02.10.2026)

- Środowisko `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia` (Python 3.13): **pytest 9.1.1**,
  pytest-cov, pytest-xdist, Hypothesis 6.168, **coverage 7.16.1** (z rozszerzeniem C),
  **mypy 2.3.1**. Brak pytest-randomly, pytest-mock, pytest-timeout, pytest-asyncio, ruff.
- `pytest`, `py.test`, `coverage`, `mypy` w PATH; `python3` tego środowiska — przez polecenie
  `pytest`/`coverage`; testy kodu z innych środowisk uruchamiaj ich interpreterem
  (`python-dane -m pytest` wymaga pytest w tamtym środowisku).
- **Globalnie `PYTEST_ADDOPTS="-p no:cacheprovider"`** (`/etc/profile.d/51-danaco-cache.sh`,
  `pam_env.conf`) — pytest nie zapisuje `.pytest_cache`, więc `--lf`, `--ff`, `--sw` **po cichu
  uruchamiają wszystko** (sprawdzone: `--lf` → `1 failed, 5 passed`). Gdy potrzebne:
  `PYTEST_ADDOPTS= pytest --lf -o cache_dir=$PWD/.pytest_cache` (→ `1 failed`).
- `MYPY_CACHE_DIR=/danaco-nexus/danaco-cache/konta/<konto>/xdg/mypy` — cache mypy poza projektem.

## 3. Co odróżnia dobre testy

1. **Asercja na dokładnej wartości** (`== Decimal("123.00")`), nie `is not None` / `> 0`.
2. **Przypadki brzegowe w parametryzacji**: zero, grosz, próg (`1000` i `999.99`), zaokrąglenie
   połówki, wartość ujemna (wyjątek z komunikatem).
3. **Pieniądze w `Decimal`** z jawnym zaokrąglaniem; float tylko z `pytest.approx`.
4. **Niezależność**: każdy test sam przygotowuje dane (`tmp_path`, fixture), brak kolejności.
5. **Pokrycie gałęzi**, nie tylko linii, z progiem w konfiguracji; brakujące gałęzie przeczytane.
6. **Szybkie**: cały zestaw w sekundach (`--durations` pokazuje winowajców); wolne testy oznaczone
   markerem i uruchamiane osobno.

## 4. Konfiguracja projektu (sprawdzona)

```toml
# pyproject.toml
[tool.pytest.ini_options]
pythonpath = ["src"]          # układ src/ bez instalacji pakietu
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = ["wolny: testy powyżej 1 s"]

[tool.coverage.run]
branch = true
source = ["sklep"]

[tool.coverage.report]
show_missing = true
fail_under = 90
```

## 5. Przepisy (sprawdzone 02.10.2026)

Projekt próbny: `src/sklep/ceny.py` — `cena_brutto(netto: Decimal, stawka=23)` (wyjątek dla ujemnej,
zaokrąglenie `ROUND_HALF_UP`) i `rabat(kwota, staly)` (5% od 1000, stały klient +2 pp).

### 5.1 Parametryzacja z czytelnymi nazwami i wyjątki

```python
from decimal import Decimal as D
import pytest
from sklep.ceny import cena_brutto

@pytest.mark.parametrize("netto, stawka, oczekiwane", [
    (D("100"), 23, D("123.00")),
    (D("0.01"), 23, D("0.01")),
    (D("10.005"), 0, D("10.01")),        # połówka grosza w górę
    (D("99.99"), 8, D("107.99")),
], ids=["standard", "grosz", "zaokraglenie", "vat8"])
def test_cena_brutto(netto, stawka, oczekiwane):
    assert cena_brutto(netto, stawka) == oczekiwane

def test_ujemna_cena():
    with pytest.raises(ValueError, match="ujemna"):
        cena_brutto(D("-1"))
```

`pytest -q` → `6 passed in 0.11s`. Porażka pokazuje identyfikator przypadku i wartości:
`FAILED tests/test_ceny.py::test_cena_brutto[standard] - AssertionError: assert Decimal('123.00') ==
Decimal('123.01')`. `match=` sprawdza komunikat (wyrażenie regularne) — sam typ wyjątku bywa
rzucany z innego miejsca. Lista testów bez uruchamiania: `pytest --co -q`; jeden przypadek:
`pytest "tests/test_ceny.py::test_cena_brutto[grosz]"`, po fragmencie nazwy: `-k "grosz or vat"`.

### 5.2 Kody wyjścia (do skryptów i CI)

| Kod | Znaczenie (sprawdzone) |
|---|---|
| 0 | wszystkie testy przeszły |
| 1 | są nieudane testy |
| 2 | przerwano (Ctrl-C, błąd zbierania testów) |
| 4 | błąd użycia (np. `pytest --bogus`) |
| 5 | **nie zebrano żadnego testu** (`-k nieistnieje`) — w CI traktuj jak błąd: zła ścieżka lub filtr |

### 5.3 Pokrycie linii a pokrycie gałęzi

Test `rabat(D("2000"), staly=True) == D("140.00")` wykonuje **każdą linię** funkcji `rabat`:

```bash
coverage run -m pytest -q && coverage report
# src/sklep/ceny.py   10   0   4   1   93%   10->12
```

`Miss 0` (linie 100%), ale `BrPart 1` i `10->12`: gałąź „klient niestały” (warunek fałszywy) nigdy
nie była sprawdzona. Bez `branch = true` raport pokazałby 100%. Brakującą gałąź uzupełnij testem
z wartością, która zmienia wynik (`rabat(2000, False) == 100.00`), nie testem „dla pokrycia”.

Bramka: `fail_under = 90` → przy 86%: `Coverage failure: total of 86 is less than fail-under=90`,
**kod 2**. Raporty: `coverage json -o cov.json` (pola `percent_covered`, `covered_branches`,
`num_branches` — do automatycznych bramek), `coverage html` (do przeglądu, katalog `htmlcov/`),
`coverage xml` (CI). Przez wtyczkę: `pytest --cov=sklep --cov-branch --cov-fail-under=90`.

Pokrycie mówi, czego testy na pewno nie sprawdzają; wysokie pokrycie nie dowodzi, że coś
sprawdzają — do tego testy mutacyjne.

### 5.4 Szybkość

```bash
pytest -n 8                  # pytest-xdist: 32 testy po 0,1 s — 3,48 s → 1,31 s
pytest --durations=10        # 10 najwolniejszych faz (call/setup/teardown)
pytest -m "not wolny"        # pominięcie testów oznaczonych @pytest.mark.wolny
pytest -x                    # stop po pierwszej porażce
```

`-n` wymaga niezależnych testów (wspólny plik, port lub baza = losowe porażki). Na serwerze
współdzielonym `-n 8`, nie `-n auto` (32 rdzenie).

### 5.5 Przydatne fixture wbudowane

| Fixture | Do czego |
|---|---|
| `tmp_path` | katalog tymczasowy per test (pliki wejścia/wyjścia) |
| `monkeypatch` | podmiana zmiennych środowiska, atrybutów, `sys.path` na czas testu |
| `capsys` / `caplog` | przechwycenie wyjścia i logów do asercji |
| `pytest.approx` | porównanie float: `assert 0.1 + 0.2 == pytest.approx(0.3)` |

### 5.6 mypy

```bash
mypy src/sklep/typy.py
# typy.py:3: error: Incompatible return value type (got "Decimal | Literal[0]", expected "Decimal")  [return-value]
# typy.py:5: error: Item "None" of "Decimal | None" has no attribute "quantize"  [union-attr]
# kod wyjścia 1
mypy --strict src/            # brak adnotacji, Any, nieużywane ignore — dla nowego kodu
```

Pierwszy błąd to realna pułapka: `sum([])` zwraca `0` (int), nie `Decimal` — naprawa
`sum(pozycje, Decimal(0))`. Drugi: brak obsługi `None`. Wprowadzanie typów do starego kodu:
zacznij bez `--strict`, potem per moduł `[[tool.mypy.overrides]] strict = true`.

### 5.7 Ikony i zasoby Danaco

```bash
danaco-ikona zestawy --kategoria "UI 24px"                       # solar (CC-BY-4.0), tabler, lucide, iconoir (MIT/ISC)
danaco-ikona szukaj "arrow right" --zestaw lucide --limit 5       # lucide:arrow-right … (pokazano 5 z 30)
danaco-ikona svg lucide:house --rozmiar 32 --kolor '#7c3aed' --wyjscie dom.svg   # stroke="#7c3aed"
danaco-zasoby statystyki                                         # razem 3362 (biblioteki, szablony, kroje, 3D…)
danaco-zasoby szukaj wykres --rodzaj biblioteka --limit 3 --json # 39 trafień: @mantine/charts, @mui/x-charts, recharts
```

Licencja ikony decyduje o użyciu: CC-BY-4.0 wymaga podania autora w materiale; MIT/ISC/Apache —
nie. Zestawy obrysowe (Lucide) kolorują `stroke`, wypełniane (Material Symbols) — `fill`. Zanim
dodasz bibliotekę z `danaco-zasoby` do projektu, sprawdź `sciezka` z JSON (`ls`) i licencję.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--lf`/`--ff` uruchamiają wszystko | globalne `-p no:cacheprovider` | `PYTEST_ADDOPTS= pytest --lf -o cache_dir=…` |
| `ModuleNotFoundError` dla własnego pakietu | układ `src/` bez instalacji | `pythonpath = ["src"]` |
| kod wyjścia 5 w CI | filtr/ścieżka nie zebrały testów | popraw `-k`/`testpaths` |
| `'wolny' not found in markers` | `--strict-markers` bez deklaracji | `markers = […]` w konfiguracji |
| pokrycie 100%, a błąd w gałęzi `else` | mierzone tylko linie | `branch = true` |
| `Coverage failure: total of … is less than fail-under` (kod 2) | próg niespełniony | dopisz testy brakujących gałęzi |
| losowe porażki przy `-n` | współdzielony stan (plik, port, baza) | `tmp_path`, unikalne porty, osobne bazy |
| `assert 0.30000000000000004 == 0.3` | float | `pytest.approx` albo `Decimal` |
| mypy: `Decimal \| Literal[0]` | `sum()` bez wartości początkowej | `sum(x, Decimal(0))` |

## 7. Weryfikacja przed oddaniem

- [ ] `pytest` kod 0; liczba testów zgodna z oczekiwaną (nie 0 — kod 5).
- [ ] Pokrycie gałęzi ≥ progu projektu; brakujące gałęzie świadomie opisane.
- [ ] `mypy` bez błędów dla zmienionych modułów.
- [ ] Przypadki brzegowe z §3 obecne w parametryzacji.
- [ ] Pliki robocze (`.coverage`, `htmlcov/`, `.pytest_cache`) nie trafiają do repozytorium.

## 8. Łączenie z innymi programami

- `testy-mutacyjne-i-wlasciwosciowe` — Hypothesis i testy mutacyjne na tym samym zestawie.
- `bats` (powłoka), `gotestsum` (Go), `newman`/`hurl` (API), `wdio` (e2e) — inne warstwy testów.
- `pokrycie-testami-c-cpp` — pokrycie kodu C/C++ (gcovr, lcov).
- `watchexec` — `watchexec -e py -- pytest -q -x` przy pracy nad kodem.
