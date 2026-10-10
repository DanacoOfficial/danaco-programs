---
name: ccache
description: "Pamięć podręczna wyników kompilacji C i C++ (ccache 4.12.3) dla gcc i clang: powtórna budowa tego samego kodu kopiuje gotowe pliki .o zamiast kompilować, trafienia między katalogami budowy przez CCACHE_BASEDIR i CCACHE_NOHASHDIR, statystyki ccache -s i --print-stats, limit -M, integracja z CMake (CMAKE_C_COMPILER_LAUNCHER, CMAKE_CXX_COMPILER_LAUNCHER), Make (CC=\"ccache clang\") i Meson. Używaj zawsze, gdy powtórne budowy C/C++ trwają za długo (czyste katalogi, CI, przełączanie gałęzi, worktree), gdy ccache ma 0% trafień albo trzeba policzyć trafienia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0661
  program: ccache
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.12.3"
---

# ccache — pamięć podręczna kompilacji C i C++

ccache liczy skrót z kompilatora, flag, treści źródła i nagłówków. Gdy skrót jest w pamięci, kopiuje gotowy
plik obiektowy. Nie przyspiesza pierwszej budowy ani linkowania — tylko powtórne kompilacje tego samego.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ccache` → `/danaco-nexus/danaco-programs/bin/ccache`; `ccache version 4.12.3` |
| pamięć konta | `cache_dir = /danaco-nexus/danaco-cache/konta/<konto>/xdg/ccache`, `max_size = 500.0 MB` (z `~/.config/ccache/ccache.conf`) |
| własny `CCACHE_DIR` | bez pliku konfiguracji ma domyślny limit 5 GB — ustaw `ccache -M` |
| pomiar (projekt 401 plików C++) | zimna budowa 32,5 s, ciepła 0,44 s (401/401 trafień); 366 MB pamięci |

## Kiedy ccache, a kiedy co innego

| Problem | Rozwiązanie |
|---|---|
| powtórne budowy tego samego kodu | **ccache** |
| długie linkowanie | `mold` |
| pierwsza budowa za wolna | `-j`, mniej nagłówków w nagłówkach, prekompilowane nagłówki, `ninja` |
| Rust | przyrostowa kompilacja `cargo` |

## Włączenie

```bash
cmake -S . -B build -G Ninja -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
make CC="ccache clang" CXX="ccache clang++"
CC="ccache cc" meson setup build
```

Działa tylko, gdy kompilator jest wywoływany przez ccache — sprawdzaj `ccache -s` po budowie.

## Przepisy

### Trafienie przy powtórnej kompilacji

```bash przepis
export CCACHE_DIR="$PWD/pamiec"
printf 'int f(int x) { return x * 2; }\n' > a.c
ccache -z > /dev/null
ccache clang -c a.c -o a.o && ccache clang -c a.c -o a.o
ccache --print-stats | grep -E '^(direct_cache_hit|cache_miss)\b'
ccache -s | grep -E '^ +Hits:' | head -1
# oczekiwane: cache_miss	1
# oczekiwane: direct_cache_hit	1
# oczekiwane: Hits:               1 /   2 (50.00%)
```

`--print-stats` daje liczniki do skryptów; `ccache -z` zeruje je przed pomiarem jednej budowy.

### Trafienia między katalogami przy -g

```bash przepis
export CCACHE_DIR="$PWD/pamiec"
mkdir k1 k2 && printf 'int f(int x) { return x * 2; }\n' | tee k1/a.c > k2/a.c
(cd k1 && ccache clang -g -c a.c -o a.o) && (cd k2 && ccache clang -g -c a.c -o a.o)
ccache --print-stats | grep -E '^direct_cache_hit\b'
export CCACHE_DIR="$PWD/pamiec2" CCACHE_NOHASHDIR=1
(cd k1 && rm a.o && CCACHE_BASEDIR=$PWD ccache clang -g -c a.c -o a.o)
(cd k2 && rm a.o && CCACHE_BASEDIR=$PWD ccache clang -g -c a.c -o a.o)
ccache --print-stats | grep -E '^direct_cache_hit\b'
# oczekiwane: direct_cache_hit	0
# oczekiwane: direct_cache_hit	1
```

Z `-g` katalog roboczy trafia do informacji debug, więc wchodzi do skrótu — klony, katalogi CI i worktree
nie trafiają. `CCACHE_BASEDIR` (korzeń repozytorium) zamienia ścieżki na względne, a `CCACHE_NOHASHDIR=1`
wyłącza katalog ze skrótu. Cena: gdb potrzebuje wtedy `directory <korzeń>`.

### CMake z ccache

```bash przepis
# limit: 300
export CCACHE_DIR="$PWD/pamiec"
mkdir src && printf 'int main(void) { return 0; }\n' > src/main.c
printf 'cmake_minimum_required(VERSION 3.20)\nproject(p C)\nadd_executable(p src/main.c)\n' > CMakeLists.txt
cmake -S . -B build -G Ninja -DCMAKE_C_COMPILER_LAUNCHER=ccache > /dev/null
ccache -z > /dev/null && cmake --build build > /dev/null
rm -r build && cmake -S . -B build -G Ninja -DCMAKE_C_COMPILER_LAUNCHER=ccache > /dev/null && cmake --build build > /dev/null
ccache --print-stats | grep -E '^direct_cache_hit\b'
# oczekiwane: direct_cache_hit	1
```

### Limit i rozmiar pamięci

```bash przepis
export CCACHE_DIR="$PWD/pamiec"
ccache -M 2G > /dev/null
ccache -p | grep -E 'max_size'
ccache -s | grep -o 'Cache size (GB): [0-9.]* / 2.0'
# oczekiwane: max_size = 2.0 GB
# oczekiwane: Cache size (GB): 0.0 / 2.0
```

`-M` zapisuje limit w `ccache.conf` wskazanego katalogu. Jednostka w `-s` zależy od limitu: `GB` dla limitu ustawionego z `G`, `GiB` dla domyślnego. `ccache -C` czyści całą pamięć, `ccache -c` usuwa
nadmiar ponad limit.

## Diagnoza słabych trafień

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 0% trafień w innym katalogu | `-g` i ścieżka w skrócie | `CCACHE_BASEDIR` + `CCACHE_NOHASHDIR=1` |
| trafienia `Preprocessed` zamiast `Direct` | makra `__DATE__`, `__TIME__`, generowane nagłówki | usuń makra czasu, generuj deterministycznie |
| 0 wywołań w statystykach | kompilator nie idzie przez ccache | launcher w CMake albo `CC="ccache …"` |
| pudło po zmianie typu budowy | inne flagi (`Debug` kontra `RelWithDebInfo`) | zamierzone |
| pamięć rośnie | własny `CCACHE_DIR` z domyślnym 5 GB | `ccache -M` |

Powód pudła pojedynczej kompilacji: `CCACHE_DEBUG=1` zapisuje obok `.o` plik `*.ccache-log`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ccache` · danaco-id-0661 · plik `SKILL.md`
