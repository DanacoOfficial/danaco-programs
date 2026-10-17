---
name: valgrind
description: "Valgrind 3.26.0 uruchamia gotowy program natywny (C, C++, Rust) na wirtualnym procesorze bez rekompilacji: memcheck wykrywa wycieki, zapis poza tablicą, użycie po zwolnieniu i niezainicjowane wartości z miejscem w kodzie, helgrind i drd — wyścigi wątków, massif i dhat — profil sterty, callgrind — profil instrukcji per funkcja (działa bez uprawnień perf). Używaj zawsze, gdy pada „wyciek pamięci”, „segfault”, „invalid write”, „wyścig wątków”, „gdzie program zjada CPU” bez roota, „kontrola pamięci w CI”. Szybszą alternatywą z rekompilacją są sanitizery clang, samą stertę liczy heaptrack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0907
  program: valgrind
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "3.26.0"
---

# valgrind

Rama instrumentacji dynamicznej: tłumaczy kod maszynowy programu i każdą instrukcję obudowuje
kontrolą wybranego narzędzia (`--tool=`). Działa na gotowej binarce, bez rekompilacji i bez
uprawnień `perf` — kosztem spowolnienia programu.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `valgrind` → nakładka (ustawia `VALGRIND_LIB` i `--extra-debuginfo-path`) → `kod/debug-c/program/usr/bin/valgrind` |
| wersja | `valgrind-3.26.0` |
| aliasy | `ms_print`, `callgrind_annotate`, `callgrind_control`, `cg_annotate`, `cg_diff`, `cg_merge`, `vgdb` i in. |
| koszt | memcheck ok. 18×, callgrind ok. 35× wolniej niż natywnie (pętla C, 02.10.2026) |
| jądro | działa przy `perf_event_paranoid=4` i `ptrace_scope=1` — program uruchamiasz pod valgrindem |

Kiedy co innego: szybsze wykrywanie tych samych błędów w testach — `clang -fsanitize=address,undefined`
albo `-fsanitize=thread` (wymaga rekompilacji; programu z ASan nie uruchamiaj pod valgrindem);
wycieki i szczyty sterty bez spowolnienia — `heaptrack`; profil CPU z prawdziwym czasem — `samply`
albo `flamegraph` (jako root); zatrzymanie w miejscu błędu — `gdb`.

## Zasady pracy

1. Kompiluj z `-g` (najlepiej `-O0` albo `-O1`), żeby raport wskazywał plik i wiersz.
2. W CI zawsze `--error-exitcode=1`: bez niego valgrind zwraca kod programu nawet przy błędach.
3. Wycieki: `--leak-check=full --show-leak-kinds=definite` (albo `all`); „definitely lost” to
   prawdziwy wyciek, „still reachable” — pamięć wskazywana do końca programu.
4. Niezainicjowane wartości: `--track-origins=yes` dopisuje, gdzie powstała zmienna.
5. Skaluj dane wejściowe: valgrind spowalnia kilkadziesiąt razy; `timeout` ustawiaj z zapasem.
6. Znane, nienaprawialne zgłoszenia (biblioteki zewnętrzne) tłum plikiem `--suppressions`,
   wygenerowanym przez `--gen-suppressions=all`.
7. Raport maszynowy: `--xml=yes --xml-file=raport.xml` (rodzaje błędów w `<kind>`).

## Przepisy

Przepisy budują `assets/bledy.c` — program z celowymi błędami wybieranymi argumentem.

### Wyciek z miejscem alokacji i kodem wyjścia

```bash przepis
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q --leak-check=full --error-exitcode=1 ./bledy wyciek > log.txt 2>&1 || echo "kod=$?"
grep -o '40 bytes in 1 blocks are definitely lost' log.txt
grep -o 'main (bledy.c:34)' log.txt
# oczekiwane: kod=1
# oczekiwane: 40 bytes in 1 blocks are definitely lost
# oczekiwane: main (bledy.c:34)
```

### Zapis poza tablicą i niezainicjowana wartość

```bash przepis
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q ./bledy zapis 2>&1 | grep -m2 -o -E 'Invalid write of size 4|main \(bledy.c:39\)'
valgrind -q --track-origins=yes ./bledy niezainicjowane 2>&1 | grep -m2 -o -E 'Conditional jump or move depends on uninitialised value|created by a stack allocation'
# oczekiwane: Invalid write of size 4
# oczekiwane: main (bledy.c:39)
# oczekiwane: Conditional jump or move depends on uninitialised value
# oczekiwane: created by a stack allocation
```

Zapis `t[10]` w tablicy 10 elementów nie wywołuje awarii natywnie — valgrind go wychwytuje.

### Wyścig wątków (helgrind, drd)

```bash przepis
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q --tool=helgrind ./bledy wyscig > helgrind.txt 2>&1
valgrind -q --tool=drd ./bledy wyscig > drd.txt 2>&1
grep -o -E 'Possible data race during (read|write) of size 4|data symbol "licznik"' helgrind.txt | sort -u
grep -m1 -o -E 'Conflicting (load|store) by thread' drd.txt
# oczekiwane: Possible data race during
# oczekiwane: data symbol "licznik"
# oczekiwane: Conflicting
```

Helgrind podaje stosy obu wątków i nazwę zmiennej; drd jest szybszy przy wielu wątkach.

### Profil sterty w czasie (massif)

```bash przepis
# opcja-spoza-pomocy: --massif-out-file — valgrind --tool=massif --help
# opcja-spoza-pomocy: --dhat-out-file — valgrind --tool=dhat --help
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q --tool=massif --massif-out-file=massif.out ./bledy sterta
ms_print massif.out > wykres.txt
grep -m1 -o '4.769^' wykres.txt
valgrind --tool=dhat --dhat-out-file=dhat.json ./bledy sterta 2>&1 | grep -o 'At t-gmax: 5,000,000 bytes in 50 blocks'
# oczekiwane: 4.769^
# oczekiwane: At t-gmax: 5,000,000 bytes in 50 blocks
```

`ms_print` rysuje wykres ASCII zużycia w czasie (szczyt 4,769 MB = 50 × 100 000 B) i drzewo
alokacji w migawkach; `dhat` podaje szczyt (`t-gmax`) i krótko żyjące bloki.

### Profil instrukcji bez uprawnień perf (callgrind)

```bash przepis
# opcja-spoza-pomocy: --callgrind-out-file — valgrind --tool=callgrind --help
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q --tool=callgrind --callgrind-out-file=cg.out ./bledy cpu > /dev/null
callgrind_annotate cg.out > raport.txt 2> /dev/null
grep -o -E 'bledy.c:(suma_polowek|szereg)' raport.txt | sort -u
# oczekiwane: bledy.c:suma_polowek
# oczekiwane: bledy.c:szereg
```

Kolumna `Ir` to liczba wykonanych instrukcji — miara pracy procesora niezależna od obciążenia
serwera. `callgrind_annotate --inclusive=yes` liczy funkcje razem z wywoływanymi.

### Tłumienie znanego zgłoszenia i raport XML

```bash przepis
gcc -g -O0 -pthread -o bledy "$SKILL_DIR/assets/bledy.c"
valgrind -q --leak-check=full --gen-suppressions=all ./bledy wyciek 2>&1 | sed -n '/^{/,/^}/p' > znane.supp
valgrind -q --leak-check=full --suppressions=znane.supp --error-exitcode=1 ./bledy wyciek > /dev/null 2>&1 && echo stlumione
valgrind -q --xml=yes --xml-file=raport.xml --leak-check=full ./bledy wyciek > /dev/null 2>&1
grep -o '<kind>Leak_DefinitelyLost</kind>' raport.xml
# oczekiwane: stlumione
# oczekiwane: <kind>Leak_DefinitelyLost</kind>
```

Nazwę `<insert_a_suppression_name_here>` w pliku tłumień zmień na opisową, a ramki `fun:` zawęź
do biblioteki, której dotyczy problem.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| CI zielone mimo błędów | brak `--error-exitcode` | `--error-exitcode=1` |
| raport bez plików i wierszy | brak `-g` | kompilacja z `-g` |
| awaria na starcie albo lawina fałszywych zgłoszeń | program zbudowany z AddressSanitizer | valgrind albo ASan, nie oba naraz |
| „still reachable” w każdym programie | pamięć bibliotek do końca procesu | `--show-leak-kinds=definite` |
| test trwa kilkadziesiąt razy dłużej | instrumentacja | mniejsze dane, dłuższy `timeout` |
| brak błędu, który natywnie występuje losowo | inna kolejność wątków pod valgrindem | `helgrind`/`drd` zamiast liczenia na awarię |

Debugowanie w miejscu błędu: `valgrind --vgdb=yes --vgdb-error=0 ./program`, a w drugim terminalu
`gdb ./program` i `target remote | vgdb`.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/bledy.c` | gdy potrzebujesz programu z przewidywalnym wyciekiem, zapisem poza tablicą, niezainicjowaną wartością, wyścigiem, szczytem sterty albo obciążeniem CPU |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `valgrind` · danaco-id-0907 · plik `SKILL.md`
