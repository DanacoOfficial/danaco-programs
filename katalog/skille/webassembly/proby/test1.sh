#!/bin/bash
set -x
export PATH=/danaco-nexus/danaco-programs/bin:$PATH
cd ~/tmp/skille-proby/webassembly

cat > liczby.c << 'EOF'
#include <stdio.h>
#include <emscripten.h>

EMSCRIPTEN_KEEPALIVE
int czy_pierwsza(int n) {
    if (n < 2) return 0;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) return 0;
    }
    return 1;
}

EMSCRIPTEN_KEEPALIVE
int fibonacci(int n) {
    int a = 0, b = 1;
    for (int i = 0; i < n; i++) {
        int t = a + b;
        a = b;
        b = t;
    }
    return a;
}

int main(int argc, char **argv) {
    printf("Liczby pierwsze do 30: ");
    for (int i = 2; i <= 30; i++) if (czy_pierwsza(i)) printf("%d ", i);
    printf("\n");
    printf("Fibonacci(15) = %d\n", fibonacci(15));
    return 0;
}
EOF

echo "== 1. kompilacja bez optymalizacji =="
time emcc liczby.c -O0 -s WASM=1 -s STANDALONE_WASM -o liczby-o0.wasm --no-entry \
  -s EXPORTED_FUNCTIONS=_czy_pierwsza,_fibonacci,_main 2>&1 | tail -20
ls -la liczby-o0.wasm

echo "== 2. kompilacja z optymalizacja emcc -O3 =="
time emcc liczby.c -O3 -s WASM=1 -s STANDALONE_WASM -o liczby-o3.wasm --no-entry \
  -s EXPORTED_FUNCTIONS=_czy_pierwsza,_fibonacci,_main 2>&1 | tail -20
ls -la liczby-o3.wasm

echo "== 3. kompilacja do JS+WASM (normalny tryb przegladarkowy/node) =="
time emcc liczby.c -O2 -o liczby.js 2>&1 | tail -20
ls -la liczby.js liczby.wasm

echo "== 4. wasm-opt dodatkowa optymalizacja na wersji O0 =="
wasm-opt -O3 liczby-o0.wasm -o liczby-o0-wasmopt.wasm
ls -la liczby-o0.wasm liczby-o0-wasmopt.wasm

echo "== 5. wasm-objdump -h (naglowki sekcji) =="
wasm-objdump -h liczby-o3.wasm

echo "== 6. wasm-objdump -x (pelne info: importy/eksporty) =="
wasm-objdump -x liczby-o3.wasm 2>&1 | head -40

echo "== 7. wasm2wat - tekstowa reprezentacja (fragment) =="
wasm2wat liczby-o3.wasm -o liczby-o3.wat
wc -l liczby-o3.wat
head -20 liczby-o3.wat

echo "== 8. uruchomienie przez wasmtime (modul standalone z main) =="
wasmtime run liczby-o3.wasm

echo "== 9. wasmtime z limitem fuel (przerwanie po wyczerpaniu 'paliwa' wykonania) =="
wasmtime run --fuel 100000 liczby-o3.wasm 2>&1

echo "== 10. wasmtime wywolanie konkretnej funkcji eksportowanej z argumentem =="
wasmtime run --invoke fibonacci liczby-o3.wasm 10 2>&1

echo "== 11. rozmiary porownanie =="
ls -la liczby-o0.wasm liczby-o0-wasmopt.wasm liczby-o3.wasm

echo "== 12. wasm-objdump -d (disasemblacja jednej funkcji) =="
wasm-objdump -d liczby-o3.wasm 2>&1 | head -30

echo "OK"
