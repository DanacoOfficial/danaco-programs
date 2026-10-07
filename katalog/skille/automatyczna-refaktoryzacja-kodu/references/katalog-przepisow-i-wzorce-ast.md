# automatyczna-refaktoryzacja-kodu — katalog przepisów OpenRewrite i wzorce AST jscodeshift

## Popularne, gotowe przepisy OpenRewrite (nazwy do `-Drewrite.activeRecipes=`)

Nazwy sprawdzone w `openrewrite discover` 01.10.2026 (1971 przepisów w instalacji serwera):

**Migracje wersji Javy:** `org.openrewrite.java.migrate.Java8toJava11`,
`org.openrewrite.java.migrate.UpgradeToJava17`, `org.openrewrite.java.migrate.UpgradeToJava21`.

**Frameworki:** `org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_0` … `UpgradeSpringBoot_3_5`,
`org.openrewrite.java.testing.junit5.JUnit4to5Migration`.

**Porządki:** `org.openrewrite.staticanalysis.CommonStaticAnalysis` (zestaw; sprawdzony w SKILL.md),
`org.openrewrite.staticanalysis.SimplifyBooleanExpression`, `…UnnecessaryParentheses`,
`…UseDiamondOperator`, `org.openrewrite.java.RemoveUnusedImports`, `org.openrewrite.java.format.AutoFormat`.
Stary pakiet `org.openrewrite.java.cleanup.*` nie istnieje (Maven odpowiada „Recipe(s) not found …
Did you mean: org.openrewrite.staticanalysis…”). Przepisy `org.openrewrite.java.security.*` nie są
zainstalowane; dla GitHub Actions są `org.openrewrite.github.security.*`.

## Pisanie własnego przepisu YAML (bez kodu Javy)

OpenRewrite pozwala definiować proste przepisy deklaratywnie, składając istniejące przepisy w jeden
(bez pisania Javy):

```yaml
# rewrite.yml
type: specs.openrewrite.org/v1beta/recipe
name: pl.danacogroup.SprzataneeKlienta
displayName: Sprzątanie kodu klienta przed przekazaniem
description: Łączy kilka standardowych przepisów porządkowych w jeden, wygodny do jednego wywołania.
recipeList:
  - org.openrewrite.staticanalysis.CommonStaticAnalysis
  - org.openrewrite.java.RemoveUnusedImports
  - org.openrewrite.java.format.AutoFormat
```
```bash
openrewrite run -Drewrite.activeRecipes=pl.danacogroup.SprzataneeKlienta   # rewrite.yml w katalogu projektu jest czytany domyślnie
```
Ten wzorzec (własny plik YAML łączący kilka gotowych przepisów) jest właściwym sposobem na
zbudowanie "standardowego zestawu sprzątania" Danaco bez pisania kodu Javy — przydatne, gdy ten sam
zestaw przepisów ma być stosowany powtarzalnie w wielu projektach klientów.

## Wzorce AST jscodeshift — katalog gotowych do adaptacji transformacji

### Zamiana `function` na arrow function
```javascript
module.exports = function(fileInfo, api) {
  const j = api.jscodeshift;
  return j(fileInfo.source)
    .find(j.FunctionExpression)
    .replaceWith(path => j.arrowFunctionExpression(
      path.value.params, path.value.body, false))
    .toSource();
};
```

### Dodanie brakującego importu na górze pliku
```javascript
module.exports = function(fileInfo, api) {
  const j = api.jscodeshift;
  const root = j(fileInfo.source);
  const mainImport = j.importDeclaration(
    [j.importDefaultSpecifier(j.identifier('React'))],
    j.literal('react'));
  root.find(j.Program).get('body', 0).insertBefore(mainImport);
  return root.toSource();
};
```

### Zmiana nazwy wywołania funkcji globalnie (np. migracja API biblioteki)
```javascript
module.exports = function(fileInfo, api) {
  const j = api.jscodeshift;
  return j(fileInfo.source)
    .find(j.CallExpression, { callee: { name: 'starNazwa' } })
    .forEach(path => { path.value.callee.name = 'nowaNazwa'; })
    .toSource();
};
```

### Znajdowanie i logowanie wzorca bez modyfikacji (tryb inspekcji)
```javascript
module.exports = function(fileInfo, api) {
  const j = api.jscodeshift;
  const znalezione = j(fileInfo.source).find(j.CallExpression, { callee: { name: 'eval' } });
  if (znalezione.size() > 0) {
    console.log(`${fileInfo.path}: znaleziono ${znalezione.size()} wywolan eval()`);
  }
  return fileInfo.source; // bez zmian - tylko raportowanie
};
```
Zwrócenie ORYGINALNEGO, niezmienionego `fileInfo.source` sprawia, że plik trafia do kategorii
`unmodified`, a zwrócenie `undefined` — do `skipped` (sprawdzone 01.10.2026) — użyteczny wzorzec do
budowania własnego "audytu wzorców w kodzie" (np. wykrywanie niebezpiecznego `eval()` w całym
repozytorium klienta) bez ryzyka przypadkowej modyfikacji plików.

## Debugowanie własnej transformacji jscodeshift

```bash
jscodeshift -t transformacja.js --dry --print -v 2 plik.js
```
`-v 2` (verbose poziom 2) pokazuje dodatkowe informacje o przebiegu transformacji na każdym pliku —
przydatne przy diagnozowaniu, dlaczego transformacja nie łapie oczekiwanego wzorca AST (najczęstsza
przyczyna: niedokładne kryteria w `.find()`, np. sprawdzanie `{name: 'x'}` gdy węzeł ma zagnieżdżoną
strukturę wymagającą `{callee: {name: 'x'}}`).

Do EKSPLORACJI struktury AST nieznanego fragmentu kodu przed napisaniem transformacji — narzędzia
online typu AST Explorer (poza serwerem, wymagałoby dostępu do internetu przez przeglądarkę) są
zwykle najszybszą drogą researchu, ale na serwerze bez przeglądarki interaktywnej można też
wypisać strukturę programowo:
```javascript
module.exports = function(fileInfo, api) {
  const j = api.jscodeshift;
  console.log(JSON.stringify(j(fileInfo.source).find(j.Program).paths()[0].value, null, 2).slice(0, 2000));
  return fileInfo.source;
};
```

## Kiedy openrewrite jest przesadą, a zwykła kompilacja + IDE wystarczy

Dla JEDNORAZOWEJ, pojedynczej zmiany w małym projekcie (np. "zmień nazwę jednej metody w trzech
miejscach") narzut uruchomienia Mavena + pobrania zależności przepisu może przewyższać po prostu
ręczną zmianę wspomaganą przez `jdtls` (funkcja rename, patrz skill `serwery-jezyka-lsp`).
`openrewrite` opłaca się przy zmianach SYSTEMATYCZNYCH na DUŻĄ skalę (cały projekt, wiele modułów,
setki wystąpień tego samego wzorca) — właśnie tam, gdzie ręczna zmiana byłaby czasochłonna i
podatna na przeoczenia.

## Uruchamianie jscodeshift na wielu plikach/katalogach naraz

```bash
jscodeshift -t transformacja.js src/ --extensions=js,jsx,ts,tsx --ignore-pattern="**/*.test.js"
```
Domyślnie `jscodeshift` przechodzi katalog REKURENCYJNIE — podanie samego katalogu (`src/`) zamiast
listy plików wystarcza do transformacji całego drzewa. `--ignore-pattern` (można podać wielokrotnie)
wyklucza pliki testowe/generowane, których zwykle nie chcemy dotykać tą samą transformacją co kod
produkcyjny. Dla bardzo dużych repozytoriów `-c`/`--cpus` kontroluje równoległość — domyślnie prawie
wszystkie dostępne rdzenie, co na współdzielonym serwerze Nexusa (gdzie inni autorzy też pracują)
warto świadomie ograniczyć (`--cpus=4`) zamiast zostawiać wartość domyślną zajmującą niemal cały
procesor.

## Odczytywanie listy plików ze stdin zamiast argumentów

```bash
git diff --name-only main | grep '\.js$' > zmienione.txt
jscodeshift -t transformacja.js --stdin < zmienione.txt
```
Przydatne, gdy transformacja ma dotyczyć TYLKO plików zmienionych w bieżącej gałęzi/PR-ze (typowy
scenariusz bramki jakości w CI), a nie całego repozytorium — łączy `jscodeshift` z wyjściem `git
diff` bez potrzeby ręcznego wypisywania listy plików.

## Struktura wyniku `jscodeshift` do parsowania programowego

Podsumowanie na końcu przebiegu ma stałą strukturę:
```
Results:
0 errors
0 unmodified
0 skipped
1 ok
```
Cztery liczniki: `errors` (transformacja rzuciła wyjątek na tym pliku — wymaga ręcznego przeglądu),
`unmodified` (transformacja się wykonała, ale nie zmieniła treści — częste przy wzorcu "tylko
raportuj" z sekcji wyżej), `skipped` (plik pominięty, np. nie pasuje do `--extensions`), `ok` (zmiana
zastosowana pomyślnie). W skrypcie agenta warto parsować to podsumowanie (proste wyrażenie regularne
na liczbę przy `errors`) jako bramkę: niezerowa liczba `errors` powinna zatrzymać dalszy pipeline
(np. automatyczny commit zmian) do ręcznego przejrzenia. Prościej: `--fail-on-error` — wtedy kod
wyjścia jest 1 przy błędach (bez flagi 0, sprawdzone 01.10.2026).
