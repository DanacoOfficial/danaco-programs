---
skill: birdfont-export
danaco-id: danaco-id-0540
program: birdfont-export
plik: references/przygotowanie-glifow-svg.md
temat: "Przygotowanie glifów SVG dla Birdfont, nazwy rodziny i granice zastosowania"
---

# Przygotowanie glifów SVG dla Birdfont, nazwy rodziny i granice zastosowania

## Kiedy czytać ten plik

Czytaj go, gdy rysujesz albo przerabiasz SVG na glify (logotyp, ikony marki, kilka liter), gdy import kończy się błędem `is not the name of a glyph`, gdy wynik ma nazwę „Typeface” albo gdy trzeba ocenić, czy ten
program w ogóle nadaje się do zadania (krój tekstowy wymaga innych narzędzi).

## Spis treści

- Nazwy plików SVG
- Rysunek glifu
- Polecenia i opcje
- Wynik i nazwa rodziny
- Granice zastosowania

## Nazwy plików SVG

Nazwa pliku jest nazwą glifu: pojedynczy znak (`A.svg`) albo kod (`U+0105.svg`, od 4 do 6 cyfr szesnastkowych). Inne nazwy przerywają import komunikatem `zly.svg is not the name of a glyph or a Unicode value.` (kod wyjścia 255). Nazwy `emoji_uXXXX.svg` to konwencja `nanoemoji`, nie Birdfonta. Znaki spoza ASCII wygodniej zapisać kodem (`U+0105.svg` dla „ą”).

## Rysunek glifu

Birdfont czyta kontury z SVG (prostokąty, koła, wielokąty i ścieżki) w kwadratowym `viewBox`, np. `0 0 100 100`; kolory są ignorowane, bo font jest jednobarwny. Tekst zamień na krzywe, bez filtrów i masek.
Jeden glif to jeden plik. Wzory: `assets/A.svg` (kwadrat), `assets/B.svg` (koło), `assets/U+0105.svg` (trójkąt).

## Polecenia i opcje

| Polecenie | Znaczenie |
|---|---|
| `birdfont-import PROJEKT.bf A.svg B.svg …` | tworzy albo uzupełnia projekt `.bf` z glifów SVG |
| `birdfont-export -t -o KATALOG PROJEKT.bf` | zapisuje TTF i EOT (`-t`); katalog musi istnieć |
| `birdfont-export -s -o KATALOG PROJEKT.bf` | zapisuje font SVG (`Typeface.svg`) |
| `--filter ZNAKI` | opcja filtra znaków; w próbie na trzech glifach nie zawęziła cmap, więc nie polegaj na niej |

Ostrzeżenia Vala i GTK (`glyph has already been added: .notdef`, `No font data for FK`) są nieszkodliwe. Program odkłada kopie projektów w `~/.config/birdfont/backup`.

## Wynik i nazwa rodziny

`birdfont-export -t` zapisuje zawsze `Typeface.ttf`, `Typeface Mac.ttf` i `Typeface.eot`, a rodzina nazywa się „Typeface”. Kolejny eksport do tego samego katalogu nadpisze pliki, więc zmień nazwę od razu albo użyj osobnego
katalogu. Nazwę rodziny (name ID 1, 4, 6) ustawia `scripts/litery-do-fontu.sh`; wynik ma wtedy własną nazwę i sprawdzoną cmap (A, B, ą w próbie).

## Granice zastosowania

Zastosowanie: logotyp lub 3–10 ikon jako znaki do wpisania w programie biurowym, szybki TTF z narysowanych liter. Brak kerningu, metryk projektowych i wariantów, więc to nie krój tekstowy: do niego służą `fontc` (źródła UFO,
designspace) i `fontforge`. Kolorowe emoji i ikony wielobarwne buduje `nanoemoji`. Po zbudowaniu sprawdź `hb-shape` i `hb-view`, a krój do publikacji `fontspector`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `birdfont-export` · danaco-id-0540 · plik `references/przygotowanie-glifow-svg.md`