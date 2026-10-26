---
skill: ninja
danaco-id: danaco-id-0796
program: ninja
plik: references/skladnia-i-podnarzedzia.md
temat: "Składnia build.ninja, podnarzędzia -t, zmienne reguł, pule, rspfile, jobserver i komunikaty błędów"
---

# Składnia build.ninja i podnarzędzia

## Kiedy czytać ten plik

Gdy piszesz albo generujesz `build.ninja` ręcznie (skrypt, własny generator), gdy trzeba użyć
podnarzędzia `-t` innego niż w `SKILL.md`, albo gdy komunikat błędu Ninja jest niejasny.

## Składnia w pigułce

```ninja
ninja_required_version = 1.10        # sprawdzane przy parsowaniu
builddir = build                     # tu trafiają .ninja_log i .ninja_deps
cflags = -O2 -Wall                   # zmienna najwyższego poziomu

rule cc                              # wcięcie = zmienne reguły; pusta linia kończy blok
  command = cc $cflags -MD -MF $out.d -c $in -o $out
  depfile = $out.d
  deps = gcc                         # depfile trafia do .ninja_deps (MSVC: deps = msvc)
  description = CC $out

build wyj.o | wyj.map: cc wej.c | ukryte.h || generowany.h |@ walidacja
#     jawne | niejawne wyjścia : reguła jawne | niejawne || tylko kolejność |@ walidacje
build all: phony program             # alias
default program                      # cel domyślny
include wspolne.ninja                # ten sam zakres zmiennych
subninja modul/build.ninja           # nowy zakres zmiennych
```

`$$` w poleceniu to dosłowny `$`; `$in` i `$out` to listy plików rozdzielone spacją.

## Zmienne reguł

| Zmienna | Znaczenie |
|---|---|
| `restat = 1` | po wykonaniu sprawdź, czy wynik naprawdę się zmienił; gdy nie — zależne kroki zostają |
| `generator = 1` | reguła regenerująca `build.ninja`; zmiana jej polecenia nie wymusza przebudowy, `-t clean` jej nie czyści bez `-g` |
| `pool = nazwa` | ograniczenie liczby jednoczesnych kroków (`pool nazwa` z `depth = N`); wbudowana `console` daje dostęp do terminala |
| `rspfile`, `rspfile_content` | lista argumentów w pliku odpowiedzi — omija limit długości linii poleceń |
| `dyndep` | zależności odkrywane w czasie budowy (moduły Fortranu, C++20) — zwykle generuje je CMake |

Pule w CMake: `set_property(GLOBAL PROPERTY JOB_POOLS link=2)` i `CMAKE_JOB_POOL_LINK=link` —
szeregowe linkowanie dużych programów C++ chroni pamięć.

## Podnarzędzia `-t`

| Narzędzie | Do czego |
|---|---|
| `targets [depth N\|rule R\|all]` | lista celów |
| `rules [-d]` | reguły (z opisami) |
| `query plik` | wejścia i wyjścia pliku |
| `inputs [-d] cel` | wszystkie wejścia celu |
| `multi-inputs cel…` | pary cel→wejście |
| `commands [-s] cel` | polecenia potrzebne do celu (`-s` tylko ostatnie) — gotowy skrypt odtworzenia |
| `deps [plik]` | zależności z `.ninja_deps` |
| `missingdeps` | cele zależne od plików generowanych bez zależności od generatora |
| `graph [cel]` | graf w formacie DOT (`\| dot -Tsvg`) |
| `compdb [reguły]`, `compdb-targets cel` | `compile_commands.json`; `-x` rozwija `@plik.rsp` |
| `clean [-g\|-r reguła]`, `cleandead` | usuwanie wyników |
| `recompact`, `restat` | porządkowanie `.ninja_log` i `.ninja_deps` |
| `browse` | przeglądarka grafu (serwer HTTP na porcie 8000) — na serwerze używaj `graph` |

## Jobserver

Ninja 1.13 jest klientem jobservera GNU Make w stylu FIFO (domyślny w make 4.4.1): wywołany jako
`+ninja` bez `-j` w przepisie Makefile nie przekracza wspólnej puli `make -jN`. Jawne `-j N` wyłącza
jobserver. Styl `--jobserver-style=pipe` jest ignorowany z ostrzeżeniem
`Ignoring jobserver: Pipe-based protocol is not supported!`.

## Zmienna NINJA_STATUS

Format paska postępu; domyślnie `"[%f/%t] "`. Pola: `%f` ukończone, `%t` wszystkie, `%p` procent,
`%r` biegnące, `%u` pozostałe, `%e` sekundy, `%E` przewidywany koniec, `%w`/`%W` w formacie `mm:ss`.

## Komunikaty błędów

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `loading 'build.ninja': No such file or directory` | katalog nieskonfigurowany albo zły `-C` | `cmake -S . -B "$B" -G Ninja` albo `meson setup`, potem `ninja -C "$B"` |
| `build.ninja:9: unexpected indent` | pusta linia w bloku `rule` albo wcięcie poza blokiem | usuń pustą linię |
| `multiple rules generate a.txt` | dwa kroki z tym samym wynikiem | jeden krok na wynik |
| `dependency cycle: a -> b -> a` | cykl zależności | usuń krawędź, sprawdź `-t query` |
| `'x', needed by 'y', missing and no known rule to make it` | brak źródła albo reguły dla pliku generowanego | przywróć plik albo dodaj krok |
| `unknown target 'kalk:Release'` | Multi-Config bez `CMAKE_CROSS_CONFIGS=all` | `-f build-Release.ninja kalk` |
| `manifest 'build.ninja' still dirty after 100 tries` | skopiowany katalog budowy CMake | skonfiguruj od nowa |
| `FAILED: [code=1] …`, `build stopped: subcommand failed` | błąd polecenia (kompilatora) | czytaj tekst pod `FAILED`, wszystkie błędy: `-k 0` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ninja` · danaco-id-0796 · plik `references/skladnia-i-podnarzedzia.md`
