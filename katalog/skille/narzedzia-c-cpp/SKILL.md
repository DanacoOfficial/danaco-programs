---
name: narzedzia-c-cpp
description: "Trzy narzędzia budowy C/C++/Rust: doxygen 1.18 (dokumentacja API z komentarzy i bramka „brak nieopisanych funkcji i parametrów”), ccache 4.12 (pamięć podręczna kompilacji, trafienia między katalogami budowy) i mold 2.42 (szybki linker, także dla cargo). Sięgaj przy „wygeneruj dokumentację z komentarzy”, „sprawdź, czy API jest udokumentowane”, „przyspiesz powtórne budowy”, „ccache nie trafia”, „skróć linkowanie”. rr nie nagrywa na tym serwerze — debugowanie: skille debugery-natywne i debugowanie."
---

# doxygen, ccache, mold — dokumentacja i szybkość budowy kodu natywnego

## 1. Kiedy które narzędzie

| Problem | Narzędzie | Czego nie robi |
|---|---|---|
| Dokumentacja API C/C++ z komentarzy, kontrola kompletności opisu | `doxygen` | nie sprawdza, czy opis jest prawdziwy |
| Powtórna budowa tego samego kodu trwa za długo (czysty katalog, CI, przełączanie gałęzi) | `ccache` | nie przyspiesza pierwszej budowy ani linkowania |
| Długie linkowanie dużych binarek (C++, Rust, dużo informacji debug) | `mold` | nie przyspiesza kompilacji |
| Błąd niedeterministyczny, „cofanie w czasie” | `rr` — **nie działa**: `kernel.perf_event_paranoid=4`, rr wymaga ≤ 3 (sprawdzone 01.10.2026). Zamiast: `gdb` (skill `debugery-natywne`), sanitizery (skill `clang`) | |

Python → Sphinx/pydoc, nie doxygen. Rust → `cargo doc`. Przyspieszenie pierwszej budowy →
mniej nagłówków w nagłówkach, prekompilowane nagłówki, `-j` (skill `cmake`).

Wersje (01.10.2026): `doxygen 1.18.0`, `ccache 4.12.3`, `mold 2.42.1`; wszystkie w PATH.

## 2. doxygen — dokumentacja, która jest sprawdzana

### Co odróżnia dobrą dokumentację API od przeciętnej

- Każda funkcja publiczna ma `\brief` (jedno zdanie: co robi, nie jak), każdy parametr `\param`
  z jednostką i zakresem („kwota w groszach, > 0”), `\return` z wartościami błędów.
- Opisane są **warunki brzegowe i własność pamięci**: kto zwalnia wskaźnik, czy funkcja jest
  bezpieczna wątkowo, co przy `NULL`.
- Dokumentuje się nagłówki (interfejs), nie pliki `.c`/`.cpp`.
- Dokumentacja nie kłamie: nazwy w `\param` zgadzają się z sygnaturą. To jedyna część
  „prawdziwości”, którą doxygen sprawdza — reszta należy do przeglądu.

### Przepis: konfiguracja z bramką jakości

Sprawdzone 01.10.2026 na nagłówku z czterema funkcjami, w tym celowo błędnymi:

```bash
doxygen -s -g Doxyfile           # krótki Doxyfile bez komentarzy (do repozytorium)
cat >> Doxyfile <<'EOF'
PROJECT_NAME = Konto
INPUT = include
RECURSIVE = YES
GENERATE_LATEX = NO              # domyślnie YES; bez tego śmieci w latex/
GENERATE_XML = YES               # do mierzenia pokrycia i dla Breathe/Sphinx
QUIET = YES
WARN_IF_UNDOCUMENTED = YES
WARN_IF_DOC_ERROR = YES
WARN_NO_PARAMDOC = YES           # bez tego brak \param nie jest zgłaszany
WARN_AS_ERROR = FAIL_ON_WARNINGS # generuje całość, a na końcu kod 1
WARN_LOGFILE = doxygen-ostrzezenia.txt
OUTPUT_LANGUAGE = Polish
EOF
doxygen Doxyfile; echo $?        # 0,01 s; kod 1
cat doxygen-ostrzezenia.txt
```

Zgłoszenia z próby (każde to inna klasa błędu):

```
konto.h:19: error: Member nieopisana(int x) (function) of file konto.h is not documented.
konto.h:11: error: The following parameter of przelew(int z, int na, long kwota) is not documented: parameter 'na'
konto.h:11: error: return type of member przelew is not documented
konto.h:16: error: argument 'idd' of command @param is not found in the argument list of zamknij(int id)
```

Decyzje:

- `WARN_AS_ERROR`: `FAIL_ON_WARNINGS` (pełny raport + kod 1) do CI i pracy agenta; `YES`
  przerywa na pierwszym ostrzeżeniu — gorsze, bo naprawiasz po jednym.
- Istniejący, nieudokumentowany projekt: najpierw `WARN_AS_ERROR = NO`, policz ostrzeżenia
  (`wc -l doxygen-ostrzezenia.txt`) jako punkt odniesienia, wymagaj, by liczba nie rosła; po
  uzupełnieniu przełącz na `FAIL_ON_WARNINGS`.
- `EXTRACT_ALL = YES` tylko do zwiedzania cudzego kodu — wyłącza ostrzeżenia o brakach, więc nie
  łącz go z bramką.
- Kod wewnętrzny wyłącz z bramki przez `EXCLUDE`/`EXCLUDE_PATTERNS` (np. `*/detail/*`), nie przez
  obniżanie progów dla całości.
- Diagramy wywołań (`HAVE_DOT = YES`, `CALL_GRAPH = YES`) wymagają `dot` (Graphviz jest na
  serwerze); włączaj tylko na życzenie — wydłużają generowanie wielokrotnie.

### Pokrycie dokumentacją z XML

```bash
python3 - <<'EOF'
import glob, xml.etree.ElementTree as ET
razem = opisane = 0
for f in glob.glob("xml/*.xml"):
    for m in ET.parse(f).iter("memberdef"):
        if m.get("kind") != "function" or m.get("prot") != "public": continue
        razem += 1
        if "".join(m.find("briefdescription").itertext()).strip(): opisane += 1
print(f"funkcje publiczne: {razem}, z opisem: {opisane}")
EOF
```

Liczba z XML jest przydatna do raportu dla klienta („udokumentowane 312 z 340 funkcji”).
Pojedyncza funkcja może się powtarzać (deklaracja w pliku i w grupie) — porównuj trend, nie
wartość bezwzględną z innym narzędziem.

## 3. ccache — kiedy trafia, a kiedy nie

### Model

ccache liczy skrót z kompilatora, flag, treści źródła i nagłówków. Jeśli skrót jest w pamięci —
kopiuje gotowy `.o` zamiast kompilować. Na danaco-nexus domyślnie: `cache_dir =
/danaco-nexus/danaco-cache/konta/<konto>/xdg/ccache`, `max_size = 500 MB` (z `~/.config/ccache/ccache.conf`).
Własny `CCACHE_DIR` bez pliku konfiguracji dostaje domyślne 5 GB.

### Przepis: CMake + Ninja (zmierzone 01.10.2026)

Projekt próbny: 401 plików C++ (STL: `string`, `vector`, `map`, `algorithm`), `-j8`, `nice`.

```bash
export CCACHE_DIR="$TMPDIR/ccache-projekt"   # osobny katalog: nie mieszaj z innymi projektami
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
ccache -z; cmake --build build -j8; ccache -s
```

| Przebieg | Czas | Trafienia |
|---|---|---|
| pierwsza budowa (pusta pamięć) | 32,5 s | 0 / 401 |
| ten sam katalog po usunięciu `build/` | 0,44 s | 401 / 401 (direct) |
| inny katalog budowy (`build2/`), domyślne ustawienia | pełna kompilacja | 0 / 401 |
| inny katalog + `CCACHE_BASEDIR=$PWD` | pełna kompilacja | 0 / 401 |
| inny katalog + `CCACHE_BASEDIR=$PWD` + `CCACHE_NOHASHDIR=1` (drugi katalog po zapełnieniu) | jak wyżej trafienia | 401 / 401 |
| typ `Debug` zamiast `RelWithDebInfo` | 15,4 s | 0 / 401 (inne flagi) |

Wnioski do zastosowania:

- **Przy `-g` katalog roboczy wchodzi do skrótu** (ścieżka trafia do informacji debug). Żeby
  trafiać między klonami, katalogami CI albo worktree, ustaw obie zmienne: `CCACHE_BASEDIR`
  (korzeń repozytorium) i `CCACHE_NOHASHDIR=1`. Cena: ścieżki w debug info są względne — gdb
  potrzebuje wtedy `directory <korzeń>`.
- Zmiana typu budowy, kompilatora, flag lub makr `-D` to zawsze pudło — tak ma być.
- 401 obiektów z debug info zajęło 366 MB pamięci. Limit (`ccache -M 2G` w `CCACHE_DIR`)
  ustaw do skali projektu; domyślne 500 MB konta wystarcza na mały projekt.
- Trafienia „Preprocessed” zamiast „Direct” oznaczają, że ccache musiał uruchomić preprocesor —
  nadal szybciej, ale zwykle winne są makra `__DATE__`/`__TIME__` w kodzie.

### Diagnoza słabych trafień

```bash
ccache -z && cmake --build build -j8 && ccache -s     # liczby z jednej budowy
CCACHE_DEBUG=1 cmake --build build -j8                # obok .o powstają *.ccache-log z powodem pudła
ccache -s -v                                          # pełne liczniki, w tym wywołania nienadające się do zapamiętania
```

## 4. mold — szybkie linkowanie

### Pomiar (01.10.2026)

Linkowanie 401 obiektów z debug info (binarka 96 MB):

| Linker | Czas |
|---|---|
| GNU ld (bfd, domyślny) | 0,27 s |
| lld | 0,07 s |
| mold | 0,06 s |
| gold | brak na serwerze (`cannot find 'ld'`) |

Przy tak małym projekcie oszczędność jest symboliczna; mold ma sens, gdy linkowanie trwa sekundy
(duże C++, Rust z zależnościami, wiele binarek testowych) i jest powtarzane w pętli
edycja–budowa–test. Pierwszy krok przed zmianą linkera: zmierz, ile trwa link (`ninja -d stats`
albo czas ostatniego kroku), zamiast zakładać.

### Włączenie

```bash
cmake -B build -G Ninja -DCMAKE_LINKER_TYPE=MOLD          # CMake ≥ 3.29 (na serwerze 4.2.3), sprawdzone
c++ … -fuse-ld=mold                                        # ręcznie lub w Makefile
RUSTFLAGS="-C link-arg=-fuse-ld=mold" cargo build          # Rust, sprawdzone
mold -run cargo build --release                            # podmiana linkera dla całego polecenia, sprawdzone
readelf -p .comment build/program | grep mold              # dowód, że linkował mold
```

Ograniczenia: tylko ELF (Linux); do budowy pod Windows/macOS (cargo-xwin, zig) zostaje
domyślny linker celu. Po zmianie linkera uruchom testy — różnice w kolejności inicjalizacji
obiektów globalnych C++ potrafią ujawnić ukryty błąd (to błąd kodu, nie mold).

## 5. Łączny przepis: szybka i sprawdzalna budowa C++

1. `CCACHE_DIR`, `CCACHE_BASEDIR`, `CCACHE_NOHASHDIR=1` w skrypcie budowy (sekcja 3).
2. `cmake -G Ninja -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCMAKE_LINKER_TYPE=MOLD
   -DCMAKE_EXPORT_COMPILE_COMMANDS=ON` (ostatnie dla clang-tidy, skill `clang-narzedzia`).
3. `cmake --build build -j8`, potem `ctest --test-dir build --output-on-failure`.
4. `doxygen Doxyfile` z `FAIL_ON_WARNINGS` jako krok bramki (sekcja 2).
5. Raport: czas budowy zimnej i ciepłej, trafienia ccache (`ccache -s`), liczba ostrzeżeń
   doxygen = 0.

Wzorzec CMake z automatycznym wykryciem ccache/mold i odpowiedniki dla Meson i Makefile:
`references/integracja-systemy-budowy.md`.

## 6. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| doxygen kod 0, a funkcje bez opisu | brak `WARN_IF_UNDOCUMENTED`/`WARN_NO_PARAMDOC`, albo `EXTRACT_ALL=YES` | ustawienia z sekcji 2 |
| katalog `latex/` z tysiącami plików | `GENERATE_LATEX` domyślnie YES | `GENERATE_LATEX = NO` |
| `argument 'x' of command @param is not found` | opis nie nadąża za zmianą sygnatury | popraw `\param`; to realny błąd dokumentacji |
| ccache 0% trafień w CI lub innym katalogu | `-g` + ścieżka w skrócie | `CCACHE_BASEDIR` + `CCACHE_NOHASHDIR=1` |
| ccache trafia „Preprocessed”, nie „Direct” | `__DATE__`/`__TIME__`, zmienne nagłówki generowane | usuń makra czasu, generuj nagłówki deterministycznie |
| pamięć ccache rośnie bez końca | limit nie ustawiony we własnym `CCACHE_DIR` (5 GB) | `ccache -M 2G`; `ccache -C` czyści |
| `cannot find 'ld'` przy `-fuse-ld=gold` | gold nie jest zainstalowany | `-fuse-ld=mold` albo `lld` |
| `rr needs /proc/sys/kernel/perf_event_paranoid <= 3, but it is 4` | ustawienie jądra serwera | decyzja właściciela; do tego czasu gdb i sanitizery |

## 7. Łączenie z innymi programami

- `cmake` — generator Ninja i zmienne `CMAKE_*_LAUNCHER`, `CMAKE_LINKER_TYPE`.
- `clang`, `clang-narzedzia` — sanitizery, clang-tidy, clang-format na tym samym `compile_commands.json`.
- `pokrycie-testami-c-cpp` — pokrycie testami (ccache nie przeszkadza; flagi pokrycia dają osobne wpisy).
- `debugery-natywne`, `debugowanie` — gdb i lldb zamiast rr.
- `cargo-narzedzia-jakosci`, `cargo-kompilacja-krzyzowa` — Rust; mold przez `RUSTFLAGS` lub `mold -run`.

Sprzątanie po próbach: `rm -r "$TMPDIR/ccache-projekt" build` (kosz). Licencje: doxygen GPL-2.0
(wygenerowana dokumentacja należy do autora kodu), ccache GPL-3.0, mold MIT.
