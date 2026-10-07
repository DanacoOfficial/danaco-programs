---
name: debugery-natywne
description: "GDB 17 i LLDB 21 w trybie wsadowym dla C, C++, Rust i innych programów natywnych: stos wywołań w chwili awarii, pułapki warunkowe, punkty obserwacji („kto zmienia tę zmienną”), analiza zrzutów core z apport (/var/lib/apport/coredump), dołączanie do działającego procesu (sudo przy ptrace_scope=1), skrypty Pythona w gdb, gdbserver. Sięgaj przy „program się wywala (SIGSEGV, SIGABRT)”, „pokaż backtrace”, „kto nadpisuje tę wartość”, „przeanalizuj plik core”, „proces wisi — co robi”. Metoda diagnozy i zakleszczenia: skill debugowanie."
---

# debugery-natywne — gdb, lldb, gdbserver

## 1. Kiedy debuger, a kiedy inne narzędzie

| Objaw | Pierwsze narzędzie | Debuger potem do… |
|---|---|---|
| SIGSEGV / SIGABRT, wiadomo jak wywołać | `gdb -batch -ex run -ex bt --args …` | zmiennych w ramkach, warunku awarii |
| Uszkodzenie pamięci, wyciek, odczyt poza tablicą | ASan/UBSan (skill `clang`; działa też z gcc) | zatrzymania w miejscu raportu ASan |
| „Wartość się psuje, nie wiadomo gdzie” | `watch` w gdb (sekcja 4.3) | — |
| Proces wisi lub zjada CPU | `gdb -p PID -ex 'thread apply all bt'` (sudo) | stan wątków i blokad |
| Awaria była, procesu już nie ma | plik core (sekcja 5) | pełny stan z chwili awarii |
| Program w Go | `dlv` (skill `dlv`) | gdb nie rozumie gorutyn |
| Python, Java | `py-spy`/`pdb`, `jstack`/`jcmd` | gdb tylko dla warstwy natywnej |
| Wywołania systemowe, pliki, sieć | `strace` (skill `sledzenie-i-profilowanie`) | — |
| Gdzie ucieka czas | profilery (skill `profilowanie-aplikacji`) | — |

Metoda pracy od objawu do przyczyny, bisekcja i błędy niedeterministyczne: skill `debugowanie`.
`rr` (nagrywanie i cofanie) nie działa na tym serwerze: `kernel.perf_event_paranoid=4`, rr wymaga ≤ 3.

Wersje (01.10.2026): `GNU gdb 17.1`, `lldb 21.1.8`, `gdbserver 17.1`; `rust-gdb` i `rust-lldb`
w PATH (formatowanie `Vec`, `String`, `Option`).

## 2. Warunki na danaco-nexus

- **Agent pracuje bez terminala** — zawsze tryb wsadowy: `gdb -batch -ex … --args program arg…`,
  `lldb -b -o … -o quit -- program arg… < /dev/null`. Każde wywołanie z `timeout 60`, bo program
  czekający na wejście albo pętla w skrypcie gdb zawiesza sesję.
- **`--args` obowiązkowo przy argumentach.** `gdb -batch -ex run ./prog 3` traktuje `3` jako PID
  (albo plik core): sprawdzone — „Could not attach to process … ptrace_scope”, a potem uruchamia
  program **bez** argumentu. Wynik wygląda jak inny błąd.
- **`kernel.yama.ptrace_scope = 1`:** gdb może uruchomić program sam (dziecko), ale `gdb -p PID`
  na cudzym (nawet własnym, niepotomnym) procesie kończy się „ptrace: Operation not permitted …
  check the setting of /proc/sys/kernel/yama/ptrace_scope”. Dołączanie: `sudo $(command -v gdb) -p PID`
  (konto admin ma sudo; sudo nie widzi PATH programów, stąd `command -v`). **Dołączenie zatrzymuje
  proces** — na usłudze produkcyjnej uprzedź i zrób jeden szybki zrzut.
- Brak debuginfod (zmienne nieustawione) — symbole bibliotek systemowych tylko z pakietów `-dbgsym`
  albo bez nich; własny kod kompiluj z `-g`.

## 3. Przygotowanie programu do debugowania

- `-g -O0` (albo `-Og`) — pełne zmienne i ramki. Sprawdzone: ta sama awaria z `-O2 -g` pokazała
  w `bt` tylko `main` — rekurencja `poziom()` została wchłonięta przez optymalizację, a zmienne
  bywają `<optimized out>`. Do diagnozy zbuduj wersję debug; jeśli błąd znika przy `-O0`, to wskazówka
  na niezdefiniowane zachowanie (UB) — wtedy UBSan/ASan, nie debuger.
- CMake: `-DCMAKE_BUILD_TYPE=Debug`; Rust: `cargo build` (profil dev ma symbole); Meson: `--buildtype=debug`.
- Wydanie produkcyjne: buduj z `-g`, a symbole oddziel (`objcopy --only-keep-debug`) — wtedy core z
  produkcji da się przeczytać.
- **stdout przy awarii:** przy przekierowaniu do pliku/potoku `printf` jest buforowany blokowo i
  ginie razem z procesem. Sprawdzone: `./crash 3 | cat` nie wypisało „suma=3”, `stdbuf -oL ./crash 3 | cat`
  wypisało. Ostatni log przed awarią nie jest dowodem, gdzie program doszedł — patrz `bt`.

## 4. Przepisy (sprawdzone 01.10.2026)

Program próbny: `poziom(n)` rekurencyjnie aż do dereferencji `NULL`; `suma()` czyta o jeden
element tablicy za daleko; `gcc -g -O0 crash.c -o crash`.

### 4.1 Awaria: gdzie i dlaczego

```bash
timeout 60 gdb -batch -ex run -ex bt -ex 'frame 0' -ex 'info locals' -ex 'info args' --args ./crash 5
```

```
Program received signal SIGSEGV, Segmentation fault.
#0  poziom (n=0) at crash.c:6
#1  poziom (n=1) at crash.c:6   … #5 poziom (n=5) …
#6  main (argc=2, argv=…) at crash.c:11
p = 0x0
```

Czytanie: ramka `#0` to miejsce awarii, nie zawsze przyczyna. Przyczyną jest wartość, która
przyszła z wyższej ramki (`frame N`, `info locals`). Dla wątków: `thread apply all bt`.
Długi stos: `bt 10` (najświeższe) i `bt -10` (najstarsze).

LLDB, ten sam przypadek:

```bash
timeout 60 lldb -b -o run -o 'bt 3' -o quit -- ./crash 3 < /dev/null
# stop reason = signal SIGSEGV: address not mapped to object (fault address=0x0)
# frame #0: crash`poziom(n=0) at crash.c:6:55
```

Bez `-o quit` i `< /dev/null` lldb może zostać na monicie `(lldb)` i zjeść kolejne polecenia skryptu.

### 4.2 Pułapka warunkowa i automatyzacja w Pythonie

```bash
gdb -batch -ex 'break poziom if n == 1' -ex run -ex 'print n' -ex bt --args ./crash 4
```

```python
# s.py — wynik jako dane, nie tekst do parsowania
import gdb
gdb.execute("break poziom if n == 1")
gdb.execute("run 4")
print("ramka:", gdb.selected_frame().name(), "n =", int(gdb.parse_and_eval("n")))
bt = gdb.execute("bt", to_string=True)
print("ramek:", bt.count("\n#") + 1)
gdb.execute("kill")
```

```bash
timeout 60 gdb -batch -x s.py --args ./crash 4     # ramka: poziom n = 1 / ramek: 5
```

Skrypt w Pythonie zamiast wielu `-ex` wybieraj, gdy wynik ma trafić do raportu albo gdy pętla
po ramkach/wątkach. Pętla bez warunku końca zawiesza gdb — dlatego `timeout`.

### 4.3 „Kto psuje tę zmienną” — punkt obserwacji

```bash
gdb -batch -ex 'break main' -ex run -ex 'watch licznik if licznik < 0' -ex continue -ex bt --args ./w
```

```
Hardware watchpoint 2: licznik
Old value = 3
New value = -5
#0  b () at w.c:4
#1  main () at w.c:5
```

Sprzętowe punkty obserwacji (zwykle 4) nie spowalniają programu; `watch` na wyrażeniu z
wywołaniem funkcji albo zbyt dużym obszarze przechodzi na programowe — tysiące razy wolniej.
Zmienna lokalna: postaw `watch` po wejściu do jej funkcji, przestaje działać po wyjściu z ramki.
Pole przez wskaźnik: `watch -l p->pole` (adres, nie wyrażenie).

### 4.4 Przepełnienie, którego debuger nie widzi

Odczyt `t[3]` w tablicy 3-elementowej w zwykłej kompilacji przechodzi bez śladu. ASan:

```bash
gcc -g -O0 -fsanitize=address crash.c -o crash-asan && ./crash-asan
# ERROR: AddressSanitizer: heap-buffer-overflow … READ of size 4
#   #0 in suma crash.c:5   #1 in main crash.c:10
# 0x… is located 8 bytes after 36-byte region
```

Zatrzymanie w debugerze dokładnie w chwili raportu: `gdb -batch -ex 'break __asan_report_load4' -ex run -ex bt --args ./crash-asan`
(rodzina `__asan_report_*`; przy nieznanym rozmiarze `rbreak ^__asan_report_`).

### 4.5 Proces, który wisi

```bash
sudo $(command -v gdb) -batch -p $PID -ex 'thread apply all bt' -ex detach > stosy.txt
```

Sprawdzone na `sleep`: stos kończy się w `__GI___clock_nanosleep`. Wzorce: wszystkie wątki w
`futex_wait`/`pthread_mutex_lock` → zakleszczenie (porównaj, kto trzyma którą blokadę); jeden wątek
w Twoim kodzie przy każdym zrzucie → pętla (zrób 3 zrzuty co kilka sekund); `read`/`poll` →
czeka na wejście lub sieć (skill `sledzenie-i-profilowanie`, `strace -p`).

### 4.6 Zdalnie: gdbserver

```bash
gdbserver 127.0.0.1:11010 ./crash 5 &                       # port z zakresu zadania, tylko lokalnie
gdb -batch -ex 'target remote 127.0.0.1:11010' -ex continue -ex bt ./crash
```

Binarka z symbolami musi być po stronie gdb. Ma sens dla programu w kontenerze albo na innym
koncie; na tym samym koncie prościej uruchomić gdb bezpośrednio.

## 5. Zrzuty core (post mortem)

Na serwerze `core_pattern = |/usr/share/apport/apport …`. Sprawdzone 01.10.2026:

- przy domyślnym `ulimit -c 0` **żaden** core nie powstaje;
- po `ulimit -c unlimited` apport zapisuje go w **`/var/lib/apport/coredump/`** jako
  `core._ścieżka_do_programu.UID.….PID.…`, właściciel — konto, prawa `r--------`;
- w bieżącym katalogu nic się nie pojawia (stąd stara błędna teza „core nie działa”).

```bash
ulimit -c unlimited
./crash 5                                                     # Naruszenie ochrony pamięci (zrzut pamięci)
C=$(ls -t /var/lib/apport/coredump/core.*crash* | head -1)
gdb -batch -ex bt -ex 'frame 0' -ex 'info locals' ./crash "$C"   # ten sam stos co w 4.1
```

Zrzut bez awarii (np. przed restartem zawieszonej usługi): `sudo $(command -v gcore) -o "$TMPDIR/stan" PID`.
Core zawiera całą pamięć procesu (hasła, dane klientów) — trzymaj w `$TMPDIR`, po analizie usuń
(`rm`), nie załączaj do zgłoszeń. Pliki w `/var/lib/apport/coredump` sprząta system.

## 6. Raport z diagnozy (co oddać)

1. Polecenie odtwarzające awarię (z argumentami, danymi wejściowymi, flagami kompilacji).
2. Stos (`bt`) z ramką przyczyny i wartościami, które do niej doprowadziły.
3. Przyczyna jednym zdaniem: „`suma()` czyta `t[n]` dla `n == 3`, tablica ma 3 elementy”.
4. Poprawka + dowód: ten sam przypadek pod ASan bez zgłoszeń, test regresyjny.

## 7. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Could not attach to process” przy zwykłym `run`, program bez argumentów | argument po nazwie programu bez `--args` (gdb bierze go za PID) | `--args ./prog arg…` |
| `ptrace: Operation not permitted` przy `-p` | `ptrace_scope=1` | `sudo $(command -v gdb) -p PID` |
| `bt` pokazuje tylko `main`, zmienne `<optimized out>` | `-O2`, inlining | `-O0 -g` / `-Og` |
| `No symbol table is loaded` | brak `-g` albo strip | przebuduj z `-g`; dla wydań oddzielne symbole |
| brak pliku core | `ulimit -c 0`; plik w `/var/lib/apport/coredump`, nie w katalogu | `ulimit -c unlimited`, szukaj tam |
| ostatni `printf` nie pojawił się, choć kod tam doszedł | bufor stdout zginął przy awarii | `stdbuf -oL`, `fflush`, `setvbuf`; ufaj `bt` |
| lldb „wisi” po `-b` | brak `-o quit`, stdin otwarty | `-o quit … < /dev/null` |
| `watch` bardzo wolny | punkt programowy | `watch -l` na adresie, mniejszy obszar |
| skrypt gdb nie kończy się | pętla w Pythonie / program czeka na stdin | `timeout 60`, `< /dev/null` |

## 8. Łączenie z innymi programami

- `debugowanie` — metoda, bisekcja (`git bisect run`), wyścigi, minimalizacja wejścia.
- `clang` — sanitizery (ASan, UBSan, TSan) jako pierwsze narzędzie przy błędach pamięci.
- `sledzenie-i-profilowanie` — `strace`, `ltrace`, `valgrind`.
- `dlv` (Go), `jdk-narzedzia-diagnostyczne` (`jhsdb` dla JVM), `narzedzia-c-cpp` (budowa).
- `pokrycie-testami-c-cpp` — test regresyjny po poprawce i jego pokrycie.

Licencje: GDB i gdbserver — GPL-3.0 (używanie do debugowania dowolnego kodu bez ograniczeń);
LLDB — Apache-2.0 z wyjątkami LLVM.
