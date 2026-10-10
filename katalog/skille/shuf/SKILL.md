---
name: shuf
description: "Losowo miesza wiersze albo wybiera N losowych (-n), także z zakresu liczb (-i 1-100), z listy argumentów (-e) i ze zwracaniem (-r); --random-seed daje powtarzalny wynik (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba pobrać losową próbkę wierszy z dużego pliku do kontroli jakości, sprawdzić wyrywkowo rekordy po imporcie, wylosować zwycięzców albo kolejność listy, wygenerować losowe liczby do testów, i gdy próbka ma być powtarzalna."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0214
  program: shuf
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# shuf

`shuf` wypisuje losową permutację wierszy wejścia (albo jej pierwsze N elementów). Na serwerze to
uutils coreutils 0.10.0; wersja GNU: `gnushuf`.

## Kiedy `shuf`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| losowa próbka wierszy, losowa kolejność, losowe liczby | `shuf` |
| próbka dużego CSV z nagłówkiem, strumieniowo | `qsv sample` |
| próbka z bazy lub Parquet | `duckdb` (`USING SAMPLE 100 ROWS`) |
| liczby kolejne, nie losowe | `seq` |

## Najczęstsze wywołania

```bash
tail -n +2 zamowienia.csv | shuf -n 100 > probka.csv           # próbka bez nagłówka
{ head -n 1 zamowienia.csv; tail -n +2 zamowienia.csv | shuf -n 100; } > probka.csv
shuf --random-seed=2026 -n 20 lista.txt                        # powtarzalna próbka
shuf -i 1-49 -n 6                                              # 6 różnych liczb z 1–49
shuf -r -n 1000 -e orzeł reszka                                # losowanie ze zwracaniem
```

## Pułapki

- Wczytuje całe wejście do pamięci — dla wielogigabajtowych plików losuj `qsv sample` albo
  `duckdb`.
- Nagłówek CSV też zostanie wymieszany; zdejmij go `tail -n +2` i dopisz osobno.
- Każde uruchomienie daje inny wynik. Powtarzalność: `--random-seed=TEKST` (opcja uutils,
  `gnushuf` jej nie zna) albo `--random-source=plik` o stałej treści (działa w obu).
- `-n` większe niż liczba wierszy nie jest błędem — wypisze wszystkie. Liczbę sprawdzaj `wc -l`.

## Przepisy

```bash przepis
seq 1 100000 > duze.txt
shuf -n 25 duze.txt | wc -l
# oczekiwane: 25
```

```bash przepis
a=$(shuf --random-seed=42 -i 1-10 -n 3 | paste -sd' ')
b=$(shuf --random-seed=42 -i 1-10 -n 3 | paste -sd' ')
test "$a" = "$b" && echo powtarzalne
# oczekiwane: powtarzalne
```

```bash przepis
printf 'id;x\n1;a\n2;b\n3;c\n' > z.csv
{ head -n 1 z.csv; tail -n +2 z.csv | shuf -n 2; } > probka.csv
head -n 1 probka.csv; wc -l < probka.csv
# oczekiwane: id;x
# oczekiwane: 3
```

```bash przepis
shuf -i 1-49 -n 6 | sort -n | uniq | wc -l
# oczekiwane: 6
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shuf` · danaco-id-0214 · plik `SKILL.md`
