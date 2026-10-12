---
skill: glom
danaco-id: danaco-id-0137
program: glom
plik: references/diagnostyka-i-formaty.md
temat: "Opcje --debug, --inspect i --target-format, indeksy w specyfikacji, wejście listowe, przetwarzanie JSON Lines skryptem"
---

# Diagnostyka, formaty wejścia i JSON Lines w glom

## Kiedy czytać ten plik

Czytaj go, gdy ścieżka z indeksem nie działa (w tym ujemnym), gdy trzeba prześledzić, na którym kroku specyfikacja
zawodzi, gdy dane są literałem Pythona zamiast JSON albo gdy to samo mapowanie ma przejść przez plik JSON Lines.
Zapisy sprawdzono na serwerze (glom 25.12.0) na liście `[{"n":"A","p":{"c":1}},{"n":"B","p":{"c":2}}]`.

## Opcje pomocnicze

| Opcja | Zachowanie |
|---|---|
| `--debug` | przy błędzie wypisuje ślad kroków: `Target`, kolejne `Spec` i komunikat (`could not access 'zly', part 1 of Path('0', 'zly')`) |
| `--inspect` | uruchamia debugger `pdb` w funkcji `_trace`; w skrypcie bez terminala zawiesza się albo kończy z `bdb.BdbQuit`. Z `< /dev/null` kończy się kodem 1 po kilku wierszach śladu |
| `--target-format python` | dane są literałem Pythona wczytanym przez `ast.literal_eval`: krotki stają się listami, a wyrażenie z wywołaniem funkcji jest odrzucane (`malformed node or string`), więc nie wykona kodu |
| `--spec-format json` | specyfikacja zapisana jako JSON: `[{"nazwa":"n","c":"p.c"}]` daje `[{"c": 1, "nazwa": "A"}, {"c": 2, "nazwa": "B"}]` (klucze wyniku posortowane) |

## Lista na wejściu i indeksy

| Specyfikacja | Wynik dla przykładowej listy |
|---|---|
| `["n"]` (korzeń jest listą) | `["A", "B"]` |
| `"1.p.c"` z `--scalar` | `2` |
| `[("p","c")]` ze stdin | `[1, 2]` |
| `[T["p"]["c"]]` z `python-full` | `[1, 2]` |
| `len` z `python-full` i `--scalar` | `2` |
| `T[-1]["n"]` z `python-full` | `"B"` |
| `-1.n` | błąd `unknown flag "-1.n"`: pierwszy argument zaczynający się od `-` jest traktowany jak opcja |
| `-- '-1.n'` | błąd `unexpected positional arguments` |
| `(1, "n")` | `TypeError: expected spec to be dict, list, tuple, callable, string, or other Spec-like type, not: 1` |

Indeks podawaj wewnątrz napisowej ścieżki (`"1.n"`) albo przez `T[1]`; liczba całkowita jako element krotki nie
jest specyfikacją. Indeks ujemny działa tylko przez `T[-1]` w trybie `python-full`.

## Błędy wejścia

| Wejście | Komunikat | Kod |
|---|---|---|
| uszkodzony JSON na stdin | `could not load target data, got: JSONDecodeError: …` | 1 |
| brak pliku `--target-file` | `could not read target file 'nie.json', got: [Errno 2] …` | 1 |
| nieistniejący klucz | `PathAccessError … part 1 of Path('k', 'n')` | 1 |
| pusta lista `[]` ze specyfikacją `["n"]` | wynik `[]` | 0 |

## JSON Lines

Program przetwarza jeden dokument JSON na wywołanie; pętla powłoki po wierszach uruchamia interpreter dla każdego
z nich. Zamiast niej użyj `scripts/ndjson-glom.py`:

```bash
PY=/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko/bin/python
$PY -I "$SKILL_DIR/scripts/ndjson-glom.py" '{"miasto":"k.n"}' z.jsonl --pomijaj-bledy
```

Dla czterech wierszy, z których trzeci nie ma klucza `n`, wynik to trzy poprawne wiersze (`{"miasto": "Łódź"}`,
`{"miasto": "Kraków"}`, `{"miasto": "Gdańsk"}`), na stderr `wiersz 3: … could not access 'n'` i kod 1. Bez
`--pomijaj-bledy` przetwarzanie kończy się na pierwszym błędnym wierszu. Z `--pelna` specyfikacja może używać
`Coalesce`, `SKIP`, `T`, `sum`, `len` i lambd (`{"miasto":Coalesce("k.n",default="brak"),"suma":("p",sum)}`);
bez `--pelna` literał z `sum` jest odrzucany kodem 2. Specyfikacje z `--pelna` wykonują kod — nie pochodzą z danych klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glom` · danaco-id-0137 · plik `references/diagnostyka-i-formaty.md`
