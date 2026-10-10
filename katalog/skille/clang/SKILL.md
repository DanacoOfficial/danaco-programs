---
name: clang
description: "Clang 21.1.8 kompiluje C i C++ (clang, clang++) i wyłapuje błędy, zanim trafią do klienta: ostrzeżenia -Wall -Wextra -Wconversion, analizator --analyze, sanitizery ASan z LSan (pamięć, wycieki), UBSan (niezdefiniowane zachowanie), TSan (wyścigi wątków), fuzzing libFuzzer, utwardzanie binarki wydania (FORTIFY, stack protector, RELRO, PIE). Używaj zawsze, gdy pada „skompiluj C/C++”, „sprawdź kod na błędy pamięci”, „heap-buffer-overflow”, „wyścig wątków”, „sfuzzuj parser”, „utwardź binarkę”, „raport ASan bez nazw funkcji”. Formatowanie to clang-format, lint clang-tidy, budowa projektu cmake."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0665
  program: clang
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.1.8"
---

# clang

Kompilator C, C++ i Objective-C z rodziny LLVM. Poza samą kompilacją daje instrumentację
sprawdzającą program w czasie działania (sanitizery), wbudowany fuzzer i analizator statyczny.
Ten plik skupia się na tym, czego nie da się wyczytać z `--help`: wyborze narzędzia, pułapkach tej
instalacji i flagach do testów i wydań.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `clang`, `clang++` → nakładka (biblioteki LLVM przez `LD_LIBRARY_PATH`) → `kod/clang-llvm/program/usr/bin` |
| wersja | `Ubuntu clang version 21.1.8`, cel `x86_64-pc-linux-gnu` |
| symbolizer | runtime sanitizerów szuka `/usr/bin/llvm-symbolizer-21`, którego nie ma — raporty bez nazw funkcji, dopóki nie ustawisz ścieżki (zasady, punkt 1) |
| aliasy | `clang++`, `clang-cl`, `lld`, `ld.lld`, `llvm-ar`, `llvm-nm`, `llvm-objdump`, `llvm-readelf`, `llvm-symbolizer`, `llvm-profdata`, `opt`, `llc` i inne narzędzia LLVM 21 |

Kiedy co innego: formatowanie — `clang-format`; lint i modernizacja — `clang-tidy`; serwer języka —
`clangd`; budowa projektu — `cmake` z `ninja`; błędy pamięci gotowej binarki bez rekompilacji —
`valgrind`; pokrycie testami — `llvm-cov`; fuzzing całego programu — `afl-fuzz`; WebAssembly — `emcc`;
debugowanie — `lldb`, `gdb`.

## Zasady pracy

1. Przed uruchomieniem programu z sanitizerem ustaw
   `ASAN_SYMBOLIZER_PATH=/danaco-nexus/danaco-programs/bin/llvm-symbolizer` (ASan, LSan, UBSan),
   a dla TSan `TSAN_OPTIONS=external_symbolizer_path=/danaco-nexus/danaco-programs/bin/llvm-symbolizer`.
   Bez tego raport ma tylko adresy i ostrzeżenie `invalid path to external symbolizer!`.
2. Testy pod ASan i UBSan budują się z `-g -O0` albo `-O1 -fno-omit-frame-pointer`. Przy `-O1`
   kompilator może usunąć kod z niezdefiniowanym zachowaniem, zanim sanitizer go zobaczy (pętla
   `i <= n` czytająca za tablicą przeszła bez raportu, przy `-O0` — `heap-buffer-overflow`).
3. UBSan domyślnie raportuje i działa dalej (kod 0). W testach dodawaj
   `-fno-sanitize-recover=undefined` — zatrzymuje się na pierwszym błędzie z kodem 1.
4. TSan buduj osobno: `-fsanitize=address,thread` kończy się błędem kompilacji.
5. W celach fuzzingu i testach zgłaszaj błąd przez `abort()`, `assert()` albo `__builtin_trap()`,
   nigdy przez celowe UB (`*(int*)0 = 1`) — optymalizator usuwa taką gałąź.
6. `$?` po potoku to kod ostatniego polecenia; kod programu z sanitizerem bierz z `${PIPESTATUS[0]}`
   albo zapisuj wynik do pliku.
7. Na współdzielonym serwerze ograniczaj równoległość budowy (`-j 4`) i czas fuzzingu
   (`-max_total_time`).

## Przepisy

### Ostrzeżenia i analizator statyczny

```bash przepis
clang --version | head -1
printf '#include <stdio.h>\n#include <string.h>\nint dl(const char *s) { return strlen(s); }\nint main(int argc, char **argv) {\n  int x; unsigned u = argc;\n  if (argc > 3) x = 1;\n  printf("%%d %%u\\n", x, u - dl(argv[0]));\n  return 0;\n}\n' > ostrz.c
clang -c ostrz.c -o /dev/null 2>&1 | grep -c warning || true
clang -Wall -Wextra -Wconversion -c ostrz.c -o /dev/null 2>&1 | grep -o '\[-W[a-z0-9-]*\]' | sort -u
clang --analyze ostrz.c -o /dev/null 2>&1 | grep -o 'uninitialized value'
# oczekiwane: clang version 21.1.8
# oczekiwane: [-Wshorten-64-to-32]
# oczekiwane: [-Wsometimes-uninitialized]
# oczekiwane: uninitialized value
```

Bez flag kompilator nie zgłasza nic. Dla nowego kodu: `-Wall -Wextra -Wpedantic -Wconversion
-Wshadow -Werror`; w starym kodzie liczba ostrzeżeń jako punkt odniesienia, który nie może rosnąć.

### AddressSanitizer z nazwami funkcji i wierszami

```bash przepis
printf '#include <stdlib.h>\nint suma(int *t, int n) { int s = 0; for (int i = 0; i <= n; i++) s += t[i]; return s; }\nint main(void) { int *t = calloc(9, sizeof(int)); int s = suma(t, 9); free(t); return s; }\n' > asan.c
clang -g -O0 -fsanitize=address asan.c -o asan
ASAN_SYMBOLIZER_PATH=/danaco-nexus/danaco-programs/bin/llvm-symbolizer ./asan > raport.txt 2>&1 || echo "kod=$?"
grep -o -E 'heap-buffer-overflow|in suma .*asan.c:2|located 0 bytes after 36-byte region' raport.txt | sort -u
# oczekiwane: kod=1
# oczekiwane: heap-buffer-overflow
# oczekiwane: asan.c:2
# oczekiwane: located 0 bytes after 36-byte region
```

ASan obejmuje też LeakSanitizer: niezwolnione bloki na końcu programu dają `ERROR: LeakSanitizer:
detected memory leaks` i kod 1 (wyłączenie: `ASAN_OPTIONS=detect_leaks=0`).

### UBSan: raport z kontynuacją i bez

```bash przepis
printf '#include <limits.h>\n#include <stdio.h>\nint main(int argc, char **argv) {\n  int t[4] = {0}; int i = argc + 3; int x = INT_MAX - 1 + argc;\n  printf("%%d %%d\\n", t[i], x + argc);\n  return 0;\n}\n' > ub.c
clang -g -fsanitize=undefined ub.c -o ub && ./ub > a.txt 2>&1; echo "kod=$?"
clang -g -fsanitize=undefined -fno-sanitize-recover=undefined ub.c -o ub2 && ./ub2 > b.txt 2>&1 || echo "zatrzymany=$?"
grep -c 'runtime error' a.txt b.txt
# oczekiwane: kod=0
# oczekiwane: zatrzymany=1
# oczekiwane: a.txt:2
# oczekiwane: b.txt:1
```

Bez `-fno-sanitize-recover` program zgłasza indeks poza tablicą i przepełnienie `int`, liczy dalej
śmieci i kończy się kodem 0 — test „przechodzi”.

### ThreadSanitizer

```bash przepis
printf '#include <pthread.h>\n#include <stdio.h>\nstatic int licznik;\nstatic void *praca(void *a) { (void)a; for (int i = 0; i < 100000; i++) licznik++; return NULL; }\nint main(void) { pthread_t a, b; pthread_create(&a, 0, praca, 0); pthread_create(&b, 0, praca, 0); pthread_join(a, 0); pthread_join(b, 0); printf("%%d\\n", licznik); return 0; }\n' > tsan.c
clang -g -O1 -fsanitize=thread tsan.c -o tsan
TSAN_OPTIONS=external_symbolizer_path=/danaco-nexus/danaco-programs/bin/llvm-symbolizer ./tsan > t.txt 2>&1 || echo "kod=$?"
grep -o 'SUMMARY: ThreadSanitizer: data race .*tsan.c:4' t.txt | sed 's|/.*/||'
(clang -fsanitize=address,thread tsan.c -o x 2>&1 || true) | grep -o "not allowed with '-fsanitize=thread'"
# oczekiwane: kod=66
# oczekiwane: tsan.c:4
# oczekiwane: not allowed with '-fsanitize=thread'
```

TSan kończy program kodem 66 i pokazuje oba konfliktujące dostępy; wyścig istnieje, nawet gdy
wynik programu „wychodzi” poprawny.

### Fuzzing libFuzzer

```bash przepis
# limit: 180
printf '#include <stddef.h>\n#include <stdint.h>\nint LLVMFuzzerTestOneInput(const uint8_t *d, size_t n) {\n  if (n >= 4 && d[0] == 0x46 && d[1] == 0x55 && d[2] == 0x5a && d[3] == 0x5a) __builtin_trap();\n  return 0;\n}\n' > fz.c
clang -g -O1 -fsanitize=fuzzer,address fz.c -o fz
mkdir korpus
timeout 120 ./fz -max_total_time=60 -max_len=16 korpus > fuzz.log 2>&1 || echo "znaleziono=$?"
grep -o 'Test unit written to ./crash-' fuzz.log
# oczekiwane: znaleziono=
# oczekiwane: Test unit written to ./crash-
```

libFuzzer śledzi porównania, więc słowo `FUZZ` znajduje w ułamku sekundy. Odtworzenie: `./fz crash-…`;
minimalizacja: `./fz -minimize_crash=1 -runs=10000 crash-…`; słownik formatu: `-dict=plik`.

### Utwardzenie binarki wydania

```bash przepis
printf '#include <stdio.h>\n#include <string.h>\nint main(int argc, char **argv) { char b[16]; strcpy(b, argv[0]); printf("%%s %%d\\n", b, argc); return 0; }\n' > prog.c
clang -O2 -D_FORTIFY_SOURCE=3 -fstack-protector-strong -fstack-clash-protection -fcf-protection -fPIE -pie -Wl,-z,relro,-z,now prog.c -o prog
readelf -d prog | grep -o 'Flags: NOW PIE'
readelf -l prog | grep -c GNU_RELRO
nm -D prog | grep -o -E '__stack_chk_fail|__strcpy_chk' | sort -u
# oczekiwane: Flags: NOW PIE
# oczekiwane: 1
# oczekiwane: __stack_chk_fail
# oczekiwane: __strcpy_chk
```

`strcpy` zamienione na `__strcpy_chk` to FORTIFY, `__stack_chk_fail` — ochrona stosu.
`_FORTIFY_SOURCE` działa tylko z optymalizacją (`-O1` i wyżej). Zbiorczą ocenę daje
`hardening-check prog`.

## Który sanitizer do jakiego pytania

| Pytanie | Flagi | Koszt |
|---|---|---|
| odczyt lub zapis poza tablicą, użycie po zwolnieniu, wycieki | `-fsanitize=address` | ok. 2× wolniej |
| przepełnienie `int`, złe przesunięcia, indeks poza tablicą stałej wielkości | `-fsanitize=undefined -fno-sanitize-recover=undefined` | mały, razem z ASan |
| wyścigi danych | `-fsanitize=thread` (osobna budowa) | 5–15× wolniej |
| niezainicjowana pamięć | `-fsanitize=memory` (cały kod i zależności instrumentowane) albo `valgrind` | duży |
| czy parser wytrzyma dowolne dane | `-fsanitize=fuzzer,address` | minuty–godziny |
| które gałęzie testy omijają | `-fprofile-instr-generate -fcoverage-mapping`, raport `llvm-cov` | mały |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| raport ASan z samymi adresami, `invalid path to external symbolizer!` | brak `/usr/bin/llvm-symbolizer-21` | `ASAN_SYMBOLIZER_PATH=…/bin/llvm-symbolizer` |
| ASan milczy przy oczywistym błędzie | `-O1` usunął kod z UB | `-O0` w testach sanitizerów |
| UBSan wypisuje błąd, test przechodzi | domyślne odzyskiwanie | `-fno-sanitize-recover=undefined` |
| `not allowed with '-fsanitize=thread'` | ASan i TSan razem | osobne budowy |
| fuzzer nic nie znajduje | celowe UB w celu fuzzingu | `__builtin_trap()`, `abort()` |
| kod 0 mimo raportu | `$?` z `head` albo `tee` | `${PIPESTATUS[0]}` |
| `FORTIFY` nie działa | brak optymalizacji | `-O2 -D_FORTIFY_SOURCE=3` |
| binarka skopiowana poza nakładkę nie startuje | brak bibliotek LLVM | wywołuj `clang` z `bin/` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `clang` · danaco-id-0665 · plik `SKILL.md`
