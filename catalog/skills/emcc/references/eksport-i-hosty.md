---
skill: emcc
danaco-id: danaco-id-0700
program: emcc
plik: references/eksport-i-hosty.md
temat: "Wywoływanie modułu z JavaScriptu i innych hostów: eksporty, cwrap, napisy, tablice, MODULARIZE"
---
# Eksport i hosty

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy moduł ma być wywoływany z JavaScriptu (Node, strona WWW), gdy funkcje
przyjmują napisy albo tablice, albo gdy wynik ma być modułem ES do bundlera.

## Funkcje eksportowane

- `EMSCRIPTEN_KEEPALIVE` przed definicją (nagłówek `<emscripten.h>`) eksportuje funkcję bez listy w wierszu polecenia.
- `-sEXPORTED_FUNCTIONS=_f1,_f2` — nazwy C z podkreślnikiem; `_malloc` i `_free` dopisz, gdy host przekazuje bufory.
- `-sEXPORTED_RUNTIME_METHODS=cwrap,ccall,UTF8ToString,stringToUTF8,HEAPU8` — pomocniki JavaScript; w 3.1.69 bez tej listy
  `Module.cwrap` nie istnieje.
- W module `.wasm` nazwa nie ma podkreślnika: `wasm-objdump -x x.wasm` pokazuje `"kwadrat"`.

## Napisy i tablice

Liczby całkowite i zmiennoprzecinkowe przechodzą bezpośrednio. Napis i tablica to wskaźnik w pamięci
modułu: host alokuje `_malloc`, kopiuje dane do `HEAPU8`, wywołuje funkcję i zwalnia `_free`. Wzór
funkcji bibliotecznej z trzema rodzajami argumentów: `assets/biblioteka.c`.

Przykład w Node po `emcc biblioteka.c -O2 -sEXPORTED_RUNTIME_METHODS=cwrap,UTF8ToString -sMODULARIZE -sEXPORT_NAME=Biblioteka -o biblioteka.js`:

```js
const Biblioteka = require('./biblioteka.js');
Biblioteka().then((m) => {
  const dlugosc = m.cwrap('dlugosc_napisu', 'number', ['string']);
  console.log(dlugosc('zażółć'));
});
```

`cwrap` z typem `'string'` sam alokuje i zwalnia bufor; długość liczona w bajtach UTF-8, nie w znakach.

## Tryby wyjścia JavaScript

| Flaga | Skutek |
|---|---|
| `-sMODULARIZE -sEXPORT_NAME=Nazwa` | `require` zwraca fabrykę zwracającą obietnicę |
| `-sEXPORT_ES6` | moduł ES (`import Nazwa from './x.js'`), potrzebny dla bundlerów |
| `-sENVIRONMENT=web` albo `node` | wycina kod drugiego środowiska, zmniejsza `.js` |
| `-sALLOW_MEMORY_GROWTH` | pamięć rośnie ponad domyślne 16 MB; bez niej `malloc` zwraca 0 |
| `-sINITIAL_MEMORY=64MB` | start z dużym buforem, gdy dane są duże |
| `-sSINGLE_FILE` | `.wasm` wbudowany w `.js` jako base64 (jeden plik do wdrożenia) |

## Wywołanie bez JavaScriptu

`wasmtime run --invoke funkcja x.wasm 12` działa tylko dla modułu `STANDALONE_WASM` i funkcji na liczbach.
Napisy i tablice wymagają hosta, który zarządza pamięcią modułu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `emcc` · danaco-id-0700 · plik `references/eksport-i-hosty.md`
