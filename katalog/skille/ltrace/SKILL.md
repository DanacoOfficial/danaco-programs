---
name: ltrace
description: "Śledzenie wywołań funkcji bibliotek współdzielonych (ltrace 0.7.91): malloc, free, getenv, fopen, funkcje libssl i inne wołane przez PLT, z argumentami i wynikami, filtrem funkcji (-e) i podsumowaniem liczby oraz czasu (-c). Używaj, gdy trzeba zobaczyć, co program robi na styku z bibliotekami: skąd bierze ustawienie (getenv), ile razy alokuje pamięć, którą funkcję biblioteki woła przed błędem, mając tylko gotową binarkę bez źródeł. Wywołania jądra śledzi strace; binarek statycznych i zbudowanych z -fno-plt (wiele programów Go i Rusta) ltrace nie widzi."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sudo dla programów uruchamianych pod ltrace; -p PID tylko z sudo (ptrace_scope=1); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0776
  program: ltrace
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.7.91"
---

# ltrace — wywołania funkcji bibliotek

`ltrace` przechwytuje wywołania funkcji z bibliotek współdzielonych przez tablicę PLT i wypisuje je
z argumentami i wynikiem. To poziom wyżej niż `strace`: zamiast `brk` i `mmap` widać `malloc(64)`.

## Ograniczenia, które trzeba znać

1. Działa tylko dla programów dynamicznie linkowanych z wywołaniami przez PLT. Binarki statyczne,
   zbudowane z `-fno-plt` (częste w Go i Ruście) albo z pełnym RELRO i wiązaniem natychmiastowym mogą
   nie pokazać nic. Wtedy `strace` (jądro) albo `gdb` z punktami przerwania.
2. Bez prototypów funkcji `ltrace` wypisuje dodatkowe, przypadkowe argumenty (cztery rejestry), na
   przykład `malloc(64, 0x7ffc…, …)`. Liczy się pierwszy argument dla funkcji jednoargumentowych.
3. Kompilator zamienia proste wywołania na kod wbudowany (`strcpy` stałego napisu), więc nie każda
   funkcja ze źródła pojawi się w śladzie.
4. `ptrace_scope=1`: dołączenie `-p PID` wymaga sudo. Uruchamiaj program pod `ltrace`.
5. Bez `-e` śledzi każde wywołanie i mocno spowalnia program.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-e malloc+free+getenv` | tylko wybrane funkcje (`-e '*'` wszystkie) |
| `-c` | podsumowanie liczby i czasu |
| `-f` | procesy potomne |
| `-o plik` | ślad do pliku |
| `-S` | także wywołania systemowe |
| `-T`, `-tt` | czas w funkcji, znacznik czasu |
| `-s N` | długość napisów |
| `-l biblioteka` | tylko funkcje wskazanej biblioteki |

## Przepisy

Przepisy kompilują mały program C przez `gcc`, żeby zachowanie było znane.

### Przepis 1. Ślad wywołań biblioteki C

```bash przepis
printf '#include <stdlib.h>\n#include <stdio.h>\nint main(void){char *p = malloc(64); puts("danaco"); free(p); return 0;}\n' > a.c
gcc -O0 -o a a.c
ltrace -o slad.txt ./a >/dev/null
grep -oE '^(malloc|puts|free)\(' slad.txt | tr -d '(' | tr '\n' ' '; echo
# oczekiwane: malloc puts free
```

### Przepis 2. Podsumowanie liczby wywołań

```bash przepis
printf '#include <stdlib.h>\nint main(void){for (int i = 0; i < 500; i++) free(malloc(32)); return 0;}\n' > b.c
gcc -O0 -o b b.c
ltrace -c ./b 2>&1 | awk '$NF == "malloc" {print "malloc-wywolan=" $4}'
# oczekiwane: malloc-wywolan=500
```

### Przepis 3. Skąd program bierze ustawienie

Wpis `c->getenv(…)` oznacza wywołanie z programu `c`. Bez prototypu w `/etc/ltrace.conf` argument jest
wypisany jako adres, nie napis; nazwę zmiennej odczytasz z `strings ./c` albo z `gdb`.

```bash przepis
printf '#include <stdlib.h>\n#include <stdio.h>\nint main(void){const char *t = getenv("TRYB_PRACY"); printf("%%s\\n", t ? t : "domyslny"); return 0;}\n' > c.c
gcc -O0 -o c c.c
TRYB_PRACY=testowy ltrace -e getenv ./c 2>&1 | grep -o 'c->getenv(' | head -1
# oczekiwane: c->getenv(
```

### Przepis 4. Binarka statyczna: pusty ślad

```bash przepis
printf '#include <stdio.h>\nint main(void){puts("x"); return 0;}\n' > s.c
gcc -O0 -static -o s s.c 2>/dev/null || { echo "brak-libc-statycznej"; exit 0; }
n=$(ltrace ./s 2>&1 | grep -c 'puts(' || true)
echo "wywolan-puts-widocznych=$n"
# oczekiwane: wywolan-puts-widocznych=0
```

Gdy `ltrace` nic nie pokazuje, sprawdź `file program` (statically linked) i przejdź na `strace`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty ślad | binarka statyczna albo `-fno-plt` | `strace`, `gdb` |
| dziwne dodatkowe argumenty | brak prototypów funkcji | czytaj pierwszy argument |
| program bardzo zwalnia | śledzenie wszystkich funkcji | `-e` |
| `Cannot attach` przy `-p` | `ptrace_scope=1` | uruchom pod `ltrace` albo `sudo` |
| brak funkcji ze źródła | kod wbudowany przez kompilator | `-O0`, `gdb` |

## Powiązane programy

`strace` (wywołania jądra), `gdb` (punkty przerwania), `perf` (profil CPU), `valgrind` (błędy pamięci),
`bpftrace` (sondy uprobe w bibliotekach całego systemu, sudo).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ltrace` · danaco-id-0776 · plik `SKILL.md`
