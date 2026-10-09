---
name: python-narzedzia
description: "Interpreter Pythona 3.13 środowiska „narzędzia” (polecenie python-narzedzia; po wczytaniu sciezki.sh także python/python3) — to samo środowisko co pytest, mypy i coverage. Ma PyYAML, peewee (SQLite bez serwera), cbor2, python-dotenv, packaging, pathspec, click, hypothesis, sortedcontainers. Sięgaj po ten skill przy własnym skrypcie pomocniczym: konfiguracja YAML, stan zadania w SQLite, porównanie wersji pakietów, reguły .gitignore w kodzie, małe CLI, testy własności — oraz gdy pojawia się ModuleNotFoundError, brak pip albo „database is locked”. Nie do numpy, pandas, PIL i requests (python-dane, python-obrazy, python-wiedza)."
---

# python-narzedzia — środowisko Pythona ogólnego przeznaczenia

## 1. Do czego i kiedy

To interpreter **Python 3.13.15** (CPython zbudowany przez `uv` 0.12.13) w środowisku
`/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia`. To **to samo** środowisko, którego używają
polecenia jakości kodu `pytest`, `mypy`, `coverage`, `dmypy`, `stubgen` (skill **`narzedzia`**).
Ten skill opisuje stronę „piszę własny skrypt”: jakie biblioteki są pod ręką, jak ich używać i
gdzie są granice.

Typowe zastosowania:
- skrypt porządkowy agenta: lista plików do przetworzenia ze stanem w SQLite (peewee), wznawialny
  po przerwaniu;
- odczyt, walidacja i zapis konfiguracji YAML z polskimi znakami;
- porównanie wersji programów/pakietów i sprawdzenie, czy spełniają wymaganie (`>=1.0,<3.0`);
- odtworzenie reguł `.gitignore` we własnym kodzie (np. co pominąć przy pakowaniu plików dla klienta);
- małe narzędzie CLI z podkomendami i pomocą (`click`);
- kompaktowy zapis wyników pośrednich (CBOR zamiast JSON), wczytanie `.env`;
- testy własności (`hypothesis`), które same znajdują przypadki brzegowe.

### Kiedy NIE (alternatywy na serwerze)

| Potrzeba | Użyj | Dlaczego |
|---|---|---|
| numpy, pandas, polars, wykresy | `python-dane` | tu ich nie ma (`ModuleNotFoundError`) |
| obrazy, PIL | `python-obrazy` | osobne środowisko `obraz/python-obrazy` |
| `requests`, HTTP, NLP, wiedza | `python-wiedza` | `import requests` tu kończy się błędem |
| gotowe polecenia testów i typów | skill `narzedzia` | `pytest`, `mypy`, `coverage` jako CLI |
| linter/formatter | `ruff`, `basedpyright` | osobne programy |
| prosta przeróbka YAML z powłoki | `yq` | bez pisania skryptu |
| przeglądanie bazy SQLite | `sqlite3` (3.53.4) | CLI, bez kodu |
| wiele procesów intensywnie piszących do jednej bazy | PostgreSQL (skill `administracja-baz-danych`) | SQLite serializuje zapisy |
| własne pakiety z PyPI | własne środowisko przez `uv` (przepis 11) | środowisko narzędzi jest tylko do odczytu |

## 2. Instalacja, ścieżki i „który python jest który”

| Element | Ścieżka / wartość |
|---|---|
| Nakładka | `/danaco-nexus/danaco-programs/bin/python-narzedzia` — skrypt `sh` z `exec …/narzedzia/bin/python "$@"` |
| Interpreter | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python` (też `python3`, `python3.13`) |
| Interpreter bazowy | `/danaco-nexus/danaco-programs/kod/python/uv/wersje/cpython-3.13-linux-x86_64-gnu/bin` (z `pyvenv.cfg`) |
| Pakiety | `/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/lib/python3.13/site-packages` |
| `include-system-site-packages` | `false` — środowisko widzi tylko własne pakiety |
| Wpisy w rejestrze | `srodowisko-narzedzia.json` (python, python3, cbor2, dotenv, pwiz, pwmigrate…), `narzedzia-danaco.json` („python (narzedzia)”), `kod.json` (hypothesis) |

Dlaczego nakładka, a nie dowiązanie: komentarz w `python-narzedzia` wyjaśnia, że Python szuka
`pyvenv.cfg` obok wywołanego pliku, więc dowiązanie z `bin/` uruchamiało bazowy interpreter **bez**
pakietów środowiska. Nie twórz własnych dowiązań do tego interpretera — wywołuj pełną ścieżkę albo
`python-narzedzia`.

Kolejność w `PATH` (po `. /danaco-nexus/danaco-programs/katalog/sciezki.sh`): katalog `narzedzia/bin` stoi przed
`wiedza/bin`, `semgrep`, `mowa`, `glos`, `manim`, `python-obrazy` i przed `/usr/bin/python3`. Dlatego
samo `python` oznacza właśnie to środowisko — ale tylko po wczytaniu `sciezki.sh`. W skryptach i
zadaniach cron wpisuj pełną ścieżkę albo `python-narzedzia`, a nie gołe `python`. Sprawdzenie:
```bash
. /danaco-nexus/danaco-programs/katalog/sciezki.sh
which -a python | head -3
python -c 'import sys; print(sys.version.split()[0], sys.prefix)'
# 3.13.15 /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia
```
`/usr/bin/python3` to osobny, systemowy Python — bez tych pakietów.

**Brak `pip`:** `python -m pip` zwraca `No module named pip` (sprawdzone). Środowisko należy do
`root` i nie instaluje się do niego niczego. Listę pakietów wypisuj przez `importlib.metadata`
(przepis 1), nowe pakiety — we własnym środowisku (przepis 11).

## 3. Zawartość środowiska — 25 pakietów (stan z 29.09.2026)

| Pakiet | Wersja | Do czego |
|---|---|---|
| `PyYAML` | 6.0.3 | YAML; `yaml.__with_libyaml__` = True (szybkie `CSafeLoader`) |
| `peewee` | 4.5.1 | mikro-ORM (SQLite, PostgreSQL, MySQL); `playhouse` (migracje, `model_to_dict`) |
| `cbor2` | 6.1.4 | binarny format CBOR; polecenie `cbor2` (podgląd pliku jako JSON) |
| `python-dotenv` | 1.2.3 | pliki `.env`; polecenie `dotenv` (get/set/unset/list/run) |
| `packaging` | 26.3 | wersje, specyfikatory, wymagania PEP 508, znaczniki, tagi kół |
| `pathspec` | 1.1.1 | wzorce `.gitignore` (`GitIgnoreSpec`, `PathSpec`) |
| `click` | 8.5.0 | własne CLI z opcjami, podkomendami, walidacją ścieżek |
| `sortedcontainers` | 2.4.0 | `SortedList`, `SortedDict`, `SortedSet` (zależność hypothesis, przydatna sama) |
| `hypothesis` | 6.168.3 | testy własności z minimalizacją kontrprzykładów |
| `pytest`, `pytest-cov`, `pytest-xdist` | 9.1.1 / 7.1.0 / 3.8.0 | testy (skill `narzedzia`) |
| `mypy`, `mypy_extensions` | 2.3.1 / 1.1.0 | typy statyczne, `mypyc`, `stubgen`, `stubtest` |
| `coverage` | 7.16.1 | pokrycie kodu |
| `Pygments` | 2.21.0 | kolorowanie składni, polecenie `pygmentize` |
| `cffi`, `pycparser` | 2.1.1 / 3.0 | wywołania bibliotek C, `cffi-gen-src` |
| `typing_extensions` | 4.16.0 | nowsze konstrukcje typowania |
| `setuptools` | 84.0.0 | budowa pakietów |
| `execnet`, `iniconfig`, `pluggy`, `librt`, `ast_serialize` | — | zależności wewnętrzne pytest/mypy |

Polecenia w `narzedzia/bin`: `python`, `python3`, `python3.13`, `pytest`, `py.test`, `mypy`, `dmypy`,
`mypyc`, `stubgen`, `stubtest`, `coverage`, `coverage3`, `coverage-3.13`, `cbor2`, `dotenv`, `pwiz`,
`pwmigrate`, `pygmentize`, `cffi-gen-src`. Moduł `sqlite3` z biblioteki standardowej korzysta z
SQLite 3.53.1.

## 4. Pliki tymczasowe i cache

- Robocze skrypty i próby: `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (np. `mkdir -p "$TMPDIR/skrypt-x"`);
  wyniki — w katalogu projektu; nic w `~` (konto nie założy tam pliku: `Permission denied`).
- `__pycache__` powstaje obok importowanych modułów projektu. Żeby nie zaśmiecać projektu:
  `export PYTHONPYCACHEPREFIX="$TMPDIR/pycache"` (domyślnie zmienna jest pusta).
- `hypothesis` zakłada katalog `.hypothesis/` w bieżącym katalogu (sprawdzone). Przekieruj go:
  `HYPOTHESIS_STORAGE_DIRECTORY="$TMPDIR/hypothesis" pytest …` — wtedy w projekcie nic nie powstaje.
- `pytest` tworzy `.pytest_cache/`; wyłączenie: `-p no:cacheprovider`. `mypy` — `.mypy_cache/`
  (zmienna `MYPY_CACHE_DIR`), szczegóły w skillu `narzedzia`.
- Cache `uv` i `pip` są wspólne: `UV_CACHE_DIR=/danaco-nexus/danaco-cache/uv`, `PIP_CACHE_DIR=/danaco-nexus/danaco-cache/pip`,
  a `XDG_CACHE_HOME=/danaco-nexus/danaco-cache/konta/$USER/xdg` (z `/etc/profile.d/51-danaco-cache.sh`; w sesji
  bez tych zmiennych wczytaj ten plik).
- Pliki baz SQLite w trybie WAL mają towarzyszy `plik.db-wal` i `plik.db-shm` — kopiuj/usuwaj je
  razem z bazą.

## 5. Przepisy krok po kroku (sprawdzone na serwerze)

Przygotowanie: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; mkdir -p "$TMPDIR/py" && cd "$TMPDIR/py"`.

### Przepis 1. Co jest w środowisku (bez `pip`)
```bash
python-narzedzia -c "import importlib.metadata as m; print(sorted((d.metadata['Name'], d.version) for d in m.distributions()))"
python-narzedzia -c "import requests"     # ModuleNotFoundError: No module named 'requests' → inne środowisko
```

### Przepis 2. Wznawialna kolejka plików w SQLite (peewee)
```python
import peewee as pw, datetime
db = pw.SqliteDatabase("stan.db", pragmas={"journal_mode": "wal", "foreign_keys": 1})

class Plik(pw.Model):
    sciezka = pw.CharField(unique=True)
    status = pw.CharField(default="nowy", index=True)
    zmieniono = pw.DateTimeField(default=datetime.datetime.now)
    class Meta:
        database = db

db.connect(); db.create_tables([Plik])            # create_tables jest bezpieczne przy ponownym uruchomieniu
with db.atomic():                                   # jedna transakcja = szybki wsad
    for n in ["a.pdf", "b.pdf", "c.pdf"]:
        Plik.insert(sciezka=n).on_conflict_ignore().execute()
Plik.update(status="gotowy").where(Plik.sciezka == "a.pdf").execute()
print(Plik.select(Plik.status, pw.fn.COUNT(Plik.id).alias("n")).group_by(Plik.status).dicts()[:])
# [{'n': 1, 'status': 'gotowy'}, {'n': 2, 'status': 'nowy'}]
```
Drugie uruchomienie daje ten sam stan (`on_conflict_ignore` pomija istniejące wpisy) — to jest
wzorzec skryptu, który można przerwać i wznowić. Podgląd bez Pythona: `sqlite3 stan.db '.tables'`.

### Przepis 3. Model z istniejącej bazy i dodanie kolumny
```bash
pwiz -e sqlite stan.db > modele.py      # generuje klasy Model z tabel (tu: class Plik(BaseModel) …)
```
```python
from playhouse.migrate import SqliteMigrator, migrate
import peewee as pw
db = pw.SqliteDatabase("stan.db")
migrate(SqliteMigrator(db).add_column("plik", "rozmiar", pw.IntegerField(null=True)))
print([c.name for c in db.get_columns("plik")])   # ['id', 'sciezka', 'status', 'zmieniono', 'rozmiar']
```
Nowa kolumna w istniejącej tabeli musi mieć `null=True` albo `default`. `playhouse.shortcuts.model_to_dict`
zamienia rekord na słownik (np. do JSON). `pwiz -e postgresql baza` działa też dla PostgreSQL.

### Przepis 4. Kilka procesów zapisujących do jednej bazy
```python
db = pw.SqliteDatabase("wsp.db", pragmas={"journal_mode": "wal", "busy_timeout": 5000})
```
Trzy równoległe procesy po 300 transakcji dały komplet 900 wierszy (`select count(*)` = 900, 3 różne
PID-y). SQLite **serializuje** zapisy (w danej chwili pisze jeden proces), a WAL pozwala czytać w
trakcie zapisu. Domyślny `timeout` peewee to 5 s; przy dłuższych transakcjach pojawi się
`database is locked` — skracaj transakcje albo przejdź na PostgreSQL.

### Przepis 5. YAML z polskimi znakami — zapis i odczyt
```python
import yaml
d = {"klient": "Wólczańska", "lista": [1, 2]}
print(yaml.dump(d))                        # klient: "W\xF3lczańska"  ← nieczytelne
print(yaml.safe_dump(d, allow_unicode=True, sort_keys=False))   # klient: Wólczańska
dane = yaml.load(open("konf.yaml", encoding="utf-8"), Loader=yaml.CSafeLoader)  # szybki parser C
wiele = list(yaml.safe_load_all("---\na: 1\n---\na: 2\n"))       # [{'a': 1}, {'a': 2}]
```
Zawsze `safe_load`/`safe_dump` (albo `CSafeLoader`); zwykłe `yaml.load` bez `Loader` jest błędem.
`safe_load` odrzuca znaczniki Pythona: `!!python/object/apply:os.system` → `ConstructorError`.

### Przepis 6. Pułapki YAML 1.1 — sprawdź, zanim zaufasz wartości
```python
yaml.safe_load("a: 010\nb: no\nc: 1e3\nd: 2026-09-29")
# {'a': 8, 'b': False, 'c': '1e3', 'd': datetime.date(2026, 9, 29)}
```
`010` to liczba ósemkowa (8), `no`/`yes`/`on`/`off` to wartości logiczne, `1e3` bez kropki to napis,
a data staje się obiektem `date`. Kody pocztowe, numery kont, „NO” jako kod kraju — ujmuj w cudzysłów.

### Przepis 7. CBOR — mniejsze pliki wyników pośrednich
```python
import cbor2, json, datetime
rek = [{"id": i, "nazwa": f"plik{i}.pdf", "ok": True} for i in range(1000)]
print(len(json.dumps(rek).encode()), len(cbor2.dumps(rek)))     # 48780 28613
cbor2.dumps(datetime.datetime(2026, 9, 29, 12, 0))
# CBOREncodeError: naive datetime encountered and no default timezone has been set
cbor2.dumps(datetime.datetime(2026, 9, 29, 12, 0), timezone=datetime.timezone.utc)   # działa
```
CBOR zachowuje typy, których JSON nie ma: `bytes`, `set`, `datetime` (ze strefą). Podgląd pliku z
powłoki: `cbor2 wynik.cbor` → `{"a": [1, 2], "b": "ż"}`; opcje `-k` (sortuj klucze), `-p` (ładny
wydruk), `-o PLIK`.

### Przepis 8. `.env` — odczyt bez zanieczyszczania środowiska
```python
from dotenv import dotenv_values, load_dotenv
konf = dotenv_values(".env")        # słownik, os.environ bez zmian
load_dotenv(".env")                 # NIE nadpisuje zmiennych już ustawionych w powłoce
load_dotenv(".env", override=True)  # nadpisuje
```
Sprawdzone: przy `TRYB=z_powloki` w powłoce i `TRYB=z_pliku` w pliku `load_dotenv` zostawia
`z_powloki`, dopiero `override=True` daje `z_pliku`. Z powłoki:
```bash
dotenv -f .env run -- printenv NAZWA     # uruchamia polecenie ze zmiennymi z pliku
dotenv -f .env list                      # UWAGA: wypisuje wartości
dotenv -f .env set TRYB produkcja        # UWAGA: też wypisuje TRYB=produkcja
dotenv -f .env unset TRYB                # Successfully removed TRYB
```
Na serwerze działa „Straż sekretów” (hook sesji Claude): odrzuca `cat .env`, `echo $KLUCZ` i wydruk
całego środowiska. Obecność klucza sprawdzaj `grep -o '^NAZWA=' .env`, długość wartości — `${#NAZWA}`.
Nie używaj `dotenv list`/`get` na plikach z prawdziwymi sekretami.

### Przepis 9. Wersje i wymagania pakietów (`packaging`)
```python
from packaging.version import Version, InvalidVersion
from packaging.specifiers import SpecifierSet
from packaging.requirements import Requirement
sorted(["1.10", "1.2", "1.2rc1", "1.2.post1"], key=Version)   # ['1.2rc1', '1.2', '1.2.post1', '1.10']
s = SpecifierSet(">=1.0,<3.0")
list(s.filter(["0.9", "1.5", "2.9.9", "3.0", "2.0b1"]))       # ['1.5', '2.9.9'] — wersje beta pominięte
s.contains("2.0b1", prereleases=True)                         # True
r = Requirement('requests[socks]>=2.31; python_version>="3.9"')
r.name, r.extras, str(r.specifier), r.marker.evaluate()        # requests {'socks'} >=2.31 True
Version("wersja-1")                                           # InvalidVersion
```
Sortowanie napisów zamiast `Version` ustawiłoby `1.10` przed `1.2` — to najczęstszy błąd.
`packaging.utils.canonicalize_name("Python_Dotenv")` → `python-dotenv` (porównywanie nazw).

### Przepis 10. Reguły `.gitignore` we własnym kodzie (`pathspec`)
```python
import pathspec
g = pathspec.GitIgnoreSpec.from_lines(["*.pyc", "build/", "!keep.pyc", "/tylko_korzen.txt"])
list(g.match_files(["a.pyc", "keep.pyc", "build/x.o", "src/build/y",
                    "tylko_korzen.txt", "src/tylko_korzen.txt", "main.py"]))
# ['a.pyc', 'build/x.o', 'src/build/y', 'tylko_korzen.txt']
```
Wyjątek `!keep.pyc` działa, `build/` łapie katalog na każdym poziomie, `/…` zakotwicza wzorzec w
korzeniu. `GitIgnoreSpec` odwzorowuje zachowanie gita dokładniej niż starsze
`PathSpec.from_lines("gitwildmatch", …)`. Dla pojedynczych plików w repozytorium prościej:
`git check-ignore -v plik`.

### Przepis 11. Potrzebny pakiet spoza środowiska — własne środowisko przez `uv`
```bash
. /etc/profile.d/51-danaco-cache.sh           # UV_CACHE_DIR i reszta
uv venv --python /danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/python "$TMPDIR/venv-zadanie"
uv pip install --python "$TMPDIR/venv-zadanie/bin/python" NAZWA_PAKIETU
```
Pułapka (sprawdzona): `uv venv --system-site-packages` na bazie tego interpretera **nie** daje
dostępu do pakietów środowiska narzędzi — w `pyvenv.cfg` nowego środowiska `home` wskazuje
interpreter bazowy `uv`, więc `import peewee` kończy się `ModuleNotFoundError`. Jeśli naprawdę
potrzebujesz obu zestawów naraz, dopisz plik `.pth`:
```bash
SP=$(python-narzedzia -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
echo "$SP" > "$TMPDIR/venv-zadanie/lib/python3.13/site-packages/narzedzia.pth"
"$TMPDIR/venv-zadanie/bin/python" -c "import peewee; print(peewee.__version__)"   # 4.5.1
```
Instalacja wymaga dostępu do sieci; środowisko dla trwałego projektu trzymaj w katalogu projektu
(`.venv`), a nie w `$TMPDIR` (sprzątany po 2 dniach).

### Przepis 12. Małe CLI z podkomendami (`click`)
```python
import click
@click.group()
def cli():
    """Narzędzie porządkowe."""
@cli.command()
@click.argument("plik", type=click.Path(exists=True))
@click.option("--limit", "-n", default=10, show_default=True, help="Ile wierszy")
def pokaz(plik, limit):
    """Pokazuje początek pliku."""
    with open(plik, encoding="utf-8") as f:
        for _, w in zip(range(limit), f):
            click.echo(w.rstrip())
if __name__ == "__main__":
    cli()
```
`python cli.py --help` wypisuje polskie opisy z docstringów; `python cli.py pokaz brak.txt` kończy się
kodem 2 i komunikatem `Error: Invalid value for 'PLIK': Path 'brak.txt' does not exist.` — walidacja
bez własnego kodu.

### Przepis 13. Test własności znajduje przypadek brzegowy (`hypothesis`)
```python
from hypothesis import given, strategies as st
import cbor2, yaml
@given(st.dictionaries(st.text(), st.integers()))
def test_cbor(d): assert cbor2.loads(cbor2.dumps(d)) == d
@given(st.text())
def test_yaml(s): assert yaml.safe_load(yaml.safe_dump(s, allow_unicode=True)) == s
```
```bash
HYPOTHESIS_STORAGE_DIRECTORY="$TMPDIR/hypothesis" pytest -q -p no:cacheprovider test_wl.py
```
Wynik z serwera: CBOR przechodzi, a YAML **nie** — hypothesis znalazł `s='\x85'` (znak NEL), który po
zapisie z `allow_unicode=True` i odczycie wraca jako spacja. Wniosek praktyczny: YAML nie gwarantuje
wiernego przeniesienia dowolnego tekstu (znaki sterujące); do danych binarnych/surowych używaj CBOR
albo JSON. Pierwsze uruchomienie może przejść — hypothesis losuje przykłady, a znaleziony błąd
zapamiętuje w katalogu bazy przykładów i powtarza go przy kolejnych uruchomieniach.

### Przepis 14. Struktury uporządkowane i wywołanie funkcji C
```python
from sortedcontainers import SortedList
sl = SortedList([5, 1, 3]); sl.add(2)
sl, sl.bisect_left(3), list(sl.irange(2, 4))      # SortedList([1, 2, 3, 5]) 2 [2, 3]
from cffi import FFI
ffi = FFI(); ffi.cdef("int abs(int); size_t strlen(const char*);")
C = ffi.dlopen(None); C.abs(-7), C.strlen(b"Danaco")    # 7 6
```
`SortedList` utrzymuje porządek przy wstawianiu (np. kolejka priorytetów zadań, przedziały czasowe);
`cffi` w trybie ABI wywołuje funkcje z bibliotek `.so` bez kompilacji.

### Przepis 15. Kolorowanie kodu do dokumentu
```bash
pygmentize -f html -O full,style=friendly -l python skrypt.py > skrypt.html
pygmentize -f terminal -l python skrypt.py          # kolory ANSI w terminalu
pygmentize -L formatters | grep -c '^\*'             # 18 formatów wyjścia
```

## 6. Integracja z innymi programami serwera

- **`narzedzia` (pytest/mypy/coverage):** to samo środowisko — skrypt piszesz i testujesz bez zmiany
  interpretera; `mypy skrypt.py` zna typy peewee/click/packaging.
- **`sqlite3`:** podgląd i eksport baz z peewee (`sqlite3 stan.db '.mode csv' 'select * from plik'`).
- **`yq`/`jq`:** proste zapytania do YAML/JSON z powłoki; skrypt Pythona dopiero przy logice.
- **`ruff`, `basedpyright`:** formatowanie i dokładniejsza kontrola typów.
- **`uv`:** własne środowiska z dodatkowymi pakietami (przepis 11).
- **`parallel`:** wiele instancji skryptu na różnych plikach; stan wspólny w SQLite w trybie WAL.
- **`git check-ignore`:** kontrola, czy `pathspec` zgadza się z gitem na danym repozytorium.

## 7. Wydajność

- Start interpretera: `python -c pass` ~0,01 s; import `yaml, peewee, cbor2, packaging, pathspec, click`
  razem ~0,05 s. Skrypty z tego środowiska nie wymagają `nice`/`ionice`.
- Wstawianie wielu rekordów w jednej transakcji (`with db.atomic():`) jest o rzędy wielkości
  szybsze niż osobne `create()` z autocommitem.
- Duże pliki YAML: `Loader=yaml.CSafeLoader`/`Dumper=yaml.CSafeDumper` (libyaml jest dostępne).
- CBOR: w teście 1000 rekordów 28,6 kB zamiast 48,8 kB JSON; szybciej się też parsuje.
- `hypothesis`: domyślnie 100 przykładów na test; w CI ogranicz `@settings(max_examples=…)`.
- `pytest -n auto` (xdist) rozkłada testy na rdzenie (serwer ma 32 wątki).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: No module named 'numpy'`/`'requests'` | biblioteka z innej domeny | `python-dane`, `python-wiedza`, `python-obrazy` |
| `ModuleNotFoundError: peewee` w skrypcie z crona | goły `python` bez `sciezki.sh` → `/usr/bin/python3` | `python-narzedzia` albo pełna ścieżka |
| `No module named pip` | środowisko bez pip, tylko do odczytu | przepis 11 (`uv`) |
| `Permission denied` przy instalacji | site-packages należy do root | własne środowisko |
| Pakiety znikają w `uv venv --system-site-packages` | `home` = interpreter bazowy | plik `.pth` (przepis 11) |
| `klient: "W\xF3lczańska"` | `yaml.dump` bez `allow_unicode` | `safe_dump(..., allow_unicode=True)` |
| Kod pocztowy `010` → 8, `no` → False | YAML 1.1 | cudzysłowy w pliku YAML |
| `ConstructorError` przy `safe_load` | plik zawiera znaczniki Pythona | to celowe; nie przełączaj na `yaml.load` bez sprawdzenia źródła |
| `CBOREncodeError: naive datetime` | data bez strefy | `timezone=datetime.timezone.utc` albo `tzinfo` |
| `database is locked` | długa transakcja innego procesu | WAL + `busy_timeout`, krótsze transakcje |
| `IntegrityError: UNIQUE constraint failed` | ponowne wstawienie | `on_conflict_ignore()` / `on_conflict_replace()` |
| Hook odrzuca `cat .env`, `echo $KLUCZ` | Straż sekretów | `grep -o '^NAZWA='`, `${#NAZWA}` |
| Wersja `1.10` „mniejsza” od `1.2` | sortowanie napisów | `key=Version` |
| `.hypothesis/`, `__pycache__/` w repozytorium | domyślne katalogi w cwd | `HYPOTHESIS_STORAGE_DIRECTORY`, `PYTHONPYCACHEPREFIX` w `$TMPDIR` |

## 9. Checklista

- [ ] Wywołuję `python-narzedzia` albo pełną ścieżkę (nie goły `python` poza sesją z `sciezki.sh`).
- [ ] Potrzebne biblioteki są w tabeli z sekcji 3; w przeciwnym razie inne środowisko lub `uv`.
- [ ] YAML: `safe_load`/`safe_dump`, `allow_unicode=True`, wartości wrażliwe w cudzysłowach.
- [ ] SQLite: transakcje przez `db.atomic()`, WAL i `busy_timeout` przy kilku procesach.
- [ ] `.env`: `dotenv_values` zamiast `load_dotenv`, gdy nie chcę zmieniać `os.environ`; nie wypisuję wartości.
- [ ] Wersje porównuję `packaging.version.Version`, nie napisami.
- [ ] Katalogi cache (`__pycache__`, `.hypothesis`, `.pytest_cache`) nie lądują w projekcie ani w `~`.
- [ ] Skrypt przechodzi `mypy` i `pytest` (skill `narzedzia`), a `ruff` go formatuje.

## 10. Ścieżka nauki

1. **Orientacja:** sekcja 2 i przepis 1 — który interpreter, jakie pakiety, dlaczego nakładka.
2. **Dane tekstowe:** przepisy 5–6 (YAML i jego pułapki), 8 (`.env`).
3. **Stan skryptu:** przepis 2 (kolejka w SQLite), potem 3 (migracje, `pwiz`) i 4 (współbieżność).
4. **Narzędzie dla innych:** przepis 12 (`click`), przepis 15 (dokumentacja z kolorowaniem).
5. **Metadane i pliki:** przepisy 9 (`packaging`) i 10 (`pathspec`).
6. **Jakość:** przepis 13 — testy własności; potem skill `narzedzia` (pokrycie, typy).
7. **Zaawansowane:** CBOR z własnymi typami (przepis 7), `cffi` (przepis 14), `mypyc` dla gorących
   fragmentów kodu, własne środowisko rozszerzające to przez `.pth` (przepis 11).

## 11. Licencje

`PyYAML` (MIT), `peewee` (MIT), `cbor2` (MIT), `python-dotenv` (BSD-3-Clause), `packaging`
(Apache-2.0/BSD), `pathspec` (MPL-2.0 — obowiązek udostępnienia zmian dotyczy tylko zmodyfikowanych
plików samej biblioteki; zwykły import w skrypcie go nie wywołuje), `click` (BSD-3-Clause),
`sortedcontainers` (Apache-2.0), `hypothesis` (MPL-2.0, jak wyżej), `cffi` (MIT), `Pygments`
(BSD-2-Clause). Wszystkie bez ograniczeń dla użytku wewnętrznego i w pracy dla klientów.
