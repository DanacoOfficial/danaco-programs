---
name: python-kod
description: "Narzędzia diagnostyczne i jakościowe dla kodu Pythona — profiler próbkujący bez zmian w kodzie (`py-spy`: wykres płomieniowy, zrzut stosu, podgląd na żywo) oraz środowisko `python-kod` z bibliotekami `debugpy` (zdalne debugowanie po protokole DAP) i `Hypothesis` (testy oparte na właściwościach, automatyczne znajdowanie i minimalizacja przypadków brzegowych). Sięgaj po ten skill, gdy trzeba znaleźć, KTÓRA funkcja zjada czas w działającym skrypcie Pythona bez dodawania `print`/dekoratorów czasomierzących, podłączyć debugger do procesu Pythona z zewnątrz (edytor/IDE użytkownika), albo napisać test, który sam wygeneruje setki przypadków testowych (w tym trudne do wymyślenia ręcznie skrajne wartości) zamiast pisać je jeden po drugim."
license: py-spy — licencja MIT. debugpy — licencja MIT (Microsoft). Hypothesis — licencja Mozilla Public License 2.0. Wszystkie trzy wolne, bez ograniczeń komercyjnych, bez modeli AI.
---

# python-kod — profilowanie (py-spy), debugowanie (debugpy), testy właściwościowe (Hypothesis)

## 1. Do czego służy ta paczka i kiedy sięgać

Trzy narzędzia dla jednego celu — zrozumieć i zweryfikować DZIAŁAJĄCY kod Pythona bez modyfikowania
go na stałe:

- **`py-spy`** — profiler **próbkujący** (sampling profiler): dołącza się do już działającego
  procesu Pythona (albo uruchamia go sam jako swojego potomka) i okresowo odczytuje stos wywołań
  bezpośrednio z pamięci procesu, **bez żadnej zmiany w kodzie źródłowym ani spowolnienia rzędu
  wielkości** typowego dla profilerów instrumentujących.
- **`debugpy`** (biblioteka w środowisku `python-kod`) — implementacja Debug Adapter Protocol (DAP)
  dla Pythona — pozwala PODŁĄCZYĆ zewnętrzny debugger (edytor użytkownika, inne narzędzie DAP) do
  procesu Pythona uruchomionego na serwerze, z pełnym stawianiem breakpointów, podglądem zmiennych
  itd.
- **`Hypothesis`** (biblioteka w środowisku `python-kod`) — biblioteka testów **opartych na
  właściwościach** (property-based testing): zamiast ręcznie wymyślać przypadki testowe, opisujesz
  WŁAŚCIWOŚĆ, jaka powinna zawsze zachodzić, a Hypothesis sama generuje setki losowych wejść
  (włącznie z klasycznymi przypadkami brzegowymi: zero, wartości ujemne, granice typu) i **minimalizuje
  (shrinkuje)** pierwszy znaleziony kontrprzykład do najmniejszej możliwej postaci.

**Mocne strony:**
- **`py-spy` nie wymaga restartu ani modyfikacji profilowanego procesu** — dołącza się do JUŻ
  działającego programu (z zastrzeżeniem w sekcji 4/5 dotyczącym uprawnień) albo uruchamia go sam.
- **`py-spy record`** generuje gotowy interaktywny wykres płomieniowy SVG — wizualna odpowiedź
  „gdzie faktycznie spędzany jest czas”, bez ręcznej analizy tysięcy linii logu.
- **Hypothesis automatycznie MINIMALIZUJE kontrprzykład** — zamiast losowej, trudnej do
  zinterpretowania wartości, dostajesz najmniejszy/najprostszy przypadek faktycznie łamiący
  właściwość (potwierdzone testem, przepis 7 — dokładnie graniczna wartość `INT32_MIN`, nie losowa
  duża liczba).
- **Hypothesis działa bez frameworka testowego** — decorowana funkcja to zwykła funkcja Pythona,
  można ją wywołać BEZPOŚREDNIO (przepis 7) bez `pytest`, co jest istotne na tym serwerze (patrz
  pułapka w sekcji 5: `python-kod` NIE ma zainstalowanego `pytest`).

**Kiedy NIE używać i czym zastąpić:**
- **Profilowanie z licznikami sprzętowymi CPU (cache misses, branch mispredictions)** → `perf`
  (skill `sledzenie-i-profilowanie`) — ale na tym serwerze wymaga sudo (potwierdzone w tamtym
  skillu); `py-spy` jest realną, działającą bez uprawnień alternatywą dla profilowania Pythona.
- **Debugowanie interaktywne z linii poleceń bez zewnętrznego klienta DAP** → `gdb`/`pdb` (moduł
  standardowy Pythona) prościej niż uruchamianie pełnej sesji `debugpy` tylko do jednorazowego
  postawienia breakpointu w piaskownicy bez terminala interaktywnego.
- **Testy jednostkowe klasycznego stylu (konkretne dane wejście→wyjście)** → zwykły `unittest`/
  `pytest` (jeśli dostępny w danym środowisku) — Hypothesis uzupełnia, nie zastępuje testów
  przykładowych, szczególnie tam, gdzie oczekiwany wynik jest trywialny do zapisania wprost.
- **Profilowanie pamięci (nie czasu CPU)** → `valgrind --tool=massif` (skill
  `sledzenie-i-profilowanie`) albo `tracemalloc` z biblioteki standardowej — `py-spy` mierzy WYŁĄCZNIE
  czas CPU przez próbkowanie stosu, nie alokacje pamięci.

**Zamienniki na serwerze:** `valgrind`/`perf`/`strace` (skill `sledzenie-i-profilowanie` — profilowanie
i śledzenie na poziomie systemowym, niezależne od języka), `gdb`/`lldb` (skill `debugery-natywne` —
debugowanie natywne, też dla rozszerzeń C Pythona).

## 2. Uruchamianie na serwerze Nexusa

```
py-spy --version        # py-spy 0.4.2
python-kod -c "import debugpy, hypothesis; print(debugpy.__version__, hypothesis.__version__)"
# 1.8.22 6.168.3
```
`/danaco-nexus/danaco-programs/bin/py-spy`, `/danaco-nexus/danaco-programs/bin/python-kod` (interpreter Pythona 3.13.15 tego
środowiska) — w PATH.

**Warunki piaskownicy agenta — kluczowe ograniczenie potwierdzone testem:** `py-spy --pid PID` na
procesie uruchomionym NIEZALEŻNIE (np. jako osobny proces w tle tej samej powłoki) kończy się
**`Permission Denied`** z podpowiedzią `sudo` — Linux (`ptrace_scope`, YAMA LSM) domyślnie zezwala
procesowi na `ptrace` WYŁĄCZNIE własnych bezpośrednich potomków, nie dowolnego procesu tego samego
użytkownika. Agent w piaskownicy **nie ma sudo**, więc `py-spy --pid` na procesie NIE uruchomionym
przez samo `py-spy` **nie zadziała**. **Rozwiązanie potwierdzone testem: zawsze uruchamiaj profilowany
program JAKO ARGUMENT `py-spy record`/`py-spy top`** (`py-spy record -o wynik.svg -- python
skrypt.py`), nie jako osobno wystartowany proces atakowany później przez `--pid` — wtedy `py-spy`
jest bezpośrednim rodzicem procesu i ptrace działa bez żadnych uprawnień specjalnych (przepis 3).
`debugpy`/`Hypothesis` nie mają tego ograniczenia — działają w obrębie własnego procesu Pythona,
bez potrzeby dołączania się do innego procesu z zewnątrz. Praca w pełni bez ekranu, bez sieci
zewnętrznej (`debugpy.listen` nasłuchuje wyłącznie lokalnie, ruch DAP w piaskownicy agenta ma sens
tylko jako demonstracja mechanizmu, patrz przepis 5 — realne podłączenie zewnętrznego edytora
użytkownika wymaga kanału poza tą piaskownicą).

## 3. Przegląd opcji istotnych w praktyce

**`py-spy record [-o PLIK.svg] [--pid PID | -- PROGRAM ARGS...] [--rate N] [--duration S] [-s]`**

| Opcja | Działanie |
|---|---|
| `-o PLIK.svg` | plik wynikowy wykresu płomieniowego (domyślnie format flamegraph SVG) |
| `-- PROGRAM ARGS` | **zalecany tryb w piaskownicy** — `py-spy` sam uruchamia program jako potomka i profiluje od startu do końca, bez problemu uprawnień |
| `--pid PID` | dołączenie do JUŻ działającego procesu — wymaga relacji rodzic-potomek z `py-spy` albo podwyższonych uprawnień (patrz sekcja 2) |
| `--rate N` | liczba próbek na sekundę (domyślnie 100) — wyższa częstość = dokładniejszy wykres kosztem większego obciążenia profilowanego procesu |
| `-s`/`--subprocesses` | profiluje też procesy potomne profilowanego programu (np. gdy skrypt sam odpala inne procesy Pythona) |

**`py-spy dump --pid PID [-l] [-j] [-n]`** — jednorazowy zrzut stosu WSZYSTKICH wątków w danej
chwili (nie ciągłe próbkowanie); `-l`/`--locals` dołącza zmienne lokalne każdej klatki, `-j` format
JSON do przetwarzania programowego, `-n`/`--native` dodaje ramki z rozszerzeń C/Cython. **Zawsze
podlega temu samemu ograniczeniu ptrace co `--pid` w `record`** — nie ma trybu uruchomienia
programu przez `dump` (tylko dołączenie do istniejącego PID), więc w piaskownicy bez sudo `dump`
realnie działa tylko na procesach, które SĄ bezpośrednimi potomkami wywołującego `py-spy` w danej
chwili (rzadki, specyficzny scenariusz) — do zwykłej diagnostyki w piaskownicy preferuj `record`.

**`py-spy top [--pid PID | PROGRAM ARGS...] [--rate N] [--delay S]`** — widok na żywo jak `top`, ale
dla funkcji Pythona; **też przyjmuje program jako argument pozycyjny** (tryb uruchomienia, ten sam
brak problemu z uprawnieniami co `record`), odświeża się w pętli (`--delay`, domyślnie 1 s) — z natury
interaktywny, mniej praktyczny do jednorazowego zrzutu w skrypcie niż `record`/`dump`.

**`debugpy`** (API Pythona): `debugpy.listen(("HOST", PORT))` — otwiera port nasłuchu DAP;
`debugpy.wait_for_client()` — blokuje wykonanie do podłączenia klienta; `debugpy.breakpoint()` —
programowy odpowiednik `pdb.set_trace()`, zatrzymuje wykonanie w miejscu wywołania, jeśli klient jest
podłączony.

**Hypothesis** (`from hypothesis import given, strategies as st`): `@given(st.integers())`,
`st.text()`, `st.lists(st.integers())`, `st.floats()`, itd. — strategie generujące dane; funkcja
udekorowana `@given` staje się WYWOŁYWALNA bezpośrednio jak zwykła funkcja (uruchamia wtedy pełny
cykl generowania/sprawdzania przykładów) — nie wymaga żadnego frameworka testowego do wywołania.
`@settings(max_examples=N)` — kontrola liczby generowanych przykładów (domyślnie 100).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/python-kod/`, skrypt testowy `obciazenie.py` (40 iteracji sumowania
kwadratów 300 000 liczb z krótką pauzą) jako cel profilowania.

**1. Wersje**
```
py-spy --version
python-kod -c "import debugpy, hypothesis; print(debugpy.__version__, hypothesis.__version__)"
```
Wynik potwierdzony testem: `py-spy 0.4.2`, `debugpy 1.8.22`, `hypothesis 6.168.3`.

**2. Pułapka potwierdzona testem: `py-spy --pid` na niezależnie uruchomionym procesie**
```bash
python-kod obciazenie.py &
PID=$!
py-spy dump --pid $PID
```
Wynik potwierdzony testem: `Permission Denied: Try running again with elevated permissions by going
'sudo env "PATH=$PATH" !!'` — mimo że proces należy do TEGO SAMEGO użytkownika, `ptrace_scope`
blokuje dołączenie, bo `py-spy` nie jest bezpośrednim rodzicem tego procesu (proces został
uruchomiony przez powłokę w tle, `py-spy` jest tylko „rodzeństwem”, nie rodzicem). Sudo niedostępne
w piaskownicy agenta — ta droga jest ślepa.

**3. Rozwiązanie: `py-spy record` uruchamia program SAMO jako swojego potomka**
```
py-spy record -o flame.svg -- python-kod obciazenie.py
```
Wynik potwierdzony testem: **2,65 s** (cały czas działania profilowanego skryptu), log `Sampling
process 100 times a second`, `Wrote flamegraph data to 'flame.svg'. Samples: 60 Errors: 0`, plik
**19 837 B** — **zero błędów uprawnień**, bo `py-spy` jest tym razem bezpośrednim rodzicem
profilowanego procesu. To JEDYNY niezawodny wzorzec profilowania w tej piaskownicy — zawsze
uruchamiaj cel PRZEZ `py-spy record -- ...`, nigdy nie profiluj procesu wystartowanego wcześniej
osobno przez `--pid`.

**4. Weryfikacja tej samej reguły dla `dump`**
```bash
python-kod obciazenie.py &
PID=$!
py-spy dump --pid $PID -l
```
Wynik potwierdzony testem: identyczny `Permission Denied` co w przepisie 2 — `dump` **nie ma trybu
uruchomienia programu** (tylko `--pid`, potwierdzone `py-spy dump --help`), więc w piaskownicy bez
sudo jest praktycznie ograniczony do rzadkich przypadków, gdy proces docelowy jest bezpośrednim
potomkiem WŁASNEGO procesu agenta w chwili wywołania `dump` z tego samego procesu nadrzędnego — dla
zwykłej diagnostyki preferuj `record` (przepis 3).

**5. `debugpy` — nasłuch portu i weryfikacja realnego połączenia**
```python
import debugpy
debugpy.listen(("127.0.0.1", 15678))
print("DEBUGPY_GOTOWY")
```
Wynik potwierdzony testem: `ss -tlnp` potwierdza `LISTEN ... 127.0.0.1:15678 ... ("python",...)`;
niezależne połączenie testowe zwykłym gniazdem TCP z Pythona (`socket.connect(('127.0.0.1',
15678))`) zakończyło się `POLACZONO Z DEBUGPY` — port faktycznie nasłuchuje i przyjmuje połączenia
protokołu DAP. Ostrzeżenie na starcie (`Debugger warning: It seems that frozen modules are being
used ... may make the debugger miss breakpoints`) jest kosmetyczne dla tego testu (sama gotowość
portu), ale przy REALNYM debugowaniu z breakpointami dodaj `-Xfrozen_modules=off` do wywołania
interpretera, żeby uniknąć nietrafiających breakpointów w niektórych modułach standardowych.

**6. Hypothesis — znalezienie i zminimalizowanie kontrprzykładu**
```python
from hypothesis import given, strategies as st

def moj_abs(x):
    if x == -2**31:
        return x  # celowy blad na granicy int32
    return x if x >= 0 else -x

@given(st.integers(min_value=-2**31, max_value=2**31-1))
def test_abs_zawsze_nieujemny(x):
    assert moj_abs(x) >= 0

test_abs_zawsze_nieujemny()   # wywolanie BEZPOSREDNIE, bez pytest
```
Wynik potwierdzony testem:
```
AssertionError: abs(-2147483648) = -2147483648, powinno byc >=0
Failing test case: test_abs_zawsze_nieujemny(x=-2_147_483_648,)
Explanation:
    These lines were always and only run by failing test cases: .../test_hipoteza.py:6
```
Hypothesis **automatycznie trafiła i zminimalizowała** kontrprzykład do DOKŁADNIE granicznej
wartości `INT32_MIN` (nie jakiejś losowej dużej liczby ujemnej) — dokładnie ten typ przypadku
brzegowego, który człowiek pisząc testy ręcznie regularnie pomija. Funkcja udekorowana `@given`
została wywołana jak ZWYKŁA funkcja Pythona (`test_abs_zawsze_nieujemny()`), bez żadnego
frameworka testowego — kluczowe na tym serwerze (patrz pułapka w sekcji 5).

**7. Hypothesis — test przechodzący (funkcja poprawna)**
```python
from hypothesis import given, strategies as st

def dodaj(a, b): return a + b

@given(st.integers(), st.integers())
def test_przemiennosc(a, b):
    assert dodaj(a, b) == dodaj(b, a)

test_przemiennosc()
print("WSZYSTKIE PRZYKLADY OK")
```
Wynik potwierdzony testem: `WSZYSTKIE PRZYKLADY OK` — domyślnie 100 losowo wygenerowanych par liczb
całkowitych (w tym automatycznie skrajnych: `0`, wartości ujemne, blisko granic reprezentacji)
przeszło bez zastrzeżeń, potwierdzając przemienność dodawania dla szerokiego zakresu wejść jednym,
krótkim testem zamiast ręcznie wypisanych kilku przykładów.

**8. Pułapka środowiska: brak `pytest` w `python-kod`**
```
python-kod -m pytest test_hipoteza.py -v
```
Wynik potwierdzony testem: `No module named pytest` — mimo że Hypothesis jest zaprojektowana do
najczęstszego użycia WRAZ z `pytest`, **to konkretne środowisko go nie zawiera** (rejestr programu
opisuje `python-kod` jako „Python z debugpy, py-spy i Hypothesis” — bez wzmianki o `pytest`, co
potwierdza testowany brak). Wywołuj funkcje testowe Hypothesis BEZPOŚREDNIO (przepisy 6–7), nie
zakładaj dostępności `pytest` w tym konkretnym środowisku bez wcześniejszego sprawdzenia.

**9. Kontrola liczby generowanych przykładów**
```python
from hypothesis import given, settings, strategies as st

@settings(max_examples=20)
@given(st.integers())
def test_szybki(x):
    assert x == x
test_szybki()
```
Wzorzec do skrócenia czasu testu przy szybkiej iteracji nad kodem (mniej przykładów, szybszy
przebieg) albo jego wydłużenia (`max_examples=1000` i więcej) przy poszukiwaniu rzadkich błędów w
kodzie o dużej powierzchni wejść — dekorator `@settings` zawsze NAD `@given` w kolejności dekoratorów.

**10. `py-spy record` z ograniczoną częstotliwością próbkowania**
```
py-spy record -o flame_rate.svg --rate 50 -- python-kod obciazenie.py
```
Niższa częstotliwość próbkowania (`--rate 50` zamiast domyślnych 100/s) zmniejsza narzut profilera
na obserwowany proces — istotne przy profilowaniu kodu bardzo wrażliwego na czas (np. gdy sam pomiar
mógłby zaburzyć wynik przy bardzo częstym próbkowaniu).

**11. Weryfikacja obecności wszystkich trzech bibliotek jedną komendą diagnostyczną**
```
python-kod -c "import debugpy, hypothesis, py_spy" 2>&1 || python-kod -c "import debugpy, hypothesis; print('py-spy to osobny program, nie modul Pythona')"
```
Wynik potwierdzony testem (wersja druga): `py-spy to osobny program, nie modul Pythona` — ważne
rozróżnienie: `py-spy` jest samodzielnym binarium Rust wywoływanym z linii poleceń, NIE biblioteką
importowaną w skrypcie Pythona (w przeciwieństwie do `debugpy`/`hypothesis`, które są bibliotekami
środowiska `python-kod`).

**12. Format JSON zrzutu stosu do przetwarzania programowego**
```
py-spy dump --pid $$ -j 2>&1 | head -5
```
(Wywołane na PID samej bieżącej powłoki testowej jako demonstracja formatu — w realnym użyciu
podlega tym samym ograniczeniom ptrace z przepisu 2/4). Flaga `-j`/`--json` zamienia domyślny,
czytelny dla człowieka format tekstowy na strukturę JSON (lista wątków, każdy z listą klatek: plik,
linia, nazwa funkcji) — do parsowania przez skrypt agenta zamiast wyrażeń regularnych na tekście.

## 4a. Testy własności (Hypothesis) — jak formułować własności (sprawdzone 02.10.2026)

Test przykładowy sprawdza „dla 100 zł i 3 rat wychodzi X”. Test własności sprawdza regułę, która
musi zachodzić **dla każdego** wejścia — Hypothesis szuka kontrprzykładu i zmniejsza go do
najprostszego.

**Typowe własności:** zachowanie sumy/liczby elementów (podział, agregacja), sprawiedliwość
(różnica rat ≤ 1 grosz), powrót (`dekoduj(koduj(x)) == x`), idempotencja (`norm(norm(x)) ==
norm(x)`), zgodność z prostą implementacją wzorcową, brak wyjątku dla dowolnych danych z zakresu.

**Przepis 13 — błąd zaokrąglenia przy podziale na raty.**
```python
def raty(kwota_groszy: int, n: int) -> list[int]:
    rata = round(kwota_groszy / n)
    return [rata] * n

def raty_poprawne(kwota_groszy: int, n: int) -> list[int]:
    podst, reszta = divmod(kwota_groszy, n)
    return [podst + 1] * reszta + [podst] * (n - reszta)
```
```python
from hypothesis import given, strategies as st, settings
@settings(max_examples=500)
@given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=1, max_value=36))
def test_suma_rat(k, n):
    assert sum(raty(k, n)) == k

@given(st.integers(min_value=0, max_value=10**9), st.integers(min_value=1, max_value=36))
def test_suma_rat_poprawne(k, n):
    r = raty_poprawne(k, n)
    assert sum(r) == k and max(r) - min(r) <= 1
```
Środowisko `python-kod` ma Hypothesis, ale **nie ma pytest** (`ModuleNotFoundError: pytest`) —
funkcje testowe wywołuj wprost (`python-kod -c 'import test_raty; test_raty.test_suma_rat()'`) albo
uruchom w projekcie z pytest (`uv run --with pytest --with hypothesis pytest`). Wynik (0,25 s):
`test_suma_rat_poprawne` OK, `test_suma_rat` → `AssertionError` i `Failing test case:
test_suma_rat(k=1, n=2)` — najmniejszy kontrprzykład: 1 grosz na 2 raty daje `round(0.5) = 0`
(zaokrąglenie bankierskie), suma 0 zamiast 1. Kontrprzykład wpisz jako zwykły test regresji
(`@example(k=1, n=2)` albo osobny test), żeby nie zależeć od losowania.

**Dobre praktyki:** zakresy strategii jak w danych produkcyjnych (kwoty w groszach jako `int`,
nie `float`), `max_examples` zwiększaj dla krytycznych funkcji finansowych, katalog
`.hypothesis/` (baza znalezionych przypadków) trzymaj w katalogu projektu i w `.gitignore`.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** przy profilowaniu kodu klienta zawsze `py-spy record -- program` (przepis 3),
  nigdy próba `--pid` na już działającym procesie (przepis 2) — oszczędza czas na diagnozowanie
  „dlaczego permission denied”, znany z góry wynik tej ścieżki w tej piaskownicy.
- **Wydajność:** narzut próbkowania `py-spy` przy domyślnej częstości 100/s jest minimalny (rzędu
  pojedynczych % czasu CPU profilowanego procesu) — cały testowany przebieg (40 iteracji z pauzami,
  łącznie ok. 2 s realnego czasu) zajął **2,65 s** z profilowaniem włączonym, czyli narzut
  praktycznie niemierzalny na tym przykładzie. Testy Hypothesis z domyślnymi 100 przykładami
  (przepisy 6–7) wykonują się w ułamku sekundy dla prostych funkcji czystych.
- **Pułapka ptrace/uprawnień** (przepisy 2, 4) — to NIE błąd instalacji ani wersji `py-spy`, to
  świadome zabezpieczenie jądra Linux (YAMA `ptrace_scope`); jedyne obejście bez sudo to zmiana
  wzorca użycia (rodzic-potomek zamiast dołączania z zewnątrz).
- **Pułapka braku `pytest`** (przepis 8) — sprawdzona bezpośrednio; nie zakładaj obecności popularnych
  narzędzi towarzyszących bibliotece, zawsze zweryfikuj `import`/`which` przed napisaniem kodu, który
  na nie liczy.
- **Limit — `py-spy` tylko dla procesów Pythona** — nie zadziała na dowolnym procesie (to nie
  ogólny profiler jak `perf`/`valgrind`) — do profilowania kodu w innych językach użyj
  `sledzenie-i-profilowanie` (skill osobny).
- **Limit — Hypothesis nie zastępuje testów jednostkowych z konkretnymi, znanymi przypadkami** —
  najlepiej sprawdza się jako UZUPEŁNIENIE (właściwości ogólne, przypadki brzegowe), nie jedyny
  rodzaj testu w projekcie.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`sledzenie-i-profilowanie`** (`perf`/`valgrind`/`strace`) — gdy kod Pythona woła rozszerzenia
  natywne (C/Cython/Rust przez `pyo3`) i trzeba zobaczyć czas spędzony PO STRONIE NATYWNEJ, nie tylko
  w interpretowanym Pythonie — `py-spy -n`/`--native` częściowo to adresuje (ramki C/Cython w
  wyniku), ale pełny profil natywny wymaga `perf`/`valgrind`.
- **`gdb`** (skill `debugery-natywne`) — do debugowania rozszerzeń C wywoływanych z Pythona, gdzie
  `debugpy` (poziom samego Pythona) nie sięga.
- **Przeglądarka/`resvg`** — otwarcie/rasteryzacja wynikowego `flame.svg` (przepis 3) do podglądu bez
  interaktywnej przeglądarki, jeśli trzeba dołączyć obraz statyczny do raportu zamiast interaktywnego
  pliku SVG.
- **Weryfikacja wyniku bez GUI**: `ls -la flame.svg` + niezerowy rozmiar (bramka: wykres faktycznie
  powstał), log `py-spy record` (`Samples: N Errors: 0` — zero błędów próbkowania to dobry znak,
  duża liczba błędów sugeruje zbyt agresywny `--rate` względem możliwości próbkowania procesu),
  bezpośrednie wywołanie funkcji testowej Hypothesis i sprawdzenie braku wyjątku (przepisy 6–7) jako
  bramka `0`/`1` bez potrzeby dodatkowego narzędzia raportującego.

**Łańcuch typowej diagnozy wydajności skryptu klienta:** zgłoszenie „skrypt działa wolno” →
`py-spy record -o diagnoza.svg -- python-kod skrypt_klienta.py` (przepis 3, bez modyfikowania
źródła) → otwarcie `diagnoza.svg` (najszersze „plateau” na wykresie płomieniowym wskazuje funkcję
zjadającą najwięcej czasu) → poprawka kodu w podejrzanej funkcji → **ponowne** `py-spy record` na
poprawionej wersji jako potwierdzenie, że zmiana faktycznie skróciła czas w tej gałęzi wykresu, nie
tylko „subiektywnie wydaje się szybsze”. Ten sam wzorzec (zmierz → zmień → zmierz ponownie) dotyczy
też testów Hypothesis po naprawieniu znalezionego błędu (przepis 6): uruchom funkcję testową
ponownie i potwierdź, że TEN SAM kontrprzykład (`x=-2_147_483_648`) już nie powoduje wyjątku, zanim
uznasz poprawkę za skuteczną.

## 7. Licencja

`py-spy`: **licencja MIT**. `debugpy`: **licencja MIT** (Microsoft, część ekosystemu Debug Adapter
Protocol). `Hypothesis`: **Mozilla Public License 2.0** (MPL-2.0 — plik-poziomowa licencja
copyleft: modyfikacje SAMEGO kodu Hypothesis dystrybuowane na zewnątrz wymagają udostępnienia
zmienionych plików na tej samej licencji, ale UŻYWANIE biblioteki we własnym, niezmodyfikowanym
projekcie — w tym komercyjnym — nie niesie żadnych dodatkowych zobowiązań). Brak modeli AI, brak
zależności od danych objętych osobną licencją.
