---
name: ast-grep
description: "Uczy robić kod narzędziem zamiast z głowy: masowe, poprawne zmiany po drzewie składni (ast-grep 0.45.3, tree-sitter, Go, TypeScript i Tsx, Python, Rust i 28 języków): refaktoryzacje, migracje API, zmiany sygnatur w setkach plików, reguły YAML wykrywające klasy błędów z autopoprawką i testami (ast-grep test), wpięcie w kontrolę, haki gita i CI, wyszukiwanie strukturalne w dużym repozytorium. W paczce 65 przetestowanych reguł, skrypty bezpiecznego codemodu z cofnięciem i kontrolą zestawu, migracje zmierzone na prawdziwym kodzie oraz porównanie z comby, jscodeshift, openrewrite i serena. Używaj zawsze, gdy ta sama zmiana dotyczy trzech lub więcej miejsc, przy „zmień wywołanie wszędzie”, „zmigruj API”, „zakaż wzorca w CI”, „znajdź wszystkie użycia”, „ten sam błąd w innych miejscach”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/ast-grep), offline, bez okna; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0631
  program: ast-grep
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.45.3"
---

# ast-grep: kod robiony narzędziem, nie z głowy

ast-grep parsuje pliki gramatyką tree-sitter i dopasowuje **wzorzec zapisany jak kod**: `$X` to jeden węzeł,
`$$$X` dowolnie wiele, `$_` węzeł bez przechwytywania. Nie trafia w komentarze i napisy, rozumie
zagnieżdżenia, a zmianę zapisuje jako regułę, którą można przetestować i powtórzyć. Model edytujący kod
ręcznie pomija miejsca, zmienia podobne tekstem, ale inne znaczeniem, i nie umie udowodnić kompletności.
Ta paczka uczy zastępować taką pracę regułą z liczbami przed i po oraz kontrolą kompilatora.

Zmierzone na prawdziwym kodzie (10.10.2026): zmiana sygnatury w **478 miejscach 26 plików w 0,10 s**
(kompilator potwierdził, że zostały dokładnie 4 do ręki), 15 zmian API Go w 0,02 s z tymi samymi testami po
zmianie, skan **164 689 plików** drzewa serwera w 46 s (19 s przy powtórzeniu). Szczegóły: `references/przepisy-migracje.md`.

## Kiedy ast-grep, a kiedy co innego

| Zadanie | Wybór |
|---|---|
| ta sama zmiana lub zakaz w 3 miejscach lub więcej, język z gramatyką | **ast-grep** |
| jedno lub dwa miejsca, każde inne | ręczna edycja |
| rename symbolu z odwołaniami, zależność od typów | `serena`, `gopls rename` |
| zmiana z logiką w JS i TS (importy, warunki na kilku węzłach) | `jscodeshift` |
| migracje Javy | `openrewrite` |
| format bez gramatyki, szablony, konfiguracje | `comby` |
| reguła już istnieje w linterze (`ruff`, `eslint`, `golangci-lint`) | linter z `--fix` |
| gotowe reguły bezpieczeństwa z przepływem danych | `semgrep` |

Porównanie z pomiarem na tym samym zadaniu: `references/porownanie-narzedzi.md`.

## Jak myśleć o zadaniu

1. **Zmierz przed zmianą.** `scripts/raport-wzorca.sh -t REGEX`: trafienia składniowe, pliki, rozkład wartości
   metazmiennej i liczba trafień, jakie dałby sam regex (komentarze i napisy). Zero trafień to zwykle zły
   wzorzec, nie brak kodu.
2. **Wzorzec sprawdź na drzewie.** `--debug-query=pattern`. W Go wywołanie z jednym argumentem parsuje się jako
   konwersja typu, w Pythonie adnotacja to `generic_type`, TypeScript i Tsx to różne języki
   (`references/skladnia-wzorcow.md`).
3. **Reguła z testem, nie jednorazowe `-r`.** `scripts/nowa-regula.py` dopisuje regułę i test (zły i dobry
   przypadek) i odrzuca regułę, której test nie przechodzi.
4. **Poprawka idempotentna.** Wynik `fix` nie może pasować do tej samej reguły; ogranicz metazmienne
   `constraints`. `scripts/kontrola-zestawu.py` sprawdza to dla każdego przypadku złego.
5. **Zapis w pętli do zera trafień**, z formaterem i kontrolą: `scripts/refaktor-bezpieczny.sh`. Przy porażce
   kontroli cofa dokładnie zmienione pliki.
6. **Kompilator i testy są dowodem, ast-grep nie.** Nie zna typów, importów ani wersji języka. Porównaj
   wynik testów z wynikiem sprzed zmiany.
7. **Raport z liczbami:** trafienia przed, zmiany, trafienia po (0), wynik kontroli, miejsca do ręki z powodem.

## Przepływ w skrócie

| Krok | Plik |
|---|---|
| decyzja narzędzie czy ręka, kolejność kroków | `references/przeplyw-pracy.md` |
| wzorzec nie trafia lub trafia za dużo | `references/skladnia-wzorcow.md` |
| budowa reguły, relacje, constraints, transform, fix | `references/reguly-yaml.md` |
| czy reguła już jest w bibliotece | `references/biblioteka-regul.md` |
| migracja w istniejącym repozytorium | `references/przepisy-migracje.md` |
| reguła wykrywająca klasę błędów, strojenie | `references/przepisy-reguly-bledow.md` |
| przed oddaniem | `references/kryteria-jakosci.md`, `references/bledy-typowe-agenta.md` |
| kontrola, haki, CI, formatery, wydajność | `references/integracje.md` |
| coś nie działa | `references/diagnoza.md` |

## Przepisy

Zestaw reguł: kopia do projektu, kontrola przed użyciem (78 reguł, każda z testem; poprawki sprawdzone
pod kątem idempotencji) i skan:

```bash przepis
cp -r "$SKILL_DIR/assets/reguly" .ast-grep
python3 -I "$SKILL_DIR/scripts/kontrola-zestawu.py" .ast-grep
printf 'def f(x, l=[]):\n    if x == None:\n        return 1\n' > a.py
ast-grep scan -c .ast-grep/sgconfig.yml --report-style short a.py || echo "kod $?"
# oczekiwane: reguł: 78, testów: 78, błędów: 0
# oczekiwane: error[py-mutowalny-domyslny]
# oczekiwane: kod 1
```

Migracja API w Go z formaterem i kontrolą (testy przed zmianą: jeden pada, po zmianie przechodzą):

```bash przepis
# limit: 300
export GOTOOLCHAIN=local
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cp -r "$SKILL_DIR/assets/reguly" .ast-grep && cd p
git init -q . && git add -A && git -c user.name=A -c user.email=a@example.com commit -qm start
(cd go && go test ./... 2>&1 | grep -c '^--- FAIL' || true)
bash "$SKILL_DIR/scripts/refaktor-bezpieczny.sh" -c ../.ast-grep/sgconfig.yml --filter '^go-(ioutil|errorf-v|errors-new)' -F 'goimports -w $FILES' -s 'go vet ./... && go test ./...' go | grep -E '^(trafienia|SPRAWDZENIE)' || true
# oczekiwane: 1
# oczekiwane: trafienia: 7 w 1 plikach
# oczekiwane: SPRAWDZENIE OK
```

Przed zmianą pada test `TestBladOpakowany` (błąd opakowany przez `%v` gubi przyczynę); poprawka `%v` na `%w`
naprawia go przy okazji. Zmiana, której kompilator nie przyjmuje (`interface{}` na `any` w module `go 1.12`),
zostaje cofnięta automatycznie, a drzewo wraca do stanu sprzed zmiany:

```bash przepis
# limit: 300
export GOTOOLCHAIN=local
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cp -r "$SKILL_DIR/assets/reguly" .ast-grep && cd p
git init -q . && git add -A && git -c user.name=A -c user.email=a@example.com commit -qm start
bash "$SKILL_DIR/scripts/refaktor-bezpieczny.sh" -c ../.ast-grep/sgconfig.yml --filter '^go-interface-pusty$' -s 'go build ./...' go-stary | grep -E '^(trafienia|SPRAWDZENIE)' || true
git status --short | wc -l
# oczekiwane: trafienia: 2 w 1 plikach
# oczekiwane: SPRAWDZENIE NIEUDANE
# oczekiwane: 0
```

Python: kod zgodny z usuniętym w Pythonie 3.12 `assertEquals` przestaje się wykonywać, reguły naprawiają
testy:

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cp -r "$SKILL_DIR/assets/reguly" .ast-grep && cd p/py
python3 -m unittest 2>&1 | grep -o 'FAILED (errors=3)' || true
ast-grep scan -c ../../.ast-grep/sgconfig.yml --filter '^py-unittest' -U . | tail -1 || true
python3 -m unittest 2>&1 | tail -1
# oczekiwane: FAILED (errors=3)
# oczekiwane: Applied 4 changes
# oczekiwane: OK
```

TypeScript: zmiana sygnatury ograniczona do argumentu `t`, drugi przebieg bez trafień, kompilator wskazuje
miejsce do ręki:

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cd p/ts
tsc -p . 2>&1 | grep -c 'error TS' || true
ast-grep scan -r "$SKILL_DIR/assets/przyklady/zmiana-sygnatury-ts.yml" -U . | tail -1 || true
echo "drugi przebieg: $(ast-grep scan -r "$SKILL_DIR/assets/przyklady/zmiana-sygnatury-ts.yml" --json=stream . | wc -l) trafień"
tsc -p . 2>&1 | grep -o 'error TS2554: Expected 1 arguments, but got 2' || true
# oczekiwane: 4
# oczekiwane: Applied 3 changes
# oczekiwane: drugi przebieg: 0 trafień
# oczekiwane: error TS2554: Expected 1 arguments, but got 2
```

Zagnieżdżone trafienia wychodzą w kolejnych przebiegach; skrypt powtarza zapis do zera i sam uruchamia
narzędzie importów:

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cp -r "$SKILL_DIR/assets/reguly" .ast-grep && cd p
git init -q . && git add -A && git -c user.name=A -c user.email=a@example.com commit -qm start
bash "$SKILL_DIR/scripts/refaktor-bezpieczny.sh" -c ../.ast-grep/sgconfig.yml --filter '^py-typing' -F 'ruff check --isolated --select F401 --fix -q $FILES' -s 'python3 -c "import rabaty"' py | grep -E '^(przebieg|SPRAWDZENIE)' || true
grep -c 'Optional\|List\[\|Dict\[' py/rabaty.py || true
# oczekiwane: przebieg 3: Applied
# oczekiwane: pozostało trafień: 0
# oczekiwane: SPRAWDZENIE OK
# oczekiwane: 0
```

Rust: poprawka makra z kontrolą wyniku programu (te same dane wyjściowe przed i po):

```bash przepis
bash "$SKILL_DIR/scripts/przygotuj-probki.sh" p && cp -r "$SKILL_DIR/assets/reguly" .ast-grep && cd p/rs
cargo run -q --offline 2>/dev/null
ast-grep scan -c ../../.ast-grep/sgconfig.yml --filter '^rs-format-w-println$' -U . | tail -1 || true
cargo run -q --offline 2>/dev/null
# oczekiwane: śruba: 3 szt.
# oczekiwane: Applied 1 changes
```

Dwie pułapki parsera: wywołanie Go z jednym argumentem bez kontekstu (0 trafień, bo to konwersja typu) i leksykalny
model comby, który po literale regex z apostrofem przestaje widzieć dalszy kod, a ast-grep go widzi:

```bash przepis
printf 'package p\nfunc f(r int) { ioutil.ReadAll(r) }\n' > a.go
ast-grep run -l go -p 'ioutil.ReadAll($R)' a.go || echo "bez trafień, kod=$?"
ast-grep run -l go -p 'ioutil.ReadAll($R)' --debug-query=pattern a.go 2>&1 | grep -o -m1 'type_conversion_expression' || true
ast-grep run -l go -p 'func _() { ioutil.ReadAll($R) }' --selector call_expression a.go | grep -c ReadAll || true
printf "const a = /I'm a Teapot/;\nfoo(1);\n" | comby 'foo(:[a])' 'bar(:[a])' -stdin -stdout -matcher .ts | tail -1 || true
printf "const a = /I'm a Teapot/;\nfoo(1);\n" | ast-grep run -l ts -p 'foo($A)' -r 'bar($A)' --stdin --color never | grep -o '+bar(1);' || true
# oczekiwane: bez trafień, kod=1
# oczekiwane: type_conversion_expression
# oczekiwane: foo(1);
# oczekiwane: +bar(1);
```

Nowa reguła z testem w jednym kroku (odmowa, gdy test nie przejdzie) i kontrola całości:

```bash przepis
cp -r "$SKILL_DIR/assets/reguly" .ast-grep
python3 -I "$SKILL_DIR/scripts/nowa-regula.py" .ast-grep python py-print-w-bibliotece Python 'print($$$A)' 'print w kodzie biblioteki - użyj modułu logging z poziomem i kontekstem' -w hint -z 'print("x")' -d 'logging.info("x")' -d '# print("x")' | grep 'test result' || true
python3 -I "$SKILL_DIR/scripts/kontrola-zestawu.py" .ast-grep
# oczekiwane: test result: ok. 1 passed
# oczekiwane: reguł: 79, testów: 79, błędów: 0
```

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `run -p WZORZEC -l JĘZYK` | jednorazowe wyszukanie; `-r ZAMIENNIK` diff, `-U` zapis |
| `scan -c sgconfig.yml`, `-r plik.yml`, `--inline-rules` | reguły projektu, pliku lub tekstu; `--filter REGEX` wybór reguł |
| `--selector KIND` | wybór węzła z wzorca w kontekście (Go, JSX) |
| `--debug-query=pattern\|ast` | jak ast-grep rozumie wzorzec i kod (wymaga `-l`) |
| `--json=stream` | jeden obiekt na wiersz: `file`, `range` (od 0), `text`, `metaVariables` |
| `--globs '!**/vendor/**'`, `--inspect summary` | zakres plików; liczba przeskanowanych na stderr |
| `-j N` | wątki; na współdzielonym serwerze `-j 4` |
| `outline PLIK` | symbole pliku (klasy, funkcje, sygnatury): mapa dużego pliku przed czytaniem |

Pełna lista opcji, języków i kodów wyjścia: `references/opcje-i-srodowisko.md`.

## Pułapki

- `-r` bez `-U` tylko pokazuje diff; wzorzec bez średnika gubi średnik dopasowanego węzła.
- `f($A, $$$B, $C)` zawodzi, gdy między pierwszym a ostatnim argumentem coś jest: użyj `nthChild` z `reverse: true`.
- `inside` i `has` bez `stopBy: end` sprawdzają tylko najbliższego rodzica lub dziecko.
- `constraints` filtrują po dopasowaniu i nie cofają: alternatywy `any` z constraintami rozdziel na reguły.
- W Ruście argumenty makr są niewidoczne dla wzorców wyrażeń (`assert_eq!(x.unwrap(), 1)`): druga kontrola `rg`.
- Brak `--lang` przy `--stdin` i `--debug-query` kończy się kodem 3; `-i` (tryb interaktywny) zawiesza skrypt.
- W skryptach pisz `ast-grep`, nie `sg`. Próby i klony w `$TMPDIR`, nigdy w `~`.
- Kody: `run` 1 brak trafień, `scan` 1 błąd, `test` 4 nieudany test; `pytest` w klonie ustaw `--basetemp` w
  swoim katalogu, żeby nie sprzątał cudzych katalogów tymczasowych.

## Pliki paczki

### references/

- `references/przeplyw-pracy.md`: sięgnij na początku zlecenia; decyzja narzędzie czy ręka, kroki, rozmiar zmiany.
- `references/skladnia-wzorcow.md`: sięgnij, gdy wzorzec nie trafia; pułapki Go, Tsx, Pythona i Rusta.
- `references/reguly-yaml.md`: sięgnij przed pisaniem reguły; relacje, constraints, transform, fix, idempotencja.
- `references/biblioteka-regul.md`: sięgnij przed pisaniem reguły; spis 65 gotowych reguł z wagą i poprawką.
- `references/przepisy-migracje.md`: sięgnij przy planowaniu masowej zmiany; trzy zmierzone migracje z błędami.
- `references/przepisy-reguly-bledow.md`: sięgnij, gdy z błędu ma powstać reguła; strojenie i skala skanu.
- `references/bledy-typowe-agenta.md`: sięgnij przed oddaniem zmiany masowej; błędy i poprawki.
- `references/kryteria-jakosci.md`: sięgnij przed oddaniem; progi liczbowe i lista kontrolna.
- `references/porownanie-narzedzi.md`: sięgnij, gdy wybierasz między ast-grep, comby, jscodeshift, openrewrite, serena.
- `references/integracje.md`: sięgnij przy kontroli, lefthook, pre-commit, CI, formaterach i wolnym skanie.
- `references/diagnoza.md`: sięgnij, gdy coś nie działa; objaw, przyczyna, naprawa.
- `references/opcje-i-srodowisko.md`: sięgnij po pełną listę opcji, języków, pól reguły i kodów wyjścia.

### scripts/

- `scripts/raport-wzorca.sh`: uruchom przed każdą migracją; mapa trafień i porównanie z regex.
- `scripts/refaktor-bezpieczny.sh`: uruchom do każdej zmiany masowej w repozytorium git; pętla do zera, formater, kontrola, cofnięcie.
- `scripts/nowa-regula.py`: uruchom, gdy dopisujesz regułę; wymusza test i odrzuca regułę z nieprzechodzącym testem.
- `scripts/kontrola-zestawu.py`: uruchom po każdej zmianie zestawu reguł; testy, kompletność i idempotencja poprawek.
- `scripts/generuj-reguly-tsx.py`: uruchom po zmianie reguł TypeScript; odtwarza kopie dla Tsx.
- `scripts/przygotuj-probki.sh`: uruchom, gdy potrzebujesz małych projektów Go, TypeScript, Pythona i Rusta do próby reguły.

### assets/

- `assets/reguly/sgconfig.yml`: konfiguracja zestawu; kopiuj cały katalog `assets/reguly` jako `.ast-grep`.
- `assets/reguly/rules/go.yml`: sięgnij po 20 reguł Go (ioutil, błędy, SQL, gorutyny).
- `assets/reguly/rules/typescript.yml`: sięgnij po 13 reguł TypeScript; źródło kopii Tsx.
- `assets/reguly/rules/tsx.yml`: wygenerowane kopie reguł TypeScript dla plików `.tsx`; nie edytuj.
- `assets/reguly/rules/react.yml`: sięgnij po 3 reguły tylko dla Reacta.
- `assets/reguly/rules/python.yml`: sięgnij po 24 reguły Pythona (bezpieczeństwo, migracje typów i unittest).
- `assets/reguly/rules/rust.yml`: sięgnij po 5 reguł Rusta.
- `assets/reguly/rule-tests/go-test.yml`: testy reguł Go; dopisuj tu przypadki przy zmianie reguły.
- `assets/reguly/rule-tests/typescript-test.yml`: testy reguł TypeScript.
- `assets/reguly/rule-tests/tsx-test.yml`: wygenerowane testy Tsx; nie edytuj.
- `assets/reguly/rule-tests/react-test.yml`: testy reguł Reacta.
- `assets/reguly/rule-tests/python-test.yml`: testy reguł Pythona.
- `assets/reguly/rule-tests/rust-test.yml`: testy reguł Rusta.
- `assets/przyklady/zmiana-sygnatury-ts.yml`: wzorzec dwóch reguł zmiany sygnatury z `constraints`; dopasuj nazwy.
- `assets/przyklady/wydmuszki-testow.yml`: reguły na testy bez asercji i tautologie w TypeScript.
- `assets/przyklady/lefthook.yml`: hak pre-commit ze skanem zmienionych plików.
- `assets/przyklady/pre-commit-config.yaml`: ten sam hak dla menedżera pre-commit.
- `assets/przyklady/ci-github.yml`: testy reguł i skan z adnotacjami w GitHub Actions.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `SKILL.md`
