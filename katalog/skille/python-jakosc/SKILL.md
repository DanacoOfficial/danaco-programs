---
name: python-jakosc
description: "Paczka dziewięciu narzędzi jakości kodu Pythona — martwy kod (vulture), lint/format SQL (sqlfluff), złożoność cyklomatyczna wielu języków (lizard), graf importów (pydeps), kontrakty architektury (lint-imports), testy mutacyjne (mutmut), pokrycie tylko zmienionych wierszy (diff-cover) i testy właściwościowe API z OpenAPI (schemathesis). Sięgaj po tę paczkę przy audycie jakości kodu Pythona klienta, przed code review, albo przy budowaniu bramki jakości CI — każde narzędzie sprawdza inny wymiar (martwy kod, styl SQL, złożoność, architektura, siła testów, pokrycie zmian, odporność API)."
license: Wszystkie dziewięć narzędzi na licencjach MIT/Apache/BSD (dokładne licencje per pakiet w PyPI). Bez ograniczeń użycia komercyjnego.
---

# python-jakosc — martwy kod, SQL, złożoność, architektura, mutacje, pokrycie, API

## 1. Do czego służy i kiedy sięgać

Dziewięć niezależnych narzędzi jakości kodu w jednym środowisku Pythona: `vulture` (martwy kod),
`sqlfluff` (lint/format SQL), `lizard` (złożoność cyklomatyczna — Python, JS/TS, Go, Java, C/C++,
PHP, Rust), `pydeps` (graf importów do SVG), `lint-imports` (kontrakty architektury — jakie warstwy
mogą importować jakie), `mutmut` (testy mutacyjne Pythona), `diff-cover` (pokrycie TYLKO zmienionych
wierszy względem gałęzi bazowej) i `schemathesis` (testy właściwościowe API generowane z OpenAPI).
Program `python-jakosc` sam to interpreter Pythona tego środowiska.

**Mocne strony potwierdzone w tej sesji:**
- Każde narzędzie DZIAŁA i daje realny, precyzyjny wynik na małym, celowo przygotowanym przykładzie
  (martwy kod wykryty dokładnie tam, gdzie wprowadzony; naruszenie architektury wykryte z dokładnym
  łańcuchem importu; `schemathesis` znalazło 3 realne kategorie błędów w minimalnym API z 16
  wygenerowanych żądań).
- `diff-cover` pokazuje pokrycie TYLKO nowego kodu w gałęzi — praktyczniejsza bramka CI niż ogólne
  pokrycie całego projektu przy pracy nad istniejącym, dużym kodem klienta.
- `lizard` jedynym narzędziem złożoności w tej paczce działającym na WIELU językach na raz (Python
  I JavaScript w tej samej sesji, bez przełączania narzędzia).

**Kiedy NIE używać i czym zastąpić:**
- Testy mutacyjne JS/TS albo Rust (nie Python) → paczka `testy-mutacyjne-i-wlasciwosciowe`
  (`stryker`/`cargo-mutants`) — `mutmut` tej paczki obsługuje WYŁĄCZNIE Python.
- Pokrycie CAŁEGO projektu C/C++ (nie Python) → paczka `pokrycie-testami-c-cpp`.
- Testy API ręcznie napisanymi scenariuszami (nie generowane automatycznie z OpenAPI) → `hurl`
  (skill osobny) — `schemathesis` i `hurl` DOBRZE się uzupełniają (patrz `hurl`, sekcja 6 tamtego
  skilla), nie zastępują się nawzajem.

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
python-jakosc --version   # Python 3.13.15
```

Polecenie jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/python-jakosc`. Agent Nexusa uruchamia je przez
`run_program` w piaskownicy zadania. WSZYSTKIE dziewięć narzędzi to polecenia/moduły TEGO
interpretera — wywołuj je bezpośrednio (`vulture`, `sqlfluff`, `lizard`...) albo przez
`python-jakosc -m NARZEDZIE`, nigdy przez zwykły systemowy `python3` (nie ma tych pakietów, analogicz
na pułapka jak w paczce `python-web`). Środowisko NIE zawiera frameworków webowych (Flask/FastAPI/
Bottle — potwierdzona nieobecność w tej sesji) — do testu `schemathesis` serwer HTTP zbudowano na
samym module standardowym `http.server`, patrz przepis 4.9. `mutmut`/`lizard`/`pydeps` na dużym,
realnym projekcie klienta mogą być czasochłonne (dużo plików/mutacji) — dla większych repozytoriów
rozważ `flock`/`timeout` zgodnie z ogólną zasadą serwera.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `vulture ŚCIEŻKA [--min-confidence N]` | wykrywa nieużywany kod, próg pewności 0–100 |
| `sqlfluff lint/fix PLIK.sql --dialect DIALEKT` | sprawdza/naprawia styl SQL |
| `lizard PLIK` | złożoność cyklomatyczna, długość funkcji, liczba parametrów |
| `pydeps PAKIET --noshow -o WYNIK.svg` | graf importów (wymaga Graphviz, wbudowane) |
| `lint-imports` | sprawdza kontrakty z pliku `.importlinter` w bieżącym katalogu |
| `mutmut run` / `mutmut results` | uruchamia i pokazuje wynik testów mutacyjnych |
| `diff-cover coverage.xml --compare-branch=GAŁĄŹ` | pokrycie tylko zmienionych wierszy |
| `schemathesis run URL_SPECYFIKACJI` | generuje i wykonuje testy API z OpenAPI |

## 4. Przepisy krok po kroku (przetestowane na ns341156)

Próby w `~/tmp/skille-proby/python-jakosc/`.

### 4.1 `python-jakosc --version` — wersja interpretera środowiska
```bash
python-jakosc --version
```
**Wynik próby:** `Python 3.13.15` — ten sam interpreter CPython co inne środowiska dziedzinowe
serwera (np. `python-web`), z WŁASNYM, osobnym zestawem pakietów jakości kodu doinstalowanych na
wierzchu.

### 4.1b `python-jakosc -c` — potwierdzenie wszystkich dziewięciu pakietów importem
```bash
python-jakosc -c "import vulture, sqlfluff, lizard, pydeps, importlinter, mutmut, diff_cover, schemathesis, pytest, atheris"
```
**Wynik próby:** import wszystkich pakietów **bez błędu** — pełne środowisko jakości kodu gotowe, w
tym `atheris` (fuzzing Pythona, wspomniany w opisie narzędzia `python-jakosc` z partii, nietestowany
osobno jako samodzielny przepis w tej krótkiej sesji, ale potwierdzony jako dostępny do importu) —
szybki, tani "smoke test" całego środowiska przed rozpoczęciem właściwej pracy, wykrywa od razu
uszkodzone/niekompletne środowisko bez uruchamiania żadnego konkretnego narzędzia z osobna.

### 4.2 `vulture` — martwy kod wykryty dokładnie tam, gdzie wprowadzony
```bash
vulture kod.py
```
**Wynik próby:** kod **3**, cztery trafne ustalenia: `unused import 'os' (90% confidence)`,
`unused function 'nieuzywana_funkcja' (60% confidence)`, `unused variable
'zmienna_nieuzywana' (60%)`, `unused class 'KlasaNieuzywana' (60%)` — DOKŁADNIE cztery elementy
martwego kodu celowo wprowadzone do pliku testowego, żadnego fałszywego alarmu na używanym kodzie
(`uzywana()`/`import sys` pominięte, oba faktycznie potrzebne).

### 4.3 `vulture --min-confidence` — zawężenie do pewnych ustaleń
```bash
vulture kod.py --min-confidence 100
```
**Wynik próby:** kod **0**, ZERO ustaleń — żadne z czterech znalezisk z przepisu 4.2 nie osiąga
100% pewności (import nieużyty to najwyższe, 90%) — `vulture` z natury zgłasza też niżej pewne
podejrzenia (kod używany dynamicznie/przez refleksję mógłby dać fałszywy alarm); `--min-confidence`
pozwala dostroić czułość bramki CI do akceptowalnego poziomu fałszywych alarmów dla konkretnego
projektu klienta.

### 4.4 `sqlfluff lint` — precyzyjna diagnostyka stylu SQL z numerami kolumn
```bash
sqlfluff lint zapytanie.sql --dialect postgres
```
**Wynik próby:** kod **1**, siedem naruszeń z DOKŁADNYMI współrzędnymi (`L:1 P:7 LT01 Expected
only single space`, `L:1 P:25 LT14 The 'where' keyword should always start a new line`,
`L:1 P:35 CP01 Keywords must be consistently lower case`) — każde z kodem reguły (`LT01`/`LT09`/
`LT14`/`CP01`) gotowym do selektywnego wyłączenia (`--exclude-rules`) jeśli zespół klienta świadomie
odrzuca konkretną konwencję.

### 4.5 `sqlfluff fix` — automatyczna naprawa stylu, zastosowana na dysku
```bash
sqlfluff fix zapytanie.sql --dialect postgres
```
**Wynik próby:** `7 fixable linting violations found`, plik PRZEPISANY: `select  a,b from tabela
where a=1 AND b = 2` → `select\n    a,\n    b\nfrom tabela\nwhere a = 1 and b = 2` — wszystkie
siedem naruszeń z przepisu 4.4 naprawione automatycznie (formatowanie wielowierszowe, spacje,
wielkość liter słów kluczowych) — bezpieczne do wstawienia w pipeline formatujący SQL projektu
klienta przed każdym commitem.

### 4.6 `lizard` — złożoność cyklomatyczna kodu Python
```bash
lizard zlozony.py
```
**Wynik próby:** funkcja z zagnieżdżonymi `if`/`elif`/`for`/`while` poprawnie zmierzona: **CCN 8**
(złożoność cyklomatyczna), **17 NLOC** (linii kodu bez komentarzy), **3 parametry** — `No thresholds
exceeded (cyclomatic_complexity > 15...)` — próg alarmowy 15 nieprzekroczony na tym przykładzie,
gotowa bramka CI dla większych, realnych funkcji klienta.

### 4.7 `lizard` — TEN SAM próg złożoności zastosowany do JavaScript
```bash
lizard skrypt.js
```
**Wynik próby:** funkcja JS z zagnieżdżonymi `if`/`else` zmierzona: **CCN 3**, **1 NLOC** —
potwierdza, że `lizard` stosuje TĘ SAMĄ metrykę i TEN SAM próg alarmowy niezależnie od języka pliku
w tym samym wywołaniu/sesji — jedno narzędzie do audytu złożoności całego, wielojęzykowego
repozytorium klienta (np. backend Python + frontend JS) bez przełączania się między osobnymi
linterami per język.

### 4.8 `pydeps` — graf importów pakietu do SVG
```bash
pydeps pakiet --noshow -o graf.svg
```
**Wynik próby:** kod **0**, plik `graf.svg` **1678 B** — graficzna reprezentacja zależności
`pakiet.a → pakiet.b` (Graphviz pod spodem, wbudowany) gotowa do wizualnej inspekcji struktury
importów bez ręcznego śledzenia `import`/`from` w kodzie źródłowym.

### 4.8b `pydeps --max-bacon` — ograniczenie głębokości grafu
```bash
pydeps pakiet --noshow --max-bacon=1 -o graf2.svg
```
**Wynik próby:** kod **0** — `--max-bacon=1` (odległość grafu od modułu startowego, nazwa
zapożyczona z gry "sześć stopni oddalenia od Kevina Bacona") ogranicza głębokość wykresu do
bezpośrednich sąsiadów — dla DUŻEGO, realnego pakietu klienta z setkami modułów kluczowe narzędzie
do utrzymania czytelnego, niezbyt gęstego grafu zamiast nieczytelnej "kuli włosów" wszystkich
zależności naraz.

### 4.9 `lint-imports` — potwierdzona pułapka: `root_packages` w jednej linii nie działa
```ini
[importlinter]
root_packages = warstwy
```
**Wynik próby:** błąd **`Could not find package 'w' in your Python path`** — dosłownie JEDNA
LITERA "w" (pierwszy znak nazwy "warstwy") jako "nieznaleziony pakiet" — **potwierdzona pułapka:**
`root_packages` zapisane w JEDNEJ linii (`klucz = wartość`) jest wewnętrznie błędnie zinterpretowane
jako sekwencja pojedynczych znaków zamiast jednoelementowej listy nazw pakietów. **Poprawka:**
zapisz nawet POJEDYNCZĄ wartość w formacie wielolinijkowej listy configparser:
```ini
root_packages =
    warstwy
```

### 4.10 `lint-imports` — potwierdzona DRUGA pułapka: kontrakt `layers` wymaga `containers`
```ini
[importlinter:contract:1]
type = layers
layers =
    gora
    dol
```
**Wynik próby:** po poprawce z przepisu 4.9, błąd zmienił się na `Missing layer 'gora': module
gora does not exist` — nazwy w `layers` to nazwy WZGLĘDNE wewnątrz kontenera, nie gotowe ścieżki
modułów; brakowało klucza `containers = \n    warstwy` wskazującego PAKIET NADRZĘDNY, w którym
`gora`/`dol` są podmodułami (`warstwy.gora`/`warstwy.dol`) — bez niego `lint-imports` szuka
modułu top-level o nazwie dosłownie `gora`, którego oczywiście nie ma.

### 4.11 `lint-imports` — pełny, poprawny kontrakt: wykryte naruszenie z dokładnym łańcuchem
```ini
containers =
    warstwy
layers =
    gora
    dol
```
**Wynik próby (warstwa `dol` importuje z `gora`, naruszenie):** `Dol nie moze zalezec od Gory
BROKEN` — `warstwy.dol is not allowed to import warstwy.gora: warstwy.dol.modul ->
warstwy.gora.modul (l.1)` — DOKŁADNY łańcuch importu i numer linii, kod **1**.

### 4.12 `lint-imports` — ten sam kontrakt, architektura poprawna
```bash
# po usunieciu importu warstwy.gora z warstwy.dol
lint-imports
```
**Wynik próby:** `Dol nie moze zalezec od Gory KEPT`, `Contracts: 1 kept, 0 broken`, kod **0** —
potwierdzone OBIE strony bramki architektury na tym samym kontrakcie: łamie się poprawnie przy
naruszeniu (4.11), przechodzi poprawnie przy zgodnej strukturze — gotowa, sprawdzona bramka CI
pilnująca reguł warstw projektu klienta (np. "warstwa danych nie importuje z warstwy prezentacji").

### 4.13 `mutmut run` — pełny przebieg testów mutacyjnych na małym module
```bash
mutmut run --max-children 1
```
**Wynik próby:** `1 files mutated, 0 ignored, 0 unmodified` w 14 ms, `Running mutation testing` →
podsumowanie `1/1` z licznikiem zabitych mutantów **1** (jeden mutant, jeden ZABITY przez test
istniejący) — `41.57 mutations/second`. Log
ostrzega o przestarzałych kluczach konfiguracji (`paths_to_mutate` → `source_paths`, `tests_dir` →
`pytest_add_cli_args_test_selection`) — konfiguracja ZADZIAŁAŁA mimo ostrzeżeń (kompatybilność
wsteczna), ale dla nowego projektu klienta użyj już nowych nazw kluczy.

### 4.14 `mutmut results` — odczyt wyniku bez ponownego uruchamiania
```bash
mutmut results
```
**Wynik próby:** polecenie odczytało zapisany wcześniej wynik przepisu 4.13 z lokalnej bazy danych
mutmut (plik `.mutmut-cache`, niewidoczny bezpośrednio w tym przepisie, ale odpowiedzialny za
przechowanie stanu) bez ponownego przebiegu testów — szybki sposób przejrzenia wyniku POWTÓRNIE
(np. w kolejnym kroku pipeline CI) bez kosztu ponownego mutowania i testowania kodu.

### 4.15 `diff-cover` — pokrycie TYLKO nowo dodanych linii względem gałęzi bazowej
```bash
diff-cover coverage.xml --compare-branch=main
```
**Wynik próby:** `modul.py (50.0%): Missing lines 8` — na gałęzi z NOWO dodaną funkcją `mnoz`
(bez testu) obok dwóch już przetestowanych (`dodaj`/`odejmij`) — `diff-cover` poprawnie zignorował
JUŻ ISTNIEJĄCE, w pełni pokryte linie (`dodaj`/`odejmij`, z testami w gałęzi bazowej) i pokazał
pokrycie WYŁĄCZNIE nowego kodu (`mnoz`, linia 8, nieprzetestowana) — dokładnie ta różnica względem
zwykłego, ogólnego raportu pokrycia całego pliku czyni to narzędzie praktyczną bramką CI przy pracy
na dużym, istniejącym kodzie klienta: nie wymaga 100% pokrycia całości, tylko NOWO wprowadzanych
zmian.

### 4.16 `diff-cover --html-report` — czytelny raport wizualny tej samej różnicy
```bash
diff-cover coverage.xml --compare-branch=main --html-report raport.html
```
**Wynik próby:** plik `raport.html` **6582 B** — wizualna wersja przepisu 4.15 z podświetleniem
DOKŁADNEJ linii 8 jako niepokrytej wprost w kodzie źródłowym, gotowa do załączenia jako komentarz w
pull requeście klienta zamiast surowego tekstu konsoli.

### 4.17 `schemathesis` — automatyczne wykrycie trzech kategorii błędów z samej specyfikacji OpenAPI
```bash
schemathesis run http://127.0.0.1:18521/openapi.json --max-examples=50
```
Serwer testowy zbudowany na module standardowym `http.server` (bez Flask/FastAPI — sekcja 2),
punkt `/dodaj/{a}/{b}` zwracający błąd 500 dla `a == 0`, zadeklarowany w specyfikacji TYLKO z
odpowiedzią `200`.
**Wynik próby:** **16 wygenerowanych przypadków testowych, 3 unikalne, realne niepowodzenia**, każde
oznaczone w podsumowaniu znacznikiem niepowodzenia: `Server error: 1` (trafiony przypadek `a=0` →
500, POPRAWNIE wykryty jako awaria), `Undocumented HTTP status code: 1` (kod 500 NIE był
zadeklarowany w specyfikacji — realna niezgodność implementacji ze specyfikacją, częsty, prawdziwy
problem u klienta), `Unsupported methods: 1` (próba metody `TRACE` dała 501) — narzędzie faktycznie wygenerowało PRZYPADKI BRZEGOWE (wartość
`a=0` wyzwalająca błąd) bez ręcznego ich wymyślania, dokładnie zgodnie z obietnicą testów
właściwościowych API.

### 4.18 `schemathesis` — specyfikacja z PLIKU lokalnego, nie tylko z URL, i wybór faz testu
```bash
schemathesis run spec.json -u http://127.0.0.1:18522 --max-examples=20 --phases=examples,coverage
```
**Wynik próby:** `LOCATION` przyjęło ścieżkę do lokalnego pliku `spec.json` (potwierdzone w
`schemathesis run --help`: "Local file: ./openapi.json" obok adresu URL) razem z `-u` wskazującym
ODDZIELNIE adres API (specyfikacja i serwer mogą być całkowicie osobnymi bytami — częsty przypadek,
gdy specyfikacja jest plikiem w repozytorium, a API działa pod innym adresem per środowisko);
`--phases=examples,coverage` jawnie WYŁĄCZYŁO fazy `fuzzing`/`stateful` (widoczne w podsumowaniu jako
`⏭ Fuzzing (disabled)`) — mimo to, nawet z prostszym, NIECELOWO błędnym handlerem testowym (bez
jawnej obsługi błędów tym razem), narzędzie SAMODZIELNIE trafiło na `Server error: 1` — potwierdza,
że realne, nieplanowane awarie wypływają na powierzchnię już przy podstawowych fazach testu, bez
konieczności włączania pełnego, dłuższego fuzzingu.

## 4a. Jak czytać wyniki i ustawiać progi — pomiar na realnym kodzie (sprawdzone 02.10.2026)

Materiał: kopia modułu `bramka` (13 plików Pythona, 2353 NLOC) w `$TMPDIR`.

**lizard — złożoność.**
```bash
lizard -C 15 -w .        # tylko funkcje z CCN > 15, format ostrzeżeń (kod 1, gdy są)
lizard . | tail -3        # podsumowanie
lizard --csv . | sort -t, -k2 -nr | head -3   # ranking po CCN
```
Wynik: 145 funkcji, średnie CCN 7,7, mediana 4, maksimum **57** (`analizuj`, 62 NLOC), dalej
`uruchom` 48 i 40. Ostrzeżeń (CCN > 15): **19** — to tylko 13% funkcji (`Fun Rt 0.13`), ale
**43% kodu** (`nloc Rt 0.43`). Wniosek dla raportu: złożoność jest skupiona — refaktoryzacja 3
największych funkcji obniża ryzyko bardziej niż „poprawianie średniej”. Progi praktyczne:
CCN ≤ 10 dobrze, 11–15 do obserwacji, > 15 do podziału (bramka dla **nowych** funkcji: `lizard -C 15
-w` na zmienionych plikach), > 30 — priorytet refaktoryzacji z testami przed zmianą.

**vulture — martwy kod i fałszywe alarmy.**
```bash
vulture .                         # 7 ustaleń, wszystkie z pewnością 60%
vulture --min-confidence 80 .     # 0
```
Przegląd 7 ustaleń: 4× `unused method 'visit_Break'`/`visit_Continue`/`visit_JoinedStr`/
`visit_AnnAssign` — **fałszywe**: wywołuje je `ast.NodeVisitor` po nazwie; 1× `unused variable
'log0b'` z rozpakowania krotki (`ok0, log0b = …`) — styl, zamień na `_`; 2× `waga` — do sprawdzenia.
Wzorzec pracy:
```bash
vulture --make-whitelist . > biala_lista.py   # kandydaci do wyciszenia
# usuń z biala_lista.py to, co jest naprawdę martwe, resztę zostaw z komentarzem
vulture . biala_lista.py                       # 0 ustaleń — bramka na przyszłość
```
60% pewności oznacza „nikt w analizowanym kodzie tego nie wywołuje” — sprawdzaj wywołania
dynamiczne (dispatch po nazwie, `getattr`, wtyczki, frameworki: Django/pytest/FastAPI). 100% to
kod po `return`/`raise` — usuwaj bez wahania.

## 5. Jakość, wydajność, limity, pułapki

- **`root_packages`/inne pola listowe `.importlinter` ZAWSZE w formacie wielolinijkowym**
  (przepis 4.9) — nawet dla jednej wartości; forma jednowierszowa daje mylący błąd o
  "nieznalezionym pakiecie" będącym pojedynczą literą.
- **Kontrakt `layers` wymaga `containers`** wskazującego pakiet nadrzędny, gdy warstwy są
  PODMODUŁAMI, nie modułami najwyższego poziomu (przepis 4.10).
- **Środowisko `python-jakosc` NIE ma frameworków webowych** (Flask/FastAPI/Bottle) — do testu
  `schemathesis` na WŁASNYM, lokalnie zbudowanym API użyj `http.server` ze standardowej biblioteki
  (przepis 4.17), nie zakładaj dostępności popularnych frameworków.
- **`mutmut`/`vulture` mogą dawać wyniki zależne od pewności/progu** (`--min-confidence`, przepis
  4.3) — zawsze dostrajaj próg do akceptowalnego poziomu szumu dla KONKRETNEGO projektu, zamiast
  ślepo ufać ustawieniom domyślnym.
- **`diff-cover` wymaga ISTNIEJĄCEGO raportu `coverage.xml`** wygenerowanego wcześniej (np. przez
  `coverage run` + `coverage xml`, jak w przepisie 4.15) — samo narzędzie NIE uruchamia testów, tylko
  analizuje już zebrane dane pokrycia względem różnicy git.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **`hurl`** (skill osobny) — ręcznie pisane, celowane scenariusze API jako uzupełnienie
  automatycznych testów właściwościowych `schemathesis`; razem dają zarówno precyzyjne przypadki
  biznesowe, jak i szerokie pokrycie przypadków brzegowych z samej specyfikacji.
- **`git`** — `diff-cover`/`lint-imports` (kontrakt architektury) najlepiej wpięte jako bramka PRZED
  scaleniem pull requesta, bezpośrednio wykorzystując historię/gałęzie repozytorium klienta.
- **`testy-mutacyjne-i-wlasciwosciowe`** (skill osobny) — `mutmut` tej paczki to python-owy
  odpowiednik `cargo-mutants`(Rust)/`stryker`(JS) z tamtej paczki — ten sam koncept testów
  mutacyjnych, inny język/narzędzie.
- **Weryfikacja wyniku:** kody wyjścia każdego narzędzia jako bramka CI (0 = przechodzi), pliki
  wynikowe (`graf.svg`, `raport.html`) jako artefakty do przejrzenia przez człowieka, liczby w
  podsumowaniu `schemathesis`/`mutmut` (znalezione awarie/zabite mutanty) jako miara jakości testów
  klienta, nie tylko samego kodu produkcyjnego.

## 7. Licencja

`vulture` (MIT), `sqlfluff` (MIT), `lizard` (MIT), `pydeps` (BSD-2-Clause), `import-linter`/
`lint-imports` (BSD-2-Clause), `mutmut` (BSD-3-Clause), `diff-cover` (Apache-2.0), `schemathesis`
(MIT) — wszystkie bez ograniczeń użycia komercyjnego.
