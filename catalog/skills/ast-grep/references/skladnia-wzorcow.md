---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/skladnia-wzorcow.md
temat: "Metazmienne, wzorzec z kontekstem i selektorem, drzewo składni, pułapki Go, TypeScript i Tsx, Pythona i Rusta"
---

# Składnia wzorców i pułapki parsowania

Kiedy czytać ten plik: gdy wzorzec nie trafia, trafia za mało albo za dużo, oraz zawsze przed
pierwszym wzorcem w Go, Pythonie (adnotacje typów), Ruście (makra) i JSX.

## Podstawy

Wzorzec to fragment kodu w tym samym języku, który ast-grep parsuje do drzewa i dopasowuje do
poddrzew w plikach. `$X` dopasowuje jeden węzeł, `$$$X` zero lub więcej węzłów, `$_` jeden węzeł bez
przechwytywania, `$X` użyte dwa razy wymaga równych węzłów. Metazmienna pisana małymi literami
(`$x`) nie jest metazmienną. Dopasowanie nie widzi komentarzy ani zawartości napisów jako kodu, a
przestrzenie i nowe wiersze nie mają znaczenia.

Dopasowanie jest strukturalne, więc `foo($A)` nie dopasuje `foo(1, 2)`, a `foo($$$A)` dopasuje
`foo()`, `foo(1)` i `foo(1, 2)`. Poprawka `-r` używa tych samych nazw; `$$$A` w zamienniku wstawia
argumenty z oryginalnymi separatorami.

## Praca z drzewem: zawsze, gdy wzorzec nie działa

```
ast-grep run -l go -p 'ioutil.ReadAll($X)' --debug-query=pattern plik.go   # jak ast-grep rozumie wzorzec
ast-grep run -l go -p 'ioutil.ReadAll(r)' --debug-query=ast plik.go        # drzewo kodu z nazwami węzłów
```

`--debug-query=pattern` pokazuje węzeł, w który zamienił się wzorzec. Jeśli widzisz `ERROR` albo
inny rodzaj węzła niż w kodzie, który chcesz znaleźć, wzorzec jest złym fragmentem języka, a nie
kod jest „nietypowy”. Nazwy węzłów z drzewa wpisujesz w `kind:` i `--selector`.

## Wzorzec z kontekstem i selektorem

Fragment, który sam w sobie nie jest poprawną konstrukcją, zapisujesz w kontekście i wskazujesz
węzeł, o który chodzi. W wierszu poleceń: `-p 'func _() { ioutil.ReadAll($R) }' --selector call_expression`.
W regule YAML:

```yaml
rule:
  pattern:
    context: "func _() { ioutil.ReadAll($R) }"
    selector: call_expression
fix: io.ReadAll($R)
```

`fix` operuje na węźle wskazanym selektorem, więc kontekst nie trafia do wyniku.

## Go

- **Wywołanie z jednym argumentem parsuje się jako konwersja typu.** `ioutil.ReadAll($R)`,
  `http.Get($U)`, `md5.Sum($D)` i nawet `fmt.Println($$$A)` dają węzeł `type_conversion_expression`
  i nie trafiają w żadne wywołanie. Dwa i więcej argumentów parsuje się już jako wywołanie. Zawsze
  używaj kontekstu z `selector: call_expression` dla wywołań `pakiet.Funkcja` z jednym lub zmienną
  liczbą argumentów. Bez argumentów (`md5.New()`) wzorzec działa wprost.
- Odwołanie do składowej pakietu bez wywołania (`ioutil.Discard`) parsuje się jako `qualified_type`;
  użyj kontekstu `func _() { _ = ioutil.Discard }` i `selector: selector_expression`.
- Pusty interfejs: wzorzec `interface{}` działa wprost.
- Zmiany w importach ast-grep nie wykonuje: po poprawce `goimports -w` na zmienionych plikach.
- Wersję języka deklaruje `go.mod`: `any` wymaga `go 1.18`, `os.ReadFile` wymaga `go 1.16`.

## TypeScript, Tsx i JavaScript

- **TypeScript i Tsx to różne języki.** Reguła z `language: TypeScript` nie skanuje plików `.tsx`,
  a gramatyka Tsx nie czyta rzutowań `<Typ>x` ani generycznych funkcji strzałkowych `<T>(x: T) => x`
  w plikach `.ts`. Zestaw trzyma osobne kopie; `scripts/generuj-reguly-tsx.py` tworzy je z wersji
  TypeScript, więc dopisz regułę raz.
- Atrybut JSX nie jest samodzielnym wzorcem. Zapisz go w pełnym elemencie albo w kontekście:
  `context: '<div dangerouslySetInnerHTML={{ __html: $V }} />'` z `selector: jsx_attribute`.
- Dla `async`: `$A.forEach(async ($$$P) => $B)` i osobno `async function`; wzorzec `async $F` nie
  dopasowuje obu zapisów.
- Pusty `catch {}` bez parametru i `catch (e) {}` to ten sam węzeł `catch_clause`; komentarz w
  środku bloku zmienia treść bloku (reguła `ts-puste-catch` traktuje go jako świadome pominięcie).

## Python

- **Adnotacja typu to `generic_type`, a nie `subscript`.** `Optional[$T]` jako wzorzec dopasowuje
  wartość `cast(Optional[int], x)`, ale nie adnotację `x: Optional[int]`. Do adnotacji użyj
  `context: "x: Optional[$T] = 1"` z `selector: generic_type`. Zapis kwalifikowany
  (`typing.Optional[int]`) w adnotacji jest zwykłym `subscript`.
- Argumenty nazwane to węzły `keyword_argument`; warunek „ma argument `shell=True`” zapisz
  relacją `has` na `arguments`, a nie wzorcem `f($$$A, shell=True, $$$B)`.
- f-string to węzeł `string` z potomkiem `interpolation`.

## Rust

- Argumenty makra to ciąg tokenów, nie wyrażenia: `dbg!($$$A)` i `unimplemented!($$$A)` działają, ale wzorzec
  `$X.unwrap()` nie trafia w wywołania wewnątrz `assert_eq!(…)`, `vec![…]` i innych makr (w `fd` 30 z 93
  wywołań `.unwrap()` leży w makrach). Do kodu w makrach użyj `rg` jako drugiej kontroli. `println!("{}", format!($$$A))` dopasuje się dosłownie i można
  go poprawić na `println!($$$A)`.
- Słowa zarezerwowane w makrach (`try!`) dają `ERROR` w wzorcu i nie trafiają w nic.
- Atrybuty (`#[test]`) są osobnymi węzłami przed funkcją, więc „poza testami” wyrażaj
  przez `ignores` w regule (ścieżki `**/tests/**`) i warunek na `mod_item` o nazwie `tests`.

## Argumenty w środku listy

`f($F, $$$A, $E)` (metazmienna po `$$$`) zawodzi, gdy między pierwszym a ostatnim argumentem jest
jakiś argument: `$$$A` zjada wszystko, a dopasowanie nie cofa się. Ostatni argument wskaż relacją,
nie wzorcem:

```yaml
rule:
  pattern: { context: "func _() { fmt.Errorf($F, $$$A) }", selector: call_expression }
  has:
    field: arguments
    has:
      nthChild: { position: 1, reverse: true }
      regex: '(^err$|Err$)'
```

`nthChild` liczy elementy nazwane od 1; `reverse: true` liczy od końca. Pierwszy argument wskazuje
`nthChild: 1`, a w wywołaniach `…Context(ctx, zapytanie)` zapytanie to `nthChild: 2`.

## Ścisłość dopasowania

`--strictness` (`cst`, `smart` domyślny, `ast`, `relaxed`, `signature`) mówi, które węzły
nienazwane i komentarze są ignorowane. Zostaw `smart`; `relaxed` rozważ tylko wtedy, gdy wzorzec ma
dopasować się mimo komentarzy wewnątrz konstrukcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/skladnia-wzorcow.md`
