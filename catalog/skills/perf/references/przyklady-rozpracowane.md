---
skill: perf
danaco-id: danaco-id-0812
program: perf
plik: references/przyklady-rozpracowane.md
temat: "Cztery rozpracowane diagnozy: pamięć (C), procesor (Python), narzut środowiska (Go), czekanie (Python), z poleceniami, liczbami i raportem"
---

# Przykłady rozpracowane

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą drogę od zlecenia do raportu na prawdziwych danych. Wszystkie liczby pochodzą
z prób na własnych programach (`assets/obciazenia/`) z 11.10.2026, przy obciążeniu serwera około 130.

## Przykład 1. „Przetwarzanie macierzy trwa za długo” (pamięć, C)

**Zlecenie.** Program sumuje tablicę 4096x4096 (64 MB) sześć razy: 0,79 s zegarowo.

**Pomiar** (`pomiar.py -r 5`): czas procesora 575 ms (błąd 3,5%), IPC 0,33, 116 chybień na 1000
instrukcji. Hipoteza: pamięć (IPC poniżej 0,8, chybienia powyżej 10).

**Profil** (`profil.sh -d`, 538 próbek): `suma_kolumnami` 93% własnego, `main` 2,8%. Ścieżka:
`main → suma_kolumnami`; z `-g` bez DWARF `main` znikał ze stosu (liść bez ramki).

**Rozumowanie.** Tablica jest ułożona wierszami, a pętla zewnętrzna biegnie po kolumnach: kolejny
odczyt jest o 16 KB dalej, każdy w innej linii pamięci podręcznej. Liczba instrukcji tej pracy jest
dobra, to pamięć jest wąskim gardłem.

**Poprawka.** Zamiana kolejności pętli (`wiersz` zewnętrzna, `kolumna` wewnętrzna) w `suma_wierszami`.

**Zysk** (`porownaj-pomiary.py`): procesor 575 → 68 ms (8,5x), cykle 2640 → 307 mln (8,6x),
instrukcje 875 → 854 mln (bez zmiany), chybienia 101 → 0,9 mln, IPC 0,33 → 2,78; zegar 4,0x przy błędzie 28%.
Profil „po”: `suma_kolumnami` zniknęła, wagi całkowite 8,4x mniejsze. Wynik obu: `suma=301989870`.

## Przykład 2. „Raport zamówień liczy się minutę” (procesor, Python)

**Zlecenie.** Skrypt tworzy listę unikalnych klientów z 60 tys. zamówień: 1,4 s procesora.

**Pomiar.** IPC 3,3, chybień 0,1 na 1000: procesor liczy sprawnie, więc **za dużo liczy**.

**Profil** (`profil.sh -F 4999 -g 'py::|PyUnicode'`, 7197 próbek, `-X perf`, `sudo perf report`):

```text
99.1%  py::main:…/raport_zamowien.py
98.5%  py::unikalne_klienci:…/raport_zamowien.py
55.0% (łącznie) 48.7% (własnego)  PyUnicode_RichCompare
```

**Rozumowanie.** Funkcja Pythona zajmuje 98,5%, a pod spodem prawie połowa czasu to porównania napisów
(`PyUnicode_RichCompare`): `klient not in unikalni` przeszukuje listę liniowo, więc koszt rośnie
kwadratowo (6000 unikalnych razy 60 tys. sprawdzeń).

**Poprawka.** `list(dict.fromkeys(zamowienia))` (zachowuje kolejność, wyszukiwanie w stałym czasie).

**Zysk.** Procesor 1451 → 27 ms (53x), instrukcje 23,1 → 0,18 mld (125x), zegar 1712 → 43 ms. IPC
3,74 → 1,63: to nie jest regresja. Wynik: 6000 unikalnych w obu wariantach.

## Przykład 3. „Program w Go zjada procesor przy budowaniu raportu” (narzut środowiska)

**Pomiar.** 7,9 s dla 60 tys. pozycji. **Profil** (bez DWARF; Go ma ramki):

```text
własny:  24,3% runtime.memmove   10,5% runtime.unlock2   8,4% runtime.freeDeadSpanSPMCs
łączny:  52,2% runtime.concatstring2   44,4% runtime.bgsweep   42,5% main.raportWolny
```

**Rozumowanie.** `raport += fmt.Sprintf(…)` w pętli kopiuje cały napis przy każdym dopisaniu (kwadratowo),
a porzucone kopie obciążają zbieranie nieużytków (`bgsweep`). Twoja funkcja to tylko 42,5%; reszta to
koszt środowiska wywołany przez nią. Poprawka tylko pętli by tego nie wskazała.

**Poprawka.** `strings.Builder` + `fmt.Fprintf(&b, …)`. **Zysk.** 7,9 s → 0,02 s, wynik tej samej długości.

## Przykład 4. „Pobieranie kursów jest wolne, ale procesor prawie nie pracuje” (czekanie)

**Pomiar.** 20 pobrań: zegar 1037 ms, `task-clock` 18,5 ms, wykorzystanie 0,02. Hipoteza: czekanie.
Profil CPU pominięty: nie ma co profilować.

**Off-CPU** (`offcputime-bpfcc -p PID -m 1000 3`): stos `clock_nanosleep ← time_sleep ← _PyEval_EvalFrameDefault`,
suma 2 953 223 µs z 3 s (98%).

**Poprawka.** Pula 10 wątków (`ThreadPoolExecutor`), bo żądania są niezależne.

**Zysk.** Zegar 1112 → 175 ms (6,3x). Procesor 34 → 30 ms (bez zmiany): zysk widać wyłącznie w zegarze.
W raporcie zaznacz, że serwer miał obciążenie około 120, a wynik zegara obarczony jest błędem.

## Szablon

`assets/szablon-raportu-wydajnosci.md`: objaw, pomiar i hipoteza, gorąca ścieżka, poprawka, zysk, ograniczenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `perf` · danaco-id-0812 · plik `references/przyklady-rozpracowane.md`
