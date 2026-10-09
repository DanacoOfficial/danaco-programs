---
name: uv
description: "Menedżer projektów i pakietów Pythona (uv 0.12.13, Astral) — zakłada projekt z pyproject.toml, rozwiązuje i blokuje zależności (uv.lock), tworzy środowisko wirtualne i instaluje do niego automatycznie przy `uv run`/`uv sync`, uruchamia samodzielne skrypty z zależnościami zapisanymi w nagłówku (PEP 723), obsługuje workspace wielu pakietów, wybiera interpreter CPython (3.10, 3.12, 3.13, systemowy 3.14) oraz uruchamia narzędzia Pythona jednorazowo bez trwałej instalacji (`uv tool run`, czyli `uvx`). Sięgaj po ten skill zawsze, gdy trzeba założyć nowy projekt lub skrypt Pythona z własnymi zależnościami (inny niż gotowe środowiska domenowe `srodowiska/*`), zablokować wersje dla powtarzalności, sprawdzić lockfile w CI, podnieść jedną zależność, dołożyć pakiet obok środowiska domenowego, przełączyć wersję interpretera albo odpalić narzędzie CLI napisane w Pythonie bez zaśmiecania środowiska."
---

# uv — menedżer projektów i pakietów Pythona

## 1. Do czego to służy i co odróżnia dobrą pracę

`uv` (Astral, **0.12.13**) to jeden plik binarny w Rust, który zastępuje `pip`, `venv`, `pip-tools`,
`pipx` i częściowo `pyenv`. Trzy warstwy:

1. **Projekt** (`uv init`/`add`/`remove`/`lock`/`sync`/`run`) — `pyproject.toml` deklaruje
   zakresy wersji, `uv.lock` zamraża dokładne wersje i skróty dla wszystkich platform, `.venv`
   powstaje i aktualizuje się samo przy `uv run`.
2. **Skrypt** (`uv add --script`, `uv run --script`) — jeden plik `.py` z zależnościami w komentarzu
   `# /// script` (PEP 723); idealny na skrypty pomocnicze agenta i narzędzia przekazywane klientowi.
3. **Narzędzia i interpretery** (`uvx`, `uv tool`, `uv python`) — jednorazowe CLI z PyPI i wybór
   wersji Pythona.

**Dobra praca z uv to:**
- powtarzalność: `uv.lock` w repozytorium, w automatyzacji `--locked` (błąd zamiast cichej zmiany);
- świadome `requires-python` (nie przypadkowe „>= wersja, którą miałem pod ręką");
- aktualizacje punktowe (`--upgrade-package`), z przeglądem diffu `uv.lock`;
- brak mieszania modeli: projekt ma swój `.venv`; środowiska domenowe serwera zostają nietknięte.

**Kiedy NIE używać:**
- Zadanie mieści się w gotowym środowisku domenowym (`srodowiska/dane`, `wiedza`, `narzedzia`,
  środowiska obrazu/dźwięku/mowy z torch, numpy, PIL) → użyj jego `bin/python`. Jeśli brakuje jednego
  lekkiego pakietu — przepis 9 (nakładka), nie instalacja do środowiska domenowego.
- Jednorazowe sprawdzenie testów/typów → środowisko `narzedzia` ma `pytest`, `mypy`, `coverage`.
- Zależności JS → `pnpm`/`npm`.

## 2. Uruchamianie na serwerze Nexusa

`/danaco-nexus/danaco-programs/bin/uv` → `/danaco-nexus/danaco-programs/kod/python/uv/uv` (obok `uvx`). Zmienne ustawione
globalnie (sprawdzone 01.10.2026):

| Zmienna | Wartość | Znaczenie |
|---|---|---|
| `UV_CACHE_DIR` | `/danaco-nexus/danaco-cache/uv` | wspólny cache pakietów — **20 GB** (`uv cache size` 01.10.2026) |
| `UV_PYTHON_INSTALL_DIR` | `/danaco-nexus/danaco-programs/kod/python/uv/wersje` | interpretery zarządzane przez uv (root, tylko do odczytu) |
| `UV_TOOL_DIR` | `/danaco-nexus/danaco-cache/uv-narzedzia` | narzędzia z `uv tool install` |

Interpretery (`uv python list --only-installed`): CPython **3.13.15**, **3.12.14**, **3.10.21**
(zarządzane) i systemowy **3.14.4**. **`uv python install` nowej wersji nie zadziała** z konta
nie-root: `Permission denied … /danaco-nexus/danaco-programs/kod/python/uv/wersje/.tmp…` (sprawdzone 01.10.2026).
Potrzebna inna wersja → zgłoś właścicielowi serwera; do tego czasu wybieraj z czterech dostępnych.

Sieć: bezpośredni dostęp do PyPI. Projekty zakładaj w katalogu zadania lub `$TMPDIR`, nigdy w `~`.

## 3. Wiedza, która decyduje o jakości

### 3.1 Zakresy, lockfile i trzy tryby synchronizacji
- `pyproject.toml` mówi „co jest dopuszczalne" (`httpx<1`, `rich>=13`), `uv.lock` — „co dokładnie
  zainstalowano". Lockfile jest **lepki**: zwykłe `uv lock` nie podnosi wersji już zablokowanych,
  jeśli nadal spełniają zakres. Podniesienie: `uv lock --upgrade-package rich` (jedna) albo
  `uv lock --upgrade` (wszystkie — duży diff, przegląd obowiązkowy).
- Trzy zachowania przy niezgodności `pyproject.toml` z `uv.lock` (sprawdzone 01.10.2026):

| Polecenie | Co robi | Kiedy |
|---|---|---|
| `uv sync` / `uv run` | po cichu przelicza lock i instaluje | praca lokalna |
| `uv sync --locked` / `uv lock --check` | **kod 1**: `The lockfile … needs to be updated, but --locked was provided` | CI, bramka przed scaleniem |
| `uv sync --frozen` / `uv run --frozen` | instaluje to, co w locku, **nie sprawdza** zgodności (kod 0, nowej zależności brak → `ModuleNotFoundError`) | obraz Dockera budowany z gotowego locka |

  Najczęstszy błąd: `--frozen` w CI „bo nie zmienia locka" — przepuszcza projekt, w którym ktoś
  dopisał zależność do `pyproject.toml` bez `uv lock`. Do kontroli używaj `--locked`.

### 3.2 `requires-python`
`uv init` wpisuje `>=` wersji aktywnego interpretera (tu `>=3.13`). Wtedy `uv run --python 3.12`
i `uv python pin 3.12` kończą się błędem niezgodności. Jeśli kod ma działać u klienta na 3.10–3.12,
ustaw zakres od razu, zanim dojdą zależności, i sprawdzaj na najniższej wersji:
`uv run --python 3.10 pytest`.

### 3.3 Odtwarzalność w czasie
`uv lock --exclude-newer 2025-01-01` rozwiązuje zależności tak, jakby był ten dzień (sprawdzone:
`rich` 13.9.4 zamiast 15.0.0). Przydaje się do odtworzenia starego błędu klienta albo do zbudowania
środowiska „z dnia wydania". Data zapisuje się w locku; jej usunięcie wymaga ponownego `uv lock`
(komunikat `Resolving despite existing lockfile due to removal of global exclude newer`).

### 3.4 Cache współdzielony
`uv cache clean` bez argumentu kasuje 20 GB używane przez wszystkie konta i projekty — nie wolno.
Punktowo: `uv cache clean pakiet`; porządki starych wpisów: `uv cache prune` (decyzja właściciela).

## 4. Przegląd poleceń

| Polecenie | Co robi |
|---|---|
| `uv init [--lib] [--no-readme] [--name N] [katalog]` | nowy projekt (aplikacja / biblioteka z `src/`) |
| `uv add pakiet` / `--dev` / `--group nazwa` / `--optional extra` | zależność + lock + instalacja |
| `uv remove pakiet` | usunięcie wraz z zależnościami przechodnimi |
| `uv lock [--check] [--upgrade-package P] [--exclude-newer DATA]` | przeliczenie / kontrola locka |
| `uv sync [--locked\|--frozen] [--no-dev] [--all-packages]` | `.venv` = lock |
| `uv run [--with P] [--python V] [--isolated --no-project] polecenie` | uruchomienie w środowisku projektu; `--with` dokłada pakiet tylko na to wywołanie |
| `uv add --script plik.py P`, `uv run --script plik.py`, `uv lock --script plik.py` | skrypty PEP 723 i ich lock (`plik.py.lock`) |
| `uv tree [--depth 1] [--outdated] [--invert --package P]` | drzewo, nowsze wersje, kto wymaga P |
| `uv export --no-hashes -o requirements.txt` | most do narzędzi oczekujących `requirements.txt` |
| `uv venv [--python V] katalog`, `uv pip install --python …/bin/python P` | luźne środowisko poza modelem projektu |
| `uv pip freeze --python ŚCIEŻKA`, `uv pip install -c ograniczenia.txt` | zrzut wersji, instalacja z ograniczeniami |
| `uv build [--package P]`, `uv version [--bump major\|minor\|patch]` | koło + sdist, wersja w `pyproject.toml` |
| `uvx narzędzie` = `uv tool run`, `uv tool install` | CLI jednorazowo / trwale (do `UV_TOOL_DIR`) |
| `uv format`, `uv check` | formatowanie i kontrole projektu (silnik Ruff) |
| `uv cache dir\|size\|clean P` | pamięć podręczna |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026 w `$TMPDIR`)

**Przepis 1 — nowy projekt, zależność, uruchomienie.**
```bash
uv init --no-readme --name faktury
uv add 'httpx<1'
uv run python -c 'import httpx; print(httpx.__version__)'
```
`uv add` tworzy `.venv`, `uv.lock` i instaluje (dziesiątki ms z cache). Ponowny `uv sync` przy
zgodnym stanie: 5 ms.

**Przepis 2 — samodzielny skrypt z zależnościami w nagłówku (PEP 723).**
```bash
uv add --script raport.py 'httpx<1'      # dopisuje blok # /// script … # ///
uv run --script raport.py                # 0,084 s: "3.13.15 0.28.1"
uv lock --script raport.py               # powstaje raport.py.lock
```
Blok w pliku:
```python
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "httpx<1",
# ]
# ///
```
Decyzja: skrypt jednoplikowy przekazywany dalej → PEP 723 (+ `.lock` obok dla pełnej
powtarzalności); kod wieloplikowy z testami → projekt (`uv init`).

**Przepis 3 — bramka CI: czy lockfile jest aktualny.**
```bash
# ktoś dopisał "rich" do pyproject.toml bez uv lock
uv lock --check        # kod 1
uv sync --locked       # kod 1: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
uv sync --frozen       # kod 0 — i brak rich w .venv (pułapka, sekcja 3.1)
```
W CI: `uv sync --locked && uv run pytest`.

**Przepis 4 — aktualizacja jednej zależności z przeglądem.**
```bash
uv tree --outdated --depth 1     # pyyaml v6.0.2 (latest: v6.0.3), rich v13.9.4 (latest: v15.0.0)
uv lock --upgrade-package rich   # Updated rich v13.9.4 -> v15.0.0
git diff --stat uv.lock
uv run pytest
```
Zmiana głównej wersji (13 → 15) → przeczytaj listę zmian i uruchom testy przed commitem.

**Przepis 5 — zgodność ze starszym Pythonem.**
```bash
uv run --python 3.12 python -V
# błąd: … incompatible with the project's Python requirement: >=3.13
```
Naprawa: `requires-python = ">=3.10"` w `pyproject.toml`, `uv lock`, potem testy na skrajnych
wersjach: `uv run --python 3.10 pytest` i `uv run --python 3.13 pytest`.

**Przepis 6 — pakiet doraźnie, bez zmiany projektu.**
```bash
uv run --with humanize python -c 'import humanize; print(humanize.naturalsize(20*1024**3, binary=True))'
# 20.0 GiB
uv run --isolated --no-project --python 3.12 python -c 'import sys; print(sys.version_info[:2])'
# (3, 12)
```
`--with` nie dotyka `pyproject.toml` ani `uv.lock`.

**Przepis 7 — workspace: aplikacja i biblioteka w jednym repozytorium.**
```bash
uv init --no-readme --name sklep
uv init --lib --no-readme pakiety/rdzen   # dopisuje [tool.uv.workspace] members = ["pakiety/rdzen"]
uv add --package sklep rdzen              # [tool.uv.sources] rdzen = { workspace = true }
uv run python -c 'import rdzen; print(rdzen.hello())'   # Hello from rdzen!
```
Jeden `uv.lock` dla całości, zmiany w `rdzen` widoczne od razu (instalacja edytowalna).

**Przepis 8 — budowa paczki i podbicie wersji.**
```bash
uv build --package rdzen                  # dist/rdzen-0.1.0-py3-none-any.whl i .tar.gz
uv version --package rdzen --bump minor   # rdzen 0.1.0 => 0.2.0
```
Przed przekazaniem koła: `unzip -l dist/*.whl` (czy są wszystkie moduły i nic zbędnego).

**Przepis 9 — brakujący lekki pakiet obok środowiska domenowego.**
Środowisko domenowe jest samo w sobie venv, więc `--system-site-packages` **nie** widzi jego
pakietów (sprawdzone: `ModuleNotFoundError: pandas`). Działa nakładka przez plik `.pth`:
```bash
D=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/bin/python
uv venv --python "$D" nakladka
SP=$("$D" -c 'import site; print(site.getsitepackages()[0])')
echo "$SP" > nakladka/lib/python3.13/site-packages/zz-srodowisko-dane.pth
uv pip freeze --python "$D" > ogr-dane.txt
uv pip install --python nakladka/bin/python -c ogr-dane.txt python-slugify
nakladka/bin/python -c 'import pandas, slugify; print(pandas.__version__, slugify.slugify("Zażółć gęślą jaźń"))'
# 3.0.5 zazolc-gesla-jazn
```
Nakładka waży ~0,5 MB. Ograniczenia z `freeze` chronią przed podmianą bibliotek domenowych: próba
`numpy<2` daje `requirements are unsatisfiable` (środowisko ma numpy 2.5.3) zamiast cichego
zepsucia pandas.

**Przepis 10 — eksport dla systemu bez uv.**
```bash
uv export --no-hashes --no-dev -o requirements.txt
```
Plik zawiera `pakiet==wersja` z komentarzami `# via …`. Do obrazu produkcyjnego wolę skróty
(`uv export` bez `--no-hashes`) i `pip install --require-hashes -r requirements.txt`.

**Przepis 11 — narzędzie CLI jednorazowo.**
```bash
uvx cowsay -t "Nexus"
```
Środowisko tymczasowe w cache, projekt nietknięty. Najpierw sprawdź, czy narzędzie nie jest już w
katalogu programów (`/danaco-nexus/danaco-programs/katalog/INDEKS.md`) — tam jest wersja przetestowana.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `incompatible with the project's Python requirement` | `requires-python` za wąskie | poszerz zakres, `uv lock` (przepis 5) |
| `needs to be updated, but --locked was provided` | `pyproject.toml` zmieniony bez `uv lock` | `uv lock`, commit obu plików |
| `ModuleNotFoundError` mimo wpisu w `pyproject.toml` | `--frozen` na nieaktualnym locku | `uv lock`; w CI `--locked` |
| `Permission denied … uv/wersje/.tmp…` | `uv python install` bez uprawnień | użyj 3.10/3.12/3.13/3.14 albo zgłoś właścicielowi |
| `No solution found … unsatisfiable` | sprzeczne zakresy lub ograniczenia | `uv tree --invert --package P`, poluzuj zakres |
| wersja nie rośnie po `uv lock` | lock lepki | `uv lock --upgrade-package P` |
| `ModuleNotFoundError: pandas` w nakładce | `--system-site-packages` nie widzi venv domenowego | plik `.pth` (przepis 9) |
| dysk się kończy | cache 20 GB | `uv cache clean pakiet`, nie całość |

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Jakość w projekcie:** `uv add --dev pytest mypy` → `uv run pytest`, `uv run mypy src`; formatowanie
  i lint `uv format`, `uv check` albo skill `ruff`; martwe/niezadeklarowane zależności — skill
  `python-jakosc-kodu` (`deptry`); podatności — skill `osv-scanner`:
  `osv-scanner scan -L uv.lock` (sprawdzone 01.10.2026, osv-scanner 2.6.0: w locku zbudowanym z
  `--exclude-newer 2025-01-01` wskazał pygments 2.18.0, poprawka w 2.20.0).
- **Pakowanie aplikacji:** `uv build` → skille `pyinstaller`, `nuitka`, `pakowanie-wydan`.
- **Weryfikacja:** `uv lock --check` (kod 0), `uv sync --locked` (kod 0), testy na najniższej i
  najwyższej wspieranej wersji Pythona, `git diff uv.lock` przejrzany przy każdej zmianie zależności,
  `uv tree --depth 1` bez niespodziewanych pakietów.

## 8. Licencja

`uv` — MIT lub Apache-2.0 (do wyboru), bez ograniczeń komercyjnych. Interpretery CPython — licencja
PSF. Pakiety z PyPI mają własne licencje: `uv pip show pakiet` lub skill `zgodnosc-licencyjna-kodu`.
