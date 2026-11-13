---
skill: stylelint
danaco-id: danaco-id-1110
program: stylelint
plik: references/rules-and-configuration.md
temat: "Dobór reguł, SCSS i Less przez overrides, wymuszanie zmiennych CSS, wpięcie w pre-commit i CI, migracja konfiguracji ze starszych wersji"
---

# Reguły i konfiguracja Stylelint

Kiedy czytać ten plik: gdy zestaw z `assets/stylelintrc-poprawnosc.yml` nie wystarcza, projekt
miesza CSS z SCSS albo Less, klient chce wymusić tokeny projektowe zamiast stałych kolorów, trzeba
wpiąć Stylelint w pre-commit lub CI albo konfiguracja projektu pochodzi ze Stylelint 14–15.

## Reguły według wagi

Błędy realne — włączaj zawsze, każda wskazuje kod, którego przeglądarka po cichu nie zastosuje:

| Reguła | Co łapie |
|---|---|
| `declaration-property-value-no-unknown` | literówka w wartości (`display: flexx`, `margin: 10pxx`) |
| `property-no-unknown` | nieznana właściwość (`colr`) |
| `unit-no-unknown` | nieznana jednostka (`10pxx`) |
| `color-no-invalid-hex` | zły zapis hex (`#ggg`, `#12`); `#fff`, `#ffff`, `#ffffff` są poprawne |
| `declaration-block-no-duplicate-properties` | ta sama właściwość dwa razy w bloku |
| `no-duplicate-selectors` | ten sam selektor w kilku miejscach pliku |
| `no-invalid-position-at-import-rule` | `@import` po innych regułach (ignorowany przez przeglądarkę) |
| `named-grid-areas-no-invalid` | niespójne `grid-template-areas` |
| `no-invalid-double-slash-comments` | komentarz `//` w CSS (zjada następną deklarację) |

Konwencje — dla zespołów i wielu projektów: `selector-class-pattern` (wzorzec nazw klas, np.
`"^[a-z][a-z0-9-]*$"`), `selector-max-id: 0` (bez selektorów po identyfikatorze),
`no-descending-specificity` (selektor słabszy po mocniejszym — częsta przyczyna „styl się nie
stosuje”), `value-keyword-case`.

Ograniczające — włączaj świadomie, w starym kodzie dają setki ustaleń: `declaration-no-important`,
`max-nesting-depth` (SCSS), `selector-max-compound-selectors`.

Wagę ustawia druga forma reguły: `"property-no-unknown": [true, {"severity": "warning"}]`.
Nowe reguły wprowadzaj jako `warning`, po uprzątnięciu podnieś do `error` albo użyj `--suppress`.

## SCSS i Less w jednym projekcie

Parser i reguły dla wybranych plików ustawia `overrides`; pakiety `postcss-scss` i `stylelint-scss`
muszą być w `devDependencies` projektu:

```json
{
  "rules": { "color-no-invalid-hex": true, "property-no-unknown": true },
  "overrides": [
    {
      "files": ["**/*.scss"],
      "customSyntax": "postcss-scss",
      "plugins": ["stylelint-scss"],
      "rules": { "scss/at-rule-no-unknown": true, "scss/dollar-variable-pattern": "^[a-z][a-z0-9-]*$" }
    },
    { "files": ["**/*.less"], "customSyntax": "postcss-less" }
  ]
}
```

W SCSS wyłącz `at-rule-no-unknown` z rdzenia i włącz `scss/at-rule-no-unknown` — rdzeń nie zna
`@mixin`, `@include`, `@use`. Gotowe zestawy: `stylelint-config-standard-scss`,
`stylelint-config-recommended-scss` (instalacja w projekcie).

## Wymuszanie tokenów projektowych

Projekt z paletą w zmiennych CSS (np. wygenerowaną z tokenów) chroni się przed kolorami wpisywanymi
ręcznie regułą `declaration-property-value-disallowed-list`:

```json
{
  "rules": {
    "declaration-property-value-disallowed-list": {
      "/^(color|background-color|border-color)$/": ["/^#/", "/^rgb/", "/^hsl/"]
    }
  }
}
```

Deklaracja `color: #333` daje ustalenie, `color: var(--kolor-tekst)` przechodzi.

## Pre-commit i CI

- Pre-commit: tylko zmienione arkusze, bez pustego globu jako błędu:
  `git diff --cached --name-only --diff-filter=ACM -- '*.css' '*.scss' | xargs -r stylelint --max-warnings 0`.
- CI: cały projekt z pamięcią podręczną poza drzewem roboczym:
  `stylelint '**/*.{css,scss}' --max-warnings 0 --cache --cache-location "$TMPDIR/stylelint-cache"`;
  raport dla przeglądu `-f github` (adnotacje w pull requeście) albo `-f json -o raport.json`.
- Kod 78 w CI oznacza zepsutą konfigurację — zatrzymuj potok z osobnym komunikatem.
- Formater (prettier, biome) uruchamiaj przed Stylelint, żeby poprawki `--fix` nie walczyły
  z formatowaniem.

## Migracja konfiguracji ze starszych wersji

Stylelint 16 usunął 76 reguł formatowania (m.in. `indentation`, `string-quotes`, `color-hex-case`,
`number-leading-zero`, `declaration-colon-space-after`, `max-line-length`). Każda w konfiguracji daje
`Unknown rule` i kod 2. Postępowanie:

1. `stylelint --print-config plik.css` — złożona konfiguracja po `extends`.
2. Usuń reguły formatowania; formatowanie przejmuje prettier albo biome.
3. Zaktualizuj `stylelint-config-standard` w projekcie do wersji zgodnej z 17.
4. `--report-needless-disables` — usuń komentarze `stylelint-disable`, które nic już nie wyłączają.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stylelint` · danaco-id-1110 · plik `references/rules-and-configuration.md`
