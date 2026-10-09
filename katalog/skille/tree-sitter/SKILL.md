---
name: tree-sitter
description: "tree-sitter CLI 0.25 — narzędzie deweloperskie do TWORZENIA, TESTOWANIA i ODPYTYWANIA gramatyk składniowych (parserów przyrostowych) niezależnie od konkretnego języka programowania — generowanie parsera z opisu `grammar.js`, parsowanie plików do drzewa składni, zapytania w języku zapytań tree-sitter (`.scm`), podświetlanie składni, generowanie tagów definicji/odwołań i testy korpusowe. Sięgaj po ten skill, gdy trzeba zbudować parser dla NOWEGO/niestandardowego formatu tekstowego (własny DSL, format konfiguracji klienta, stary format danych), napisać/zdebugować zapytanie `.scm` używane potem przez `ast-grep`/edytor, albo zrozumieć strukturę drzewa składni istniejącego języka na potrzeby innego narzędzia; także zapytania `.scm` na prawdziwym kodzie Pythona/JS przez wiązania py-tree-sitter (uv --with) i wykrywanie węzłów ERROR/MISSING. NIE jest to gotowy zestaw wyszukiwania w istniejącym kodzie wielu języków „od ręki” — do tego służy `ast-grep` (używa tree-sitter pod spodem, z gramatykami popularnych języków już wbudowanymi)."
license: tree-sitter (CLI i biblioteka runtime) — licencja MIT — bez ograniczeń użycia komercyjnego. Poszczególne gramatyki językowe (tree-sitter-python, tree-sitter-javascript itd.) publikowane są zwykle na tej samej licencji MIT przez społeczność, ale są to osobne repozytoria — sprawdź licencję konkretnej gramatyki przed jej wykorzystaniem, jeśli pochodzi spoza tego serwera.
---

# tree-sitter — tworzenie i testowanie gramatyk składniowych

## 1. Do czego służy i kiedy sięgać

`tree-sitter` to CLI projektu Tree-sitter — silnika parsowania przyrostowego, który zamienia tekst
źródłowy w **drzewo składni** (konkretne drzewo składniowe, CST) na podstawie gramatyki opisanej w
pliku `grammar.js`. To narzędzie **deweloperskie do budowania i debugowania samych gramatyk**, a nie
gotowy zestaw parserów do wszystkich języków — w przeciwieństwie do `ast-grep` (który UŻYWA
tree-sitter z już wbudowanymi gramatykami popularnych języków do wyszukiwania strukturalnego w
ISTNIEJĄCYM kodzie), `tree-sitter` CLI zaczyna z **pustym zestawem gramatyk** i to Ty (albo
gramatyka pobrana skądinąd) dostarczasz opis języka. Wersja na serwerze: **0.25.9**
(`tree-sitter --version`).

**Mocne strony:**
- **Parsowanie przyrostowe** (cecha silnika, nie tylko CLI) — biblioteka potrafi zaktualizować
  drzewo składni po edycji fragmentu tekstu bez pełnego re-parsowania całego pliku (istotne przy
  integracji z edytorem/LSP, mniej istotne przy jednorazowym wywołaniu CLI).
- **Własny język zapytań** (`.scm`, składnia zbliżona do Scheme/S-expression) do dopasowywania
  wzorców w drzewie składni — ten sam mechanizm zasila podświetlanie składni, generowanie tagów
  (`tags`) i wyszukiwanie strukturalne w `ast-grep`.
- **Testy korpusowe wbudowane** (`tree-sitter test`) — format plików `test/corpus/*.txt` z parą
  „kod źródłowy → oczekiwane drzewo” do regresyjnego sprawdzania gramatyki przy jej rozwoju.
- **Generowanie parsera w C** — `tree-sitter generate` produkuje czysty kod C (`parser.c`),
  kompilowalny do biblioteki współdzielonej używanej potem przez inne narzędzia (edytory, `ast-grep`,
  biblioteki wiązań językowych).

**Kiedy NIE używać i czym zastąpić:**
- **Wyszukiwanie strukturalne w istniejącym kodzie popularnego języka** (Python, JS, Go, Rust...) →
  `ast-grep` — ma te gramatyki JUŻ wbudowane, nie trzeba niczego pisać ani generować.
- **Strukturalne diffowanie dwóch wersji pliku** → `difft` — też oparty o tree-sitter, ale gotowy do
  użycia bez pisania gramatyki.
- **Indeks symboli/definicji w dużym repozytorium wielu języków** → `ctags`/`gopls`/language-server
  konkretnego języka — dojrzalsze i pełniejsze niż ręcznie pisane `tags.scm` dla nowej gramatyki.
- **Parsowanie formatu, dla którego JUŻ istnieje solidny parser w Pythonie/innym języku** (JSON, YAML,
  XML, CSV) → użyj dedykowanej biblioteki (`jq`, `yq`, `xmllint`) zamiast budować od zera gramatykę
  tree-sitter dla dobrze znanego formatu.
- **Jednorazowe sprawdzenie „czy ten plik jest poprawnym JSON/YAML”** → walidator formatu, nie
  budowa całej gramatyki.

**Zamienniki na serwerze:** `ast-grep` (wyszukiwanie/przepisywanie strukturalne w istniejących
językach z gotowymi gramatykami), `difft` (diff strukturalny gotowy do użycia).

## 2. Uruchamianie na serwerze Nexusa

```
tree-sitter --version
# tree-sitter 0.25.9
```
`/danaco-nexus/danaco-programs/bin/tree-sitter` — pakiet systemowy. **Praca w pełni bez sieci i bez ekranu**, tylko CPU —
generowanie parsera kompiluje kod C w tle (przy pierwszym `parse`/`query` w katalogu danej gramatyki),
co jest jedynym realnie obciążającym CPU krokiem, i to rzędu pojedynczych–kilkudziesięciu
milisekund dla małej gramatyki testowej (patrz przepisy).

**Warunki piaskownicy agenta — kluczowe ograniczenie potwierdzone testem:** `tree-sitter init`
(interaktywny kreator nowego projektu gramatyki, pytający o nazwę/autora/licencję) **wymaga
prawdziwego terminala i kończy się błędem `IO error: not a terminal`** w środowisku bez TTY — a
piaskownica agenta `run_program` nie daje interaktywnego terminala. **Obejście potwierdzone testem:
pomiń `tree-sitter init` całkowicie** — napisz `grammar.js` ręcznie w pustym katalogu i od razu
`tree-sitter generate` (przepisy 4–5) zadziała bez inicjalizacji, z jedynie kosmetycznym ostrzeżeniem
o starszej wersji formatu (ABI 14 zamiast 15) z powodu brakującego pliku `tree-sitter.json` — który
też można dopisać ręcznie (przepis 9), bez interaktywnego kreatora.

Domyślny katalog konfiguracji to `~/.config/tree-sitter/config.json` (Linux) — zawiera
`parser-directories` (gdzie CLI szuka ZAINSTALOWANYCH gramatyk dla `highlight`/`tags`/`dump-languages`,
domyślnie `~/github`, `~/src`, `~/source`, `~/projects`, `~/dev`, `~/git`) i motyw kolorów do
`highlight`. W piaskownicy zadania, gdzie `$HOME`/katalog roboczy znika po zakończeniu, ustaw
`XDG_CONFIG_HOME` na katalog roboczy zadania PRZED `tree-sitter init-config`, żeby konfiguracja
(i ewentualnie zainstalowane gramatyki) nie mieszały się między zadaniami.

## 3. Przegląd poleceń istotnych w praktyce

| Polecenie | Rola |
|---|---|
| `init-config` | generuje domyślny plik konfiguracyjny (`parser-directories`, motyw kolorów) |
| `init` | interaktywny kreator NOWEGO projektu gramatyki — **nie działa bez TTY** (patrz sekcja 2), pomiń w piaskownicy |
| `generate` | generuje parser C z `grammar.js` w bieżącym katalogu (`grammar.json`, `node-types.json`, `src/parser.c`) |
| `parse PLIK` | parsuje plik gramatyką z BIEŻĄCEGO katalogu projektu (nie wymaga rejestracji w `parser-directories`) — wypisuje drzewo S-expression z zakresami wiersz/kolumna |
| `parse --stat PLIK` | jak wyżej, plus statystyki szybkości parsowania (bajty/ms) |
| `query PLIK.scm PLIK_ZRODLOWY` | uruchamia zapytanie `.scm` na pliku, wypisuje dopasowane przechwycenia (`capture`) z dokładnym tekstem |
| `test` | uruchamia testy korpusowe z `test/corpus/*.txt` (format: nagłówek `===`, kod źródłowy, `---`, oczekiwane drzewo S-expression) |
| `highlight PLIK` | koloruje plik wg `queries/highlights.scm` **zarejestrowanej** gramatyki — wymaga, żeby plik leżał pod jednym z `parser-directories` ALBO gramatyka była zarejestrowana przez `tree-sitter.json` (patrz pułapka w sekcji 5) |
| `tags PLIK` | generuje listę tagów definicji/odwołań wg `queries/tags.scm` — te same wymagania rejestracji co `highlight` |
| `dump-languages` | wypisuje wszystkie gramatyki, jakie CLI widzi w skonfigurowanych `parser-directories` |
| `build [--wasm]` | kompiluje parser do biblioteki współdzielonej (`.so`/`.dylib`) albo modułu WebAssembly do użycia w innych narzędziach/przeglądarce |

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/tree-sitter/`, `XDG_CONFIG_HOME` ustawiony na podkatalog roboczy —
zbudowano od zera minimalną gramatykę `kv` (format `klucz=wartość`, jedna para na linię), żeby
zademonstrować PEŁNY cykl życia gramatyki tree-sitter, nie tylko użycie gotowej.

**1. Wersja i konfiguracja startowa**
```
tree-sitter --version
tree-sitter init-config
```
Wynik potwierdzony testem: `tree-sitter 0.25.9`; `init-config` zapisał
`config/tree-sitter/config.json` z sekcją `parser-directories` (domyślnie `~/github`, `~/src`,
`~/source`, `~/projects`, `~/dev`, `~/git`) i pełnym motywem kolorów (np. `"property": 124`,
`"string": 28` — kody kolorów terminala ANSI 256, wykorzystane potem w przepisie 10).

**2. Brak jakiejkolwiek gramatyki na starcie**
```
tree-sitter dump-languages
```
Wynik potwierdzony testem: **pusty wynik** — serwer nie ma żadnej gramatyki fabrycznie
zarejestrowanej dla CLI `tree-sitter` (w przeciwieństwie do `ast-grep`, który ma gramatyki
wbudowane we własnym pakiecie, niezależnie od tego CLI).

**3. Pułapka: `tree-sitter init` wymaga terminala interaktywnego**
```
tree-sitter init --update
```
Wynik potwierdzony testem: `IO error: not a terminal` — kreator projektu pyta o dane (nazwa,
autor, licencja) i nie ma trybu w pełni bezobsługowego w tej wersji. **W piaskownicy agenta pomiń
ten krok całkowicie** i przejdź od razu do ręcznego napisania plików (przepis 4).

**4. Ręczne napisanie minimalnej gramatyki (obejście braku `init`)**
```javascript
module.exports = grammar({
  name: 'kv',
  rules: {
    plik: $ => repeat($.wpis),
    wpis: $ => seq($.klucz, '=', $.wartosc, '\n'),
    klucz: $ => /[a-zA-Z_][a-zA-Z0-9_]*/,
    wartosc: $ => /[^\n]+/,
  }
});
```
Zapisane jako `grammar.js` w pustym katalogu — bez żadnego innego pliku, bez `tree-sitter init`.

**5. Generowanie parsera**
```
tree-sitter generate
```
Wynik potwierdzony testem: **22 ms**, powstały pliki `grammar.json`, `node-types.json`,
`src/parser.c`, `src/tree_sitter/` — z ostrzeżeniem `No tree-sitter.json file found ... Using ABI
version 14 instead` (nowszy format ABI 15 wymaga manifestu `tree-sitter.json`, który tu jeszcze nie
istnieje — patrz przepis 9). Ostrzeżenie nie przerywa działania — parser w ABI 14 jest w pełni
funkcjonalny.

**6. Parsowanie pliku w nowym języku — bez żadnej rejestracji**
```
tree-sitter parse ../../przyklad.kv
```
(plik `przyklad.kv`: `nazwa_klienta=Danaco` / `port=8080`). Wynik potwierdzony testem — poprawne
drzewo składni z dokładnymi zakresami wiersz/kolumna:
```
(plik [0, 0] - [2, 0]
  (wpis [0, 0] - [1, 0]
    (klucz [0, 0] - [0, 13])
    (wartosc [0, 14] - [0, 20]))
  (wpis [1, 0] - [2, 0]
    (klucz [1, 0] - [1, 4])
    (wartosc [1, 5] - [1, 9])))
```
**Kluczowe:** `parse` działa od razu w katalogu WYGENEROWANEJ gramatyki, bez potrzeby rejestracji w
`parser-directories` — to inny mechanizm niż `highlight`/`tags` (patrz przepis 7–8).

**7. Zapytanie `.scm` na wygenerowanym parserze**
```scheme
(klucz) @property
(wartosc) @string
```
```
tree-sitter query queries/highlights.scm ../../przyklad.kv
```
Wynik potwierdzony testem: cztery przechwycenia z dokładnym tekstem —
`capture: 0 - property ... text: "nazwa_klienta"`, `capture: 1 - string ... text: "Danaco"`, analogicznie
dla `port`/`8080`. To DOKŁADNIE ten sam mechanizm zapytań, którego używają `highlight` i `tags`
wewnętrznie — `query` jest najwygodniejszym sposobem debugowania nowego pliku `.scm` KROK PO KROKU,
zanim podepnie się go pod `highlight`/`tags`/`ast-grep`.

**8. Pułapka: `highlight`/`tags` wymagają rejestracji gramatyki, `parse`/`query` nie**
```
tree-sitter highlight ../../przyklad.kv
```
Wynik potwierdzony testem: `No language found for path ... please ensure the path ... is inside one
of the following directories ...` (lista `parser-directories` z configu, przepis 1) — **`highlight`
i `tags` szukają języka przez dopasowanie ścieżki/rozszerzenia pliku do ZAREJESTROWANYCH gramatyk w
config.json, NIE przez wykrycie „jesteśmy w katalogu projektu gramatyki”** — zupełnie inna logika
niż `parse`/`query`, które działają lokalnie. Ta sama sytuacja dla `tags`.

**9. Naprawa: rejestracja gramatyki przez `tree-sitter.json` — pierwsza próba i realny błąd**
```json
{
  "grammars": [{"name":"kv","camelcase":"Kv","scope":"source.kv","path":".","file-types":["kv"],"highlights":"queries/highlights.scm"}]
}
```
```
tree-sitter generate
```
Wynik potwierdzony testem: `Failed to parse tree-sitter.json -- missing field 'metadata' at line 12
column 1` — w wersji 0.25 manifest **wymaga** dodatkowo pola `metadata` (przynajmniej
`{"version": "0.1.0"}`) na najwyższym poziomie, czego żadna oficjalna komunikacja błędu nie
podpowiada wprost przy pierwszym podejściu — trzeba dodać je ręcznie.

**10. Naprawa dokończona — pełna rejestracja i działający `highlight`**
```json
{
  "grammars": [{"name":"kv","camelcase":"Kv","scope":"source.kv","path":".","file-types":["kv"],"highlights":"queries/highlights.scm"}],
  "metadata": {"version": "0.1.0"}
}
```
Po skopiowaniu katalogu gramatyki do `~/dev/tree-sitter-kv` (jeden z domyślnych
`parser-directories`) i ponownym `tree-sitter generate`:
```
tree-sitter dump-languages
tree-sitter highlight przyklad.kv
```
Wynik potwierdzony testem: `dump-languages` teraz pokazuje `scope: source.kv`, `file_types: ["kv"]`,
`highlights: Some(["queries/highlights.scm"])`; `highlight` wypisał tekst z **prawdziwymi kodami
kolorów ANSI 256 zgodnymi z motywem z config.json** (`\e[38;5;124m` dla `nazwa_klienta`/`port` —
kolor 124 przypisany do `property` w motywie z przepisu 1, `\e[38;5;28m` dla `Danaco`/`8080` — kolor
`string`) — pełny cykl od pustego katalogu do działającego podświetlania składni potwierdzony od
początku do końca.

**11. Testy korpusowe gramatyki**
```
test/corpus/podstawowe.txt:
==================
Prosty wpis
==================

klucz=wartosc

---

(plik
  (wpis
    (klucz)
    (wartosc)))
```
```
tree-sitter test
```
Wynik potwierdzony testem: `1. ✓ Prosty wpis`, `Total parses: 1; successful parses: 1; failed
parses: 0; success percentage: 100.00%; average speed: 2333 bytes/ms` — mechanizm regresyjny do
pilnowania, że dalszy rozwój gramatyki (nowe reguły) nie psuje wcześniej działających konstrukcji.

**12. Statystyki szybkości parsowania**
```
tree-sitter parse --stat ../../przyklad.kv
```
Wynik potwierdzony testem: to samo drzewo co przepis 6, plus `average speed: 3444 bytes/ms` —
przy pracy nad wydajnością gramatyki dla dużych plików to pierwszy wskaźnik do śledzenia w czasie.

**Polecenia dostępne, ale nieużyte w przepisach powyżej** (z `tree-sitter --help`, do kompletności
obrazu CLI): `version` — podnosi numer wersji gramatyki w jej własnym `tree-sitter.json` (analogicznie
do `npm version`, do zarządzania wydaniami gramatyki jako osobnego pakietu); `fuzz` — fuzzing samego
parsera losowymi/zmutowanymi danymi wejściowymi w poszukiwaniu awarii/zawieszeń silnika na
nietypowym wejściu (przydatne przy gramatyce, która ma parsować dane od niezaufanego źródła, np.
format wgrywany przez klienta); `complete` — generuje skrypt autouzupełniania powłoki (bash/zsh/fish)
dla samego CLI `tree-sitter`, bez związku z konkretną gramatyką. `build --wasm` kompiluje
wygenerowany parser do modułu WebAssembly zamiast natywnej biblioteki współdzielonej — do użycia w
przeglądarce albo w środowiskach bez kompilatora C dla architektury docelowej; wymaga zainstalowanego
zestawu Emscripten, którego dostępność na tym serwerze nie była przedmiotem testów w tej sesji —
przed poleganiem na tej ścieżce sprawdź `tree-sitter build --wasm` na małej gramatyce testowej i
potraktuj uczciwie brak Emscripten jako „nie wykonano — brak zależności”, jeśli się pojawi.

## 4a. Pisanie gramatyki i zapytań — wiedza, która decyduje o jakości

**Zasady projektowania gramatyki:**
- **Priorytety i łączność** — reguły rekurencyjne (`expr op expr`) bez nich dają konflikt przy
  `tree-sitter generate`. `prec.left(N, …)` / `prec.right(N, …)`: wyższe N wiąże mocniej
  (mnożenie 2, dodawanie 1), `left` dla `a - b - c`, `right` dla potęgowania i przypisania.
  `conflicts: $ => [[…]]` (GLR) tylko dla prawdziwych niejednoznaczności języka — nie jako sposób na
  uciszenie błędu.
- **Reguły ukryte** (`_expr`, nazwa od `_`) nie tworzą węzła — drzewo jest płytsze, zapytania prostsze.
- **Pola** (`field('left', …)`) — zapytania odwołują się do roli (`left:`), a nie do pozycji dziecka;
  zmiana kolejności w gramatyce nie psuje zapytań.
- **`extras`** — białe znaki i komentarze dopuszczalne wszędzie (`extras: $ => [/\s/, $.comment]`).
- **`word: $ => $.identifier`** — słowa kluczowe nie zlewają się z identyfikatorami (`iffy` ≠ `if`).
- **Odporność na błędy** — tree-sitter zawsze buduje drzewo, wstawiając `ERROR` (nadmiarowy tekst)
  albo węzły `MISSING` (brakujący token). Narzędzie oparte na gramatyce musi to sprawdzać
  (`has_error`), inaczej przetworzy kod niepoprawny jak poprawny.
- **Testy korpusowe obejmują przypadki błędne** (oczekiwane `(ERROR)`), priorytety (`1 + 2 * 3`),
  łączność (`1 - 2 - 3`) i pustą treść.

**Zapytania `.scm` — ściągawka:**

| Składnia | Znaczenie |
|---|---|
| `(binary left: (number) @lewa)` | węzeł z polem, przechwycenie `@lewa` |
| `((number) @n (#eq? @n "3"))` | predykat równości tekstu; też `#match? @x "^re"`, `#not-eq?`, `#any-of? @x "a" "b"` |
| `(block . (expression_statement (string)))` | kotwica `.` — pierwsze dziecko (np. docstring) |
| `(…)?`, `(…)*`, `(…)+` | opcjonalne / powtórzenia |
| `[(a) (b)] @x` | alternatywa |
| `(ERROR) @e`, `(MISSING) @m` | błędy składni |
| `_` / `(_)` | dowolny węzeł / dowolny węzeł nazwany |

**Przepis 13 — konflikt priorytetów i jego naprawa (sprawdzone 01.10.2026).**
```javascript
binary: $ => choice(
  seq(field('left', $._expr), '+', field('right', $._expr)),
  seq(field('left', $._expr), '*', field('right', $._expr)),
),
```
`tree-sitter generate` → `Unresolved conflict for symbol sequence: _expr '+' _expr • '+' …`.
Po zmianie na `prec.left(1, seq(… '+' …))` i `prec.left(2, seq(… '*' …))` parsowanie
`1 + 2 * 3 + 4`:
```
(binary left: (binary left: (number) right: (binary left: (number) right: (number))) right: (number))
```
czyli `(1 + (2 * 3)) + 4` — mnożenie wiąże mocniej, dodawanie lewostronnie. Sprawdzaj drzewo na
takich przykładach, nie tylko brak błędu generowania.

**Przepis 14 — błąd składni w wejściu: kod wyjścia i węzeł ERROR.**
```bash
echo '1 + * 3' > z.calc && tree-sitter parse z.calc; echo $?
```
Wynik: drzewo z `(ERROR [0, 4] - [0, 5])` wewnątrz `binary`, wiersz podsumowania
`z.calc  Parse: 0.03 ms … (ERROR [0, 4] - [0, 5])` i **kod 1**. W skrypcie kod wyjścia
`tree-sitter parse` jest gotową bramką „plik poprawny składniowo według gramatyki”.

**Przepis 15 — zapytanie z predykatem w CLI.**
```bash
printf '((number) @n (#eq? @n "3"))\n(binary left: (number) @lewa)\n' > q.scm
tree-sitter query q.scm t.calc
```
Wynik: `pattern: 1 … lewa … text: 1`, `pattern: 1 … lewa … text: 2`, `pattern: 0 … n … text: 3`.

**Przepis 16 — zapytania na prawdziwym kodzie Pythona (gramatyka z PyPI, bez budowania).**
Na serwerze nie ma gotowych gramatyk dla CLI; wiązania Pythona z gotową gramatyką działają przez
`uv` (py-tree-sitter 0.26.0, tree-sitter-python 0.25.0, sprawdzone 01.10.2026):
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
Wynik (0,22 s): `funkcja brutto linia 1 docstring`, `funkcja raport linia 5 BEZ docstringu`,
`print() w linii 6`, `has_error: False`. Inne języki: pakiety `tree-sitter-javascript`,
`tree-sitter-go`, `tree-sitter-rust`… tym samym wzorcem. Do jednorazowego wyszukania wzorca
prościej `ast-grep`; ten przepis — gdy potrzebna własna logika (raport, metryki, refaktoryzacja).

**Przepis 17 — lokalizacja błędów składni w cudzym kodzie.**
```python
def chodz(n):
    if n.type == 'ERROR' or n.is_missing:
        print(('MISSING ' + n.type) if n.is_missing else 'ERROR', 'linia', n.start_point[0] + 1,
              'kol', n.start_point[1] + 1)
    for c in n.children:
        chodz(c)
```
Dla `def f(x:` / `    return x +` wynik: `ERROR linia 1 kol 1`, `ERROR linia 2 kol 5`,
`has_error: True`. Przydatne do raportu „które pliki parser odrzuca” przed masową analizą.

## 5. Jakość, wydajność, limity, pułapki

- **Poziom studyjny:** gramatyka produkcyjna (nie testowa) zawsze z pełnym `tree-sitter.json`
  (włącznie z `metadata.version`, przepis 9), testami korpusowymi pokrywającymi realne przypadki
  brzegowe składni (nie tylko jeden szczęśliwy przypadek jak w przepisie 11), i jawnym `queries/
  highlights.scm`/`queries/tags.scm`, jeśli gramatyka ma być używana do podświetlania/nawigacji, nie
  tylko do samego parsowania.
- **Wydajność:** generowanie małej gramatyki testowej — 22 ms; parsowanie małego pliku — tysiące
  bajtów/ms (2333–3444 w testach) — dla realnych plików źródłowych rzędu dziesiątek KB spodziewaj
  się nadal pojedynczych milisekund. Największy jednorazowy koszt to kompilacja `parser.c` do kodu
  maszynowego przy pierwszym użyciu w danym katalogu (niezmierzona osobno w testach, ale niewidoczna
  jako osobne opóźnienie w normalnym `parse` — CLI zarządza tym cache'owaniem samo).
- **Pułapka `init` bez TTY** (przepis 3) — zawsze pomijaj, pisz pliki ręcznie.
- **Pułapka `parse`/`query` vs `highlight`/`tags`** (przepisy 6–8) — dwa RÓŻNE mechanizmy
  wykrywania języka w tym samym CLI: lokalny katalog projektu kontra rejestr `parser-directories`.
  Nie zakładaj, że „skoro `parse` działa, to `highlight` też zadziała” — to nieprawda bez dodatkowej
  rejestracji (przepisy 9–10).
- **Pułapka `tree-sitter.json` bez `metadata`** (przepis 9) — komunikat błędu nie podpowiada
  dokładnie, jakiego pola brakuje w sposób oczywisty dla kogoś piszącego ten plik pierwszy raz;
  zawsze dodawaj `"metadata": {"version": "0.1.0"}` na najwyższym poziomie manifestu.
- **Limit — brak gramatyk fabrycznych** (przepis 2) — to CIĘŻSZE narzędzie niż `ast-grep` do
  jednorazowego zadania „przeszukaj istniejący kod Pythona/JS” — użyj `ast-grep` do tego, `tree-sitter`
  CLI dopiero gdy trzeba obsłużyć format, dla którego żadna gotowa gramatyka nie istnieje.
- **`$HOME`/konfiguracja globalna w piaskownicy** — zawsze `XDG_CONFIG_HOME` ustawiony na katalog
  roboczy zadania (sekcja 2), inaczej `init-config`/rejestracje gramatyk mieszają się z innymi
  zadaniami/zostają po zniknięciu katalogu roboczego bez żadnego efektu przy następnym zadaniu (bo
  `$HOME` per zadanie i tak nie jest trwały) — jawne `XDG_CONFIG_HOME` w obrębie JEDNEGO wywołania to
  jedyny sposób na spójne zachowanie w obrębie tego samego zadania.

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`ast-grep`** — gdy docelowy język JEST popularny (Python, JS/TS, Go, Rust, Java...), zamiast
  budować własną gramatykę od zera, użyj `ast-grep` — gramatyka już tam jest, `tree-sitter` CLI
  zostaw do (a) debugowania WŁASNYCH zapytań `.scm` na małym wycinku przez `query` (przepis 7,
  szybsza iteracja niż przez pełny `ast-grep`), (b) języków, których `ast-grep` nie obsługuje.
- **`difft`** — diff strukturalny gotowych języków, ta sama biblioteka tree-sitter pod spodem, bez
  potrzeby pisania gramatyki.
- **`cc`/kompilator C** — `tree-sitter generate` produkuje kod C (`parser.c`); do użycia gramatyki
  poza samym CLI (wiązania Node/Python/Rust, wtyczka edytora) potrzebna kompilacja tego kodu do
  biblioteki współdzielonej — `tree-sitter build` robi to automatycznie.
- **Weryfikacja wyniku bez GUI**: `tree-sitter test` (przepis 11 — bramka regresyjna „gramatyka
  nadal parsuje to, co powinna”), `tree-sitter parse PLIK` na ręcznie przygotowanym przypadku
  brzegowym (bramka szybka, bez pisania formalnego testu korpusowego), `tree-sitter query
  queries/PLIK.scm PLIK_TESTOWY` (bramka: zapytanie faktycznie łapie to, co powinno, zanim podepniesz
  je pod `highlight`/`tags`/inne narzędzie).

**Węzły nazwane a anonimowe w wyniku `parse`:** drzewo z przepisu 6 pokazuje wyłącznie węzły
**nazwane** (`plik`, `wpis`, `klucz`, `wartosc`) — literały gramatyki podane wprost jako tekst (`'='`,
`'\n'` w regule `wpis`) są węzłami **anonimowymi** i domyślnie NIE pojawiają się w wydruku `parse`
(pokazywane są jednak w pełnym drzewie wewnętrznym używanym przez `query` — zapytanie może
dopasować też anonimowy token przez zapis literału w nawiasach, np. `"="` w pliku `.scm`, gdyby
gramatyka tego wymagała). To rozróżnienie „nazwany/anonimowy” pochodzi wprost z definicji reguł w
`grammar.js`: reguła zapisana jako wywołanie funkcji (`$.klucz`) tworzy węzeł nazwany, literał
łańcuchowy wpisany bezpośrednio w `seq(...)` pozostaje anonimowy, chyba że nada się mu nazwę przez
osobną regułę.

## 7. Licencja

tree-sitter (CLI i biblioteka runtime): **licencja MIT** — wolna, permisywna, użycie komercyjne bez
ograniczeń. Poszczególne gramatyki językowe publikowane osobno przez społeczność (np.
`tree-sitter-python`, `tree-sitter-javascript`) są zwykle też na MIT, ale to NIEZALEŻNE
repozytoria — przy pobieraniu gotowej gramatyki spoza tego serwera zawsze sprawdź jej własny plik
`LICENSE`, zamiast zakładać automatycznie tę samą licencję co sam silnik tree-sitter. Program nie
korzysta z modeli AI ani danych objętych osobną licencją.
