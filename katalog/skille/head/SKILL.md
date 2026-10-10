---
name: head
description: "Wypisuje początek pliku albo strumienia: pierwsze N wierszy, N bajtów albo wszystko poza ostatnimi N wierszami (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba podejrzeć nagłówek i pierwsze rekordy dużego CSV lub logu, przyciąć długie wyjście polecenia, zanim trafi do kontekstu, odciąć stopkę pliku albo zrozumieć kod wyjścia 141 w potoku z pipefail. Koniec pliku i śledzenie logu to tail, zakres ze środka to sed -n."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0141
  program: head
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# head

`head` wypisuje początek każdego pliku (domyślnie 10 wierszy). Na serwerze to uutils coreutils
0.10.0 (`/usr/lib/cargo/bin/coreutils/head`); wersja GNU: `gnuhead`.

## Kiedy `head`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| nagłówek i pierwsze rekordy pliku | `head -n 5` |
| ostatnie wiersze, wszystko od wiersza N, śledzenie logu | `tail` |
| wiersze 100–150 | `sed -n '100,150p'` |
| podgląd CSV jako tabeli | `qsv table`, `mlr --icsv --opprint head` |

## Najczęstsze wywołania

```bash
head -n 5 eksport.csv            # nagłówek + 4 rekordy
polecenie | head -n 200          # przycięcie wyjścia do 200 wierszy
head -n -3 raport.txt            # wszystko poza 3 ostatnimi wierszami (np. stopką)
head -c 4096 plik.bin | file -   # pierwsze bajty do rozpoznania formatu
head -q -n 1 *.csv               # pierwszy wiersz każdego pliku bez nagłówków ==> plik <==
```

## Pułapki

- `-c` liczy bajty, nie znaki: `printf 'zażółć' | head -c 3` zostawia połowę litery `ż`. Tekst
  z polskimi literami przycinaj wierszami albo `cut -c` (uutils liczy znaki).
- `producent | head` zamyka wejście po N wierszach; producent dostaje SIGPIPE i przy
  `set -o pipefail` cały potok kończy się kodem 141 (sprawdzone: `seq 1 1000000 | head -1` →
  `PIPESTATUS` = `141 0`). W skrypcie z `set -e` zaakceptuj to jawnie albo czytaj plik bezpośrednio
  (`head -n 1 plik`).
- Przy kilku plikach wypisuje nagłówki `==> plik <==`; do danych bez nagłówków dodaj `-q`.
- `-n -N` musi przeczytać cały strumień, żeby wiedzieć, gdzie jest koniec — na wielkich plikach jest
  wolniejsze niż `-n N`.

## Przepisy

```bash przepis
printf 'id;kwota\n1;10\n2;20\n3;30\n' > eksport.csv
head -n 2 eksport.csv | tail -n 1
# oczekiwane: 1;10
```

```bash przepis
seq 1 5 | head -n -2 | paste -sd,
# oczekiwane: 1,2,3
```

```bash przepis
if seq 1 1000000 | head -n 1 > /dev/null; then echo kod=0; else echo "kod=$?"; fi
# oczekiwane: kod=141
```

```bash przepis
printf 'a\nb\n' > x.txt; printf 'c\nd\n' > y.txt
head -q -n 1 x.txt y.txt | paste -sd,
# oczekiwane: a,c
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `head` · danaco-id-0141 · plik `SKILL.md`
