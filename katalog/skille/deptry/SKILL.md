---
name: deptry
description: "Porównuje zależności zadeklarowane w pyproject.toml albo requirements.txt z importami w kodzie Pythona (deptry 0.25.1) i zgłasza: import bez deklaracji (DEP001), zależność nieużywaną (DEP002), import działający tylko dzięki zależności przechodniej (DEP003), zależność deweloperską użytą w kodzie produkcyjnym (DEP004). Używaj zawsze, gdy pada „posprzątaj zależności”, „czego brakuje w pyproject”, „nieużywane pakiety”, „ModuleNotFoundError po instalacji na czysto”, „sprawdź requirements.txt”, przed wydaniem pakietu i w CI."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0687
  program: deptry
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.25.1"
---

# deptry

Skanuje importy w kodzie projektu, odrzuca bibliotekę standardową i moduły własne, a resztę porównuje
z deklaracjami zależności (PEP 621 `[project]`, `[dependency-groups]`, Poetry, PDM, uv,
`requirements*.txt`). Nazwę pakietu zamienia na nazwę modułu (`PyYAML` → `yaml`) na podstawie
metadanych **zainstalowanych** pakietów — stąd najważniejsza zasada tej paczki: deptry musi widzieć
środowisko projektu.

## 1. Kiedy deptry, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| zależności zadeklarowane a importowane | `deptry` |
| nieużywany import w pliku | `ruff` (F401) |
| znane podatności w zależnościach | `osv-scanner`, `trivy` |
| graf importów, kontrakty warstw | `pydeps`, `lint-imports` |
| martwy kod (funkcje, klasy) | `vulture` |
| instalacja i blokada wersji | `uv` |

## 2. Instalacja na serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/deptry` (skrypt) → `kod/deptry/srodowisko/bin/deptry` |
| wersja | `deptry 0.25.1`, własne środowisko Python 3.13 |
| sieć | nie używa; działa na plikach i metadanych zainstalowanych pakietów |

Środowisko deptry zawiera tylko jego zależności (m.in. `packaging`, `click`), a nie pakiety projektu.
Bez wskazania środowiska projektu deptry zgaduje nazwę modułu z nazwy pakietu i zgłasza fałszywe
DEP001 i DEP002 (przepis 2).

## 3. Zasady pracy

1. Wskaż pakiety projektu: `PYTHONPATH=.venv/lib/python3.X/site-packages deptry .` albo mapa nazw
   `--package-module-name-map 'PyYAML=yaml'`. Komunikat `Assuming the corresponding module name of
   package …` oznacza, że tego nie zrobiono.
2. Kody wyjścia: 0 brak problemów, 1 znalezione problemy.
3. Kody błędów: DEP001 import bez deklaracji, DEP002 deklaracja bez importu, DEP003 import pakietu
   przechodniego, DEP004 pakiet deweloperski w kodzie produkcyjnym. DEP003 to kod, który działa dziś
   przypadkiem — zadeklaruj pakiet wprost.
4. Wyjątki (wtyczki ładowane przez `entry_points`, sterowniki baz) zapisuj w `[tool.deptry]`
   (`per_rule_ignores`), nie wyłączaj całych kodów.
5. Domyślnie pomijane są m.in. `venv`, `.venv`, `tests`, `.git`, `build`, `dist`. Testy importujące
   `pytest` nie dadzą więc DEP004, ale kod produkcyjny tak.
6. W CI: `--no-ansi` albo `-o wynik.json`; adnotacje GitHub: `--github-output`.

## 4. Przepisy

### Przepis 1: cztery rodzaje problemów w jednym projekcie

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" p && cd p
deptry . --no-ansi --package-module-name-map 'PyYAML=yaml' 2>&1 | grep -E 'DEP|Found' || true
# oczekiwane: DEP002 'click' defined as a dependency but not used in the codebase
# oczekiwane: DEP001 'rich' imported but missing from the dependency definitions
# oczekiwane: DEP003 'packaging' imported but it is a transitive dependency
# oczekiwane: DEP004 'pytest' imported but declared as a dev dependency
# oczekiwane: Found 4 dependency issues.
```

`assets/projekt` deklaruje `click`, `requests`, `PyYAML` i grupę `dev` z `pytest`, a kod importuje
`requests`, `yaml`, `rich`, `packaging` i `pytest`.

### Przepis 2: pakiet o innej nazwie niż moduł — fałszywy alarm i dwie naprawy

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" p && cd p
deptry . --no-ansi 2>&1 | grep -E "Assuming|'yaml'|'PyYAML'" || true
mkdir -p sp/PyYAML-6.0.3.dist-info sp/yaml && : > sp/yaml/__init__.py
printf 'Metadata-Version: 2.1\nName: PyYAML\nVersion: 6.0.3\n' > sp/PyYAML-6.0.3.dist-info/METADATA
printf 'yaml\n' > sp/PyYAML-6.0.3.dist-info/top_level.txt
PYTHONPATH=sp deptry . --no-ansi 2>&1 | grep -c 'yaml\|PyYAML' || echo "PyYAML rozpoznany"
# oczekiwane: Assuming the corresponding module name of package 'PyYAML' is 'pyyaml'
# oczekiwane: DEP001 'yaml' imported but missing
# oczekiwane: DEP002 'PyYAML' defined as a dependency but not used
# oczekiwane: PyYAML rozpoznany
```

Katalog `sp` udaje `site-packages` środowiska projektu. W prawdziwym projekcie podaj
`PYTHONPATH=.venv/lib/python3.13/site-packages` (po `uv sync`).

### Przepis 3: raport JSON i pomijanie kodu

```bash przepis
cp -r "$SKILL_DIR/assets/projekt" p && cd p
deptry . --no-ansi -pmnm 'PyYAML=yaml' -o wynik.json > /dev/null 2>&1 || true
python3 -c "import json; [print(e['error']['code'], e['module']) for e in json.load(open('wynik.json'))]"
deptry . --no-ansi -pmnm 'PyYAML=yaml' --ignore DEP002,DEP003 2>&1 | grep Found || true
# oczekiwane: DEP001 rich
# oczekiwane: DEP004 pytest
# oczekiwane: Found 2 dependency issues.
```

### Przepis 4: projekt z `requirements.txt` i wyjątki w konfiguracji

```bash przepis
mkdir -p app && printf 'import requests\nimport psycopg\n' > app/main.py
printf 'requests\npsycopg[binary]\nclick\n' > requirements.txt
printf '[tool.deptry.per_rule_ignores]\nDEP002 = ["click"]\n' > pyproject.toml
deptry . --no-ansi --requirements-files requirements.txt 2>&1 | grep -E 'DEP|No dependency issues' || true
# oczekiwane: Success! No dependency issues found.
```

`click` jest świadomie zadeklarowany (np. używany w skrypcie spoza skanowanego kodu), więc wyjątek
dla DEP002 trafia do konfiguracji projektu.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| DEP001 i DEP002 dla tego samego pakietu (`yaml`/`PyYAML`) | deptry nie widzi metadanych pakietu | `PYTHONPATH` do `site-packages` projektu albo `-pmnm` |
| DEP003 dla pakietu, który „przecież działa” | pakiet przyszedł jako zależność innej zależności | zadeklaruj go wprost |
| wtyczka albo sterownik jako DEP002 | ładowany dynamicznie, bez `import` | `per_rule_ignores` w `[tool.deptry]` |
| deptry nie widzi deklaracji | nietypowy układ `pyproject.toml` | `deptry . -v` pokazuje wykryty format (PEP 621, Poetry, uv) |
| moduł własny jako DEP001 | nietypowy układ katalogów | `--known-first-party nazwa` |
| kolory ANSI w logu CI | domyślne formatowanie | `--no-ansi` |

## 6. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/projekt/pyproject.toml` | deklaracje zależności projektu próbnego (przepisy 1–3) |
| `assets/projekt/sklep/__init__.py` | importy projektu próbnego wywołujące DEP001–DEP004 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deptry` · danaco-id-0687 · plik `SKILL.md`
