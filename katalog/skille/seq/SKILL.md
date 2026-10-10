---
name: seq
description: "Generuje ciągi liczb od–krok–do, także malejące i ułamkowe (zawsze z kropką), z zerami wiodącymi (-w), własnym formatem printf (-f, np. plik_%03g.txt) albo separatorem (-s) — uutils coreutils 0.10 na danaco-nexus. Sięgaj po ten skill, gdy trzeba zrobić pętlę po zakresie liczb w skrypcie, numerowane nazwy plików lub katalogów, listę identyfikatorów albo danych testowych, plik o zadanej liczbie wierszy, i gdy seq odrzuca przecinek albo GNU seq wypisuje przecinki."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0213
  program: seq
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# seq

`seq [OD [KROK]] DO` wypisuje kolejne liczby. Na serwerze to uutils coreutils 0.10.0; wersja GNU:
`gnuseq` — zachowuje się inaczej przy liczbach ułamkowych (niżej).

## Kiedy `seq`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| ciąg liczb, numerowane nazwy, dane testowe | `seq` |
| pętla po małym zakresie w bashu | `for i in {1..12}` (bez procesu; `{01..12}` z zerami) |
| losowe liczby | `shuf -i 1-100 -n 5` |
| kolejne daty | `date -d "2026-01-01 +$i day" +%F` w pętli, `duckdb` (`range` dat) |

## Najczęstsze wywołania

```bash
for m in $(seq -w 1 12); do mkdir -p "raporty/2026-$m"; done   # 01 … 12
seq -f 'plik_%03g.txt' 1 100                                   # plik_001.txt …
seq -s, 1 10                                                   # 1,2,…,10
seq 10 -1 1                                                    # odliczanie
seq 1 1000000 > dane.txt                                       # milion wierszy do testu
```

## Pułapki

- uutils `seq` zawsze wypisuje kropkę (`seq 0 0.5 1` → `0.0 0.5 1.0`), a `gnuseq` pod pl_PL —
  przecinek (`0,0 0,5 1,0`). Skrypt przeniesiony na inny system może więc zmienić format.
- Argumenty z przecinkiem są odrzucane: `seq 0 0,5 1` → `invalid floating point argument`.
- Ułamki mają jedno miejsce po kropce; stała liczba miejsc: `-f '%.2f'`.
- Malejący ciąg wymaga ujemnego kroku (`seq 10 -1 1`); `seq 10 1` nie wypisze nic, bez błędu.
- `$(seq …)` z milionami wartości trzyma wszystko w pamięci powłoki — przetwarzaj potokiem
  `seq … | while read -r i`.

## Przepisy

```bash przepis
seq -w 8 10 | paste -sd' '
seq -s, 1 3
# oczekiwane: 08 09 10
# oczekiwane: 1,2,3
```

```bash przepis
LC_ALL=pl_PL.UTF-8 seq 0 0.5 1 | paste -sd' '
LC_ALL=pl_PL.UTF-8 gnuseq 0 0.5 1 | paste -sd' '
# oczekiwane: 0.0 0.5 1.0
# oczekiwane: 0,0 0,5 1,0
```

```bash przepis
seq -f 'plik_%03g.txt' 1 2 | paste -sd' '
seq -f '%.2f' 0 0.25 0.5 | paste -sd' '
# oczekiwane: plik_001.txt plik_002.txt
# oczekiwane: 0.00 0.25 0.50
```

```bash przepis
seq 5 -1 3 | paste -sd' '
seq 10 1 | wc -l
# oczekiwane: 5 4 3
# oczekiwane: 0
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `seq` · danaco-id-0213 · plik `SKILL.md`
