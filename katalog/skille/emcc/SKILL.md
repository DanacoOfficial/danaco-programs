---
name: emcc
description: "Emscripten 3.1.69: kompiluje C i C++ do WebAssembly (samodzielny moduł WASI albo para .js i .wasm dla Node i przeglądarki), eksportuje wybrane funkcje, buduje porty zlib i SDL2. Używaj zawsze, gdy kod C lub C++ ma działać na stronie WWW, w Node albo w wasmtime, gdy trzeba zrobić bibliotekę WASM do wywołania z JavaScriptu, albo gdy wynik WASM różni się od natywnego. Rust, optymalizacja gotowego .wasm i uruchamianie modułów to osobne programy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0700
  program: emcc
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.1.69"
---

# emcc

Kompilator Emscripten 3.1.69 (clang 21 pod spodem) zamienia C i C++ na WebAssembly. Ten plik podaje
decyzje, które agent musi podjąć przed pierwszym wywołaniem, bo zły wybór trybu daje moduł, którego nie
da się uruchomić tam, gdzie miał działać.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `emcc` i `em++` → nakładka w `/danaco-nexus/danaco-programs/bin`, własny Node 24 z SDK |
| wersja | Emscripten 3.1.69, kompilacja małego pliku 2–3 s |
| pamięć bibliotek | zamrożona (`FROZEN_CACHE`) w katalogu programu: porty zlib, SDL2 i wariant `-flto` są gotowe |
| brakujący wariant | nakładka powtarza polecenie z `EM_CACHE=$DANACO_KONTO/emscripten-cache` (np. `-sMEMORY64`, kilka sekund) |
| pozostałe polecenia pakietu | `emcmake`, `emmake`, `emconfigure`, `emar`, `embuilder`, `emrun`, `emsize`, `emstrip` |

## Wybór trybu wyjścia

| Cel | Wywołanie | Wynik | Uruchamiasz przez |
|---|---|---|---|
| strona WWW albo Node | `emcc x.c -O2 -o x.js` | `x.js` + `x.wasm` (kopiuj razem) | `node x.js`, w przeglądarce przez HTTP |
| program WASI | `emcc x.c -O3 -sSTANDALONE_WASM -o x.wasm` | sam `x.wasm` | `wasmtime run x.wasm` |
| biblioteka funkcji | `emcc x.c -O3 -sSTANDALONE_WASM --no-entry -sEXPORTED_FUNCTIONS=_f1,_f2 -o x.wasm` | mały moduł bez stdio | `wasmtime run --invoke f1 x.wasm 10`, JS hosta |
| strona z gotowym HTML | `emcc x.c -o x.html` | `x.html` + `x.js` + `x.wasm` | serwer HTTP |

Moduł z trybu przeglądarkowego importuje funkcje z `env` (np. `_emscripten_memcpy_js`), więc
`wasmtime` odmawia jego startu: `unknown import: env::...`. Dopisanie `-o x.js` po wcześniejszym
`-o x.wasm` dla tej samej nazwy nadpisuje plik `.wasm` modułem przeglądarkowym — nazywaj warianty osobno.

## Przepisy

### Moduł WASI z funkcją i argumentem

```bash przepis
cat > l.c <<'EOF'
#include <stdio.h>
int fib(int n){int a=0,b=1;for(int i=0;i<n;i++){int t=a+b;a=b;b=t;}return a;}
int main(int c,char**v){printf("fib(15)=%d\n",fib(15));return 0;}
EOF
emcc l.c -O3 -sSTANDALONE_WASM -o l.wasm 2>/dev/null
wasmtime run l.wasm
# oczekiwane: fib(15)=610
```

### Biblioteka z jedną funkcją eksportowaną

```bash przepis
cat > b.c <<'EOF'
int kwadrat(int n){return n*n;}
EOF
emcc b.c -O3 -sSTANDALONE_WASM --no-entry -sEXPORTED_FUNCTIONS=_kwadrat -o b.wasm 2>/dev/null
wasm-objdump -x b.wasm | grep -c '"kwadrat"'
wasmtime run --invoke kwadrat b.wasm 12 2>/dev/null
# oczekiwane: 144
```

Nazwa w `EXPORTED_FUNCTIONS` ma podkreślnik (`_kwadrat`), nazwa w module i w `--invoke` go nie ma.

### Tryb przeglądarkowy sprawdzony w Node

```bash przepis
cat > j.c <<'EOF'
#include <stdio.h>
int main(void){printf("wasm ok\n");return 0;}
EOF
emcc j.c -O2 -o j.js 2>/dev/null
ls j.js j.wasm
node j.js
# oczekiwane: wasm ok
```

### Typy o stałej szerokości zamiast `long`

```bash przepis
cat > t.c <<'EOF'
#include <stdio.h>
#include <stdint.h>
int main(void){printf("long=%zu int64=%zu ptr=%zu\n",sizeof(long),sizeof(int64_t),sizeof(void*));return 0;}
EOF
emcc t.c -O2 -sSTANDALONE_WASM -o t.wasm 2>/dev/null
wasmtime run t.wasm
# oczekiwane: long=4 int64=8 ptr=4
```

W wasm32 `long` ma 4 bajty (natywnie 8): kod z `unsigned long` liczący duże wartości daje cichy,
inny wynik. Zamień na `uint64_t` i porównaj wynik z natywnym (`scripts/porownaj-z-natywnym.sh`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `symbol exported via --export not found: main` | `--no-entry` razem z `_main` w eksportach | w bibliotece nie eksportuj `_main` |
| `FROZEN_CACHE is set, but cache file is missing` | wariant biblioteki spoza zamrożonej pamięci | nakładka sama powtórzy z pamięcią konta; własna `EM_CACHE` poza programami też działa |
| `fopen` zwraca NULL w `wasmtime` mimo `--dir` | warstwa plików Emscriptena to pamięć modułu, nie preopen WASI | dane przez stdin i argumenty, pliki obsługuje host |
| wynik inny niż natywny | `long` 32-bitowy, `size_t` 32-bitowy | typy z `<stdint.h>` |
| wasm nie ładuje się z `file://` | przeglądarka wymaga HTTP | `python3 -m http.server` w katalogu wyniku |
| `emcc` na `-sMEMORY64` | wariant spoza zamrożonej pamięci | czekaj kilka sekund na budowę w pamięci konta |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/eksport-i-hosty.md` | wywołanie funkcji z JavaScriptu, `cwrap`, `MODULARIZE`, pamięć, przekazywanie napisów i tablic |
| `references/przenosnosc-c.md` | kod C/C++ z projektu natywnego trafia do WASM: typy, wątki, pliki, sockety, czas |
| `references/cmake-i-pakiety.md` | `emcmake`, `emmake`, `emconfigure`, `emar`, porty zlib i SDL2, `EM_CACHE` |
| `scripts/porownaj-z-natywnym.sh` | wynik WASM ma być identyczny z natywnym; skrypt kompiluje oba i porównuje |
| `assets/biblioteka.c` | wzór modułu bibliotecznego z funkcjami na liczbach, napisach i tablicach |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `emcc` · danaco-id-0700 · plik `SKILL.md`
