---
skill: hfuzz-gcc
danaco-id: danaco-id-1021
program: hfuzz-gcc
plik: references/compiler-differences.md
temat: "Różnice gcc i drugiego kompilatora w fuzzingu honggfuzz i wybór nakładki"
---

# Różnice kompilatorów

## Kiedy czytać ten plik

Gdy wybierasz kompilator do celu albo kod buduje się tylko jednym z nich.

## hfuzz-gcc w praktyce

- **Instrumentacja:** gcc dodaje pokrycie bez śledzenia porównań, więc przechodzenie warunków jest wolniejsze niż w clangu; w próbie na celu próbnym awaria za warunkiem w czterech krokach i tak znaleziona w 1 do 2 s, a `guard_nb` w podsumowaniu wynosi 0 (to sposób raportowania, nie brak działania).
- **Sanitizery:** `address`, `undefined`, `thread`; bez `memory`.
- **Raport ASan:** biblioteka libasan z gcc sama symbolizuje, więc funkcje i linie są w raporcie bez ustawień.
- **Kiedy wybrać clang:** kod buduje się clangiem — `hfuzz-clang` daje lepsze pokrycie. gcc wybierz, gdy kod wymaga rozszerzeń GNU niedostępnych w clangu.

## Reguła wyboru

Zacznij od clanga, jeśli kod się nim buduje. Przełącz się na gcc, gdy build clangiem wymaga zmian w kodzie, których nie chcesz robić. Cel zbudowany jednym i drugim można fuzzować równolegle w osobnych katalogach wyników i porównać skróty stosu: ten sam błąd widać w obu.

## Bezpieczne wywołanie w skryptach

Nakładka potrzebuje kompilatora w PATH. Zachowaj PATH z `/danaco-nexus/danaco-programs/bin`; w okrojonym środowisku nakładki clang kończą się kodem 127, a gcc komunikatem o braku `ld` i kodem 1.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-gcc` · danaco-id-1021 · plik `references/compiler-differences.md`
