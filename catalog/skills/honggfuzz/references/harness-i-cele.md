---
skill: honggfuzz
danaco-id: danaco-id-1022
program: honggfuzz
plik: references/harness-i-cele.md
temat: "Pisanie harnessu i celów: LLVMFuzzerTestOneInput, cel z plikiem i stdin, ziarna, słownik, wybór kodu do fuzzingu"
---

# Harness i cele

## Kiedy czytać ten plik

Przed napisaniem pierwszego celu i gdy fuzzer nie pokrywa kodu, na którym ci zależy.

## Co fuzzować

Kod, który czyta dane z zewnątrz: parsery (JSON, XML, CSV, formaty binarne), dekodery obrazów i dźwięku, deserializatory, interpretery prostych języków, kod protokołów. Czysta logika biznesowa bez parsowania daje niewiele; tam lepsze są testy jednostkowe i testy właściwości.

## Harness LLVMFuzzerTestOneInput

```c
#include <stdint.h>
#include <stddef.h>

int LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar) {
    parsuj(dane, rozmiar);   /* wywołanie badanej funkcji, bez zapisu na dysk i sieci */
    return 0;
}
```

Zasady, które decydują o skuteczności:

- Zero `main()` w plikach celu: biblioteka libhfuzz dokłada własną i drugi `main` kończy się błędem linkera.
- Funkcja ma być deterministyczna i bezstanowa; po każdym wywołaniu zwolnij to, co zaalokowałeś, bo cel działa w pętli tysiące razy na sekundę, a wyciek zjada pamięć serwera.
- W C++ deklaruj `extern "C" int LLVMFuzzerTestOneInput(...)`. Bez tego plik się kompiluje i linkuje, ale libhfuzz używa zaślepki: proces kończy się kodem 1 w pętli i fuzzer nic nie pokrywa.
- Rozmiar wejścia ogranicz do sensownego dla formatu (`-F` albo warunek w harnessie), żeby mutator nie marnował czasu na megabajty.
- Parser, który zapisuje pliki, otwiera gniazda albo woła `exit()`, owiń: podmień wywołania wyjściowe na stub albo wywołaj wewnętrzną funkcję dekodującą.
- Wartości sumy kontrolnej i długości zadeklarowanej w nagłówku mutator rzadko trafi: w harnessie przelicz je z danych (`--pprocess_cmd` robi to samo na zewnątrz).

## Cel z plikiem i ze stdin

Gdy nie możesz zmienić programu na harness, honggfuzz uruchomi go jako zewnętrzny proces:

- plik: `honggfuzz -i we -o korpus -- ./program ___FILE___` (honggfuzz podstawia ścieżkę pliku);
- stdin: `honggfuzz --stdin_input -i we -o korpus -- ./program`.

To wolniejsze (nowy proces na każde wejście), więc harness w procesie jest lepszy, gdy da się go napisać. Instrumentację nadal dostajesz, jeśli program zbudujesz nakładką hfuzz.

## Ziarna korpusu

Kilka małych, poprawnych plików formatu daje szybszy start niż duże. Ziarna z różnymi cechami formatu (każda gałąź nagłówka) są warte więcej niż wiele kopii podobnych plików. Gdy nie masz prawdziwych plików, wygeneruj różnorodne warianty z jednego ziarna mutatorem `radamsa -n 50 -o 'korpus/%n.seed' ziarno`, a potem pozwól honggfuzzowi zawęzić je pokryciem (`-M`).

## Słownik

Format libFuzzera: jeden token na wiersz w cudzysłowie, `#` otwiera komentarz, znaki specjalne jako `\xNN`.

```
# słowa kluczowe formatu
"BEGIN"
"Content-Length"
"\xFF\xD8\xFF"
```

Użycie: `honggfuzz -w slownik.txt ...`. Słownik wyraźnie przyspiesza formaty tekstowe i protokoły ze stałymi etykietami; dla formatów binarnych wpisz magiczne liczby nagłówków.

## Sanitizery

`-fsanitize=address,undefined` przy kompilacji i linkowaniu każdego pliku. Bez ASan przepełnienie o kilka bajtów zwykle nie kończy się awarią i błąd umyka. `-fsanitize=memory` (clang) wymaga zbudowania całych zależności z MSan; używaj tylko dla kodu bez bibliotek zewnętrznych. ASan i MSan nie łączą się w jednym pliku wykonywalnym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `honggfuzz` · danaco-id-1022 · plik `references/harness-i-cele.md`
