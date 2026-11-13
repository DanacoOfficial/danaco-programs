---
name: hfuzz-clang
description: "hfuzz-clang to nakładka honggfuzz 2.6 na clang 21: kompiluje kod C z instrumentacją pokrycia i biblioteką libhfuzz, dzięki czemu honggfuzz kieruje mutacje do nowych gałęzi i wykrywa błędy pamięci razem z AddressSanitizerem. Sięgaj po ten skill, gdy trzeba zbudować cel fuzzingu z kodu C, napisać harness LLVMFuzzerTestOneInput, ustawić sanitizery, zbudować bibliotekę albo projekt przez CC i CXX nakładki, odtworzyć awarię z numerem linii albo gdy fuzzer nic nie pokrywa, także gdy użytkownik mówi tylko o fuzzingu parsera w C. Kod C++ buduje hfuzz-clang++; sam fuzzer to honggfuzz."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1018
  program: hfuzz-clang
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "2.6"
---

# hfuzz-clang

Nakładka zachowuje się jak clang: przyjmuje te same flagi, ale dodaje instrumentację pokrycia i linkuje libhfuzz. Cel zbudowany nią jest rozpoznawany przez honggfuzz automatycznie (`Persistent signature found`) i uruchamiany w pętli w jednym procesie, więc fuzzing jest o rzędy wielkości szybszy niż uruchamianie programu na każde wejście. Nakładka nie uruchamia fuzzera: robi to `honggfuzz -i we -o korpus -W wy --run_time N -- ./cel`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `hfuzz-clang` → `/danaco-nexus/danaco-programs/bin/hfuzz-clang` |
| kompilator pod spodem | `clang` 21.1.8 z PATH (skrypt pośredni podmienia ścieżki nagłówków honggfuzza) |
| fuzzer | `honggfuzz` 2.6 |
| wynik próby | cel próbny z błędem za czterema warunkami: awaria w 1 do 4 s, ok. 100 tys. iteracji na sekundę przy 2 wątkach |

Kiedy co innego: projekt wymaga GCC — hfuzz-gcc; kod C++ — hfuzz-clang++; fuzzing AFL++ — afl-fuzz z afl-cc; fuzzer uruchamiasz honggfuzzem.

## Przepływ pracy

1. Napisz harness (`references/harness-and-flags.md`) z jedną funkcją `int LLVMFuzzerTestOneInput(const uint8_t *dane, size_t rozmiar)`, bez własnego `main`.
2. Zbuduj: `hfuzz-clang -O1 -g -fsanitize=address,undefined pliki.c -o cel`. Flagi sanitizerów podaj przy kompilacji i linkowaniu każdego pliku.
3. Dla biblioteki albo projektu z systemem budowania ustaw `CC` i `CXX` na nakładki i zbuduj tylko bibliotekę z instrumentacją, a harness linkuj z nią (szczegóły w `references/harness-and-flags.md`).
4. Uruchom `scripts/zbuduj-i-fuzzuj.sh` albo samego honggfuzza z `--run_time`, `--threads 2`, osobnym `-o` i `nice -n 10`.
5. Awarię odtwórz poza fuzzerem: `./cel plik.fuzz`. Raport AddressSanitizera z celu zbudowanego clangiem ma numery linii dopiero z `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)`.

## Przepisy

### Budowa i rozpoznanie trybu

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
hfuzz-clang -O1 -g -fsanitize=address cel.c -o cel
nm -C cel | grep -c " T LLVMFuzzerTestOneInput"
mkdir we && printf 'ABCDEFGHIJKL' > we/z
timeout 40 honggfuzz -i we -o korpus -W wy --run_time 3 -n 2 -v -- ./cel 2>&1 | grep -c "Persistent signature found"
# oczekiwane: 1
# oczekiwane: 1
```

### Sesja z limitami i kod wyjścia awarii

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
mkdir we && printf 'ABCDEFGHIJKL' > we/z
bash "$SKILL_DIR/scripts/zbuduj-i-fuzzuj.sh" cel.c we wyniki 30 > raport.txt || echo "kod=$?"
grep -c "crashes_count:1" raport.txt
ls wyniki/awarie | grep -c SIGABRT
# oczekiwane: kod=3
# oczekiwane: 1
# oczekiwane: 1
```

Kod 3 pochodzi z `--exit_code_upon_crash`. Nowe wejścia trafiają do `wyniki/korpus`, więc katalog ziaren zostaje nietknięty.

### Odtworzenie awarii z numerem linii

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
hfuzz-clang -O1 -g -fsanitize=address cel.c -o cel
printf 'DANACO\xbe\xef\0\0\0\0\0\0AAAA' > awaria.fuzz
ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer) ASAN_OPTIONS=detect_leaks=0 ./cel awaria.fuzz > raport.txt 2>&1 || true
grep -c "ERROR: AddressSanitizer: stack-buffer-overflow" raport.txt
grep -c "cel.c:1[0-9]" raport.txt
# oczekiwane: 1
# oczekiwane: 2
```

### Pułapka: własny `main` wyłącza harness

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
printf 'int main(void) { return 0; }\n' > m.c
hfuzz-clang -O1 -g -fsanitize=address cel.c m.c -o z-main > kompilacja.txt 2>&1; echo "kompilacja: kod=$?"
printf 'DANACO\xbe\xef\0\0\0\0\0\0AAAA' > awaria.bin
./z-main awaria.bin > /dev/null 2>&1; echo "z własnym main: kod=$?"
hfuzz-clang -O1 -g -fsanitize=address cel.c -o bez-main > /dev/null 2>&1
./bez-main awaria.bin > /dev/null 2>&1 || echo "bez własnego main: kod=$?"
# oczekiwane: kompilacja: kod=0
# oczekiwane: z własnym main: kod=0
# oczekiwane: bez własnego main: kod=1
```

Drugi `main` nie powoduje błędu linkera: kompilacja kończy się sukcesem, ale `main` użytkownika wygrywa z pętlą libhfuzz i `LLVMFuzzerTestOneInput` nie jest wołana. Fuzzer pokazuje wtedy `branch_coverage_percent:0` i zero awarii.

### Pułapka: okrojony PATH

```bash przepis
cp "$SKILL_DIR/assets/cel-probny.c" cel.c
env -i /danaco-nexus/danaco-programs/bin/hfuzz-clang -O1 cel.c -o cel > blad.txt 2>&1 || echo "kod=$?"
grep -c "hfuzz-clang: brak clang w PATH" blad.txt
# oczekiwane: kod=127
# oczekiwane: 1
```

Nakładka szuka kompilatora w PATH: w środowisku bez PATH kończy się komunikatem `hfuzz-clang: brak clang w PATH` i kod 127. W skryptach i CI zachowaj PATH z `/danaco-nexus/danaco-programs/bin`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| honggfuzz pokazuje `branch_coverage_percent:0` | harness niewołany albo własny `main` w plikach celu | usuń `main`, sprawdź `nm -C cel \| grep LLVMFuzzer` |
| błąd pamięci nie powoduje awarii | brak `-fsanitize=address` | dodaj przy kompilacji i linkowaniu |
| sanitizer podany tylko przy części plików | niespójne flagi | te same flagi dla wszystkich plików celu |
| raport bez linii | brak `-g` albo symbolizatora | `-g`, `ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer)` |
| `-O2` i wyżej gubi błąd albo utrudnia odczyt stosu | agresywne optymalizacje | `-O1 -g` do fuzzingu, `-O2` dopiero do pomiaru tempa |
| fuzzing bez końca | brak `--run_time` | zawsze limit, `timeout`, `--threads` 1 do 4 |
| kod 127 albo błąd linkera `ld` | okrojony PATH | PATH z `/danaco-nexus/danaco-programs/bin` |

## Pliki paczki

- `references/harness-and-flags.md` — pisanie harnessu w C, flagi i sanitizery, budowa biblioteki przez CC i CXX; sięgnij przed pierwszym celem albo gdy projekt ma system budowania.
- `references/compiler-differences.md` — czym clang różni się od drugiego kompilatora w fuzzingu i kiedy wybrać hfuzz-gcc; sięgnij, gdy wybierasz kompilator albo kod nie buduje się jednym z nich.
- `scripts/zbuduj-i-fuzzuj.sh` — budowa celu i krótka sesja honggfuzza z limitami, kod 3 przy awarii.
- `assets/cel-probny.c` — cel próbny z błędem za warunkiem w czterech krokach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hfuzz-clang` · danaco-id-1018 · plik `SKILL.md`
