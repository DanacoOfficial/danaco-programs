---
name: automatyczna-refaktoryzacja-kodu
description: "Masowe, bezpieczne zmiany kodu na drzewie składni: OpenRewrite (Java/Maven — ok. 2000 gotowych przepisów: migracje Java 8→11→17→21, Spring Boot 3.x, JUnit 4→5, porządki analizy statycznej, własne zestawy YAML) i jscodeshift 17 (JS/TS/TSX — własne codemody w JavaScript). Sięgaj przy „zmigruj projekt Javy na 21”, „zamień JUnit 4 na 5”, „zmień API we wszystkich plikach JS/TS”, „napisz codemod”, „posprzątaj kod Javy automatycznie” — z procedurą: testy przed, podgląd, przegląd semantyki, idempotencja, testy po."
---

# Automatyczna refaktoryzacja: OpenRewrite (Java) i jscodeshift (JS/TS)

## 1. Kiedy narzędzie składniowe, a kiedy coś prostszego

| Zmiana | Narzędzie | Dlaczego |
|---|---|---|
| Migracja wersji Javy, Spring Boot, JUnit; porządki w całym projekcie Maven | `openrewrite` (gotowy przepis) | przepisy rozumieją typy i zależności, zmieniają też `pom.xml` |
| Zmiana API w JS/TS, która wymaga logiki (argumenty, importy, warunki) | `jscodeshift` (własny codemod) | pełna kontrola nad AST, zachowuje formatowanie |
| Prosty wzorzec → zamiennik, dowolny język | `ast-grep` (skill `ast-grep`) | reguła w jednej linii, szybsze niż pisanie codemodu |
| Zmiana nazwy jednego symbolu | serwer języka (`gopls rename`, skill `serwery-jezyka-lsp`) | zna wszystkie odwołania, zero konfiguracji |
| Python | `ruff --fix` (skill `ruff`), LibCST | narzędzia z tego skilla nie obsługują Pythona |
| Kotlin | brak automatu; `detekt` wskazuje, zmiany ręcznie | OpenRewrite dla Kotlina jest szczątkowy |
| Podmiana napisu bez ryzyka kolizji | `sd`/`sed` | narzędzie składniowe to przesada |

## 2. Procedura bezpiecznej refaktoryzacji (obowiązuje dla obu narzędzi)

1. **Czysty stan:** `git status` pusty, osobna gałąź. Zmiana automatyczna = osobny commit, bez
   ręcznych poprawek w tym samym commicie (przegląd i ewentualny `git revert` są wtedy proste).
2. **Punkt odniesienia:** kompilacja i testy przechodzą **przed** zmianą. Jeśli nie przechodzą —
   najpierw to, inaczej nie odróżnisz własnych regresji od starych.
3. **Podgląd:** `openrewrite dryRun` / `jscodeshift --dry --print`. Przejrzyj łatkę, policz pliki.
4. **Przegląd semantyki** — narzędzie zachowuje składnię, nie zawsze zachowanie (przykład w
   sekcji 3). Szukaj zmian obsługi `null`, kolejności wywołań, wyjątków, równości.
5. **Zastosowanie** i ponowna kompilacja + testy + linter/formatter projektu.
6. **Idempotencja:** drugie uruchomienie nie może nic zmienić (`no changes` / `skipped`). Jeśli
   zmienia — przepis lub codemod jest błędny.
7. **Raport:** przepis/codemod, liczba plików, wynik testów przed i po, lista zmian semantycznych
   wymagających uwagi recenzenta.

## 3. OpenRewrite na danaco-nexus

### Jak działa polecenie

`openrewrite` to nakładka na `mvn … rewrite-maven-plugin:6.46.1:<cel>`: pierwszy argument to cel
(`dryRun` domyślnie, `run`, `discover`, `help`), reszta trafia do Mavena. Dołączone katalogi
przepisów: `rewrite-static-analysis`, `rewrite-migrate-java 3.42.1`, `rewrite-spring 6.37.1`
(+ testowanie, GitHub Actions). `--version`/`--help` nie działają (Maven bierze je za nazwę celu);
pomoc: `openrewrite help`.

Repozytorium Mavena: `MAVEN_OPTS` z profile.d wskazuje wspólne `/danaco-nexus/danaco-cache/maven` (grupa
`programy-zapis`, zapisywalne); przepisy leżą w repozytorium wzorcowym programu. Sieć działa
bezpośrednio. Pamięć POM: `/danaco-nexus/danaco-cache/konta/<konto>/rewrite-cache`.

### Przepis: porządki analizy statycznej (sprawdzone 01.10.2026)

Projekt Maven z jedną klasą (`new ArrayList<String>()`, `if (…) return true; else return false;`,
`new Integer(…)`, `s.equals("")`):

```bash
git init -q && git add -A && git commit -qm start          # punkt powrotu
mvn -q -o compile                                           # 1,4 s, kod 0 — stan wyjściowy
openrewrite dryRun -Drewrite.activeRecipes=org.openrewrite.staticanalysis.CommonStaticAnalysis
# 8 s; 7 przepisów składowych zadziałało; łatka: target/rewrite/rewrite.patch; „Estimate time saved: 24m”
openrewrite run -Drewrite.activeRecipes=org.openrewrite.staticanalysis.CommonStaticAnalysis
git diff --stat                                             # 1 plik, +6 −8
mvn -q -o compile                                           # kod 0
openrewrite dryRun -Drewrite.activeRecipes=org.openrewrite.staticanalysis.CommonStaticAnalysis
# „Applying recipes would make no changes. No patch file generated.” — idempotentne
```

Fragment łatki — i czego w niej szukać:

```diff
-    private List<String> wpisy = new ArrayList<String>();
+    private final List<String> wpisy = new ArrayList<>();
-        if (wpisy.size() == 0) { return true; } else { return false; }
+        return wpisy.isEmpty();
-        Integer w = new Integer(s.length());
-        if (s.equals("")) return 0;
+        Integer w = Integer.valueOf(s.length());
+        if ("".equals(s)) {
+            return 0;
+        }
```

`s.equals("")` → `"".equals(s)` **zmienia zachowanie**: dla `s == null` wcześniej był
`NullPointerException`, teraz `false` i kod idzie dalej (tu: `s.length()` i tak rzuci, ale w
innym miejscu). Takie zmiany wypisz recenzentowi. `final` na polu złamie kod, który pole
przypisuje przez refleksję (frameworki DI, serializacja) — testy integracyjne obowiązkowe.

### Wybór przepisu

```bash
openrewrite discover > przepisy.txt      # ok. 2000 nazw (sprawdzone: 1971 unikalnych)
grep -E 'migrate\.UpgradeToJava|boot3\.UpgradeSpringBoot|junit5\.JUnit4to5' przepisy.txt
```

Najczęstsze (nazwy sprawdzone w `discover` 01.10.2026): `org.openrewrite.java.migrate.Java8toJava11`,
`…migrate.UpgradeToJava17`, `…migrate.UpgradeToJava21`, `org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_0` … `_3_5`,
`org.openrewrite.java.testing.junit5.JUnit4to5Migration`, `org.openrewrite.java.RemoveUnusedImports`,
`org.openrewrite.java.format.AutoFormat`. Stare nazwy `org.openrewrite.java.cleanup.*` już nie
istnieją — używaj `org.openrewrite.staticanalysis.*`.

Decyzje:

- **Duża migracja etapami:** Java 8→11, testy, commit; 11→17, testy, commit; dopiero potem 21.
  Jeden przepis „na raz do 21” daje łatkę, której nikt nie przejrzy.
- **Migracje frameworków po jednej wersji pobocznej** (`UpgradeSpringBoot_3_0`, potem `_3_1`…).
- **Własny zestaw** wielu przepisów — plik `rewrite.yml` w katalogu projektu (sprawdzone):

```yaml
type: specs.openrewrite.org/v1beta/recipe
name: pl.danaco.Porzadki
displayName: Porządki przed przekazaniem
recipeList:
  - org.openrewrite.staticanalysis.UseDiamondOperator
  - org.openrewrite.staticanalysis.SimplifyBooleanReturn
  - org.openrewrite.staticanalysis.PrimitiveWrapperClassConstructorToValueOf
```

```bash
openrewrite dryRun -Drewrite.activeRecipes=pl.danaco.Porzadki   # rewrite.yml z bieżącego katalogu
```

- Projekty Gradle: OpenRewrite działa przez wtyczkę Gradle (`org.openrewrite.rewrite`) — nakładka
  serwera obsługuje tylko Maven.

## 4. jscodeshift — własny codemod

### Przepis: zmiana API z importem (sprawdzone 01.10.2026, jscodeshift 17.4.0)

Zadanie: `oldFetch(url, opts)` → `http.get(url, opts)` i `import { oldFetch }` → `import { http }`
w plikach `.ts` i `.tsx`, bez ruszania `obj.oldFetch(…)` (inna funkcja o tej samej nazwie).

```javascript
// zmien-fetch.js
module.exports = function (file, api) {
  const j = api.jscodeshift;
  const root = j(file.source);
  let zmiany = 0;
  root.find(j.CallExpression, { callee: { type: "Identifier", name: "oldFetch" } })
    .forEach(p => { p.node.callee = j.memberExpression(j.identifier("http"), j.identifier("get")); zmiany++; });
  root.find(j.ImportSpecifier, { imported: { name: "oldFetch" } })
    .forEach(p => { p.replace(j.importSpecifier(j.identifier("http"))); zmiany++; });
  return zmiany ? root.toSource({ quote: "double" }) : undefined;   // undefined → „skipped”, plik nietknięty
};
```

```bash
jscodeshift -t zmien-fetch.js --parser=tsx --extensions=ts,tsx --dry --print src   # podgląd
jscodeshift -t zmien-fetch.js --parser=tsx --extensions=ts,tsx --dry --fail-on-error src; echo $?
jscodeshift -t zmien-fetch.js --parser=tsx --extensions=ts,tsx --cpus=4 src         # zapis
jscodeshift -t zmien-fetch.js --parser=tsx --extensions=ts,tsx src                  # idempotencja: „2 skipped”
npx tsc --noEmit && npx prettier --check src                                         # kompilacja i format projektu
```

Wyniki próby: 3 pliki w 0,3 s; `a.ts` i `b.tsx` zmienione (+4 −4 linie, formatowanie reszty linii
zachowane, `obj.oldFetch` nietknięte), plik ze składnią błędną → `1 errors`. **Bez
`--fail-on-error` kod wyjścia jest 0 mimo błędów** — z flagą 1. W skryptach i CI zawsze
`--fail-on-error` albo parsowanie linii `N errors`.

Jak pisać codemody, które nie psują kodu:

- **Dopasowuj strukturę, nie nazwę.** `{ callee: { type: "Identifier", name: … } }` zamiast samego
  `name`; inaczej złapiesz metody obiektów o tej samej nazwie.
- **Zwracaj `undefined`, gdy nic nie zmieniasz** — plik nie jest przepisywany (żadnych zmian
  białych znaków), a wynik pokazuje „skipped”, co ułatwia kontrolę idempotencji.
- **Parser:** `tsx` dla `.ts`+`.tsx` (generyki `<T,>` i JSX), `ts` gdy w `.ts` są rzutowania
  `<Typ>x` (kolidują z JSX), `babel` dla JS.
- **Najpierw codemod na kilku przypadkach testowych** (plik wejściowy → oczekiwany wynik), potem na
  repozytorium. jscodeshift ma pomocnik `defineTest` dla Jest, ale wystarczy porównanie
  `--dry --print` z plikiem oczekiwanym (`diff`).
- **Nie formatuj w codemodzie** — recast zachowuje oryginalne formatowanie nieruszanych węzłów;
  po zmianie uruchom formatter projektu (prettier, biome), nie własne reguły.
- Tylko pliki zmienione w gałęzi: `git diff --name-only main -- '*.ts' '*.tsx' | jscodeshift -t … --stdin`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Could not find goal '--version' in plugin …rewrite-maven-plugin` | flagi GNU trafiają do Mavena jako cel | `openrewrite help` |
| `Recipe(s) not found: org.openrewrite.java.cleanup.…` | stara nazwa pakietu | `org.openrewrite.staticanalysis.…`, sprawdź `discover` |
| dryRun bez łatki, a zmiany oczekiwane | przepis nie pasuje do wersji (np. już Java 21) albo zły moduł | `discover`, `-Drewrite.activeRecipes` dokładnie, `-pl moduł` |
| łatka z setkami plików i zmianami formatowania | przepis typu `AutoFormat` albo różny styl projektu | osobny commit formatowania albo bez `AutoFormat` |
| testy padają po `run` | zmiana semantyki (null, `final`, kolejność) | przejrzyj łatkę wg sekcji 3, popraw ręcznie w osobnym commicie |
| jscodeshift „N errors”, kod 0 | brak `--fail-on-error` | dodaj flagę |
| `SyntaxError: Unexpected token` w `.tsx` | zły parser | `--parser=tsx` |
| codemod zmienia także nietrafione miejsca | dopasowanie po samej nazwie | dopasowanie po typie węzła i rodzicu |
| drugie uruchomienie dalej zmienia | codemod nieidempotentny (np. dokleja import) | sprawdzaj, czy zmiana już istnieje |

## 6. Łączenie z innymi programami

- `ast-grep` — szybkie reguły wzorzec→zamiennik w wielu językach.
- `jdk-21`, `kotlinc`, `mvn`/`gradle` — kompilacja i testy po zmianie.
- `analiza-statyczna-java-kotlin` — SpotBugs/PMD wskazują, co warto naprawić przepisem.
- `jdk-narzedzia-diagnostyczne` — `jdeprscan` przed migracją wersji Javy pokazuje skalę pracy.
- `eslint`, `prettier`, `tsc` — kontrola JS/TS po codemodzie.
- Więcej wzorców codemodów i przepisów: `references/katalog-przepisow-i-wzorce-ast.md`.

Licencje (z plików POM, 01.10.2026): rewrite-maven-plugin — Apache-2.0; katalogi przepisów
`rewrite-static-analysis`, `rewrite-migrate-java`, `rewrite-spring` — Moderne Source Available
License (użycie na własnym i klienckim kodzie dozwolone, nie wolno ich oferować jako usługi
konkurencyjnej); jscodeshift — MIT.
