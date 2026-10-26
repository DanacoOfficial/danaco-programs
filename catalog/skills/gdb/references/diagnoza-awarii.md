---
skill: gdb
danaco-id: danaco-id-0708
program: gdb
plik: references/diagnoza-awarii.md
temat: "Diagnoza awarii w gdb: ramki, pułapki warunkowe, punkty obserwacji, ASan, programy z wątkami i optymalizacją"
---

# Diagnoza awarii w gdb

## Kiedy czytać ten plik

Czytaj go, gdy `stos-awarii.sh` wskazał miejsce awarii, ale nie wiadomo jeszcze, skąd wzięła się zła
wartość, albo gdy program jest wielowątkowy, zoptymalizowany lub psuje pamięć bez sygnału.

## Spis treści

1. Czytanie stosu
2. Pułapki i warunki
3. Punkty obserwacji
4. Pamięć: ASan zamiast debuggera
5. Wątki
6. Optymalizacja i symbole
7. Stdout przy awarii

## 1. Czytanie stosu

Ramka `#0` jest miejscem, w którym procesor się zatrzymał. Przyczyną bywa wartość, która przyszła z
wyższej ramki, dlatego po `bt` przechodź w górę:

```
gdb -batch -ex run -ex 'bt 10' -ex 'frame 3' -ex 'info locals' -ex 'info args' --args ./prog arg
```

- `bt 10` pokazuje 10 najświeższych ramek, `bt -10` 10 najstarszych (przy rekurencji tysiące ramek).
- `frame N` wybiera ramkę, `up` i `down` przesuwają o jedną.
- `print *wskaznik`, `print tablica[0]@5` (pięć elementów), `print/x liczba` (szesnastkowo).
- `Cannot access memory at address 0x0` przy `print *p` potwierdza wskaźnik zerowy.
- `info frame` podaje adres powrotu i zapisane rejestry, gdy stos jest uszkodzony.

## 2. Pułapki i warunki

```
gdb -batch -ex 'break poziom if n == 1' -ex run -ex 'print n' -ex bt --args ./prog 4
```

- `break plik.c:42 if i == 1000` zatrzymuje dopiero w interesującej iteracji.
- `tbreak` zatrzymuje raz, `ignore 1 500` pomija 500 pierwszych trafień pułapki 1.
- Zamiast zatrzymywać, można drukować: `commands 1` + `silent` + `printf "n=%d\n", n` + `continue` + `end`
  w pliku skryptu (`-x pułapki.gdb`); to tańsze niż setki zatrzymań.
- Pułapka na funkcji bibliotecznej, np. `break abort`, daje stos wywołań aplikacji przy SIGABRT.

## 3. Punkty obserwacji

```
gdb -batch -ex 'break main' -ex run -ex 'watch licznik if licznik < 0' -ex continue -ex bt ./prog
```

Wynik zawiera `Old value`, `New value` i stos w chwili zapisu. Zasady:

- sprzętowych punktów jest zwykle cztery i nie spowalniają programu; `watch` na wyrażeniu z wywołaniem
  funkcji albo na dużym obszarze przechodzi na programowy i działa tysiące razy wolniej;
- zmienna lokalna: ustaw `watch` po wejściu do jej funkcji, punkt znika po wyjściu z ramki;
- pole przez wskaźnik: `watch -l p->pole` obserwuje adres, nie wyrażenie;
- `rwatch` reaguje na odczyt, `awatch` na odczyt i zapis.

## 4. Pamięć: ASan zamiast debuggera

Odczyt `t[3]` w tablicy trzyelementowej przechodzi w zwykłej kompilacji bez śladu, więc gdb nie ma
czego złapać. Zbuduj z `-fsanitize=address` (gcc lub clang):

```
gcc -g -O0 -fsanitize=address awaria.c -o awaria-asan && ./awaria-asan
```

Raport podaje rodzaj błędu (`stack-buffer-overflow`, `heap-use-after-free`), funkcję i wiersz oraz
rozmiar obszaru. Żeby zatrzymać się w debuggerze w chwili raportu:
`gdb -batch -ex 'break __asan_report_load4' -ex run -ex bt ./awaria-asan` (rodzina `__asan_report_*`;
przy nieznanym rozmiarze `rbreak ^__asan_report_`). Do niezainicjowanej pamięci: `valgrind`.
Błąd, który znika przy `-O0`, to zwykle niezdefiniowane zachowanie — wtedy `-fsanitize=undefined`.

## 5. Wątki

- `thread apply all bt` — stosy wszystkich wątków; wszystkie w `futex_wait` albo `pthread_mutex_lock`
  oznaczają zakleszczenie (sprawdź, kto trzyma którą blokadę, `info threads`, `thread N`).
- Jeden wątek stale w Twoim kodzie przy kilku zrzutach co kilka sekund oznacza pętlę.
- `set scheduler-locking on` zamraża pozostałe wątki podczas kroków; `off` przywraca.
- Wyścig, który znika pod debuggerem, łap `-fsanitize=thread` i `valgrind --tool=helgrind`.

## 6. Optymalizacja i symbole

- `-O2` wchłania małe funkcje: `bt` pokazuje mniej ramek, zmienne są `<optimized out>`. Zbuduj `-O0 -g`
  albo `-Og`.
- Symbole wydania trzymaj osobno: `objcopy --only-keep-debug prog prog.dbg`, potem `gdb prog` +
  `symbol-file prog.dbg`; dzięki temu core z wydania da się czytać.
- Biblioteki systemowe nie mają symboli (brak debuginfod) — stos kończy się na adresach libc; własny
  kod kompiluj z `-g`.
- `info sharedlibrary` pokazuje, które biblioteki mają symbole; `info line funkcja` sprawdza mapowanie
  na wiersz.

## 7. Stdout przy awarii

Przy przekierowaniu do pliku albo potoku `printf` jest buforowany blokowo i ginie razem z procesem.
Ostatni wiersz logu przed awarią nie dowodzi, gdzie program doszedł; wiarygodny jest `bt`. Do próby
uruchom `stdbuf -oL ./prog` albo dodaj `fflush(stdout)`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdb` · danaco-id-0708 · plik `references/diagnoza-awarii.md`
