---
skill: wasm-objdump
danaco-id: danaco-id-0910
program: wasm-objdump
plik: references/pisanie-wat.md
temat: "Moduł pisany ręcznie jako tekst WAT: funkcje, pamięć, dane, testowanie w wasmtime"
---
# Pisanie WAT

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz mały moduł testowy bez kompilatora C albo edytujesz moduł po
`wasm2wat`.

## Szkielet

```wat
(module
  (memory (export "memory") 1)
  (data (i32.const 0) "Witaj\n")
  (func (export "suma") (param i32 i32) (result i32)
    local.get 0 local.get 1 i32.add))
```

- `(memory 1)` — jedna strona (64 KB); `(data (i32.const 0) "...")` wpisuje bajty od adresu 0.
- Eksport dodajesz inline `(func (export "nazwa") ...)`.
- Typy: `i32`, `i64`, `f32`, `f64`; operacje mają prefiks typu (`i32.add`, `f64.mul`).

## Budowa i uruchomienie

```bash
wat2wasm moduł.wat -o moduł.wasm
wasm-validate moduł.wasm
wasmtime run --invoke suma moduł.wasm 2 3
```

`wasmtime` wypisuje ostrzeżenie, że `--invoke` z argumentami jest eksperymentalne; wynik jest poprawny.
Nazwa pliku z polskimi znakami działa, nazwy funkcji lepiej zapisywać ASCII.

## Rozszerzenia

Domyślnie włączone są podstawowe rozszerzenia. Starsze lub nowsze (`--enable-gc`,
`--enable-threads`, `--enable-function-references`) podajesz zarówno przy `wat2wasm`, jak i przy
`wasm-validate`; ten sam moduł z różnymi flagami walidacji daje różne wyniki.

## Odwrotny kierunek

`wasm2wat x.wasm --fold-exprs -o x.wat` składa wyrażenia w czytelną postać zagnieżdżoną;
`--generate-names` nadaje nazwy lokalnym. Po ręcznej edycji zawsze `wat2wasm` i `wasm-validate`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-objdump` · danaco-id-0910 · plik `references/pisanie-wat.md`
