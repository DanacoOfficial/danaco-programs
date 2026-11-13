---
skill: hfuzz-clangplusplus
danaco-id: danaco-id-1019
program: hfuzz-clang++
plik: references/harness-and-flags.md
temat: "Harness w C++, flagi i sanitizery, budowa biblioteki i projektu przez nakładkę hfuzz-clang++"
---

# Harness i flagi

## Kiedy czytać ten plik

Przed pierwszym celem fuzzingu albo gdy badany kod jest częścią projektu z systemem budowania.

## Harness

```cpp
#include <stdint.h>
#include <stddef.h>

extern "C" int LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar) {
    parsuj(dane, rozmiar);
    return 0;
}
```

- Jedna funkcja, zero `main`. Własny `main` w plikach celu kompiluje się bez błędu, ale wygrywa z pętlą libhfuzz i harness nie jest wołany.
- `extern "C"` jest obowiązkowe: bez niego nazwa funkcji jest zamanglowana, libhfuzz wiąże zaślepkę i proces kończy się kodem 1 w pętli.
- Funkcja ma być bezstanowa i deterministyczna; zwalniaj pamięć po każdym wywołaniu, bo działa tysiące razy na sekundę.
- Nie zapisuj na dysk, nie otwieraj gniazd, nie wołaj `exit()`.
- Ogranicz rozmiar wejścia warunkiem w harnessie albo `honggfuzz -F`.

## Flagi kompilacji

| Flaga | Po co |
|---|---|
| `-O1 -g` | stos czytelny w raporcie; `-O2` tylko do pomiaru tempa |
| `-fsanitize=address` | zamienia uszkodzenie pamięci w awarię z raportem |
| `-fsanitize=undefined` | niezdefiniowane zachowanie: przepełnienie liczb ze znakiem, przesunięcia, wyłuskanie wskaźnika null |
| `-fno-omit-frame-pointer` | pełniejszy stos |
| `-fno-sanitize-recover=undefined` | błąd UB kończy proces zamiast tylko go wypisać; honggfuzz zapisze awarię |

Flagi sanitizerów podawaj przy kompilacji i linkowaniu każdego pliku celu. ASan i MSan nie łączą się w jednym pliku wykonywalnym.

## Biblioteka lub projekt z systemem budowania

Zbuduj bibliotekę z instrumentacją, a harness podlinkuj do niej:

```bash
CC=hfuzz-clang CXX=hfuzz-clang++ CFLAGS="-O1 -g -fsanitize=address" CXXFLAGS="-O1 -g -fsanitize=address" ./configure && make -j4
hfuzz-clang++ -O1 -g -fsanitize=address harness.cc biblioteka/.libs/libparser.a -o cel
```

- `make -j4` na serwerze współdzielonym (najwyżej 4 zadania, `nice -n 10`).
- Bibliotekę zbuduj w katalogu roboczym ($TMPDIR albo katalog projektu), nie w katalogu źródeł tylko do odczytu.
- Testy jednostkowe projektu uruchamiaj osobnym zwykłym buildem: build z instrumentacją jest wolniejszy.

## Ziarna i słownik

Kilka małych, poprawnych plików formatu w katalogu `-i`; dla formatów tekstowych słownik `-w` w formacie libFuzzera (`"token"` w wierszu, `#` komentarz).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-clangplusplus` · danaco-id-1019 · plik `references/harness-and-flags.md`
