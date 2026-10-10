---
skill: emcc
danaco-id: danaco-id-0700
program: emcc
plik: references/przenosnosc-c.md
temat: "Przenoszenie kodu C i C++ do wasm32: typy, wątki, pliki, sieć, czas, wydajność"
---
# Przenośność kodu C do WebAssembly

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy istniejący program lub biblioteka C/C++ ma zostać skompilowany do WASM albo
gdy wersja WASM zachowuje się inaczej niż natywna.

## Rozmiary typów

| Typ | x86_64 natywnie | wasm32 |
|---|---|---|
| `int` | 4 | 4 |
| `long` | 8 | 4 |
| `long long`, `int64_t` | 8 | 8 |
| `size_t`, wskaźnik | 8 | 4 |

`unsigned long n; n = 3*n+1` w pętli Collatza daje w WASM przepełnienie bez ostrzeżenia. Skutek zmierzony
10.10.2026 na typowym kodzie: inny wynik końcowy przy zerowym kodzie błędu. Naprawa: `uint64_t`, a w
formatach `printf` makra `PRIu64` z `<inttypes.h>`. Wskaźników nie zapisuj w `long`.

## Funkcje systemowe

| Funkcja | W trybie `STANDALONE_WASM` | Obejście |
|---|---|---|
| `fopen` na pliku hosta | zwraca NULL także z `wasmtime --dir` | dane przez stdin, argumenty, wbudowane w moduł |
| `getenv` | puste, dopóki host nie poda `--env KLUCZ=WARTOŚĆ` | przekaż zmienne jawnie |
| `time`, `clock_gettime` | działają (WASI) | — |
| `pthread_create` | wymaga `-pthread` i hosta z wątkami | przy braku hosta pętla sekwencyjna |
| `socket`, `fork`, `system` | brak | host po stronie JS albo przepisanie kodu |

## Wydajność

Pomiar 10.10.2026 (pętla całkowitoliczbowa, `-O3`): natywnie gcc 0,35 s, `wasmtime run` 0,43 s, Node z
`-o x.js` 0,47 s, czyli WASM jest ok. 1,2 razy wolniejszy. Rozmiar: `-O3` zmniejsza moduł o połowę
względem `-O0`; największy zysk (ok. 15 razy) daje moduł biblioteczny bez `printf` i stdio. `-flto` jest
w zamrożonej pamięci bibliotek i działa od razu.

## Kolejność przy przenoszeniu

1. Skompiluj natywnie z `-Wall -Wconversion` i usuń ostrzeżenia o typach.
2. Zbuduj do `STANDALONE_WASM` i uruchom z tymi samymi danymi: `scripts/porownaj-z-natywnym.sh`.
3. Dopiero potem dobieraj tryb wyjścia, eksporty i optymalizację (`wasm-opt`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `emcc` · danaco-id-0700 · plik `references/przenosnosc-c.md`
