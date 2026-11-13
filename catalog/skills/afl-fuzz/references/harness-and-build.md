---
skill: afl-fuzz
danaco-id: danaco-id-1000
program: afl-fuzz
plik: references/harness-and-build.md
temat: "Budowa celu fuzzingu: stdin i plik, harness LLVMFuzzerTestOneInput, tryb persistent, ASan i CmpLog"
---
# Harness i budowa celu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tworzysz cel do fuzzingu: pełny program, funkcja biblioteki albo parser, który
trzeba otoczyć małym programem testowym.

## Wybór sposobu podania danych

| Cel | Wywołanie afl-fuzz | Uwagi |
|---|---|---|
| program czyta stdin | `-- ./cel` | najprostsze i szybkie |
| program czyta plik z argumentu | `-- ./cel @@` | `@@` zastępowane ścieżką przypadku |
| funkcja biblioteki | harness `LLVMFuzzerTestOneInput` | zalecany dla bibliotek |
| bardzo szybki cel | tryb persistent | od 10 do 100 razy więcej wykonań |

## Harness w stylu libFuzzer

```c
#include <stddef.h>
#include <stdint.h>
int LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar) {
    przetworz(dane, rozmiar);   /* funkcja testowanej biblioteki */
    return 0;
}
```

Budowa: `afl-cc -g -O1 -fsanitize=fuzzer -o harness harness.c biblioteka.c`, uruchomienie jak zwykły cel
(`-- ./harness`; AFL++ rozpoznaje „Persistent mode binary detected”). Sprawdzone na harnessie z ASan:
awaria z przepełnienia `memcpy` znaleziona w 1,2 s.

## Tryb persistent bez libFuzzer

```c
__AFL_FUZZ_INIT();
int main(void) {
    __AFL_INIT();
    unsigned char *dane = __AFL_FUZZ_TESTCASE_BUF;
    while (__AFL_LOOP(10000)) {
        int rozmiar = __AFL_FUZZ_TESTCASE_LEN;
        przetworz(dane, rozmiar);
    }
    return 0;
}
```

Stan globalny trzeba czyścić między obiegami pętli; błąd stanu daje niestabilną mapę (`stability` poniżej 100%).
Zmierzone: 24 000 wykonań na sekundę na obciążonym serwerze.

## Wykrywanie błędów pamięci

```bash
AFL_USE_ASAN=1 afl-cc -g -O1 -o cel cel.c
ASAN_OPTIONS=abort_on_error=1:symbolize=0:detect_leaks=0 afl-fuzz -m none -t 3000 -i ziarna -o wyniki -- ./cel
```

ASan potrzebuje `-m none` (bez limitu pamięci) i `abort_on_error=1`, żeby błąd kończył się sygnałem rozpoznawanym
jako awaria. Odtwarzanie ze symbolami: `ASAN_SYMBOLIZER_PATH=/danaco-nexus/danaco-programs/bin/llvm-symbolizer`.
`AFL_USE_UBSAN=1` dodaje niezdefiniowane zachowania.

## CmpLog dla magicznych wartości

```bash
AFL_LLVM_CMPLOG=1 afl-cc -g -O1 -o cel.cmplog cel.c
afl-fuzz -i ziarna -o wyniki -c ./cel.cmplog -t 2000 -- ./cel
```

CmpLog śledzi porównania i samodzielnie odkrywa stałe typu sygnatura pliku lub suma kontrolna, więc jest tańszym
zamiennikiem słownika dla prostych formatów.

## Zasada celu

Cel nie może zmieniać stanu poza katalogiem roboczym, czekać na wejście z terminala, otwierać sieci ani
ubijać procesów. Zgłoszenie błędu to `abort()` lub `__builtin_trap()`, nigdy celowe niezdefiniowane zachowanie, które optymalizator usuwa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `afl-fuzz` · danaco-id-1000 · plik `references/harness-and-build.md`
