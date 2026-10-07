---
skill: unexpand
danaco-id: danaco-id-0229
program: unexpand
plik: references/expand-i-kolumny.md
temat: "unexpand i expand jako para: zamiana w obie strony, wyrównanie spacjami na kolumny TSV, porównanie plików po ujednoliceniu wcięć"
---

# unexpand, expand i kolumny tekstowe

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zamieniasz wcięcia w obie strony, gdy tekst wyrównany spacjami ma
stać się kolumnami rozdzielonymi tabulatorami (TSV) albo gdy przed porównaniem plików trzeba ujednolicić
wcięcia.

## Spis treści

1. Para expand i unexpand
2. Zamiana w obie strony
3. Wyrównanie spacjami na kolumny TSV
4. Ujednolicenie przed porównaniem
5. Gdy to nie wystarcza
6. Typowe błędy

## 1. Para expand i unexpand

| Polecenie | Działanie |
|---|---|
| `expand` | zamienia tabulatory na spacje |
| `unexpand` | zamienia spacje na tabulatory |

`unexpand` jest odwrotnością `expand`. Oba przyjmują krok tabulacji opcją `-t`.

## 2. Zamiana w obie strony

Wcięcie tabulatorem rozwinięte do czterech spacji i zwinięte z powrotem daje oryginał:

```
printf '\ta\n' | expand -t 4 | unexpand -t 4 | cat -A     # ^Ia$
```

Ta własność pozwala sprawdzić, czy krok został dobrany poprawnie: jeśli po rozwinięciu i zwinięciu
plik się zmienia, krok nie pasuje do danych albo wcięcia nie są wielokrotnością kroku.

## 3. Wyrównanie spacjami na kolumny TSV

Tekst wyrównany spacjami do kolumn można zamienić na kolumny rozdzielone tabulatorami opcją `-a`:

```
printf 'a       b\n' | unexpand -a | cat -A     # a^Ib$
```

Siedem spacji sięga pozycji tabulacji 8, więc staje się jednym tabulatorem. Zasady:

- Działa tylko tam, gdzie ciąg spacji kończy się na pozycji tabulacji. Krok 8 to domyślny rozmiar
  kolumn; dla innej szerokości kolumn podaj `-t`.
- Dwie spacje w środku wiersza (`a  b`) przy kroku 8 zostają spacjami (zmierzone).
- Wartości zawierające spacje (np. „Jan Kowalski”) mogą zostać błędnie rozdzielone, bo `unexpand`
  nie zna struktury danych.
- Do pewnego rozdzielenia kolumn użyj narzędzia znającego format (`awk`, `mlr`, `qsv`), a do
  wyrównania kolumn tekstu `tabulate`.

## 4. Ujednolicenie przed porównaniem

Gdy dwa pliki różnią się tylko wcięciami (spacje i tabulatory), `diff` pokaże każdy wiersz jako
zmieniony. Ujednolić wcięcia przed porównaniem:

```
unexpand --first-only -t 4 a.txt > a.tab
unexpand --first-only -t 4 b.txt > b.tab
diff -u a.tab b.tab
```

Albo rozwiń oba pliki przez `expand -t 4`. Ważne, żeby oba były przekształcone tą samą metodą i tym
samym krokiem.

## 5. Gdy to nie wystarcza

| Potrzeba | Narzędzie |
|---|---|
| formatowanie kodu Go | `gofmt`, `goimports` |
| wyrównanie kolumn tekstu | `tabulate` |
| rozdzielenie kolumn po strukturze danych | `awk`, `mlr`, `qsv` |
| zamiana białych znaków innego rodzaju | `tr` |

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| po rozwinięciu i zwinięciu plik się zmienia | nieodpowiedni krok | dobierz `-t` do szerokości wcięć |
| kolumny TSV rozdzielone w złych miejscach | spacje w wartościach | narzędzie znające format danych |
| `diff` pokazuje wszystkie wiersze | różne rodzaje wcięć | ujednolicenie obu plików |
| nic się nie zmienia przy `-a` | ciągi spacji nie sięgają pozycji tabulacji | zmień krok `-t` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `unexpand` · danaco-id-0229 · plik `references/expand-i-kolumny.md`
