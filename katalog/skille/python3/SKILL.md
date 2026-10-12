---
name: python3
description: "Uruchamia Pythona 3.13.15 ze środowiska narzedzia, które stoi w PATH przed systemowym /usr/bin/python3 3.14.4: gotowe PyYAML z libyaml, peewee (SQLite), cbor2, python-dotenv, packaging, pathspec, click, hypothesis, pytest i mypy, bez numpy, pandas i requests. Używaj zawsze, gdy piszesz albo uruchamiasz skrypt pomocniczy w Pythonie, gdy pada „który python”, „ModuleNotFoundError”, „No module named pip”, „externally-managed-environment”, „zrób venv”, „skrypt z YAML albo SQLite”, a także gdy skrypt działa w sesji, ale nie w cronie albo usłudze systemd."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0841
  program: python3
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.13.15"
---

# python3

Na danaco-nexus `python3` to interpreter środowiska `narzedzia`, a nie Python systemowy. Ten plik
mówi, który interpreter faktycznie startuje, co ma pod ręką i jak dołożyć pakiet, nie psując
środowiska współdzielonego przez wszystkie konta.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| `python3` w PATH | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python3` — Python 3.13.15 |
| aliasy | `python`, `python3.13` (ten sam plik), `python-narzedzia` (nakładka w `bin/` z `exec …/narzedzia/bin/python`) |
| interpreter bazowy | `/danaco-nexus/danaco-programs/kod/python/uv/wersje/cpython-3.13-linux-x86_64-gnu` (z `pyvenv.cfg`) |
| pakiety | `…/narzedzia/lib/python3.13/site-packages`, właściciel `root`, prawa 755 — tylko do odczytu |
| Python systemowy | `/usr/bin/python3` 3.14.4: ma `yaml`, nie ma `peewee` ani `pytest` |
| `pip` | brak modułu w środowisku (`No module named pip`); nakładka `bin/pip` (i `pip3`) to pip 26.2.1 interpretera `kod/python/interpretery/cpython-3.13.15`, który odmawia instalacji (PEP 668) |

Pakiety środowiska (26): PyYAML 6.0.3 (z libyaml), peewee 4.5.1, cbor2 6.1.4, python-dotenv 1.2.3,
packaging 26.3, pathspec 1.1.1, click 8.5.0, sortedcontainers 2.4.0, hypothesis 6.168.3,
pytest 9.1.1 z pytest-cov i pytest-xdist, mypy 2.3.1, coverage 7.16.1, Pygments 2.21.0, cffi 2.1.1,
black 26.10.1 (formatuje kod, który pisze `hypothesis write`), setuptools 84.0.0,
typing_extensions 4.16.0 i zależności. W tym samym katalogu `bin/` leżą polecenia
`pytest`, `mypy`, `dmypy`, `stubgen`, `stubtest`, `coverage`, `pygmentize`, `cbor2`, `dotenv`, `pwiz`,
`black`, `blackd`.

## Kiedy python3, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| skrypt pomocniczy: pliki, YAML, JSON, SQLite, wersje pakietów, małe CLI | `python3` |
| numpy, pandas, polars, wykresy | `python-dane` |
| `requests`, NLP, modele | `python-wiedza` |
| obrazy (PIL) | `python-obrazy` |
| projekt z własnymi zależnościami, lockfile | `uv` (`uv venv`, `uv add`) |
| jednorazowe narzędzie z PyPI bez instalacji | `uvx` |
| proste wyciągnięcie pola z YAML lub JSON w powłoce | `yq`, `jq` |

## Przepisy

### Który interpreter i co ma

```bash przepis
python3 -c 'import sys, yaml; print(sys.version.split()[0], yaml.__with_libyaml__)'
python3 -c 'import sys; print(sys.prefix)'
python3 -m pip --version 2>&1 | tail -1 || true
# oczekiwane: 3.13.15 True
# oczekiwane: srodowiska/narzedzia
# oczekiwane: No module named pip
```

Listę pakietów bez pip daje `importlib.metadata`:
`python3 -c "import importlib.metadata as m; print(sorted(d.metadata['Name'] for d in m.distributions()))"`.

### Pułapki YAML 1.1 i polskie znaki

```bash przepis
python3 -c 'import yaml; print(yaml.safe_load("kod: 010\nzgoda: no\nx: 1e3\nd: 2026-09-29"))'
python3 -c 'import yaml; print(yaml.safe_dump({"klient": "Wólczańska"}, allow_unicode=True), end="")'
# oczekiwane: {'kod': 8, 'zgoda': False, 'x': '1e3', 'd': datetime.date(2026, 9, 29)}
# oczekiwane: klient: Wólczańska
```

`010` to liczba ósemkowa, `no`/`yes`/`on`/`off` to wartości logiczne, `1e3` bez kropki to napis.
Kody pocztowe, numery kont i kody krajów ujmuj w cudzysłów. Zawsze `safe_load` i `safe_dump`;
bez `allow_unicode=True` zapis daje `"W\xF3lczańska"`.

### Wznawialna kolejka plików w SQLite (peewee)

```bash przepis
python3 "$SKILL_DIR/scripts/kolejka-sqlite.py" stan.db a.pdf b.pdf c.pdf
python3 "$SKILL_DIR/scripts/kolejka-sqlite.py" stan.db a.pdf b.pdf c.pdf
# oczekiwane: [('gotowy', 1), ('nowy', 2)]
```

Skrypt jest wzorcem do skopiowania: model `Plik`, wsad w `db.atomic()`, `on_conflict_ignore()`.
Drugie uruchomienie daje ten sam stan, bo `on_conflict_ignore` pomija istniejące wpisy — tak piszesz
skrypt, który można przerwać i wznowić. Wsad w `db.atomic()` jest o rzędy wielkości szybszy niż
osobne zapisy z autocommitem. Kilka procesów piszących: WAL i `busy_timeout`, krótkie transakcje.

### Porównanie wersji i reguły .gitignore

```bash przepis
python3 -c "from packaging.version import Version; print(sorted(['1.10','1.2','1.2rc1','1.2.post1'], key=Version))"
python3 -c "from packaging.specifiers import SpecifierSet; print(list(SpecifierSet('>=1.0,<3.0').filter(['0.9','1.5','2.0b1','3.0'])))"
python3 -c "import pathspec; g = pathspec.GitIgnoreSpec.from_lines(['*.pyc','build/','!keep.pyc']); print(list(g.match_files(['a.pyc','keep.pyc','src/build/x','main.py'])))"
# oczekiwane: ['1.2rc1', '1.2', '1.2.post1', '1.10']
# oczekiwane: ['1.5']
# oczekiwane: ['a.pyc', 'src/build/x']
```

Sortowanie napisów ustawiłoby `1.10` przed `1.2`. Specyfikator domyślnie pomija wersje beta.

### Własne środowisko, gdy brakuje pakietu

```bash przepis
python3 -m venv srodowisko
srodowisko/bin/python -m pip --version | cut -d' ' -f1
srodowisko/bin/python -c 'import yaml' 2>&1 | tail -1 || true
# oczekiwane: pip
# oczekiwane: No module named 'yaml'
```

Nowe środowisko ma pip, ale nie widzi pakietów środowiska `narzedzia` (także z
`--system-site-packages`, bo `home` w `pyvenv.cfg` wskazuje interpreter bazowy uv). Pakiety instaluj
`srodowisko/bin/python -m pip install …` albo szybciej `uv pip install --python srodowisko/bin/python …`.
Środowisko trwałego projektu trzymaj w katalogu projektu (`.venv`), nie w `$TMPDIR` (czyszczony po
2 dniach) i nie w `~` (zamknięty do zapisu). Gdy potrzebujesz obu zestawów naraz, dopisz plik `.pth`
ze ścieżką `python3 -c 'import sysconfig; print(sysconfig.get_path("purelib"))'` do `site-packages`
nowego środowiska.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: peewee` tylko w cronie lub usłudze | brak PATH serwera, startuje `/usr/bin/python3` 3.14 | pełna ścieżka interpretera albo `python-narzedzia` |
| skrypt z `#!/usr/bin/python3` nie widzi pytest | shebang wskazuje Pythona systemowego | `#!/usr/bin/env python3` |
| `No module named pip` | środowisko bez pip, należy do root | własne środowisko (przepis wyżej) |
| `pip install` → `externally-managed-environment` | nakładka `pip` celuje w interpreter tylko do odczytu | venv albo `uv`; nie używaj `--break-system-packages` |
| `ModuleNotFoundError: numpy`, `requests` | biblioteka z innej dziedziny | `python-dane`, `python-wiedza` |
| `__pycache__`, `.hypothesis/`, `.pytest_cache/` w projekcie | domyślne katalogi w cwd | `PYTHONPYCACHEPREFIX="$TMPDIR/pycache"`, `HYPOTHESIS_STORAGE_DIRECTORY`, `-p no:cacheprovider` |
| `database is locked` | długa transakcja innego procesu | WAL, `busy_timeout`, krótsze transakcje |

## Pliki paczki

- `scripts/kolejka-sqlite.py` — uruchom albo skopiuj, gdy skrypt ma przetwarzać listę plików
  i dać się przerwać i wznowić bez dublowania pracy.
- `references/biblioteki.md` — czytaj, gdy skrypt ma używać cbor2, python-dotenv, click, hypothesis,
  sortedcontainers albo cffi, albo potrzebujesz migracji bazy peewee (`pwiz`, `playhouse.migrate`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python3` · danaco-id-0841 · plik `SKILL.md`
