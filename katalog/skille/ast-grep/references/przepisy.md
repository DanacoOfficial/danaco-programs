---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/przepisy.md
temat: "16 przepisów: wzorce, przepisywanie, Python i Go, reguły YAML, relacje, JSON, testy reguł, constraints, outline, stdin, SARIF, zakres skanu, wydmuszki"
---

# ast-grep – przepisy krok po kroku (sprawdzone 29.09.2026 na 0.45.3)

Kiedy czytać ten plik: gdy przepis z `SKILL.md` nie wystarcza — wzorce w Go, reguły z relacjami i `constraints`, testy reguł ze snapshotami, mapa symboli `outline`, raporty dla CI i kontrola zakresu skanu.

Przepisy sprawdzono na małym projekcie w `$TMPDIR` z plikami TypeScript (`src/serwis.ts`, `src/api.ts`),
Python (`py/rabaty.py`) i Go (`go/main.go`); próby rób na kopii kodu w `$TMPDIR`.

### Przepis 1. Pierwsze wyszukiwanie wzorca

```bash
ast-grep run -p 'console.log($$$A)' src/
```

Wynik: `src/serwis.ts:9:`, `:11:` i `:22:` — wywołania w metodzie, w `if` i na najwyższym poziomie.
Komentarz `// console.log("...")` i string `"console.log(ukryte)"` w tym samym pliku nie zostały
dopasowane. `$$$A` łapie dowolną liczbę argumentów; wzorzec `console.log($A)` znalazłby tylko
wywołania z dokładnie jednym argumentem. Brak trafień kończy się kodem 1 — w skryptach nie traktuj
go jako awarii.

### Przepis 2. Podgląd przepisania i zapis — pułapka ze średnikiem

```bash
ast-grep run -p 'var $N = $V' -r 'let $N = $V' src/serwis.ts --color never    # tylko diff
ast-grep run -p 'var $N = $V;' -r 'let $N = $V;' -U src/                       # zapis
```

Bez średnika we wzorcu diff pokazał `-var licznik = 0;` → `+let licznik = 0` — **średnik zniknął**,
bo dopasowany węzeł obejmował średnik, a zamiennik go nie zawierał. Ze średnikiem we wzorcu
i zamienniku: `Applied 2 changes` i `let licznik = 0;`. Zawsze oglądaj diff przed `-U`, a po zapisie
uruchom formater (`prettier --check .` na tych plikach: `All matched files use Prettier code style!`).

### Przepis 3. Luźna równość w TypeScript (`==` → `===`)

```bash
ast-grep run -p '$A == $B' -r '$A === $B' src/ --color never | grep '│[-+]'
ast-grep run -p '$A == $B' -r '$A === $B' -U src/
prettier --check src/
```

Wynik podglądu: `if (odp.status == 200)` → `===` w `api.ts` i `if (ktory == 2)` w `serwis.ts`;
po zapisie `Applied 2 changes`. Wzorzec `$A == $B` nie dopasuje `===` ani `!=` — to inne operatory
w drzewie. Wynik to zmiana semantyki (brak konwersji typów), więc po niej uruchom testy.

### Przepis 4. Python: `== None` i `type() ==` z kontrolą przez ruff

```bash
ruff check --select E711,E721 py/ --output-format concise      # przed: 2 błędy
ast-grep run -l py -p '$X == None' -r '$X is None' -U py/
ast-grep run -l py -p 'type($X) == $T' -r 'isinstance($X, $T)' -U py/
ruff check --select E711,E721 py/                               # po: All checks passed!
```

Wynik: `if klient == None:` → `if klient is None:`, `if type(kwota) == int:` → `if isinstance(kwota, int):`;
`python3 -c "import ast; ast.parse(open('py/rabaty.py').read())"` potwierdził poprawną składnię.
ruff sam tych zmian nie wprowadził (`No fixes available`), więc ast-grep uzupełnia go przy masowych
poprawkach. `isinstance` akceptuje też podklasy — to celowa różnica znaczeniowa, sprawdź testy.

### Przepis 5. Go: wywołanie `pakiet.Funkcja(...)` — kontekst i `--selector`

```bash
ast-grep run -l go -p 'fmt.Println($$$A)' .              # 0 trafień, kod 1!
ast-grep run -l go -p 'fmt.Println($$$A)' --debug-query=pattern .
ast-grep run -l go -p 'func f() { fmt.Println($$$A) }' --selector call_expression .
ast-grep run -l go -p 'func f() { fmt.Println($$$A) }' --selector call_expression \
  -r 'log.Println($$$A)' -U .
go build -o /dev/null . ; goimports -w main.go && go build -o /dev/null .
```

W Go sam wzorzec `fmt.Println($$$A)` parsuje się jako **konwersja typu** (`type_conversion_expression`
z `qualified_type`), więc nie trafia w wywołania — `--debug-query=pattern` to pokazuje. Wzorzec
z dwoma argumentami `fmt.Println($A, $B)` parsuje się już jako wywołanie. Pewny sposób: wzorzec
w kontekście funkcji i `--selector call_expression` — znalazł `main.go:20: fmt.Println("wynik", w)`.
Po przepisaniu `go build` zgłosił `"fmt" imported and not used` i `undefined: log`: ast-grep nie
zarządza importami. `goimports -w` usunął `fmt`, dodał `log` i kompilacja przeszła.

### Przepis 6. Reguła YAML z komunikatem, wagą i kodem wyjścia

```yaml
# reguly/open-bez-with.yml
id: open-bez-with
language: Python
severity: warning
message: open() poza blokiem with - plik może zostać otwarty po błędzie
note: Użyj `with open(...) as f:`
rule:
  pattern: open($$$ARGS)
  not:
    inside:
      kind: with_statement
      stopBy: end
```

```bash
ast-grep scan -r reguly/open-bez-with.yml py/                          # warning, kod 0
ast-grep scan -r reguly/open-bez-with.yml --error=open-bez-with py/    # error, kod 1
ast-grep scan -r reguly/open-bez-with.yml py/ --report-style short
```

Wynik: `warning[open-bez-with]` z podkreśleniem `f = open(sciezka, "w")` w linii 12 i notatką. Z wagą
`error` (w pliku albo przez `--error=ID`) raport kończy się `Error: 1 error(s) found in code.` i kodem 1
— tak reguła blokuje CI. Ostrzeżenia nie zmieniają kodu wyjścia. `--report-style short` daje jedną
linię na trafienie (`plik:linia:kolumna: waga[id]: komunikat`).

### Przepis 7. `inside` i `has` — dlaczego reguła nic nie znajduje

```yaml
rule:
  pattern: console.log($$$A)
  inside:
    kind: method_definition
    stopBy: end          # bez tej linii: 0 trafień
```

Bez `stopBy: end` reguła sprawdza tylko bezpośredniego rodzica węzła (tu blok `{ }` albo instrukcję
wyrażeniową, nie metodę) i nie zwróciła nic, mimo że `console.log` stoi w metodzie `start()`. Ze
`stopBy: end` — 2 trafienia (linie 9 i 11). To samo dotyczy `has` (szukanie w głąb potomków): bez
`stopBy: end` sprawdza tylko dzieci. Domyślnie dopisuj `stopBy: end`, chyba że celowo chodzi
o najbliższego rodzica lub dziecko.

### Przepis 8. JSON dla agenta i skryptów

```bash
ast-grep run -p 'console.log($$$A)' src/ --json=stream \
  | jq -r '[.file, .range.start.line+1, .text] | @tsv'
ast-grep run -p '$A == $B' src/ --json=stream \
  | jq -c '{plik:.file, A:.metaVariables.single.A.text, B:.metaVariables.single.B.text}'
ast-grep run -p 'console.log($$$ARGS)' src/ --json=stream | jq -c '[.metaVariables.multi.ARGS[].text]'
```

Każdy obiekt ma pola `file`, `range` (linie i kolumny liczone od 0, offsety bajtowe), `text`, `lines`,
`language`, `charCount`, `metaVariables` (`single`, `multi`, `transformed`). Wynik:
`{"plik":"src/api.ts","A":"odp.status","B":"200"}`. Uwaga: lista `multi` zawiera także przecinki
(`["ktory", ",", "licznik"]`) — odfiltruj je przed liczeniem argumentów. `--json=compact` to jedna
tablica (wygodna dla `jq length`), `stream` pozwala przetwarzać wynik w trakcie.

### Przepis 9. Projekt reguł z testami i snapshotami

```bash
mkdir -p "$TMPDIR/reguly-projektu" && cd "$TMPDIR/reguly-projektu"
ast-grep new project -y
printf 'ruleDirs:\n- rules\ntestConfigs:\n- testDir: rule-tests\nutilDirs:\n- utils\n' > sgconfig.yml
ast-grep new rule bez-console-log -l typescript -y      # szkielet rules/bez-console-log.yml
```

Uzupełnij regułę (`pattern: console.log($$$ARGS)`, `fix: logger.debug($$$ARGS)`, `severity: warning`)
i test `rule-tests/bez-console-log-test.yml`:

```yaml
id: bez-console-log
valid:
  - "logger.debug('x')"
  - "// console.log('w komentarzu')"
  - "const s = 'console.log(1)'"
invalid:
  - "console.log('x')"
  - "console.log(a, b)"
```

```bash
ast-grep test --skip-snapshot-tests    # PASS, kod 0 — sprawdza tylko valid/invalid
ast-grep test                          # FAIL ...WW, kod 4 — brak snapshotów
ast-grep test -U                       # zapisuje rule-tests/__snapshots__/bez-console-log-snapshot.yml
ast-grep test                          # PASS
ast-grep scan                          # reguły projektu na bieżącym drzewie
```

Wynik: przypadek `valid`, który jednak pasuje, daje `[Noisy] Expect bez-console-log to report no issue`
i kod 4; w podsumowaniu litery `N` (noisy), `W` (snapshot niezgodny/brak), `U` (zaktualizowany), `.` (OK).
`scan` w podkatalogu projektu też znalazł `sgconfig.yml` (szuka w górę). Snapshoty zapisują dokładne
zakresy i poprawki — przejrzyj je przed zatwierdzeniem, bo `-U` akceptuje wszystko.

### Przepis 10. Warunki na meta-zmiennych i pułapka z `$$$`

Cel: dosłowne hasła i tokeny w argumentach nazwanych.

```yaml
# źle: constraints filtrują PO dopasowaniu, $$$ nie wraca, by spróbować kolejnego argumentu
rule:
  pattern: $F($$$, $K=$V, $$$)
constraints:
  K: { regex: '(?i)(haslo|token|klucz|secret)' }
  V: { kind: string }
```

Na pliku z `polacz(host="db", haslo="tajne123")` i `wyslij(token="abc", tryb="x")` ta reguła zgłosiła
tylko `wyslij` — w `polacz` wzorzec przypisał `$K=host`, warunek odrzucił trafienie i hasło przeszło
niezauważone. Poprawna wersja celuje w sam węzeł argumentu:

```yaml
id: sekrety-w-kodzie
language: Python
severity: error
message: Klucz przekazany dosłownie - pobierz go z os.environ
rule:
  kind: keyword_argument
  all:
    - has: { field: name, regex: '(?i)^(haslo|token|klucz|secret)' }
    - has: { field: value, kind: string }
```

Wynik: trafienia w liniach 1 i 3, `haslo=os.environ["HASLO"]` (linia 2) pominięte, kod 1. Do skanowania
sekretów w całych repozytoriach służą `semgrep`/`opengrep`; taka reguła to szybka blokada wzorca
specyficznego dla projektu.

### Przepis 11. Nazwy węzłów: `--debug-query` i `--kind`

```bash
ast-grep run -p 'if err != nil { panic(err) }' --lang go --debug-query=ast .
ast-grep run --lang ts --kind class_declaration src/
```

`--debug-query=ast` wypisał drzewo wzorca (`if_statement` → `condition: binary_expression`
→ `consequence: block` → `call_expression`…) i **wykonał też wyszukiwanie** w podanej ścieżce
(znalazł oba bloki `if err != nil { panic(err) }` w `main.go`). Bez `--lang` kończy się błędem
`the following required arguments were not provided: --lang`. Nazwy węzłów z tego drzewa wpisujesz
potem do `kind:`, `inside:`, `has:` i `--selector`.

### Przepis 12. Mapa symboli projektu (`outline`)

```bash
ast-grep outline src/ --color never
ast-grep outline src/serwis.ts --view signatures --items all --color never
ast-grep outline py/rabaty.py --json=compact | jq -r '.[0].items[] | "\(.symbolType) \(.name)"'
```

Wynik: `api.ts → function: pobierz`, `serwis.ts → class: Serwis, function: powitaj`; widok sygnatur
z numerami linii (`2: import { pobierz } from "./api";`, `7: export class Serwis {`,
`17: export function powitaj(imie: string): string {`). JSON zawiera `symbolType`, `name`, `signature`,
`range`, `astKind`, `isExported`. Dla agenta to tani sposób orientacji w dużym pliku przed czytaniem.

### Przepis 13. Kod z potoku (`--stdin`)

```bash
printf 'x = eval(dane)\nprint(eval("2+2"))\n' | ast-grep run -p 'eval($X)' --lang python --stdin
```

Wynik: `STDIN:1:x = eval(dane)` i `STDIN:2:print(eval("2+2"))`. Bez `--lang`:
`Error: Language must be specified for code from StdIn.`, kod 3. Przydatne dla fragmentów kodu
z generatora, diffu albo odpowiedzi modelu — bez zapisywania pliku.

### Przepis 14. Raport do CI: adnotacje GitHub i SARIF

```bash
ast-grep scan -r reguly/open-bez-with.yml py/ --format github
ast-grep scan -c sgconfig.yml --format sarif > "$TMPDIR/ast-grep.sarif"
```

Wynik `--format github`: `::warning file=py/rabaty.py,line=12,endLine=12,title=open-bez-with::open()
poza blokiem with…` — GitHub Actions zamienia takie linie w adnotacje. SARIF z wersji 0.45.3 ma
w polu najwyższego poziomu `version` wartość `0.45.3` (wersja programu), a nie `2.1.0` wymagane przez
specyfikację SARIF, i nie ma pola `$schema`; narzędzie importujące może go odrzucić — w razie
potrzeby popraw przez `jq '.version="2.1.0"'` (poprawka nie była sprawdzana z żadnym importerem).

### Przepis 15. Które pliki są skanowane: `.gitignore`, `--globs`, lista plików

```bash
ast-grep run -p 'console.log($A)' .                          # poza repo git: także build/
ast-grep run -p 'console.log($A)' --no-ignore vcs .          # w repo git: także pliki z .gitignore
ast-grep run -p 'console.log($$$A)' --globs '!**/serwis.ts' src/
ast-grep run -p 'console.log($$$A)' --files-with-matches src/
ast-grep run -p 'x' -l js --inspect summary DUŻY_KATALOG 2>&1 >/dev/null | tail -2
```

Sprawdzone: `.gitignore` z wpisem `build/` działa **tylko w repozytorium git** — w zwykłym katalogu
`build/b.js` został przeszukany, po `git init` już nie, a `--no-ignore vcs` przywrócił go do wyników.
`--globs '!…'` wyklucza ścieżki (tu: 0 trafień, kod 1). `--inspect summary` pisze na stderr
`scannedFileCount=757,skippedFileCount=5` — szybka kontrola, czy skan objął to, co trzeba.

### Przepis 16. Testy-wydmuszki JS/TS (`assets/wydmuszki-testow.yml`)

```bash
ast-grep scan -r "$SKILL_DIR/assets/wydmuszki-testow.yml" --json=stream testy/rabat.test.ts \
  | jq -r '[.ruleId, .range.start.line+1] | @tsv'
```

Plik zawiera dwie reguły rozdzielone `---`: `bez-asercji` (`it`/`test` bez `expect` ani `assert`
w głębi) i `tautologia` (`expect(a).toBe(a)`). Na pliku z trzema testami zgłosił `bez-asercji`
i `tautologia`, a poprawny test z `expect(w).toBe(90)` pominął. Tę samą treść można podać bez pliku
przez `--inline-rules "$(cat plik.yml)"` — tak robi `bramka --jakosc` dla zmienionych plików testów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/przepisy.md`
