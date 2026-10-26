---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/reguly-yaml.md
temat: "Reguły YAML: relacje i stopBy, constraints bez cofania, transform, fix, idempotencja, ignores, testy valid i invalid"
---

# Reguły YAML: budowa, pułapki, testy

Kiedy czytać ten plik: przed napisaniem własnej reguły, gdy reguła nic nie znajduje, znajduje
za dużo, albo poprawka `fix` daje zły wynik.

## Szkielet

```yaml
id: go-errorf-v-zamiast-w         # unikalny, rzeczowy, z przedrostkiem języka
language: Go                       # Go, TypeScript, Tsx, Python, Rust, JavaScript…
severity: warning                  # error blokuje CI, warning i hint nie
message: "co jest źle, jaki skutek, co zrobić"
note: "wyjątki i dowody"           # opcjonalnie
ignores: ["**/tests/**"]           # opcjonalnie: pliki pomijane
rule: { pattern: …, … }
constraints: { META: { regex: … } }
transform: { NOWA: { replace: … } }
fix: …                             # tylko gdy zamiana jest zawsze poprawna
```

Wiele reguł w jednym pliku rozdziela `---`. Komunikat czyta człowiek w CI: ma mówić, co jest źle, z
jakim skutkiem i co zrobić (co najmniej 30 znaków; `scripts/kontrola-zestawu.py` to sprawdza).

## Reguły atomowe, relacyjne i złożone

| Rodzaj | Pola | Uwaga |
|---|---|---|
| atomowe | `pattern`, `kind`, `regex`, `nthChild` | `regex` dopasowuje tekst całego węzła |
| relacyjne | `inside`, `has`, `follows`, `precedes` | domyślnie tylko najbliższy rodzic, dziecko lub sąsiad |
| złożone | `all`, `any`, `not`, `matches` | kolejność w `all` ma znaczenie dla metazmiennych |

**`stopBy: end` w prawie każdej relacji `inside` i `has`.** Bez niego `inside` sprawdza tylko
bezpośredniego rodzica, więc `console.log` w metodzie nie ma za rodzica metody (jest blok). Warunek
„do najbliższej granicy” zapisz `stopBy` z regułą granicy, np. `stopBy: { kind: function_declaration }`,
żeby `await` w funkcji zagnieżdżonej w pętli nie był uznany za `await` w pętli.

Metazmienne o tej samej nazwie w regule głównej i relacji są ujednolicane: reguła `tsx-react-key-indeks`
łączy `key={$I}` z `$A.map(($X, $I) => …)` i dzięki temu trafia tylko w klucz będący indeksem tej pętli.

## constraints: filtr po dopasowaniu, bez cofania

`constraints` sprawdzają metazmienne po dopasowaniu wzorca. Konsekwencje:

- Wzorzec `any: [ $N[$$$T], typing.$N[$$$T] ]` z `constraints: N: regex …` zawodzi: pierwsza
  alternatywa dopasuje `typing.Dict[…]` z `$N = typing.Dict`, constraint ją odrzuci i druga alternatywa
  nie dostaje szansy. Rozdziel alternatywy na osobne reguły albo zapisz warunek w samej regule
  (`all` z `kind` i `regex`).
- `$$$` nie próbuje kolejnych argumentów, gdy warunek na `$K` zawiedzie. Celuj w węzeł
  (`kind: keyword_argument` z `has`), a nie w pozycję w liście.
- Constraint może zawierać dowolną regułę: `T: { kind: template_string, has: { kind: template_substitution } }`.

## transform: przekształcenia tekstu metazmiennej

`replace` (wyrażenie regularne, grupy nazwane `(?P<nazwa>…)` i odwołanie `$nazwa` w `by`),
`substring`, `convert` (`toCase: lowerCase`, `upperCase`, `camelCase`, `snakeCase`…), `rewrite`.
Wynik transformacji dostaje nazwę i trafia do `fix` jak zwykła metazmienna:

```yaml
transform:
  NOWY_FORMAT:
    replace: { source: $F, replace: '%v(?P<koniec>["`])$', by: '%w$koniec' }
fix: fmt.Errorf($NOWY_FORMAT, $$$A)
```

Regex w `replace` nie ma `lookahead`; zakotwicz końcem (`$`) albo grupą nazwaną.

## fix: kiedy wolno

`fix` dodawaj tylko wtedy, gdy zamiana jest poprawna dla każdego dopasowania, które reguła może
zwrócić: `== None` na `is None`, `ioutil.ReadFile` na `os.ReadFile`. Gdy zamiana wymaga decyzji
(goły `except`, mutowalna wartość domyślna, `any` na konkretny typ), reguła zgłasza i uczy w komunikacie,
bez `fix`. Zasady bezpieczeństwa poprawki:

1. **Idempotencja.** Wynik poprawki nie może pasować do tej samej reguły. Poprawka `f($T)` na
   `f({$T})` bez ograniczenia opakowuje w drugim przebiegu własny wynik (z `createHttpTestServer({t: t, bodyParser: false})` powstało `createHttpTestServer({t: {t: t, bodyParser: false}})`), bo `$T` pasuje do obiektu. Ogranicz `$T` constraintem (`regex: '^t$'`) albo `kind`. `scripts/kontrola-zestawu.py`
   stosuje poprawkę do przypadków `invalid` i sprawdza, że ponowny skan nic nie znajduje.
2. **Wersja języka i zależności.** Poprawka może być poprawna składniowo i zła dla projektu
   (`any` w module `go 1.12`, `X | None` w Pythonie 3.9). Zapisz warunek w `note` i sprawdź
   kompilatorem, nie wiarą.
3. **Zagnieżdżone trafienia wychodzą w kolejnych przebiegach.** `Optional[Tuple[Optional[int]]]`: pierwszy
   przebieg poprawia zewnętrzne trafienie, wewnętrzne zostaje. Powtarzaj `scan -U`, aż liczba trafień
   spadnie do 0 (`refaktor-bezpieczny.sh` robi to sam, do `PRZEBIEGI` przebiegów).
4. **Importy nie są zmieniane.** Po poprawce uruchom narzędzie importów: `goimports -w`,
   `ruff check --select F401 --fix`, `eslint --fix` / `prettier`.

## ignores i files

`ignores` pomija pliki (glob względem katalogu skanu); `files` zawęża reguły do ścieżek. Pliki
testowe są największym źródłem fałszywych trafień przy regułach o stylu (`console.log`, `any`,
`await` w pętli): zestaw pomija w nich `**/test/**`, `**/tests/**`, `**/*.test.*`, `**/*.spec.*`.
Reguły bezpieczeństwa (SQL z konkatenacji, `eval`) działają także w testach.

## Testy reguł

Plik `rule-tests/*.yml`: dokument na regułę z `id`, listą `valid` (reguła milczy) i `invalid` (reguła
zgłasza). Przypadki dobierz tak, by pokazać granice: komentarz, napis, podobna konstrukcja
dozwolona, wersja zagnieżdżona. `ast-grep test --skip-snapshot-tests` sprawdza tylko te listy.
Snapshoty (`ast-grep test -U`) zapisują dokładne zakresy i wynik `fix` w `__snapshots__`; zatwierdzaj je
dopiero po przeglądzie, bo `-U` akceptuje wszystko. Test, który nie potrafi paść, nie jest testem:
po napisaniu reguły dopisz celowo zły przypadek do `valid` i sprawdź, że test pada.

## sgconfig.yml

`ruleDirs` i `testConfigs` ze ścieżkami względnymi. `ast-grep new project -y` zapisuje ścieżki
bezwzględne katalogu, w którym go uruchomiono: zamień je na względne, inaczej konfiguracja nie
przeniesie się do repozytorium. Katalog z `ruleDirs` musi istnieć (git nie przechowuje pustych
katalogów).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/reguly-yaml.md`
