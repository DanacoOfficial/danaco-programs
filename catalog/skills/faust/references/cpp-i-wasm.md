---
skill: faust
danaco-id: danaco-id-0495
program: faust
plik: references/cpp-i-wasm.md
temat: "Kod Fausta we własnym programie C++ i Rust oraz moduł WebAssembly w Node i AudioWorklet"
---

# Faust w C++, Rust i WebAssembly

## Kiedy czytać ten plik

Gdy efekt ma działać wewnątrz własnej aplikacji, wtyczki albo serwera (klasa C++, struktura Rust)
albo na stronie WWW (WebAssembly w AudioWorklet), a nie jako program przetwarzający pliki.

## Klasa C++

```bash
faust -lang cpp -cn Filtr -scn dsp filtr.dsp -o filtr.h
```

`-cn` nadaje nazwę klasie (kilka efektów w jednym programie), `-scn dsp` — klasę bazową
z `<faust/dsp/dsp.h>`. Użycie: `Filtr f; f.init(48000); MapUI ui; f.buildUserInterface(&ui);
ui.setParamValue("/filtr/czestotliwosc", 300); f.compute(n, wejscia, wyjscia);` — nagłówki
`<faust/gui/MapUI.h>` i `<faust/gui/meta.h>`, adres parametru z `faust -json`. `compute` przyjmuje
bloki dowolnej długości; we wtyczce wywołuj go w wywołaniu zwrotnym hosta. Próba: sinus 5 kHz przez
filtr 300 Hz dał RMS 0,0024 (−49 dB), tak samo jak WASM. Samodzielny przykład z `main()`:
`faust -i -a minimal.cpp filtr.dsp -o pelny.cpp` (`-i` wkleja nagłówki architektury).

Rust: `faust -lang rust filtr.dsp -o filtr.rs` — struktura z metodami `init`, `compute`, `set_param`.

## Moduł WebAssembly

```bash
faust -lang wasm filtr.dsp -o filtr.wasm       # obok powstaje filtr.json
```

`filtr.json` podaje `inputs`, `outputs`, `size` struktury dsp i parametry z `index` (przesunięcie
w pamięci). Moduł importuje tylko potrzebne funkcje matematyczne z `env` (`_powf`, `_tanf`…;
lista: `WebAssembly.Module.imports`) i eksportuje `init`, `compute`, `setParamValue`,
`getParamValue`, `memory`. Układ pamięci użyty w `scripts/wasm-rms.mjs`: struktura dsp od adresu 0,
za nią tablica wskaźników kanałów (wejścia, potem wyjścia), za nią bufory `float32`.

W przeglądarce ten sam kod działa w `AudioWorkletProcessor`: `process(inputs, outputs)` kopiuje
bloki 128 próbek do i z pamięci WASM i woła `compute(0, 128, wej, wyj)`. Test w Chromium — `playwright`.

## Skrypty faust2*

`faust2sndfile` (`cannot find -lmp3lame`), `faust2lv2` (`faust include files not found`),
`faust2ladspa` (brak nagłówka LADSPA) i `faust2wasm` (`failed to execute process`) nie działają
na serwerze. Zamienniki: program na plikach (`SKILL.md`, przepis 2), klasa C++ i WASM powyżej;
gotowe wtyczki LV2 — `lv2apply`. `faust2plot` działa tylko dla programów bez wejść
(`./sinus -n 6` wypisuje wartości próbek w składni Octave).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `faust` · danaco-id-0495 · plik `references/cpp-i-wasm.md`
