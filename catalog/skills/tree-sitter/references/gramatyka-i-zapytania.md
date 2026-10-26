---
skill: tree-sitter
danaco-id: danaco-id-0899
program: tree-sitter
plik: references/gramatyka-i-zapytania.md
temat: "Projektowanie gramatyki (priorytety, pola, extras, word), składnia zapytań .scm, analiza kodu Pythona przez py-tree-sitter"
---

# Gramatyka i zapytania

Kiedy czytać ten plik: przy pisaniu reguł nowej gramatyki, przy błędzie konfliktu w
`tree-sitter generate`, przy pisaniu zapytań `.scm` z predykatami i przy analizie prawdziwego
kodu Pythona albo JS bez budowania gramatyki.

## Zasady projektowania reguł

- **Priorytety i łączność.** Reguła rekurencyjna `expr op expr` bez nich daje konflikt.
  `prec.left(N, …)` i `prec.right(N, …)`: wyższe N wiąże mocniej (mnożenie 2, dodawanie 1),
  `left` dla `a - b - c`, `right` dla potęgowania i przypisania. `conflicts: $ => [[…]]` tylko dla
  prawdziwej niejednoznaczności języka, nie do uciszania błędu.
- **Reguły ukryte** (nazwa od `_`, np. `_expr`) nie tworzą węzła — drzewo jest płytsze.
- **Pola** (`field('left', …)`) — zapytania odwołują się do roli (`left:`), nie do pozycji dziecka.
- **`extras`** — znaki dopuszczalne wszędzie (białe znaki, komentarze).
- **`word: $ => $.identyfikator`** — słowa kluczowe nie zlewają się z identyfikatorami.
- **Odporność na błędy** — parser zawsze zwraca drzewo z węzłami `ERROR` i `MISSING`; narzędzie
  oparte na gramatyce musi je sprawdzać.

## Konflikt priorytetów (sprawdzone 10.10.2026)

```javascript
binary: $ => choice(
  seq(field('left', $._expr), '+', field('right', $._expr)),
  seq(field('left', $._expr), '*', field('right', $._expr)),
),
```

`tree-sitter generate` kończy się „Unresolved conflict for symbol sequence”. Po zamianie na
`prec.left(1, seq(… '+' …))` i `prec.left(2, seq(… '*' …))` wejście `1 + 2 * 3 + 4` daje
`(binary left: (binary left: (number) right: (binary …)) right: (number))`, czyli
`(1 + (2 * 3)) + 4`. Sprawdzaj kształt drzewa na takich przykładach, nie tylko brak błędu.

## Składnia zapytań .scm

| Składnia | Znaczenie |
|---|---|
| `(binary left: (number) @lewa)` | węzeł z polem, przechwycenie `@lewa` |
| `((number) @n (#eq? @n "3"))` | predykat równości; także `#match? @x "^re"`, `#not-eq?`, `#any-of? @x "a" "b"` |
| `(block . (expression_statement (string)))` | kotwica `.` — pierwsze dziecko (np. docstring) |
| `(…)?`, `(…)*`, `(…)+` | opcjonalne, powtórzenia |
| `[(a) (b)] @x` | alternatywa |
| `(ERROR) @e`, `(MISSING) @m` | błędy składni |
| `_`, `(_)` | dowolny węzeł, dowolny węzeł nazwany |
| `"="` | węzeł anonimowy (literał z gramatyki) |

Zapytanie `((number) @n (#eq? @n "3"))` z `(binary left: (number) @lewa)` na `1 + 2 * 3 + 4`
zwróciło `lewa` dla `1` i `2` oraz `n` dla `3`.

## Kod Pythona bez budowania gramatyki (py-tree-sitter, sprawdzone 01.10.2026)

Wiązania Pythona z gotową gramatyką z PyPI (py-tree-sitter 0.26.0, tree-sitter-python 0.25.0):

```python
import sys, tree_sitter_python as tspy
from tree_sitter import Language, Parser, Query, QueryCursor
PY = Language(tspy.language())
drzewo = Parser(PY).parse(open(sys.argv[1], 'rb').read())
q = Query(PY, """
(function_definition name: (identifier) @nazwa
  body: (block . (expression_statement (string))? @doc))
(call function: (identifier) @f (#eq? @f "print")) @wywolanie
""")
for wzorzec, cap in QueryCursor(q).matches(drzewo.root_node):
    if wzorzec == 0:
        n = cap['nazwa'][0]
        print("funkcja", n.text.decode(), "linia", n.start_point[0] + 1,
              "docstring" if 'doc' in cap else "BEZ docstringu")
    else:
        print("print() w linii", cap['wywolanie'][0].start_point[0] + 1)
print("has_error:", drzewo.root_node.has_error)
```

```bash
uv run -q --with tree-sitter --with tree-sitter-python python zapytanie.py probka.py
```

Wynik w 0,22 s: funkcje z informacją o docstringu, wiersze `print()`, `has_error: False`. Inne
języki: `tree-sitter-javascript`, `tree-sitter-go`, `tree-sitter-rust` tym samym wzorcem.
Lokalizacja błędów: rekurencyjnie po `node.children`, zgłaszając węzły z `type == 'ERROR'`
albo `is_missing` i ich `start_point`. Do jednorazowego wyszukania wzorca prościej `ast-grep`;
wiązania — gdy potrzebna własna logika (raport, metryki).

## Pozostałe polecenia

`build` kompiluje parser do biblioteki współdzielonej (`--wasm` — do WebAssembly, wymaga
Emscripten), `tags` generuje tagi definicji i odwołań z `queries/tags.scm` (wymaga rejestracji
jak `highlight`), `version` podnosi wersję gramatyki w `tree-sitter.json`, `fuzz` sprawdza
parser losowo zmienionym wejściem — przydatne, gdy gramatyka ma czytać dane od klientów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tree-sitter` · danaco-id-0899 · plik `references/gramatyka-i-zapytania.md`
