---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy ast-grep: regex zamiast składni, zmiana bez testu reguły, zbyt szeroki wzorzec, brak kontroli kompilatorem"
---

# Błędy typowe agenta przy ast-grep i masowych zmianach kodu

Kiedy czytać ten plik: przed oddaniem masowej zmiany, w której nie jesteś pewien kompletności, i gdy
wynik „wygląda dobrze”, a nie masz na to dowodu.

## 1. Edycja z głowy zamiast narzędzia

Objaw: dziesiątki kolejnych `Edit` tej samej zmiany, każda z innym niewielkim odstępstwem, na końcu
zdanie „zmieniłem wszystkie wystąpienia”. Dowodu nie ma, bo nikt nie policzył wystąpień przed i po.

| Słabo | Dobrze |
|---|---|
| 40 edycji `createHttpTestServer(t)` jedna po drugiej | `raport-wzorca.sh`, reguła z `fix`, `scan -U`, 0 trafień po zmianie |
| „sprawdziłem grepem” | liczba trafień składniowych przed i po w raporcie |

Próg: ta sama zmiana w trzech miejscach lub więcej to reguła (`przeplyw-pracy.md`).

## 2. Regex tam, gdzie potrzebna składnia

Objaw: `sed -i 's/console.log/logger.debug/'` albo `rg -l … | xargs sd …`. Zmienia komentarze,
napisy, dokumentację, nazwy zmiennych o podobnej nazwie i metody innych obiektów.

Zmierzone na prawdziwym kodzie (`raport-wzorca.sh -t`): `console.log` w `ky/source` — rg 19 trafień, ast-grep
0 (wszystkie 19 to przykłady w komentarzach JSDoc); `print(` w `requests` 2.9.0 — rg 29, ast-grep 3 (reszta w
docstringach); `defer` w `cobra` — rg 38, ast-grep 37. Zamiana tekstowa zmieniłaby przykłady w dokumentacji bez
żadnego sygnału błędu.

Błąd odwrotny też istnieje: `.unwrap()` w `fd` — rg 93, ast-grep 63. Brakujące 30 to wywołania wewnątrz makr
(`assert_eq!(CommandSet::new(…).unwrap(), …)`): ast-grep widzi argumenty makra Rusta jako ciąg tokenów, nie
jako wyrażenia. Wniosek „nie ma więcej trafień” w Ruście wymaga kontroli `rg` w makrach.

## 3. Zmiana bez testu reguły

Objaw: reguła napisana, uruchomiona z `-U`, nikt nie sprawdził przypadków brzegowych. Reguła bez
przypadków `valid` nie wiadomo czy jest za szeroka; bez `invalid` — czy w ogóle trafia. Powtórzenie reguły
w drugiej sesji nie ma wtedy podstaw.

Dobrze: `scripts/nowa-regula.py` (odmawia reguły bez obu rodzajów przypadków) i
`scripts/kontrola-zestawu.py` przed użyciem zestawu.

## 4. Zbyt szeroki wzorzec

Objaw: `$A.get($B)` jako „wywołanie API klienta” trafia też w `map.get(k)`, `cache.get(k)` i
`headers.get(n)`; ast-grep nie zna typów. `createHttpTestServer($T)` bez `constraints` trafia w
własny wynik poprzedniego przebiegu.

Dobrze: nazwa obiektu lub import w warunku (`constraints: { OBJ: { regex: '^api$' } }`), rozkład
wartości metazmiennej z raportu (`-m OBJ`) przed zapisem, `constraints` na argumencie.

## 5. Brak kontroli kompilatorem

Objaw: „ast-grep nie zgłosił błędów” przyjęte jako dowód poprawności. `any` w module `go 1.12`,
`X | None` w Pythonie 3.9, zmieniona sygnatura bez zmiany definicji: wszystko poprawne składniowo.

Dobrze: `-s` w `refaktor-bezpieczny.sh` z kompilatorem i testami; porównanie wyniku testów przed i po
(przy testach już czerwonych liczy się różnica, nie zielony pasek).

## 6. Jeden przebieg przy zagnieżdżeniu

Objaw: `scan -U` raz, a w kodzie zostały zagnieżdżone trafienia (`Optional[Tuple[Optional[int]]]`).
Dobrze: pętla do zera trafień; skrypt wypisuje „pozostało trafień” po każdym przebiegu.

## 7. Poprawka nieidempotentna

Objaw: dwa przebiegi dają inny wynik niż jeden (opakowane wywołanie z drugiego przebiegu).
Dobrze: `constraints` na argumencie i `kontrola-zestawu.py`, który stosuje poprawkę do przypadków złych i
skanuje wynik.

## 8. Wzorzec Go bez kontekstu

Objaw: `ioutil.ReadAll($R)` zwraca „0 trafień” i agent wnioskuje „w kodzie tego nie ma”. W Go wywołanie z
jednym argumentem parsuje się jako konwersja typu. Dobrze: `--debug-query=pattern`, kontekst z
`selector: call_expression` (`skladnia-wzorcow.md`). Wniosek „brak” wymaga potwierdzenia drugim sposobem
(`rg -c 'ioutil\.'`).

## 9. Zapomniane Tsx

Objaw: reguła `language: TypeScript` „przeszła” skan projektu React z zerem trafień, bo pliki `.tsx` są
innym językiem. Dobrze: `--inspect summary` pokazuje liczbę przeskanowanych plików; sprawdź, że obejmuje
rozszerzenia projektu, i generuj kopie Tsx.

## 10. Zmiana poza zakresem

Objaw: reguła z `fix` uruchomiona na całym repozytorium razem z `vendor/`, kodem generowanym i
zależnościami. Dobrze: `--globs '!**/vendor/**' --globs '!**/generated/**'`, ścieżka zawężona do `src/`,
`git status` po zmianie przeglądnięty pod kątem plików spoza zamiaru.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/bledy-typowe-agenta.md`
