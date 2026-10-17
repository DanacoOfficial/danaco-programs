---
name: uv
description: "Zarządza projektami, zależnościami i interpreterami Pythona jednym szybkim programem (uv 0.12.13, Astral): uv init, add, remove, lock (uv.lock), sync, run, skrypty z zależnościami w nagłówku (PEP 723), workspace, uv venv i uv pip, build i version, export do requirements.txt; interpretery 3.10, 3.12, 3.13 i systemowy 3.14. Używaj zawsze, gdy trzeba założyć projekt albo skrypt Pythona z własnymi zależnościami, zainstalować zależności projektu, sprawdzić lockfile w CI, podnieść jedną zależność, uruchomić kod na innej wersji Pythona albo dołożyć pakiet obok środowiska domenowego serwera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0905
  program: uv
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.12.13"
---

# uv

Jeden plik w Rust zastępujący `pip`, `venv`, `pip-tools` i częściowo `pyenv`. `pyproject.toml` mówi,
co jest dopuszczalne, `uv.lock` — co dokładnie zainstalowano; `.venv` powstaje i aktualizuje się
samo przy `uv run` i `uv sync`.

## 1. Kiedy uv, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| projekt albo skrypt z własnymi zależnościami, lockfile, CI | `uv` |
| jednorazowe narzędzie CLI z PyPI bez projektu | `uvx` |
| zadanie mieszczące się w gotowym środowisku (`srodowiska/dane`, `wiedza`, `narzedzia`) | `bin/python` tego środowiska |
| zależności JavaScript | `pnpm`, `npm` |
| zgodność deklaracji z importami | `deptry` |
| podatności w `uv.lock` | `osv-scanner scan -L uv.lock` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/uv` → `kod/python/uv/uv` |
| wersja | `uv 0.12.13` |
| `UV_CACHE_DIR` | `/danaco-nexus/danaco-cache/packages/uv` — wspólna pamięć wszystkich kont (ok. 20 GB) |
| `UV_PYTHON_INSTALL_DIR` | `/danaco-nexus/danaco-programs/kod/python/uv/wersje` (root, tylko do odczytu) |
| `UV_TOOL_DIR` | `/danaco-nexus/danaco-cache/packages/uv-tools` |
| interpretery | CPython 3.13.15, 3.12.14, 3.10.21 (zarządzane) i systemowy 3.14.4 |

`uv python install` z konta innego niż root kończy się `Permission denied … uv/wersje/.tmp…` —
wybieraj spośród czterech dostępnych wersji, nową zgłoś właścicielowi.

## 3. Zasady pracy

1. **`uv init` w podkatalogu innego projektu dopisuje go jako członka workspace do nadrzędnego
   `pyproject.toml`** i tworzy wspólne `.venv` i `uv.lock` piętro wyżej. W `$TMPDIR` konta leży cudzy
   `pyproject.toml`, więc zawsze `uv init --no-workspace`, chyba że workspace jest zamierzony.
2. W automatyzacji `--locked` (kod 1, gdy `uv.lock` nie odpowiada `pyproject.toml`). `--frozen` nie
   sprawdza zgodności i po cichu pomija nowe zależności — tylko do budowy obrazu z gotowego locka.
3. Lockfile jest „lepki”: `uv lock` nie podnosi wersji spełniających zakres. Jedna zależność:
   `uv lock --upgrade-package P`, wszystkie: `uv lock --upgrade` (przejrzyj `git diff uv.lock`).
4. `requires-python` ustaw świadomie od razu: `uv init` wpisuje `>=` wersji bieżącego interpretera
   (3.13), a wtedy `--python 3.12` kończy się błędem niezgodności.
5. W cudzym projekcie najpierw `uv sync --locked`; `uv add` zmienia `pyproject.toml` i `uv.lock`.
6. Pakiet doraźnie bez zmiany projektu: `uv run --with P`; kod poza projektem: `--no-project`.
7. Nie czyść całej pamięci (`uv cache clean` bez argumentu kasuje 20 GB wszystkich kont) — tylko
   `uv cache clean pakiet`.
8. Ostrzeżenie `Failed to hardlink files` wynika z pamięci na innym systemie plików — wycisza je
   `UV_LINK_MODE=copy`.

## 4. Przepisy

### Przepis 1: nowy projekt, zależność, uruchomienie

```bash przepis
uv init -q --no-workspace --no-readme --name faktury .
uv add -q 'tomli<3'
uv run python -c 'import sys, tomli; print(sys.version.split()[0], tomli.loads("a = 1"))'
grep -E '^requires-python|tomli' pyproject.toml
# oczekiwane: 3.13.15 {'a': 1}
# oczekiwane: requires-python = ">=3.13"
# oczekiwane: "tomli<3",
```

### Przepis 2: kontrola w CI — `--locked` łapie nieaktualny lock, `--frozen` nie

```bash przepis
uv init -q --no-workspace --no-readme --name faktury . && uv add -q 'tomli<3'
sed -i 's/"tomli<3",/"tomli<3",\n    "six",/' pyproject.toml
uv lock --check > /dev/null 2>&1 || echo "lock --check kod=$?"
uv sync --locked 2>&1 | grep -o 'needs to be updated, but `--locked` was provided' || true
uv sync -q --frozen && uv run -q --frozen python -c 'import six' 2>&1 | tail -1 || true
# oczekiwane: lock --check kod=1
# oczekiwane: needs to be updated, but `--locked` was provided
# oczekiwane: No module named 'six'
```

W CI: `uv sync --locked && uv run pytest`.

### Przepis 3: inna wersja Pythona i `requires-python`

```bash przepis
uv init -q --no-workspace --no-readme --name faktury .
uv run --python 3.12 python -V 2>&1 | grep -o 'incompatible with the project.s Python requirement' || true
sed -i 's/^requires-python = ">=3.13"/requires-python = ">=3.10"/' pyproject.toml
uv run -q --python 3.12 python -V
uv run -q --python 3.10 python -V
# oczekiwane: incompatible with the project's Python requirement
# oczekiwane: Python 3.12.14
# oczekiwane: Python 3.10.21
```

Kod dla klienta na 3.10–3.12 testuj na najniższej i najwyższej wersji: `uv run --python 3.10 pytest`.

### Przepis 4: samodzielny skrypt z zależnościami w nagłówku (PEP 723)

```bash przepis
printf 'import tomli\nprint(tomli.loads("kwota = 12.5"))\n' > raport.py
uv add -q --script raport.py 'tomli<3'
head -4 raport.py
uv run -q --script raport.py
# oczekiwane: # /// script
# oczekiwane: #     "tomli<3",
# oczekiwane: {'kwota': 12.5}
```

Skrypt jednoplikowy przekazywany dalej — PEP 723 (opcjonalnie `uv lock --script raport.py` daje
`raport.py.lock`); kod wieloplikowy z testami — projekt.

### Przepis 5: pakiet doraźnie, bez projektu

```bash przepis
uv run -q --no-project --with six python -c 'import six; print("six", six.__version__)'
uv run -q --no-project --python 3.12 python -c 'import sys; print(sys.version_info[:2])'
ls pyproject.toml 2> /dev/null || echo "bez zmian w katalogu"
# oczekiwane: six 1.17.0
# oczekiwane: (3, 12)
# oczekiwane: bez zmian w katalogu
```

### Przepis 6: eksport, budowa paczki i wersja

```bash przepis
uv init -q --no-workspace --no-readme --name faktury . && uv add -q 'tomli<3'
uv export -q --no-hashes --no-dev -o requirements.txt && grep '^tomli==' requirements.txt
uv build -q && ls dist
uv version --bump minor
# oczekiwane: tomli==2.5.0
# oczekiwane: faktury-0.1.0-py3-none-any.whl
# oczekiwane: faktury 0.1.0 => 0.2.0
```

`uv export` daje most do narzędzi oczekujących `requirements.txt`; do obrazu produkcyjnego eksportuj
ze skrótami (bez `--no-hashes`) i instaluj `pip install --require-hashes`.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zmieniony cudzy `pyproject.toml` (`[tool.uv.workspace] members`) i `.venv` piętro wyżej | `uv init` w podkatalogu innego projektu | `uv init --no-workspace`; cofnij wpis w nadrzędnym pliku |
| `incompatible with the project's Python requirement` | `requires-python` za wąskie | poszerz zakres, `uv lock` |
| `needs to be updated, but --locked was provided` | `pyproject.toml` zmieniony bez `uv lock` | `uv lock`, commit obu plików |
| `ModuleNotFoundError` mimo wpisu w `pyproject.toml` | `--frozen` na nieaktualnym locku | `uv lock`; w CI `--locked` |
| `Permission denied … uv/wersje/.tmp…` | `uv python install` bez uprawnień | wersje 3.10, 3.12, 3.13, 3.14 |
| `No solution found … unsatisfiable` | sprzeczne zakresy | `uv tree --invert --package P`, poluzuj zakres |
| wersja nie rośnie po `uv lock` | lock lepki | `uv lock --upgrade-package P` |
| dysk się kończy | pamięć podręczna 20 GB | `uv cache clean pakiet`, nie całość |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/polecenia-i-nakladki.md` | pełna tabela poleceń, workspace aplikacji i biblioteki, odtwarzalność w czasie (`--exclude-newer`), nakładka z brakującym pakietem obok środowiska domenowego (`.pth`), aktualizacje z przeglądem, łączenie z deptry i osv-scanner |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uv` · danaco-id-0905 · plik `SKILL.md`
