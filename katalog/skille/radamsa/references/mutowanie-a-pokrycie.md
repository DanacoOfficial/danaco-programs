---
skill: radamsa
danaco-id: danaco-id-1051
program: radamsa
plik: references/mutowanie-a-pokrycie.md
temat: "Pomiar: mutowanie na ślepo kontra fuzzing z pokryciem na głębokim błędzie parsera"
---

# Mutowanie na ślepo a fuzzing z pokryciem

Kiedy czytać ten plik: gdy wybierasz między `radamsa` a fuzzerem sterowanym pokryciem (`honggfuzz`, `afl-fuzz`, `jazzer`) dla parsera z głębokim błędem za kilkoma warunkami.

## Pomiar (sprawdzone 02.10.2026)

Cel w C z interfejsem libFuzzera `LLVMFuzzerTestOneInput`: awaria (przepełnienie bufora) tylko dla wejścia
zaczynającego się od `DANACO`, z bajtami 6–7 równymi `0xBEEF` i długością co najmniej 12, czyli typowy
błąd parsera ukryty za kilkoma warunkami.

| Metoda | Wynik |
|---|---|
| `honggfuzz -i in -W wy --run_time 120 --exit_upon_crash -n 4 -- ./cel` (cel z `hfuzz-clang -fsanitize=address`), ziarno `ABCDEFGHIJKL` | awaria po 2 s |
| to samo z celem z `hfuzz-gcc` | awaria po 2 s |
| `radamsa`, 3000 mutacji ziarna `ABCDEFGHIJKL` i uruchomienie programu w pętli powłoki | 0 awarii, 17 s |
| `radamsa`, 3000 mutacji ziarna `DANACO??ABCDEFGH` (prefiks już podany) | 0 awarii, 23 s |

Fuzzer z instrumentacją pokrycia zapamiętuje wejścia, które dotarły do nowej gałęzi, i rozbija
porównania (`memcmp`, stałe całkowite), więc przechodzi warunki krok po kroku. Mutator na ślepo musiałby
trafić wszystkie bajty naraz.

## Wnioski

- Kod parsujący dane z zewnątrz, który da się zinstrumentować (C, C++, Rust, Java): harness
  `LLVMFuzzerTestOneInput` albo `fuzzerTestOneInput` (Jazzer) i fuzzer z pokryciem. `radamsa` zostaw
  dla programów, których nie da się zinstrumentować (gotowy plik binarny, usługa sieciowa), oraz jako
  generator ziaren.
- Zawsze z sanitizerem (`-fsanitize=address,undefined`): bez niego przepełnienie o kilka bajtów często
  nie kończy się awarią i błąd przechodzi niezauważony.
- Ziarna: kilka małych, poprawnych plików formatu przyspiesza start bardziej niż duże. Słownik z nazwami
  pól i słowami kluczowymi (`-w` w honggfuzz, `-dict=` w Jazzerze) pomaga przy protokołach tekstowych.
- Skrót stosu w nazwie pliku awarii (`STACK.16ef9eabcb`) pozwala grupować awarie: ten sam skrót to zwykle
  ten sam błąd. Potem odtwórz awarię poza fuzzerem.
- W CI: krótka sesja (1–5 min) na zmienionym parserze i odtworzenie zapisanych awarii jako testów
  regresji; długie sesje (godziny) poza głównym potokiem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radamsa` · danaco-id-1051 · plik `references/mutowanie-a-pokrycie.md`
