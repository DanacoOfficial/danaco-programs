---
skill: detekt
danaco-id: danaco-id-0688
program: detekt
plik: references/rule-categories-and-config.md
temat: "Kategorie reguł detekt, budowa pliku konfiguracji, statystyki raportu i hak lefthook"
---

# detekt — kategorie reguł i plik konfiguracji

Kiedy czytać ten plik: gdy dostosowujesz reguły i progi detekt do projektu (własny `detekt.yml`),
interpretujesz statystyki raportu albo wpinasz detekt w hak git.

## Kategorie reguł zestawu domyślnego

Nazwy sekcji w `detekt.yml` odpowiadają kategoriom. Pełną listę reguł z progami wypisze
`detekt --generate-config` (plik `detekt.yml` w bieżącym katalogu).

| Kategoria | Czego dotyczy | Przykładowe reguły |
|---|---|---|
| `complexity` | rozmiar, zagnieżdżenie, złożoność | `NestedBlockDepth`, `LongMethod`, `LongParameterList`, `CyclomaticComplexMethod`, `TooManyFunctions` |
| `style` | konwencje niepokrywane przez formater | `MagicNumber`, `WildcardImport`, `UnusedPrivateMember`, `ForbiddenComment` |
| `potential-bugs` | wzorce ukrywające błąd | `UnsafeCallOnNullableType`, `Deprecation`, `UnreachableCode` |
| `exceptions` | obsługa wyjątków | `TooGenericExceptionCaught`, `SwallowedException`, `PrintStackTrace` |
| `empty-blocks` | puste bloki | `EmptyCatchBlock`, `EmptyFunctionBlock` |
| `naming` | nazwy | `FunctionNaming`, `VariableNaming`, `InvalidPackageDeclaration`, `MatchingDeclarationName` |
| `performance` | konstrukcje kosztowne | `SpreadOperator`, `ArrayPrimitive` |
| `coroutines` | korutyny | `GlobalCoroutineUsage`, `SuspendFunWithFlowReturnType` |
| `comments` | KDoc | `UndocumentedPublicClass`, `UndocumentedPublicFunction` |

## Plik konfiguracji

```yaml
build:
  maxIssues: 0
complexity:
  NestedBlockDepth:
    active: true
    threshold: 2
style:
  MagicNumber:
    ignoreNumbers: ['-1', '0', '1', '2', '100']
naming:
  InvalidPackageDeclaration:
    active: false
```

Każda reguła ma własne `active`, cała kategoria też (`complexity: active: false`).

**`--build-upon-default-config` decyduje o wyniku.** Sprawdzone 10.10.2026 na pliku z pustym `catch`,
magiczną liczbą i trzema zagnieżdżonymi `if`: `detekt -i src -c c.yml` z plikiem zawierającym tylko
`NestedBlockDepth` zgłosił wyłącznie `NestedBlockDepth`; z `--build-upon-default-config` — tę regułę
oraz `EmptyCatchBlock`, `TooGenericExceptionCaught`, `SwallowedException` i `MagicNumber`. Bez tej
opcji krótki plik konfiguracji po cichu wyłącza resztę zestawu.

## Statystyki w raporcie txt i md

- złożoność cyklomatyczna (`mcc`) — liczba niezależnych ścieżek; wysoka na mało wierszy oznacza
  funkcje robiące za dużo;
- złożoność kognitywna — kara za zagnieżdżenie i przerwania przepływu, bliższa temu, jak trudno kod
  czytać;
- `code smells per 1000 lloc` — gęstość zgłoszeń, do porównywania modułów różnej wielkości;
- `Overall debt` — szacowany czas naprawy w minutach; wskaźnik orientacyjny do porównania „przed i po”.

Statystyki opisują tylko to, co podano w `--input` — przy jednym pliku nie są statystykami projektu.

## Hak pre-commit (lefthook)

```yaml
pre-commit:
  commands:
    detekt:
      glob: "*.kt"
      run: detekt --input {staged_files} --build-upon-default-config -c detekt.yml
```

Na commicie sprawdzaj tylko zmienione pliki, pełną analizę zostaw CI.

## Wtyczka formatowania

`--plugins /danaco-nexus/danaco-programs/code/detekt/program/detekt-formatting-1.23.8.jar` dodaje reguły
stylu z dawnego ktlint (`SpacingAroundColon`, `SpacingAroundCurly`, `FunctionReturnTypeSpacing` …).
Raportuje poprawnie, ale `--auto-correct` z tą wtyczką kończy się wyjątkiem „Stack should be empty”
(kod 1) i nie zmienia pliku — formatowanie naprawiaj programem `ktlint -F`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `detekt` · danaco-id-0688 · plik `references/rule-categories-and-config.md`
