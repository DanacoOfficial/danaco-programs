---
skill: wasm-opt
danaco-id: danaco-id-0911
program: wasm-opt
plik: references/przepustki-i-narzedzia.md
temat: "Przepustki Binaryen, asyncify oraz wasm-metadce, wasm-ctor-eval, wasm-split, wasm-merge, wasm2js"
---
# Przepustki i narzędzia pakietu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy poziomy `-O` nie wystarczają: moduł ma wstrzymywać wykonanie (asyncify),
trzeba usunąć martwy kod z uwzględnieniem eksportów, wyliczyć stałe przy budowie albo podzielić moduł.

## Poziomy i przepustki

- `-O1`…`-O4`: rosnąca agresywność, `-Os` i `-Oz` kosztem czasu wykonania zmniejszają rozmiar.
- `--converge` powtarza przepustki do braku zmian; zwykle zysk poniżej procenta, kilkukrotnie dłuższa praca.
- Pojedyncze przepustki: `--dce` (martwy kod), `--duplicate-function-elimination`, `--inlining-optimizing`,
  `--flatten`. Lista: `wasm-opt --help`.
- `--print-call-graph`, `--print` i `--metrics` pokazują stan bez zapisu.
- Cechy: moduł z sekcją cech jest czytany poprawnie; przy ręcznych tekstach użyj `-all` albo `--enable-…`.

## Asyncify

`wasm-opt --asyncify -O3 x.wasm -o x.async.wasm` przekształca moduł tak, by host mógł zatrzymać i
wznowić wykonanie (synchroniczny kod C wywołujący asynchroniczne API przeglądarki). Rozmiar rośnie o
dziesiątki procent; ogranicz zakres listą `--pass-arg=asyncify-imports@env.nazwa`. Emscripten robi to
sam przy `-sASYNCIFY`, więc ręcznie stosuj tylko dla modułów spoza `emcc`.

## Narzędzia pakietu

| Polecenie | Zastosowanie |
|---|---|
| `wasm-dis x.wasm` / `wasm-as x.wast` | tekst Binaryen (S-wyrażenia) i z powrotem |
| `wasm-metadce graf.json x.wasm` | usuwa nieużywany kod względem grafu zależności host–moduł |
| `wasm-ctor-eval x.wasm --ctors=funkcja` | wylicza przy budowie inicjalizację globalną, skraca start |
| `wasm-split x.wasm --split-funcs=…` | dzieli moduł na część początkową i ładowaną później |
| `wasm-merge a.wasm A b.wasm B` | łączy moduły w jeden |
| `wasm-reduce` | zmniejsza przypadek testowy do minimum przy błędzie |
| `wasm2js x.wasm -o x.js` | moduł jako JavaScript dla środowisk bez WebAssembly |

## Weryfikacja po każdej przepustce

`wasm-validate` (wabt) i uruchomienie z tym samym wejściem: wynik musi być identyczny. Optymalizator
zachowuje semantykę, ale błędny graf w `wasm-metadce` usuwa funkcje używane przez hosta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-opt` · danaco-id-0911 · plik `references/przepustki-i-narzedzia.md`
