---
name: cut
description: "Wycina kolumny z każdego wiersza po jednoznakowym separatorze (-d, -f), po znakach (-c) albo bajtach (-b); --complement odwraca wybór, -s pomija wiersze bez separatora (uutils coreutils 0.10 na danaco-nexus, -c liczy znaki UTF-8). Sięgaj po ten skill, gdy trzeba wyciągnąć kolumnę z pliku TSV albo prostego CSV bez cudzysłowów, pierwsze pola z wyjścia innego polecenia, przyciąć wiersze do N znaków, i gdy cut rozcina pole z przecinkiem w cudzysłowach albo zwraca puste pola przy wielu spacjach."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0125
  program: cut
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# cut

`cut` wypisuje wybrane pola, znaki albo bajty każdego wiersza. Na serwerze to uutils coreutils
0.10.0; wersja GNU: `gnucut`.

## Kiedy `cut`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kolumna z TSV, logu o stałym separatorze, wyjścia polecenia | `cut` |
| CSV z polami w cudzysłowach, wybór kolumny po nazwie | `qsv select`, `mlr cut -f`, `awk --csv` |
| kolumny rozdzielone dowolną liczbą spacji | `awk '{print $2}'` |
| warunek albo obliczenie na polu | `awk` |
| ostatnie pole przy zmiennej liczbie pól | `awk -F. '{print $NF}'` albo `rev \| cut \| rev` |

## Najczęstsze wywołania

```bash
cut -d$'\t' -f1,3 dane.tsv                     # pola 1 i 3 z TSV
cut -d';' -f2- eksport.csv                     # od pola 2 do końca (eksport z polskiego Excela: średnik)
cut -d, -f2 --complement plik.csv              # wszystko poza polem 2
cut -d';' -f1,3 --output-delimiter=$'\t' a.csv # zmiana separatora w wyniku
cut -c1-80 dlugie.txt                          # pierwsze 80 znaków każdego wiersza
```

## Pułapki

- Nie rozumie cudzysłowów CSV: `"Kowalski, Jan",Kraków` → `cut -d, -f2` daje ` Jan"`.
- Separator to dokładnie jeden znak; dwie spacje obok siebie dają puste pole. Wyrównane kolumny
  ściśnij `tr -s ' '` albo użyj `awk`.
- Pole spoza zakresu nie daje błędu, tylko pusty wiersz — przy pustym wyniku sprawdź separator
  (w polskich eksportach zwykle `;`).
- Wiersz bez separatora jest wypisywany w całości; `-s` go pomija (przydatne przy nagłówkach i
  komunikatach w środku danych).
- uutils `-c` liczy znaki UTF-8 (`cut -c1-4` na `zażółć` → `zażó`), a GNU `gnucut -c` — bajty.
  Skrypt przenoszony na inny system może więc ciąć litery w połowie.

## Przepisy

```bash przepis
printf 'id\tnazwa\tcena\n1\tkubek\t19.99\n' > dane.tsv
cut -f3 dane.tsv | tail -n 1
# oczekiwane: 19.99
```

```bash przepis
echo '"Kowalski, Jan",Kraków,1200.50' | cut -d, -f2
# oczekiwane:  Jan"
```

```bash przepis
echo 'a;b;c;d' | cut -d';' -f2- --output-delimiter=' | '
echo 'a,b,c' | cut -d, -f2 --complement
# oczekiwane: b | c | d
# oczekiwane: a,c
```

```bash przepis
echo 'zażółć gęślą' | cut -c1-4
printf 'komunikat\nx,y\n' | cut -d, -f2 -s
# oczekiwane: zażó
# oczekiwane: y
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cut` · danaco-id-0125 · plik `SKILL.md`
