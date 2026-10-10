---
skill: hfuzz-gplusplus
danaco-id: danaco-id-1020
program: hfuzz-g++
plik: references/roznice-kompilatorow.md
temat: "Różnice g++ i drugiego kompilatora w fuzzingu honggfuzz i wybór nakładki"
---

# Różnice kompilatorów

## Kiedy czytać ten plik

Gdy wybierasz kompilator do celu albo kod buduje się tylko jednym z nich.

## hfuzz-g++ w praktyce

- **Instrumentacja:** g++ dodaje pokrycie bez śledzenia porównań; w próbie na celu próbnym awaria za warunkiem w czterech krokach znaleziona w 1 do 2 s, a `guard_nb` w podsumowaniu wynosi 0 (sposób raportowania, nie brak działania).
- **Sanitizery:** `address`, `undefined`, `thread`; bez `memory`.
- **Raport ASan:** libasan z gcc sama symbolizuje; nazwy funkcji C++ są odmanglowane.
- **Kiedy wybrać clang++:** kod buduje się clangiem — `hfuzz-clang++` daje lepsze pokrycie. g++ wybierz, gdy projekt wymaga GCC (np. rozszerzeń GNU, bibliotek budowanych tylko tym kompilatorem).

## Reguła wyboru

Zacznij od clanga, jeśli kod się nim buduje. Przełącz się na gcc, gdy build clangiem wymaga zmian w kodzie, których nie chcesz robić. Cel zbudowany jednym i drugim można fuzzować równolegle w osobnych katalogach wyników i porównać skróty stosu: ten sam błąd widać w obu.

## Bezpieczne wywołanie w skryptach

Nakładka potrzebuje kompilatora w PATH. Zachowaj PATH z `/danaco-nexus/danaco-programs/bin`; w okrojonym środowisku nakładki clang kończą się kodem 127, a gcc komunikatem o braku `ld` i kodem 1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-gplusplus` · danaco-id-1020 · plik `references/roznice-kompilatorow.md`
