# Dodatki — kiedy narzędzie spoza tej czwórki i kompilacja wieloplikowa

Uzupełnienie do `SKILL.md` tej paczki (`python-rozszerzenia-natywne`). Przepisy 10–12 z pełnymi błędami
i naprawą (mypyc/cffi-gen-src/f2py) są teraz w samym `SKILL.md` — ten plik zawiera wyłącznie materiał
koncepcyjny uzupełniający, nietestowany bezpośrednio na tym serwerze.

## Kiedy sięgnąć po narzędzie SPOZA tej czwórki

Żadne z czterech narzędzi tego skilla nie jest zainstalowane jako gotowe środowisko dla poniższych
alternatyw — ta sekcja to wyłącznie wskazówka **koncepcyjna**, czym można by zastąpić dane narzędzie,
gdyby zadanie klienta tego wymagało (nie przetestowano na tym serwerze, bo wymagałoby to instalacji
dodatkowych pakietów poza zakresem tego dopisania):

- **Cython** (`.pyx`, kompilowany do C) — podobny cel do `mypyc` (przyspieszenie kodu Pythona przez
  kompilację), ale **inny język źródłowy**: Cython to nadzbiór składni Pythona z własnymi rozszerzeniami
  (`cdef`, typy C wprost w kodzie), wymaga nauczenia się nowej składni; `mypyc` kompiluje **zwykły,
  otypowany Python** bez zmiany składni — prostszy próg wejścia, gdy kod już ma adnotacje typów (jak w
  tej paczce, przepis 3–4).
- **Numba** (`@numba.jit`, kompilacja just-in-time) — najbliższy odpowiednik dla kodu **numerycznego z
  pętlami po tablicach NumPy** — `mypyc` nie specjalizuje się w operacjach tablicowych tak jak Numba;
  jeśli wąskie gardło to pętla po dużej tablicy NumPy element-po-elemencie, Numba zwykle daje większe
  przyspieszenie niż `mypyc` na tym samym kodzie.
- **Rust + PyO3** (`cargo`/`rustc`, skill osobny) — gdy trzeba **nowego** kodu natywnego pisanego od
  zera (nie owijania/kompilowania istniejącego Pythona/Fortranu) — bezpieczniejszy niż czyste C (bez
  klasy błędów pamięci typowych dla C), z gotowym mostem do Pythona przez `PyO3`/`maturin`. Właściwy
  wybór, gdy nie ma już gotowego kodu Fortranu do owinięcia przez `f2py`, a projekt ma być długofalowo
  utrzymywany.
- **`ctypes`** (biblioteka standardowa, zero dodatkowych narzędzi) — dla **prostego** wiązania z małą,
  już skompilowaną biblioteką `.so`/`.dll` o stabilnym ABI — mniej pracy niż pełny CFFI +
  `cffi-gen-src`, gdy nie trzeba generować/kompilować nowego kodu C, tylko wywołać istniejące funkcje.

## Kompilacja wielu plików naraz

`mypyc` przyjmuje wiele plików w jednym wywołaniu (`mypyc plik1.py plik2.py plik3.py`) i buduje je jako
**jedno** rozszerzenie z wzajemnymi zależnościami między modułami rozpoznanymi statycznie — szybsze
wywołania między skompilowanymi funkcjami (bez narzutu zwykłego wywołania Pythona) niż przy osobnej
kompilacji każdego pliku i imporcie międzymodułowym przez zwykły mechanizm importu Pythona. Dla `f2py`
analogicznie: `f2py -c plik1.f90 plik2.f90 -m modul` łączy wiele plików źródłowych Fortranu w jeden
moduł Pythona, przydatne gdy podprogram w jednym pliku wywołuje funkcję pomocniczą zdefiniowaną w
drugim.

## Peewee/`pwiz`-podobne generatory kodu z innych ekosystemów (kontekst)

Dla porównania: wzorzec „wygeneruj kod z istniejącej struktury" powtarza się też poza tą paczką —
`pwiz` (paczka `dane-narzedzia-python`, ta sama partia) robi dokładnie to samo co `cffi-gen-src`
(przepis 5, 11) i `f2py -h` (przepis 2), tylko dla schematu bazy danych zamiast interfejsu C/Fortran:
odczytaj istniejącą strukturę, wygeneruj gotowy kod Pythona do dalszej edycji. Rozpoznanie tego
wspólnego wzorca ułatwia przewidzenie zachowania nowego, nieznanego narzędzia tego typu — zawsze szukaj
opcji `-h`/`--help-only`/`--dry-run`-podobnej najpierw, zanim narzędzie coś faktycznie zbuduje/zapisze.
