---
skill: depcruise
danaco-id: danaco-id-0684
program: depcruise
plik: references/architecture-rule-patterns.md
temat: "dependency-cruiser 18.5.0: wzorce reguł forbidden dla warstw, granic funkcji, monorepo, zakazanych pakietów, devDependencies i sierot; najważniejsze opcje options"
---

# Wzorce reguł architektury

## Kiedy czytać ten plik

Czytaj, gdy piszesz albo poprawiasz reguły w `.dependency-cruiser.js` (`.cjs`): warstwy, granice
funkcji, pakiety monorepo, zakazane biblioteki, sieroty, a także gdy ustawiasz `options` dla
TypeScriptu. Reguły warstw i granic funkcji (`$1`) sprawdzono 10.10.2026 na dependency-cruiser 18.5.0.

## Budowa reguły

Każda reguła w `forbidden` ma `name`, `severity` (`error`, `warn`, `info`, `ignore`), `comment` oraz
`from` i `to`. Warunki ścieżek (`path`, `pathNot`) to wyrażenia regularne na ścieżce względnej do
katalogu uruchomienia. Inne warunki `to`: `circular`, `orphan` (w `from`), `dependencyTypes`
(`npm-dev`, `npm-optional`, `core`, `local`, `type-only`…), `couldNotResolve`, `reachable`, `moreThanOneDependencyType`.

## Warstwy UI → logika → dane

```js
module.exports = {
  forbidden: [
    {
      name: "ui-tylko-przez-logike",
      severity: "error",
      comment: "Prezentacja nie sięga do danych z pominięciem logiki biznesowej.",
      from: { path: "^src/ui" },
      to: { path: "^src/dane" },
    },
    {
      name: "dane-nie-znaja-ui",
      severity: "error",
      comment: "Warstwa danych nie może zależeć od prezentacji.",
      from: { path: "^src/dane" },
      to: { path: "^src/ui" },
    },
    { name: "no-circular", severity: "error", comment: "Cykle psują inicjalizację i testy.", from: {}, to: { circular: true } },
  ],
  options: { doNotFollow: { path: "node_modules" }, tsPreCompilationDeps: true },
};
```

## Granice funkcji (odwołanie do grupy)

```js
{
  name: "funkcje-osobno",
  severity: "error",
  comment: "Funkcje biznesowe rozmawiają przez warstwę wspólną, nie przez swoje wnętrza.",
  from: { path: "^src/funkcje/([^/]+)/" },
  to: { path: "^src/funkcje/([^/]+)/", pathNot: "^src/funkcje/$1/" },
}
```

`$1` w `to` oznacza grupę złapaną w `from.path`. Sprawdzone: `koszyk/index.js` → `platnosci/api.js`
zgłoszone, `koszyk/index.js` → `koszyk/pomoc.js` nie.

## Monorepo: tylko publiczne API pakietu

```js
{
  name: "pakiety-przez-index",
  severity: "error",
  comment: "Między pakietami tylko przez eksportowane API (src/index).",
  from: { path: "^pakiety/([^/]+)/" },
  to: { path: "^pakiety/([^/]+)/src/", pathNot: ["^pakiety/$1/", "^pakiety/[^/]+/src/index\\."] },
}
```

## Zakazane pakiety i devDependencies

```js
{
  name: "bez-moment",
  severity: "warn",
  comment: "moment jest przestarzały; użyj Intl albo date-fns.",
  from: {},
  to: { path: "^node_modules/moment" },
},
{
  name: "produkcja-bez-dev-dep",
  severity: "error",
  comment: "Kod wydawany nie może importować devDependencies.",
  from: { path: "^src", pathNot: "\\.(spec|test)\\.[jt]s$" },
  to: { dependencyTypes: ["npm-dev"] },
}
```

Na czas migracji z zakazanego pakietu zostaw `warn`, po migracji podnieś do `error`.

## Sieroty z wyjątkami

```js
{
  name: "no-orphans",
  severity: "warn",
  comment: "Plik bez importów i bez importujących jest prawdopodobnie martwy.",
  from: { orphan: true, pathNot: ["\\.d\\.ts$", "(^|/)\\.[^/]+\\.(js|cjs|mjs|ts|json)$", "\\.config\\.", "^src/index\\."] },
  to: {},
}
```

Reguła daje sygnał przy okazji. Dokładną listę nieużywanych plików, eksportów i zależności poda `knip`,
bo zna punkty wejścia frameworków.

## Reguły z `depcruise --init oneshot`

`no-circular` (warn), `no-orphans`, `no-deprecated-core`, `not-to-deprecated`, `no-non-package-json`,
`not-to-unresolvable`, `no-duplicate-dep-types`, `not-to-spec`, `not-to-dev-dep`, `optional-deps-used`,
`peer-deps-used`. Własne reguły dopisuj na początku `forbidden`, a `no-circular` podnieś do `error`.

## Najważniejsze `options`

| Opcja | Znaczenie |
|---|---|
| `doNotFollow: { path: "node_modules" }` | pakiety są węzłami, ale ich wnętrza się nie śledzi |
| `exclude: { path: "…" }` | moduły całkowicie pomijane (np. wygenerowany kod) |
| `includeOnly: "^src"` | tylko moduły pasujące do wzorca |
| `tsConfig: { fileName: "tsconfig.json" }` | aliasy ścieżek i rozwiązywanie modułów TypeScript |
| `tsPreCompilationDeps: true` | importy samych typów też są zależnościami |
| `enhancedResolveOptions` | `exportsFields`, `conditionNames`, `extensions` dla nietypowych pakietów |
| `reporterOptions.archi.collapsePattern` | zwijanie modułów w grafie `archi` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `references/architecture-rule-patterns.md`
