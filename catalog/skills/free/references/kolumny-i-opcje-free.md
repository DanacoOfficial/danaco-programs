---
skill: free
danaco-id: danaco-id-0270
program: free
plik: references/kolumny-i-opcje-free.md
temat: "Kolumny i opcje free: total, used, free, shared, buff/cache, available; jednostki -h -b -m; odświeżanie -s; język nagłówków"
---

# Kolumny i opcje `free`

## Kiedy czytać ten plik

Czytaj go, gdy odczytujesz wynik `free` i nie wiesz, która liczba mówi o dostępnej pamięci, gdy dobierasz
jednostki, gdy `free` ma pracować w skrypcie (stabilne nagłówki) albo gdy mierzysz pamięć w czasie.

## Wynik `free`

Przykład (nagłówki w języku angielskim, jednostki MiB, wartości przykładowe zbliżone do maszyny serwera):

```text
               total        used        free      shared  buff/cache   available
Mem:          128000       15000       21000         500       93000      113000
Swap:          16384       11776        4608
```

| Kolumna | Znaczenie |
|---|---|
| `total` (razem) | cała pamięć fizyczna albo cały swap |
| `used` (zajęte) | pamięć zajęta przez procesy |
| `free` (wolne) | pamięć zupełnie nieużywana |
| `shared` (współdzielona) | pamięć współdzielona (na przykład `tmpfs`) |
| `buff/cache` | bufory jądra i pamięć podręczna plików |
| `available` (dostępne) | ile pamięci dostanie nowy proces bez swapowania |

## Dostępna, nie wolna

Mała wartość `free` (wolne) nie oznacza braku pamięci. Jądro używa wolnej pamięci na bufory i pamięć podręczną
plików, a przy potrzebie ją zwalnia. Liczy się kolumna `available` (dostępne). Pomiar z maszyny serwera:
125 GiB razem, około 105 GiB dostępne mimo niewielkiej wartości `free`.

Wykorzystanie bez nasycenia nie jest problemem: 90 procent pamięci zajęte przez pamięć podręczną to zdrowy
serwer.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-h` | czytelne jednostki (Ki, Mi, Gi) |
| `-b` | bajty |
| `-m` | mebibajty |
| `-s N` | odświeżaj co N sekund |
| `-c N` | zakończ po N próbkach (z `-s`) |
| `-t` | wiersz z sumą RAM i swap |

`free -h` jest domyślnym wywołaniem dla człowieka. W skryptach używaj `free -b` (bajty), bo nie wymaga
parsowania jednostek.

## Język nagłówków

Nagłówki zależą od `LANG`. W sesji po polsku są po polsku („razem”, „dostępne”), w środowisku wyczyszczonym
(`env -i`) po angielsku. W skryptach ustaw `LC_ALL=C`:

```bash
LC_ALL=C free -b | awk '/^Mem:/ {print $7}'
```

Wiersz `Mem:` jest wtedy stabilny; siódma kolumna wiersza to `available`.

## Pamięć w czasie

`free -s 5` wypisuje stan co 5 sekund. Gdy zużycie rośnie z minuty na minutę, a liczba procesów jest
stała, jeden proces ma wyciek: sprawdź `ps -o rss= -p PID` kilka razy w odstępach. Aktywny swap widać w
kolumnach `si` i `so` polecenia `vmstat 1 5`; wartości większe od zera w kolejnych sekundach oznaczają
swapowanie.

## Swap

Zajęty swap przy `si` i `so` równym 0 to tylko stare, nieużywane strony odłożone na dysk. Pomiar z maszyny
serwera: swap zajęty 11,5 GiB przy `vmstat 1` pokazującym `si` i `so` równe 0 nie jest problemem.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „mało pamięci”, bo `free` ma 2 GB | pamięć podręczna liczona jako zajęta | patrz na `available` |
| skrypt nie znajduje nagłówka `Mem:` | nagłówki po polsku | `LC_ALL=C` |
| liczby trudne do porównania | różne jednostki | `-b` w skryptach |
| zajęty swap uznany za problem | stare nieużywane strony | `vmstat 1 5` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `free` · danaco-id-0270 · plik `references/kolumny-i-opcje-free.md`
