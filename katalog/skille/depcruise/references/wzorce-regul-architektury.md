---
skill: depcruise
danaco-id: danaco-id-0684
program: depcruise
plik: references/wzorce-regul-architektury.md
temat: "dependency-cruiser 18.3.1: gotowe wzorce reguł forbidden dla warstw UI logika dane, modułów funkcjonalnych, monorepo, zakazanych pakietów i modułów osieroconych, opcje options"
---

# Wzorce reguł architektury w depcruise

**Kiedy czytać ten plik.** Sięgnij po niego, gdy piszesz własne reguły w `.dependency-cruiser.js` (lub `.cjs`) dla warstw, modułów funkcjonalnych, monorepo albo zakazanych pakietów. Wzorce oparte na dokumentacji dependency-cruiser 18.3.1; reguła warstw `ui-nie-do-danych` została sprawdzona na projekcie próbnym paczki (`assets/projekt-probny`).

## Zasady pisania reguł

- Każda reguła ma `name`, `severity` (`error`, `warn`, `info`), `comment` wyjaśniający powód oraz części `from` i `to`.
- Wartości `path` to wyrażenia regularne dopasowywane do ścieżki względem katalogu uruchomienia, więc uruchamiaj z korzenia projektu i pisz `^src/…`.
- `error` stosuj tylko dla reguł, które zespół respektuje; nowe reguły zaczynaj jako `warn`.
- Komentarz jest komunikatem dla autora zmiany: napisz w nim, dlaczego zależność jest zakazana.

## Warstwy UI, logika, dane

```js
module.exports = {
  forbidden: [
    {
      name: "ui-tylko-przez-logike",
      severity: "error",
      comment: "Prezentacja nie może pomijać warstwy logiki biznesowej.",
      from: { path: "^src/ui" },
      to: { path: "^src/dane", pathNot: "^src/logika" },
    },
    {
      name: "dane-nie-zaleza-od-ui",
      severity: "error",
      comment: "Warstwa danych nie może zależeć od prezentacji.",
      from: { path: "^src/dane" },
      to: { path: "^src/ui" },
    },
    {
      name: "no-circular",
      severity: "error",
      from: {},
      to: { circular: true },
    },
  ],
  options: {
    doNotFollow: { path: "node_modules" },
    tsPreCompilationDeps: true,
  },
};
```

`tsPreCompilationDeps: true` każe traktować importy typów w TypeScript jako zależności, co pozwala ograniczyć także źródła samych typów.

## Moduły funkcjonalne

Dla projektów podzielonych na funkcje biznesowe moduły jednej funkcji nie powinny sięgać do wnętrza innej:

```js
{
  name: "funkcje-bez-zaleznosci-bezposrednich",
  severity: "warn",
  comment: "Funkcje komunikują się przez warstwę wspólną.",
  from: { path: "^src/funkcje/([^/]+)/" },
  to: { path: "^src/funkcje/([^/]+)/", pathNot: "^src/funkcje/$1/" },
}
```

Odwołanie `$1` do grupy z `from.path` pochodzi z dokumentacji dependency-cruiser; nie sprawdzono go na serwerze.

## Monorepo

```js
{
  name: "pakiet-ui-tylko-przez-index",
  severity: "error",
  comment: "Współdzielenie kodu między pakietami tylko przez eksportowane API.",
  from: { path: "^pakiety/panel-klienta" },
  to: { path: "^pakiety/serwer-api/src", pathNot: "^pakiety/serwer-api/src/index" },
}
```

## Zakazane pakiety

Reguły obejmują także zależności od pakietów npm:

```js
{
  name: "brak-moment",
  severity: "error",
  comment: "Pakiet moment jest przestarzały; użyj natywnego Intl.",
  from: {},
  to: { path: "^node_modules/moment" },
}
```

## Wbudowane reguły z --init oneshot

| Reguła | Cel |
|---|---|
| `no-circular` | zakaz cykli |
| `no-orphans` | moduły bez połączeń |
| `not-to-spec` | produkcja nie importuje testów |
| `not-to-dev-dep` | kod wydawany nie używa `devDependencies` |

## Moduły osierocone

```js
{
  name: "no-orphans",
  severity: "warn",
  comment: "Plik bez importów i bez importujących jest prawdopodobnie martwy.",
  from: { orphan: true, pathNot: ["^src/index\\.", "\\.test\\.", "\\.config\\."] },
  to: {},
}
```

Reguła daje dodatkowy sygnał przy okazji sprawdzania architektury. Dokładną analizę nieużywanych plików, eksportów i zależności wykona `knip`, który zna punkty wejścia frameworków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise` · danaco-id-0684 · plik `references/wzorce-regul-architektury.md`
