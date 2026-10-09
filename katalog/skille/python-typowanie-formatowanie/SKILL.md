---
name: python-typowanie-formatowanie
description: "Cztery narzędzia jakości kodu Python uzupełniające `mypy`/`pytest`/`coverage` (skill `narzedzia`) — `dmypy` (mypy jako demon w tle, drugie i kolejne sprawdzenie tego samego projektu nawet dziesięciokrotnie szybsze), `stubgen` (generuje szkielet plików `.pyi` z adnotacjami typów z istniejącego kodu albo modułu skompilowanego), `stubtest` (sprawdza, czy ręcznie pisany/generowany plik `.pyi` zgadza się z faktyczną implementacją w runtime — łapie rozjazd stubu z kodem), `yapf` (formater kodu Google z czterema gotowymi stylami i trybem różnicowym). Sięgaj po ten skill, gdy: `mypy` jest zbyt wolne przy wielokrotnym sprawdzaniu tego samego, dużego projektu (dmypy), trzeba wygenerować adnotacje typów dla nieotypowanego kodu albo biblioteki bez stubów (stubgen), trzeba zweryfikować że plik `.pyi` faktycznie opisuje bieżącą implementację (stubtest), albo trzeba sformatować kod Pythona w konkretnym, nazwanym stylu (yapf) — jako uzupełnienie/alternatywa dla `ruff format`."
---

# python-typowanie-formatowanie — dmypy, stubgen, stubtest, yapf

## 1. Do czego służy i kiedy sięgać

Skill `narzedzia` dokumentuje `mypy` (statyczna kontrola typów) jako jedno z sześciu głównych poleceń
tamtej paczki, ale explicite wyłącza z zakresu cztery pokrewne narzędzia z tego samego środowiska
(`srodowiska/narzedzia`) — `dmypy`, `stubgen`, `stubtest` — oraz jedno z zupełnie innego środowiska
(`srodowiska/twarze`) o tej samej tematyce ogólnej (jakość/prezentacja kodu Python) — `yapf`. Ta paczka
domyka ten temat.

**Cztery narzędzia w skrócie:**

| Polecenie | Rola | Środowisko |
|---|---|---|
| `dmypy` | `mypy` jako demon — drugie i kolejne sprawdzenie tego samego kodu dużo szybsze | `narzedzia` |
| `stubgen` | generuje szkielet plików `.pyi` (adnotacje typów) z istniejącego kodu | `narzedzia` |
| `stubtest` | sprawdza zgodność pliku `.pyi` z faktyczną implementacją w runtime | `narzedzia` |
| `yapf` | formater kodu Pythona (styl Google), cztery gotowe presety | `twarze` |

**Mocne strony:**
- **`dmypy` daje zmierzone, ok. 10× przyspieszenie drugiego i kolejnych sprawdzeń** tego samego
  projektu (potwierdzone: 0,945 s pierwsze uruchomienie z wystartowaniem demona, 0,097 s drugie) —
  realna oszczędność czasu przy iteracyjnej pracy nad jednym plikiem/projektem w pętli agenta
  (napisz-sprawdź-popraw-sprawdź).
- **`stubgen` automatyzuje żmudną pracę pisania `.pyi` ręcznie** — szczególnie przydatne przy
  przygotowywaniu paczki/modułu do dystrybucji z typami dla klienta, który sam typów w kodzie nie ma.
- **`stubtest` łapie rozjazd między deklaracją typu a rzeczywistością** — częsty problem, gdy `.pyi`
  pisany ręcznie „z pamięci" przestaje pasować po refaktoryzacji kodu; bez `stubtest` taki rozjazd
  ujawnia się dopiero jako błędne podpowiedzi typów u kogoś, kto korzysta z Twojej biblioteki.
- **`yapf` z gotowymi stylami (`pep8`, `google`, `facebook`, `chromium`)** — szybkie dopasowanie do
  konwencji konkretnego zespołu/repozytorium klienta bez ręcznego konfigurowania reguł, jak trzeba by
  zrobić w bardziej „surowym" formaterze.

**Kiedy NIE używać i czym zastąpić:**
- **Pierwsze, jednorazowe sprawdzenie typów małego skryptu** — zwykłe `mypy plik.py` (skill `narzedzia`)
  wystarczy, narzut startu demona `dmypy` nie zwraca się przy jednym uruchomieniu.
- **Formatowanie stylu jako pierwszy wybór na tym serwerze** — `ruff format` (osobny skill, bardzo
  szybki, no-config) jest domyślnym wyborem Danaco; `yapf` sięgaj wtedy, gdy klient/repozytorium ma
  już ustaloną konfigurację `yapf`/styl Google, albo gdy trzeba dokładnie jednego z czterech nazwanych
  presetów tego narzędzia, których `ruff format` nie odtwarza jeden do jednego.
- **Generowanie stubów dla całego dużego, obcego pakietu „na wszelki wypadek"** — `stubgen` na module
  bez własnych adnotacji typów da głównie `Incomplete` wszędzie (przepis 2) — mało wartościowe; lepiej
  ograniczyć się do modułów, które już mają sensowne adnotacje w kodzie źródłowym.
- **Kontrola typów jako jedyne sito jakości kodu** — jak w skillu `narzedzia`: zawsze uzupełniaj testem
  `pytest` na krytycznej ścieżce, typy nie łapią błędów logiki.

**Zamienniki na serwerze:** `mypy` (podstawowe, jednorazowe sprawdzenie, skill `narzedzia`),
`basedpyright` (alternatywny, szybszy kontroler typów z bogatszym zestawem reguł, osobny skill),
`ruff format`/`prettier` (formatowanie — `ruff` dla Pythona, `prettier` dla JS/TS/CSS/HTML, oba bez
potrzeby wyboru „stylu" jak w `yapf`).

## 2. Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/dmypy
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/stubgen
/danaco-nexus/danaco-programs/kod/python/srodowiska/narzedzia/bin/stubtest
/danaco-nexus/danaco-programs/obraz/twarze/srodowisko/bin/yapf
```

Wersje: `dmypy`/`stubgen`/`stubtest` dzielą wersję z `mypy` w tym samym środowisku — **mypy 2.3.1**
(skill `narzedzia`, sekcja 3.2). `yapf` — sprawdzaj `yapf --version`; żyje w środowisku `twarze`
(reszta tego środowiska to biblioteki do obróbki twarzy — GFPGAN/CodeFormer, osobny skill; `yapf` to
tylko dołączony narzędziowy dodatek deweloperski tego venv, niezwiązany funkcjonalnie z resztą).

Wszystkie cztery to lekkie operacje na plikach tekstowych/kodzie — CPU, ułamki sekund do
pojedynczych sekund (`dmypy` przy starcie demona), `nice`/`ionice`/`timeout` niepotrzebne. `dmypy`
**zostawia proces demona działający w tle** między wywołaniami (patrz sekcja 5) — pamiętaj o
`dmypy stop` na koniec zadania w piaskownicy, żeby nie zostawić wiszącego procesu.

## 3. Przegląd opcji istotnych w praktyce

### `dmypy`
- `dmypy run -- PLIK.py [PLIK2.py...]` — najwygodniejsza forma: startuje demona, jeśli jeszcze nie
  działa, i od razu sprawdza podane pliki; **`--` przed plikami jest wymagane**, żeby opcje mypy nie
  pomyliły się z opcjami samego `dmypy`.
- `dmypy status` — czy demon działa (`Daemon is up and running` / `No status file found`).
- `dmypy stop` — zatrzymuje demona (zwalnia pamięć/proces w tle).
- `dmypy restart` — restart (np. po zmianie konfiguracji `mypy.ini`, której demon nie widzi automatycznie
  w trakcie działania).
- Konfiguracja (`--strict`, `--ignore-missing-imports` itd.) — te same flagi co zwykłe `mypy`, podane po
  `run --` albo przy starcie demona.

### `stubgen`
- `stubgen PLIK.py -o KATALOG` — generuje `.pyi` do wskazanego katalogu, zachowując strukturę pakietu.
- `stubgen -m NAZWA_MODULU -o KATALOG` — generuje stub dla **zainstalowanego** modułu (importowalnego),
  nie tylko pliku na dysku — przydatne dla modułów skompilowanych (`.so`, jak wynik `mypyc`/`f2py` z
  paczki `python-rozszerzenia-natywne`), gdzie nie ma czytelnego źródła `.py` do ręcznej analizy.
- `stubgen -p PAKIET -o KATALOG` — cały pakiet (rekurencyjnie po submodułach).
- `--include-docstrings` — kopiuje docstringi z oryginału do wygenerowanego `.pyi` (domyślnie
  pomijane — stuby zwykle mają zawierać tylko sygnatury typów, nie dokumentację).

### `stubtest`
- `stubtest NAZWA_MODULU` — porównuje `.pyi` znaleziony przez `MYPYPATH`/`PYTHONPATH` z faktycznym
  modułem zaimportowanym w runtime; wymaga, żeby **oba** (moduł i jego `.pyi`) były widoczne w ścieżkach
  wyszukiwania.
- `--check-typeshed` — sprawdza cały wbudowany typeshed (biblioteka standardowa) zamiast konkretnego
  modułu — **nie łącz z listą modułów w tym samym wywołaniu** (błąd `cannot pass both --check-typeshed
  and a list of modules`, potwierdzone testem).
- `--allowlist PLIK` — lista znanych, zaakceptowanych rozbieżności do pominięcia (przydatne przy
  stopniowym domykaniu dużej liczby błędów zamiast blokowania się na wszystkich naraz).

### `yapf`
- `yapf PLIK` — wypisuje sformatowaną wersję na stdout (**nie modyfikuje** pliku bez `-i`).
- `-i`/`--in-place` — nadpisuje plik(i) wejściowe.
- `-d`/`--diff` — pokazuje różnicę (format `diff -u`) zamiast pełnego wyniku — do przeglądu przed
  zaakceptowaniem zmiany.
- `-r`/`--recursive` — formatuje rekurencyjnie cały katalog.
- `--style {pep8,google,facebook,chromium}` — cztery wbudowane style; różnice ujawniają się głównie przy
  łamaniu długich wywołań funkcji i argumentów słowa kluczowego, nie na prostym kodzie (przepis 4).
- `--style-help` — wypisuje pełną listę parametrów danego stylu (przydatne do zbudowania własnego pliku
  `.style.yapf` na bazie jednego z gotowych presetów).
- `-l START-END` — formatuje tylko wskazany zakres linii (przydatne po drobnej ręcznej edycji jednego
  fragmentu dużego pliku, bez ryzyka niezamierzonego przeformatowania reszty).

## 4. Przepisy krok po kroku (przetestowane na tym serwerze, ns341156, 2026-09-28)

Wszystkie przepisy w `~/tmp/skille-proby/python-typowanie-formatowanie/`.

### Przepis 1 — `dmypy`: pierwsze uruchomienie (start demona) i drugie (z cache)

```bash
dmypy status
dmypy run -- typy.py
```
Wynik pierwszego wywołania: `Daemon started`, potem `typy.py:2: error: Incompatible return value type
(got "int", expected "str") [return-value]`, `Found 1 error in 1 file` — czas **0,945 s** (start
procesu demona + sprawdzenie).
```bash
dmypy run -- typy.py
```
Wynik drugiego wywołania (ten sam plik, demon już działa): **identyczny błąd, czas 0,097 s** — **9,7×
szybciej**. `dmypy status` teraz pokazuje `Daemon is up and running`.
```bash
dmypy stop
```
Wynik: `Daemon stopped`. **Zawsze kończ sesję pracy `dmypy stop`** — piaskownica agenta jest tymczasowa,
ale w obrębie jednego zadania z wieloma wywołaniami warto jawnie zwolnić proces w tle, gdy sprawdzanie
typów się skończyło, żeby nie zużywał pamięci niepotrzebnie do końca zadania.

### Przepis 2 — `stubgen`: generowanie `.pyi` z adnotowanego modułu

```python
# moj_modul.py
class Kalkulator:
    def __init__(self, start: int = 0) -> None:
        self.wartosc = start
    def dodaj(self, x: int) -> "Kalkulator":
        self.wartosc += x
        return self
def pomnoz(a: int, b: int) -> int:
    return a * b
STALA: int = 42
```
```bash
stubgen moj_modul.py -o wyjscie_stubgen
cat wyjscie_stubgen/moj_modul.pyi
```
Wynik (potwierdzone):
```python
from _typeshed import Incomplete

class Kalkulator:
    wartosc: Incomplete
    def __init__(self, start: int = 0) -> None: ...
    def dodaj(self, x: int) -> Kalkulator: ...

def pomnoz(a: int, b: int) -> int: ...

STALA: int
```
**Pułapka:** `self.wartosc = start` w `__init__` **bez jawnej adnotacji typu** dało w stubie
`wartosc: Incomplete` zamiast `wartosc: int` — `stubgen` **nie zawsze** wnioskuje typ atrybutu instancji
z przypisania w konstruktorze, nawet gdy typ parametru (`start: int`) jest znany. **Naprawa:** dodaj
jawną adnotację przy przypisaniu (`self.wartosc: int = start`) w kodzie źródłowym przed generowaniem
stubu, jeśli zależy Ci na precyzyjnym typie zamiast ogólnego `Incomplete`.

### Przepis 3 — `stubtest`: wykrycie rozjazdu stubu z implementacją

```bash
cp wyjscie_stubgen/moj_modul.pyi .
PYTHONPATH=. MYPYPATH=. stubtest moj_modul
```
Wynik (stub zgodny z implementacją): `Success: no issues found in 1 module`.

Usuń z pliku `.pyi` sygnaturę `pomnoz` (symulacja: ktoś ręcznie edytował stub i zapomniał dodać nową
funkcję) i uruchom ponownie:
```bash
PYTHONPATH=. MYPYPATH=. stubtest moj_modul
```
Wynik (potwierdzone):
```
error: moj_modul.pomnoz is not present in stub
Stub: in file .../moj_modul.pyi
MISSING
Runtime: in file .../moj_modul.py:11
def (a: int, b: int) -> int
Found 1 error (checked 1 module)
```
Dokładnie wskazuje **którego** elementu brakuje i **gdzie** w obu plikach szukać — gotowa bramka jakości
w CI/pre-commit dla projektów dystrybuujących własne pliki `.pyi` obok kodu (np. rozszerzenia natywne z
paczki `python-rozszerzenia-natywne`, gdzie plik `.py` źródłowy po kompilacji `mypyc` znika z dystrybucji
i tylko `.pyi` opisuje API na zewnątrz).

**Pułapka:** `stubtest moj_modul --check-typeshed` w jednym wywołaniu kończy się błędem `cannot pass
both --check-typeshed and a list of modules` (potwierdzone) — to dwa osobne tryby użycia, nie łącz ich.

### Przepis 4 — `yapf`: domyślny styl vs `--style google` na prostym kodzie

```python
# brzydki.py
def  f(a,b ,c=1):
  x={'a':1,'b':2}
  if a==1:
      return   a+b+c
  else:
    return a-b
```
```bash
yapf brzydki.py
yapf --style google brzydki.py
```
Wynik: **oba style dały identyczny rezultat** na tym prostym przykładzie —
```python
def f(a, b, c=1):
    x = {'a': 1, 'b': 2}
    if a == 1:
        return a + b + c
    else:
        return a - b
```
(spacje wokół operatorów, jeden odstęp po przecinku, spójne wcięcie 4 spacje). **Różnice między stylami
`pep8`/`google`/`facebook`/`chromium` ujawniają się dopiero na bardziej złożonym kodzie** — długie
wywołania funkcji z wieloma argumentami słowa kluczowego, zagnieżdżone struktury danych — nie na
pojedynczych, krótkich wyrażeniach jak w tym przykładzie; użyj `yapf --style-help` do pełnego porównania
parametrów przed wyborem stylu dla konkretnego repozytorium.

### Przepis 5 — `yapf`: tryb różnicowy przed akceptacją, potem zapis w miejscu

```bash
yapf -d brzydki.py
```
Wynik: standardowy `diff -u` (`--- brzydki.py (original)` / `+++ brzydki.py (reformatted)`) — pozwala
agentowi **pokazać** proponowaną zmianę formatowania przed jej zastosowaniem, np. w opisie commita albo
do akceptacji przez człowieka, zamiast od razu nadpisywać plik.
```bash
yapf -i brzydki.py
cat brzydki.py
```
Wynik: plik nadpisany sformatowaną wersją w miejscu. **Kolejność zalecana w pracy agenta:** najpierw
`-d` do przeglądu, dopiero po akceptacji `-i` do zapisu — szczególnie na cudzym kodzie, gdzie
niespodziewana duża zmiana formatowania utrudnia późniejszy przegląd `git diff` zmian merytorycznych.

### Przepis 6 — `dmypy check`: różnica względem `run` (nie startuje demona automatycznie)

```bash
dmypy stop
dmypy check typy.py
```
Wynik (potwierdzone): **`No status file found`** — `check`, w przeciwieństwie do `run`, **nie startuje
demona sam**, jeśli jeszcze nie działa; kończy się błędem zamiast cichym automatycznym startem.
```bash
dmypy start
dmypy check typy.py
```
Wynik: `typy.py:2: error: Incompatible return value type (got "int", expected "str")  [return-value]` —
po jawnym `dmypy start` polecenie `check` działa identycznie jak `run --`. **Kiedy `check` zamiast
`run`:** w skryptach, które chcą **wykryć**, czy demon już działa (i np. zalogować ostrzeżenie/zdecydować
inaczej), zamiast bezwarunkowo go uruchamiać — `run` maskuje tę informację, zawsze „po prostu działa".

### Przepis 7 — `stubgen -m`: stub z zainstalowanego modułu (nie z pliku na dysku)

```bash
stubgen -m json -o stub_json
cat stub_json/json/__init__.pyi
```
Wynik (potwierdzone): `Processed 1 modules`, `Generated stub_json/json/__init__.pyi` z pełnymi
sygnaturami (`def dumps(obj, *, skipkeys: bool = False, ... ) -> ...`, re-eksporty `JSONDecodeError`/
`JSONEncoder` z podmodułów). **Różnica względem przepisu 2:** `-m NAZWA` generuje stub z modułu
**zaimportowanego w runtime** (tu: `json` z biblioteki standardowej), nie z konkretnej ścieżki pliku —
działa identycznie dla dowolnego zainstalowanego pakietu w danym środowisku, w tym dla modułów
skompilowanych bez czytelnego źródła `.py` (rozszerzenia z paczki `python-rozszerzenia-natywne`), gdzie
podanie ścieżki pliku (jak w przepisie 2) nie miałoby sensu.

### Przepis 8 — `yapf -l`: formatowanie tylko wskazanego zakresu linii

```python
# wiele_funkcji.py
def a( x ):
    return x
def b( y ):
    return y
def c( z ):
    return z
```
```bash
yapf -l 3-3 wiele_funkcji.py
```
Wynik (potwierdzone):
```python
def a( x ):
    return x


def b(y):
    return y
def c( z ):
    return z
```
Tylko funkcja `b` (linia 3) została sformatowana (`def b( y ):` → `def b(y):`), `a` i `c` pozostały
nietknięte. **Efekt uboczny potwierdzony testem:** `yapf` dodał też dodatkową pustą linię **przed**
sformatowanym fragmentem (odstęp między `a` a `b` urósł do dwóch linii) — formatowanie zakresu
**normalizuje też odstępy wokół** wskazanych linii, nie tylko ich samą treść. Przydatne po drobnej,
ręcznej edycji jednej funkcji w dużym, nieformatowanym pliku — bez ryzyka przeformatowania reszty pliku,
którego nie chcesz ruszać w tym samym kroku (np. cudzy kod niezwiązany z bieżącą zmianą).

### Przepis 9 — `stubgen --include-docstrings`: zachowanie dokumentacji w stubie

```python
# z_docstring.py
def f(a: int) -> int:
    """Zwraca a plus jeden."""
    return a + 1
```
```bash
stubgen z_docstring.py -o bez_doc          # domyślnie
stubgen --include-docstrings z_docstring.py -o z_doc
```
Wynik (potwierdzone): bez flagi → `def f(a: int) -> int: ...` (docstring **pominięty**); z
`--include-docstrings` → `def f(a: int) -> int:` + `"""Zwraca a plus jeden."""` (docstring
**zachowany**, ciało nadal `...` bo to stub, nie implementacja). Użyj `--include-docstrings`, gdy stub
ma służyć też jako dokumentacja API (np. `.pyi` publikowany razem z rozszerzeniem skompilowanym przez
`mypyc`, gdzie oryginalny `.py` z docstringami znika z dystrybucji) — domyślnie pomijane, bo klasyczne
zastosowanie stubów to sama sygnatura typu dla checkerów, bez treści dokumentacji.

### Przepis 10 — `dmypy recheck`: ponowne sprawdzenie bez podawania nazwy pliku — pułapka szerszego zakresu

```bash
dmypy run -- typy.py
```
Wynik: błąd typu jak w przepisie 1. Po poprawieniu pliku (`def zle(a: int) -> str:` → `-> int:`):
```bash
dmypy recheck
```
Wynik (potwierdzone): `Success: no issues found in **51 source files**` — nie tylko `typy.py`!
**Pułapka:** `recheck` bez argumentów sprawdza ponownie **cały ostatnio znany zestaw źródeł**
demona, który w katalogu roboczym z nagromadzonymi plikami `.py` z wcześniejszych testów (`moj_modul.py`,
`z_docstring.py`, `wiele_funkcji.py`...) okazał się obejmować 51 plików, nie jeden. **Wniosek
praktyczny:** `dmypy recheck` jest wygodne do szybkiej pętli „popraw–sprawdź" **tylko** w katalogu
zawierającym wyłącznie pliki jednego, zamierzonego projektu — w katalogu roboczym z przypadkowym
nagromadzeniem plików próbnych z wielu niezwiązanych zadań lepiej użyć jawnego `dmypy run -- plik.py`
(przepis 1) z konkretną nazwą, żeby mieć pewność zakresu sprawdzenia.

### Przepis 11 — `yapf`: plik `.style.yapf` w katalogu roboczym realnie zmienia wynik

```python
# dlugi.py
def funkcja(argument_pierwszy, argument_drugi, argument_trzeci, argument_czwarty):
    return argument_pierwszy
```
Bez pliku `.style.yapf` (domyślny `pep8`, limit 79 znaków):
```bash
yapf dlugi.py
```
```python
def funkcja(argument_pierwszy, argument_drugi, argument_trzeci,
            argument_czwarty):
    return argument_pierwszy
```
Z plikiem `.style.yapf` w tym samym katalogu (`column_limit = 60`, `indent_width = 2`):
```bash
yapf dlugi.py
```
Wynik (potwierdzone):
```python
def funkcja(argument_pierwszy, argument_drugi,
            argument_trzeci, argument_czwarty):
  return argument_pierwszy
```
Przy limicie 60 znaków lista argumentów łamie się **wcześniej** (po drugim argumencie zamiast po
trzecim), wcięcie ciała funkcji to **2 spacje**, nie 4 — `yapf` **automatycznie wykrywa i stosuje** plik
`.style.yapf` z katalogu bieżącego (albo nadrzędnego) bez potrzeby podawania `--style` w wierszu poleceń.
Sprawdź `find . -name .style.yapf` przed założeniem, że działa czysto domyślny `pep8` — repozytorium
klienta może mieć własną konfigurację, którą `yapf` zastosuje niejawnie.

### Przepis 12 — `dmypy suggest`: wymaga funkcji z ostatnio sprawdzonego zestawu plików

```bash
dmypy run -- typy.py
dmypy suggest moj_modul.pomnoz
```
Wynik (potwierdzone): `Cannot find module for moj_modul.pomnoz` — **`suggest` działa tylko na
funkcjach/modułach, które były częścią plików już przekazanych do wcześniejszego `dmypy run`** w tej
samej sesji demona; `moj_modul.py` nie był argumentem `run` w tym wywołaniu (tylko `typy.py`), więc
`suggest` nie ma go w swoim kontekście. Poprawne użycie: `dmypy run -- caly_projekt/*.py` (wszystkie
pliki naraz), potem `dmypy suggest caly_projekt.modul.funkcja` na funkcji **z tego samego** zestawu —
przydatne do szybkiego zaproponowania sygnatury typu dla nieotypowanej funkcji na podstawie sposobu, w
jaki jest faktycznie wywoływana w reszcie już sprawdzonego kodu.

## 4a. Strategia typowania istniejącego kodu — z pomiarem (sprawdzone 01.10.2026, mypy 2.3.1)

Materiał: kopia modułu `bramka` serwera (13 plików, 2797 wierszy) w `$TMPDIR`, cache mypy poza
katalogiem kodu (`--cache-dir`).

| Przebieg | Czas | Błędy |
|---|---|---|
| `mypy .` — zimny | 1,42 s | **12** w 6 plikach |
| `mypy .` — z cache | 0,17 s | 12 |
| `dmypy check .` po zmianie jednego pliku | 0,10 s | 12 |
| `mypy --warn-unreachable --strict-equality --extra-checks .` | — | 14 |
| `mypy --strict .` | 1,27 s | **138** w 11 plikach |

Rozkład `--strict`: `no-untyped-def` 54, `type-arg` 43, `no-untyped-call` 28, `attr-defined` 5,
`assignment` 4, `arg-type` 2, `operator` 1, `no-any-return` 1. Wniosek: 125 z 138 to **braki
adnotacji** (dług), a 12 błędów trybu domyślnego to kandydaci na **realne błędy** — te naprawiaj
najpierw.

**Przykład realnego błędu z tego przebiegu** (`glowny.py:165`, `[arg-type]`):
```python
if licencje.powod(lic):
    powody.append(licencje.powod(lic))   # str | None → list[str]
```
Funkcja wywołana dwa razy: mypy nie zawęża typu drugiego wywołania (mogłoby zwrócić `None`).
Naprawa i zarazem jedno wywołanie mniej:
```python
if (powod := licencje.powod(lic)) is not None:
    powody.append(powod)
```

**Kolejność wdrażania ścisłości:**
1. Napraw błędy trybu domyślnego (`arg-type`, `attr-defined`, `assignment`, `operator`).
2. `--warn-unreachable --strict-equality --extra-checks` — tanie, łapią martwe gałęzie i porównania
   zawsze fałszywe (tu +2).
3. `disallow_untyped_defs` per moduł — zaczynając od modułów rdzeniowych:
   ```toml
   [tool.mypy]
   warn_unreachable = true
   strict_equality = true
   [[tool.mypy.overrides]]
   module = ["bramka.licencje", "bramka.glowny"]
   disallow_untyped_defs = true
   ```
4. `disallow_any_generics` (`list` → `list[str]`), na końcu `strict = true` globalnie.
5. `warn_unused_ignores = true` — zbędne `# type: ignore` wychodzą same po każdej naprawie.

Liczbę błędów każdej kategorii zapisuj przed i po
(`mypy . | grep -oE '\[[a-z-]+\]$' | sort | uniq -c | sort -rn`) — to miara postępu do raportu.
`reveal_type(wyrazenie)` w kodzie (usuwane po sprawdzeniu) pokazuje, jaki typ mypy wywnioskował.

## 5. Jakość, wydajność, limity, pułapki

- **`dmypy` zostawia proces w tle** — w piaskownicy agenta (katalog roboczy zadania znika po
  zakończeniu) to nieszkodliwe, ale w obrębie jednego, dłuższego zadania z wieloma osobnymi wywołaniami
  `run_program` demon nie przetrwa między osobnymi wywołaniami programu (każde `run_program` to nowy
  proces) — realny zysk z `dmypy` widać tylko przy **wielu sprawdzeniach w jednym wywołaniu/skrypcie
  powłoki**, nie między osobnymi, niezależnymi krokami agenta.
- **`stubgen` daje `Incomplete` bez jawnych adnotacji atrybutów instancji** (przepis 2) — dodawaj typy
  przy `self.x: TYP = ...` w kodzie źródłowym, jeśli precyzyjny stub ma znaczenie.
- **`stubtest` wymaga, żeby moduł BYŁ importowalny** (`PYTHONPATH`) **i** stub był widoczny
  (`MYPYPATH`) — pominięcie któregoś z nich daje mylący błąd o nieznalezieniu modułu, nie o różnicy
  typów; zawsze ustawiaj oba jawnie w tym samym wywołaniu (przepis 3).
- **`yapf` na prostym kodzie nie różnicuje stylów** (przepis 4) — nie oceniaj przydatności konkretnego
  stylu na trywialnym przykładzie, testuj na fragmencie reprezentatywnym dla rzeczywistego kodu
  projektu (długie wywołania, zagnieżdżone struktury).
- **Wydajność:** wszystkie cztery narzędzia — pojedyncze sekundy albo mniej na plikach tej skali co w
  przepisach; `dmypy` po rozgrzaniu demona rzędu dziesiątek milisekund.
- **Poziom studyjny:** dla kodu oddawanego klientowi zawsze uruchamiaj `stubtest` po każdej zmianie
  publicznego API, jeśli projekt dystrybuuje osobne pliki `.pyi` — rozjazd stubu z implementacją to
  błąd niewidoczny w zwykłych testach `pytest` (testy testują zachowanie w runtime, nie zgodność
  deklaracji typu widzianej przez użytkowników biblioteki).

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`dmypy` → `mypy` (skill `narzedzia`):** te same flagi konfiguracyjne, ten sam silnik — `dmypy` to
  warstwa demona nad tym samym `mypy`, wyniki identyczne, różni się tylko czas drugiego i kolejnych
  sprawdzeń.
- **`stubgen` → `stubtest` → dystrybucja:** naturalny łańcuch — wygeneruj stub (`stubgen`), zweryfikuj
  zgodność (`stubtest`), dopiero potem dołącz `.pyi` do paczki/repozytorium jako część publicznego API.
- **`stubgen -m` → paczka `python-rozszerzenia-natywne`:** po skompilowaniu modułu przez `mypyc`/`f2py`
  (ta sama partia, osobny skill) oryginalny `.py` bywa niedostępny/nieaktualny dla użytkownika
  rozszerzenia — `stubgen -m nazwa_skompilowanego_modulu` generuje stub **z zaimportowanego,
  działającego modułu**, nie z pliku źródłowego, co działa nawet dla czystych rozszerzeń `.so`.
- **`yapf` → `ruff`/`git diff`:** `yapf -d` przed `git diff` jako podwójna kontrola — najpierw pokaż,
  co zmieniłoby formatowanie, potem (po ewentualnym zastosowaniu) `git diff` pokazuje faktyczną zmianę
  do przeglądu przez człowieka/w opisie commita.
- **Weryfikacja wyniku:** `dmypy run -- plik.py` z kodem wyjścia `0` = brak błędów typów (jak zwykłe
  `mypy`); `stubtest moduł` z kodem wyjścia `0` = stub zgodny z implementacją (bramka programowa gotowa
  do CI); `yapf -d plik.py` z **pustym** wyjściem = plik już jest sformatowany zgodnie z wybranym stylem
  (przydatne jako szybki test „czy trzeba w ogóle formatować" bez modyfikowania pliku).

## 7. Licencja

`dmypy`/`stubgen`/`stubtest` — część projektu **mypy**, licencja **MIT** (ta sama co `mypy` w skillu
`narzedzia`). `yapf` — licencja **Apache License 2.0** (projekt Google). Wszystkie cztery: wolne użycie
komercyjne bez ograniczeń, brak modeli AI ani danych z osobną licencją — narzędzia operują wyłącznie na
kodzie źródłowym dostarczonym przez użytkownika/agenta.
