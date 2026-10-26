---
skill: hfuzz-clang
danaco-id: danaco-id-1018
program: hfuzz-clang
plik: references/roznice-kompilatorow.md
temat: "Różnice clang i drugiego kompilatora w fuzzingu honggfuzz i wybór nakładki"
---

# Różnice kompilatorów

## Kiedy czytać ten plik

Gdy wybierasz kompilator do celu albo kod buduje się tylko jednym z nich.

## hfuzz-clang w praktyce

- **Instrumentacja:** clang dodaje pokrycie z porównaniami (trace-cmp): honggfuzz rozbija stałe i `memcmp` krok po kroku. W próbie na celu z warunkiem w czterech krokach raport pokazał `guard_nb:7` i `branch_coverage_percent:85`.
- **Sanitizery:** pełny zestaw (`address`, `undefined`, `memory`, `thread`); MSan wymaga zbudowania zależności z MSan.
- **Raport ASan:** numery linii wymagają `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)`; bez tego widać adresy i moduły.
- **Kiedy wybrać gcc:** kod, który nie buduje się clangiem (rozszerzenia GNU, asembler wewnątrz kodu, własny łańcuch narzędzi) — `hfuzz-gcc`.

## Reguła wyboru

Zacznij od clanga, jeśli kod się nim buduje. Przełącz się na gcc, gdy build clangiem wymaga zmian w kodzie, których nie chcesz robić. Cel zbudowany jednym i drugim można fuzzować równolegle w osobnych katalogach wyników i porównać skróty stosu: ten sam błąd widać w obu.

## Bezpieczne wywołanie w skryptach

Nakładka potrzebuje kompilatora w PATH. Zachowaj PATH z `/danaco-nexus/danaco-programs/bin`; w okrojonym środowisku nakładki clang kończą się kodem 127, a gcc komunikatem o braku `ld` i kodem 1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-clang` · danaco-id-1018 · plik `references/roznice-kompilatorow.md`
