---
skill: wasm-opt
danaco-id: danaco-id-0911
program: wasm-opt
plik: references/pomiar-zysku.md
temat: "Pomiar zysku optymalizacji modułu WASM: rozmiar surowy i po gzip, wybór poziomu"
---
# Pomiar zysku

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba uzasadnić wybór poziomu optymalizacji albo podać liczby w raporcie.

## Co mierzyć

1. Rozmiar surowy: `stat -c %s x.wasm`.
2. Rozmiar po kompresji: `gzip -9 -c x.wasm | wc -c` (strona dostarcza moduł skompresowany, więc ta liczba decyduje o czasie ładowania).
3. Czas wykonania: `hyperfine` na `wasmtime run x.wasm` albo test w Node dla modułów przeglądarkowych.
4. Poprawność: porównanie wyjścia z wersją sprzed optymalizacji.

## Typowe wyniki (pomiar 10.10.2026, program z `printf` i pętlą)

| Wariant | Rozmiar |
|---|---|
| `emcc -O0` | 14 655 B |
| `emcc -O0` + `wasm-opt -O3` | 13 082 B |
| `emcc -O3` | 6 682 B |
| `emcc -O3` + `wasm-opt -Oz --strip-debug` | 6 631 B |
| `emcc -O3 --no-entry`, jedna funkcja | 354 B |

Wniosek: kompilator daje więcej niż optymalizator po fakcie; największy skok to usunięcie stdio z
modułu bibliotecznego. `wasm-opt` po `emcc -O3` zmniejsza o kilka procent.

## Wybór poziomu

- Strona z ładowaniem przez sieć: `-Oz` i kompresja Brotli lub gzip serwera.
- Obliczenia w pętli: `-O3`, porównaj czas z `-Os`.
- Brak pewności: zmierz oba i wybierz mniejszy, jeśli czas różni się o mniej niż 5 procent.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wasm-opt` · danaco-id-0911 · plik `references/pomiar-zysku.md`
