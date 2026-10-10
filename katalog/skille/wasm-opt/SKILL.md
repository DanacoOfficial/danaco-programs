---
name: wasm-opt
description: "Binaryen 133: wasm-opt optymalizuje i zmniejsza gotowy moduł WebAssembly (-O3 szybkość, -Oz rozmiar), usuwa nazwy i dane debug, robi asyncify, a polecenia pakietu (wasm-dis, wasm-as, wasm-metadce, wasm-ctor-eval, wasm-split, wasm-merge, wasm2js) edytują moduły dalej. Używaj zawsze, gdy plik .wasm po emcc, Rust albo Go ma być mniejszy lub szybszy przed publikacją, gdy trzeba zmierzyć zysk optymalizacji albo zamienić moduł na asyncify."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0911
  program: wasm-opt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "133"
---

# wasm-opt

Optymalizator Binaryen 133 przetwarza gotowy `.wasm`. Zysk zależy od tego, jak moduł powstał, więc
ten plik uczy najpierw mierzyć, a dopiero potem wybierać poziom.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `wasm-opt` → `/danaco-nexus/danaco-programs/bin/wasm-opt`, wersja 133 |
| polecenia pakietu | `wasm-dis`, `wasm-as`, `wasm-metadce`, `wasm-ctor-eval`, `wasm-split`, `wasm-merge`, `wasm-reduce`, `wasm-shell`, `wasm2js` |
| zapis wyniku | tylko z `-o`; bez niego `warning: no output file specified, not emitting output` i brak pliku |

## Wybór poziomu

| Cel | Wywołanie |
|---|---|
| najmniejszy plik na stronę | `wasm-opt -Oz --strip-debug x.wasm -o x.min.wasm` |
| szybkość wykonania | `wasm-opt -O3 x.wasm -o x.opt.wasm` |
| rozmiar bez dużej straty szybkości | `wasm-opt -Os x.wasm -o x.opt.wasm` |
| powtarzaj do ustabilizowania | dodaj `--converge` |
| rozmiar tylko z usunięcia metadanych | `wasm-opt --strip-debug --strip-producers x.wasm -o x.wasm` |

Zawsze kompiluj w źródle z `-O3` (`emcc`) — optymalizacja na kodzie `-O0` daje mniej niż kompilator.
`wasm-opt` jest ostatnim krokiem przed publikacją. Zysk mierz `scripts/zysk-optymalizacji.sh`.

## Przepisy

### Zysk na module po emcc

```bash przepis
cat > l.c <<'EOF'
#include <stdio.h>
int fib(int n){int a=0,b=1;for(int i=0;i<n;i++){int t=a+b;a=b;b=t;}return a;}
int main(void){printf("fib=%d\n",fib(15));return 0;}
EOF
emcc l.c -O0 -sSTANDALONE_WASM -o l0.wasm 2>/dev/null
wasm-opt -Oz --strip-debug l0.wasm -o lz.wasm
test "$(stat -c %s lz.wasm)" -lt "$(stat -c %s l0.wasm)" && echo mniejszy
wasmtime run lz.wasm
# oczekiwane: mniejszy
# oczekiwane: fib=610
```

### Sucha próba bez zapisu

```bash przepis
cat > a.wat <<'EOF'
(module (func (export "f") (result i32) i32.const 1))
EOF
wat2wasm a.wat -o a.wasm
wasm-opt -O3 a.wasm 2>&1 | head -2
test ! -e a.min.wasm && echo brak pliku
# oczekiwane: no output file specified
# oczekiwane: brak pliku
```

### Metryki przed i po

```bash przepis
cat > m.wat <<'EOF'
(module (func $mart (result i32) i32.const 9) (func (export "g") (result i32) i32.const 3))
EOF
wat2wasm m.wat -o m.wasm
wasm-opt --metrics -O3 m.wasm -o m.out.wasm 2>&1 | grep -E '\[funcs\]'
wasm-objdump -x -j Function m.out.wasm | head -3
# oczekiwane: [funcs]
```

### Tekst z modułu przez wasm-dis

```bash przepis
cat > p.wat <<'EOF'
(module (func (export "id") (param i32) (result i32) local.get 0))
EOF
wat2wasm p.wat -o p.wasm
wasm-dis p.wasm | head -3
# oczekiwane: (module
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wynikowego | pominięte `-o` | zawsze `-o` |
| `wasm-opt` nie zmniejszył modułu | moduł już po `emcc -O3` albo bardzo mały | zysk zwykle kilka procent; duży zysk daje moduł bez stdio |
| błąd walidacji przy nowych instrukcjach | cecha spoza domyślnych | `-all` albo `--enable-simd`, `--enable-bulk-memory` |
| moduł po `-Oz` nie działa w `wasmtime` | moduł był przeglądarkowy (importy `env`) | uruchamiaj w hoście JavaScript |
| funkcja eksportowana zniknęła | `wasm-metadce` albo `--dce` bez grafu | podaj listę korzeni, sprawdź `wasm-objdump -x` |
| zmieniona kolejność nazw | `--strip-debug` usuwa sekcję `name` | zachowaj plik z nazwami do debugowania |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/przepustki-i-narzedzia.md` | wybór przepustek, asyncify, `wasm-metadce`, `wasm-ctor-eval`, `wasm-split`, `wasm2js` |
| `references/pomiar-zysku.md` | raportowanie zysku: rozmiar surowy i gzip, kiedy `-Oz`, kiedy `-O3` |
| `scripts/zysk-optymalizacji.sh` | porównanie poziomów na jednym module z walidacją wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-opt` · danaco-id-0911 · plik `SKILL.md`
