---
skill: wasm-objdump
danaco-id: danaco-id-0910
program: wasm-objdump
plik: references/odczyt-modulu.md
temat: "Odczyt cudzego modułu WASM: sekcje, typy, importy, eksporty, pamięć i rozmiary"
---
# Odczyt modułu WASM

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dostajesz gotowy `.wasm` i musisz ustalić, co robi, czego wymaga od hosta,
co eksportuje i dlaczego jest duży.

## Kolejność badania

1. `wasm-validate x.wasm` — czy plik jest poprawny.
2. `wasm-objdump -h x.wasm` — sekcje i ich rozmiary w bajtach; sekcja `Code` dominuje w kodzie, `Data` w modułach z tekstami.
3. `wasm-objdump -x -j Import x.wasm` — czego moduł wymaga od hosta.
4. `wasm-objdump -x -j Export x.wasm` — co oferuje.
5. `wasm-objdump -x -j Memory x.wasm` oraz `-j Global` — limit pamięci (strony po 64 KB) i wskaźnik stosu.
6. `wasm2wat x.wasm -o x.wat` — czytanie logiki wybranej funkcji.

## Co mówią importy

| Przestrzeń | Znaczenie | Host |
|---|---|---|
| `wasi_snapshot_preview1.*` | system WASI (stdout, argumenty, czas) | `wasmtime`, Node z WASI |
| `env.*` | funkcje dostarczone przez JavaScript Emscriptena | plik `.js` obok modułu |
| `wbg.*` | wiązania wasm-bindgen | plik `.js` generowany przez wasm-bindgen |
| inne | własny interfejs aplikacji | kod hosta aplikacji |

Moduł zbudowany `emcc x.c -o x.js` importuje `env._emscripten_memcpy_js`; ten sam kod z
`-sSTANDALONE_WASM` ma wyłącznie importy WASI i działa w `wasmtime`.

## Typowe eksporty

`memory` (pamięć współdzielona z hostem), `__indirect_function_table`, `_initialize` (moduł
biblioteczny wymaga wywołania przed użyciem funkcji) albo `_start` (program z `main`).
Eksporty `_emscripten_stack_restore` i `emscripten_stack_get_current` w module bibliotecznym to
pomocniki stosu, nie funkcje użytkowe.

## Rozmiar

`wasm-objdump -h` pokazuje, która sekcja jest duża. Duża sekcja `Code` — `wasm-opt -Oz`; duża `Data` —
napisy i tablice w źródle; sekcja `name` i `.debug_*` — `wasm-strip` albo `wasm-opt --strip-debug`.
`wasm-stats x.wasm` liczy instrukcje, więc pokazuje, czy moduł używa SIMD albo pamięci masowej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-objdump` · danaco-id-0910 · plik `references/odczyt-modulu.md`
