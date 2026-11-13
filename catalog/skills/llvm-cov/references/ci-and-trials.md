---
skill: llvm-cov
danaco-id: danaco-id-1035
program: llvm-cov
plik: references/ci-and-trials.md
temat: "Próg pokrycia w CI, wiele uruchomień, sanitizery razem z pokryciem i pokrycie wyników fuzzingu"
---
# Pokrycie w CI i w praktyce

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy pokrycie ma być kontrolą w potoku, gdy testy to wiele procesów albo gdy chcesz ocenić,
co sprawdził fuzzing.

## Kontrola w CI

1. Zbuduj z instrumentacją: `scripts/zbuduj-z-pokryciem.sh`.
2. Uruchom pełny zestaw testów z `LLVM_PROFILE_FILE="cov-%p-%m.profraw"` (`%m` rozróżnia moduły ładowane dynamicznie).
3. `scripts/raport-pokrycia.sh ./testy --min-linie 80 --html pokrycie --lcov pokrycie.lcov`.
4. Próg ustaw nieco poniżej bieżącej wartości i podnoś go stopniowo; nagły wysoki próg zatrzymuje pracę bez poprawy jakości.

Kod wyjścia 1 oznacza pokrycie poniżej progu lub brak plików `.profraw`. Dla zmian w pull requeście porównuj
`lines.percent` z wartością z gałęzi głównej, a nie tylko z progiem bezwzględnym.

## Zasady poprawnego pomiaru

- Program musi zakończyć się normalnie (`return` z `main` lub `exit`). Przy `_exit`, `abort` i zabiciu sygnałem
  liczniki nie są zapisywane; w testach przerywanych ustaw w kodzie wywołanie `__llvm_profile_write_file()`.
- Jedna wersja LLVM do budowy i raportu (tu 21.1.8).
- Po zmianie kodu usuń stare `.profraw` — nie pasują do nowego mapowania i dają błąd `malformed instrumentation profile data`.
- Procesy potomne dziedziczą `LLVM_PROFILE_FILE`, więc `%p` jest konieczne.

## Pokrycie z sanitizerami

Instrumentację pokrycia można łączyć z ASan i UBSan w jednej budowie
(`clang -fsanitize=address,undefined -fprofile-instr-generate -fcoverage-mapping`), ale wolniej; mierz pokrycie osobno
od sanitizerów, jeśli czas testów jest istotny.

## Pokrycie fuzzingu

Korpus z `afl-fuzz` (`queue/`) odtwórz na binarce z pokryciem:

```bash
for przypadek in wyniki/default/queue/id:*; do LLVM_PROFILE_FILE="korpus-%p.profraw" ./cel < "$przypadek" > /dev/null; done
scripts/raport-pokrycia.sh ./cel --katalog .
```

Raport pokazuje gałęzie, do których fuzzer nie dotarł; dopisz ziarna lub słownik dla tych miejsc.

## Czego raport nie mówi

Wysokie pokrycie nie oznacza dobrych asercji: test, który uruchamia kod bez sprawdzania wyniku, też je zwiększa.
Uzupełniaj pokrycie testami mutacyjnymi i przeglądem krytycznych gałęzi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llvm-cov` · danaco-id-1035 · plik `references/ci-and-trials.md`
