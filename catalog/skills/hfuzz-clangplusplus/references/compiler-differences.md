---
skill: hfuzz-clangplusplus
danaco-id: danaco-id-1019
program: hfuzz-clang++
plik: references/compiler-differences.md
temat: "Różnice clang++ i drugiego kompilatora w fuzzingu honggfuzz i wybór nakładki"
---

# Różnice kompilatorów

## Kiedy czytać ten plik

Gdy wybierasz kompilator do celu albo kod buduje się tylko jednym z nich.

## hfuzz-clang++ w praktyce

- **Instrumentacja:** clang++ dodaje pokrycie z porównaniami (trace-cmp); w próbie na celu próbnym awaria za warunkiem w czterech krokach znaleziona w 1 do 2 s.
- **Sanitizery:** `address`, `undefined`, `memory`, `thread`; dla C++ dodaj `-fsanitize=undefined` na wyjątkach i rzutowaniach.
- **Raport ASan:** nazwy funkcji C++ są odmanglowane, numery linii wymagają `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)`.
- **Kiedy wybrać g++:** kod, który nie buduje się clangiem — `hfuzz-g++`.

## Reguła wyboru

Zacznij od clanga, jeśli kod się nim buduje. Przełącz się na gcc, gdy build clangiem wymaga zmian w kodzie, których nie chcesz robić. Cel zbudowany jednym i drugim można fuzzować równolegle w osobnych katalogach wyników i porównać skróty stosu: ten sam błąd widać w obu.

## Bezpieczne wywołanie w skryptach

Nakładka potrzebuje kompilatora w PATH. Zachowaj PATH z `/danaco-nexus/danaco-programs/bin`; w okrojonym środowisku nakładki clang kończą się kodem 127, a gcc komunikatem o braku `ld` i kodem 1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-clangplusplus` · danaco-id-1019 · plik `references/compiler-differences.md`
