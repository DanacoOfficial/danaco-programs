---
skill: xargs
danaco-id: danaco-id-0369
program: xargs
plik: references/rownolegle-przetwarzanie.md
temat: "Równoległe przetwarzanie xargs -P: zależność od -n, dobór liczby procesów, kolejność wyjścia, pomiar przyspieszenia, kiedy parallel"
---

# Równoległe przetwarzanie z `xargs -P`

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz przetwarzać pliki na kilku rdzeniach, `-P` nie przyspiesza pracy, kolejność wyjścia jest nieprzewidywalna albo musisz zdecydować między `xargs` a `parallel`. Fakty z rejestru (zweryfikowano 2026-10-01) i prób z 01.10.2026.

## `-P` wymaga `-n`

- Opcja `-P N` uruchamia do N procesów jednocześnie.
- Bez `-n` (lub `-I`) `xargs` przekazuje wszystkie argumenty jednemu procesowi, więc nie ma czego rozdzielić.
- Równoległość wymaga `-n 1` (jeden plik na proces) albo `-n N` (porcja na proces).
- Przykład: `printf 'a\0b\0' | xargs -0 -P2 echo` wypisze `a b` w jednym wierszu, jednym wywołaniem; `xargs -0 -n1 -P2 echo` wypisze `a` i `b` osobnymi procesami.

## Pomiar przyspieszenia

Osiem zadań po 0,5 s każde (sprawdzone):

| Wywołanie | Czas |
|---|---|
| sekwencyjnie | 4,05 s |
| `-P 4` | 1,03 s |

Wniosek: przy zadaniach niezależnych czas spada niemal proporcjonalnie do liczby procesów, aż do wyczerpania rdzeni lub przepustowości dysku.

## Dobór liczby procesów

- `-P` nie większe niż przydział procesora dla zadania.
- Na serwerze współdzielonym nie przekraczaj liczby rdzeni przydzielonych zadaniu.
- Zadania wejścia-wyjścia (dysk, sieć) saturują dysk lub łącze wcześniej niż rdzenie; zwiększanie `-P` ponad to nic nie daje.
- Ciężkie programy (kodowanie wideo, render) uruchamiaj z małym `-P` i pod `nice`.

## Kolejność wyjścia

- Procesy kończą się w różnej kolejności, więc wyjście z `-P` jest nieuporządkowane.
- Wiersze z różnych procesów mogą się przeplatać, jeśli polecenie pisze wiele wierszy.
- Gdy kolejność ma znaczenie, każdy proces powinien pisać do osobnego pliku, a wynik należy złożyć po zakończeniu.
- Do deterministycznego porównania posortuj wyjście: `... | sort`.
- Gdy potrzebna jest zachowana kolejność wyjścia, wznawianie lub podstawienia nazw plików, wybierz `parallel`.

## Wzorce

### Przetwarzanie obrazów równolegle

```
find . -name '*.png' -print0 | xargs -0 -P 8 -n 1 oxipng -o 4
```

### Przetwarzanie plików skryptem

```
find dane -name '*.tsv' -print0 | xargs -0 -r -P 4 -n 1 ./przetworz.sh
```

`-n 1` oznacza jeden plik na wywołanie, a `-P` nie powinno przekraczać przydziału procesora zadania.

### Porcje po kilka plików

```
find . -name '*.log' -print0 | xargs -0 -r -P 4 -n 20 gzip
```

## Kiedy `parallel` zamiast `xargs`

| Potrzeba | Narzędzie |
|---|---|
| prosta lista plików, polecenie z argumentem na końcu | `xargs` |
| zachowana kolejność wyjścia | `parallel` |
| wznawianie przerwanego przetwarzania | `parallel` |
| podstawienia nazw plików (część nazwy, rozszerzenie) | `parallel` |
| `-I {}` w środku polecenia, proste przypadki | `xargs` |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-P` nie przyspiesza | brak `-n`, wszystko w jednym procesie | `-n 1` albo `-n N` |
| przeplecione wiersze wyjścia | procesy piszą jednocześnie | osobne pliki wyjściowe |
| serwer obciążony | `-P` zbyt duże | `-P` nie większe niż przydział, `nice` |
| nieprzewidywalna kolejność | równoległe zakończenia | `sort` albo `parallel` |
| błąd jednego zadania niezauważony | brak sprawdzenia kodu | `set -o pipefail`, kod wyjścia `xargs` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xargs` · danaco-id-0369 · plik `references/rownolegle-przetwarzanie.md`
