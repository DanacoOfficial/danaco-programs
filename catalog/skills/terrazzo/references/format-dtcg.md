---
skill: terrazzo
danaco-id: danaco-id-0615
program: terrazzo
plik: references/format-dtcg.md
temat: "Format DTCG: typy, aliasy, tryby, tokeny złożone, nazewnictwo warstw, przejście ze Style Dictionary"
---

# Format tokenów DTCG

## Kiedy czytać ten plik

Sięgnij tu, gdy piszesz albo poprawiasz `tokens.json`: potrzebujesz zapisu typu (kolor, wymiar,
cień, typografia, przejście), aliasu, trybu, zasad nazewnictwa albo zamieniasz stary plik Style
Dictionary na DTCG. Wzory zbudowano Terrazzo 2.7.1 na serwerze.

## Podstawy

```json
{
  "color": {
    "$type": "color",
    "marka": { "$value": { "colorSpace": "srgb", "components": [0.294, 0.231, 1] }, "$description": "Główny kolor marki" },
    "akcent": { "$value": "{color.marka}" }
  },
  "space": { "$type": "dimension", "m": { "$value": { "value": 16, "unit": "px" } } },
  "font": { "$type": "fontFamily", "tekst": { "$value": ["Inter", "system-ui", "sans-serif"] } }
}
```

- `$type` grupy dziedziczą tokeny w środku; `$description` trafia do komentarzy w CSS i JS.
- Alias `"{color.marka}"` zostaje w CSS aliasem: `--color-akcent: var(--color-marka);`.
- Typy proste: `color`, `dimension`, `fontFamily`, `fontWeight`, `duration`, `cubicBezier`, `number`,
  `string`, `boolean`, `link`; złożone: `shadow`, `border`, `typography`, `gradient`, `transition`,
  `strokeStyle`.
- Kolor zapisuj obiektowo (`colorSpace`, `components` 0–1, opcjonalnie `alpha`). Zapis `"#4b3bff"`
  przechodzi z ostrzeżeniem o wycofaniu. W CSS kolor wychodzi jako `rgb(29.4% 23.1% 100%)`.

## Tryby (jasny, ciemny, marki)

```json
"tlo": { "$value": { "colorSpace": "srgb", "components": [1, 1, 1] },
  "$extensions": { "mode": {
    "jasny": { "colorSpace": "srgb", "components": [1, 1, 1] },
    "ciemny": { "colorSpace": "srgb", "components": [0.07, 0.067, 0.165] } } } }
```

Selektory trybów ustawia wtyczka CSS (`modeSelectors`, patrz `konfiguracja.md`). Ten sam mechanizm
obsługuje wiele marek: tryby `danaco`, `partner` z selektorem `[data-brand="partner"]`.

## Tokeny złożone

```json
{
  "shadow": { "$type": "shadow", "karta": { "$value": {
    "color": { "colorSpace": "srgb", "components": [0, 0, 0], "alpha": 0.15 },
    "offsetX": { "value": 0, "unit": "px" }, "offsetY": { "value": 4, "unit": "px" },
    "blur": { "value": 12, "unit": "px" }, "spread": { "value": 0, "unit": "px" } } } },
  "typography": { "$type": "typography", "naglowek": { "$value": {
    "fontFamily": ["Inter", "sans-serif"], "fontSize": { "value": 32, "unit": "px" },
    "fontWeight": 700, "lineHeight": 1.2, "letterSpacing": { "value": -0.02, "unit": "em" } } } },
  "motion": { "$type": "transition", "szybko": { "$value": {
    "duration": { "value": 150, "unit": "ms" }, "delay": { "value": 0, "unit": "ms" },
    "timingFunction": [0.2, 0, 0, 1] } } }
}
```

Wynik w CSS (sprawdzony):

```css
--motion-szybko: 150ms 0ms cubic-bezier(0.2, 0, 0, 1);
--shadow-karta: 0px 4px 12px 0px rgb(0% 0% 0% / 0.15);
--typography-naglowek: var(--typography-naglowek-font-weight) var(--typography-naglowek-font-size)/var(--typography-naglowek-line-height) var(--typography-naglowek-font-family);
```

Typografia daje też zmienne cząstkowe (`-font-size`, `-letter-spacing`…). Skrót `font` nie obejmuje
odstępu liter: `h1 { font: var(--typography-naglowek); letter-spacing: var(--typography-naglowek-letter-spacing); }`.

## Nazewnictwo i warstwy

- Nazwy bez polskich znaków (zmienne CSS i JS): `color.tlo`, nie `color.tło`; reguła
  `core/consistent-naming` z `kebab-case` pilnuje formy.
- Trzy warstwy: prymitywy (`color.fiolet.500`), semantyczne (`color.tekst`, `color.tlo.karta`),
  opcjonalnie komponentowe (`button.tlo`). Komponenty używają tylko semantycznych — zmiana motywu
  nie dotyka komponentów.
- Nazwa według roli, nie wyglądu: `color.blad`, nie `color.czerwony`.
- Skale z odstępami (100…900) zostawiają miejsce na wartości pośrednie; `core/duplicate-values`
  wskazuje tokeny, które powinny być aliasem.

## Przejście ze Style Dictionary

Stary plik (`{"color": {"marka": {"value": "#4b3bff"}}}`) nie ma `$`. Kroki: (1) `value`→`$value`,
`type`→`$type`, `comment`→`$description`, np.
`jq 'walk(if type=="object" and has("value") then {"$value": .value} + (if has("type") then {"$type": .type} else {} end) else . end)'`;
(2) aliasy `{color.marka.value}` → `{color.marka}`; (3) `terrazzo check`; (4) zapis obiektowy
kolorów. Style Dictionary 4 też czyta DTCG — jeden plik może obsłużyć oba narzędzia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `terrazzo` · danaco-id-0615 · plik `references/format-dtcg.md`
