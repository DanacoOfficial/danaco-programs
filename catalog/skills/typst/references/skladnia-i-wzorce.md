---
skill: typst
danaco-id: danaco-id-0464
program: typst
plik: references/skladnia-i-wzorce.md
temat: "Składnia Typst i sprawdzone wzorce: style, strona, obrazy, wzory, dane, integracje"
---

# Składnia Typst i sprawdzone wzorce

Kiedy czytać ten plik: piszesz lub poprawiasz plik `.typ` i potrzebujesz składni, wzorca strony
firmowej, osadzenia grafiki, wzoru dla grafiki albo animacji, tabeli z danych lub połączenia
z innym programem. Wzorce sprawdzono na typst 0.15.1 (10.10.2026).

## Tryb znaczników i tryb kodu

| Zapis | Znaczenie |
|---|---|
| `= Tytuł`, `== Podrozdział` | nagłówki |
| `- punkt`, `+ punkt numerowany`, `/ Termin: opis` | listy |
| `*pogrubienie*`, `_kursywa_`, `` `kod` `` | wyróżnienia |
| `#let x = 5`, `#x` | zmienna i jej wstawienie |
| `#for i in range(3) [ … ]`, `#if warunek [ … ]` | pętla i warunek |
| `#set text(font: "Archivo", lang: "pl")` | domyślne parametry elementu |
| `#show heading: it => …` | przekształcenie każdego elementu danego typu |
| `<etykieta>`, `@etykieta` | etykieta i odwołanie |
| `$ a^2 + b^2 = c^2 $` | wzór w bloku (spacje przy `$`); `$x$` — w wierszu |

## Strona firmowa: nagłówek, stopka, numeracja

```typst
#set page(paper: "a4", margin: (x: 2cm, y: 2.5cm),
  header: [Danaco #h(1fr) Raport],
  footer: context align(center)[Strona #counter(page).display() z #counter(page).final().first()])
#set heading(numbering: "1.")
#outline(title: "Spis treści")
```

`#h(1fr)` wypycha tekst do prawej krawędzi. `context` daje dostęp do liczników w chwili składu.
Pełny szablon jest w `assets/raport.typ`.

## Styl marki: kolory i bloki

```typst
#show heading.where(level: 1): it => text(fill: rgb("#1a5fb4"), it)
#let uwaga(tresc) = block(fill: rgb("#fff3cd"), inset: 8pt, radius: 4pt, tresc)
#uwaga[Termin płatności: 14 dni.]
```

Funkcja zdefiniowana przez `#let` przyjmuje treść w nawiasach kwadratowych; tak budujesz ramki,
karty i wyróżnienia bez powtarzania stylu.

## Obrazy i dane

```typst
#image("logo.svg", width: 3cm)
#table(columns: 2, ..csv("dane.csv").flatten())
#let d = json("wynik.json")
Suma: #d.suma
```

`#image` przyjmuje między innymi PNG, JPEG i SVG; ścieżki są względne do pliku `.typ` albo do
`--root`, gdy zaczynają się od `/`. Dane liczy skrypt (Python, `jq`, `duckdb`) i zapisuje CSV lub
JSON, a dokument tylko je składa — liczby nie trafiają ręcznie do źródła.

## Wzór dla grafiki i animacji

```typst
#set page(width: auto, height: auto, margin: 4pt, fill: none)
#set text(size: 24pt)
$ f(x) = integral_(-oo)^oo hat(f)(xi) e^(2 pi i xi x) dif xi $
```

`typst compile wzor.typ wzor.svg` daje SVG przyciętą do wzoru z przezroczystym tłem;
`--ppi 300` z rozszerzeniem `.png` — PNG z kanałem alfa (sprawdzone: 1123×520 RGBA). Tak wstawisz
poprawną typografię matematyczną do grafiki, wideo albo animacji bez instalacji LaTeX.

## Integracje

| Program | Połączenie |
|---|---|
| `pandoc` | `pandoc dok.md -o dok.pdf --pdf-engine=typst` — Markdown do PDF przez typst |
| `typst-offline` | ten sam kompilator z lokalną kopią pakietów `@preview` (cetz, fletcher, touying, letter-pro) |
| `verapdf` | walidacja po `--pdf-standard a-2b` albo `ua-1` |
| `pdftotext`, `pdfinfo`, `pdffonts` | kontrola tekstu, liczby stron, znakowania i osadzonych krojów |
| `resvg`, `svgo`, `inkscape` | dalsza obróbka eksportu SVG |

## Kontrola przed oddaniem

1. `pdftotext wynik.pdf -` — tekst i polskie znaki wyciągają się poprawnie.
2. `pdffonts wynik.pdf` — osadzony krój marki, nie zastępczy.
3. `pdfinfo wynik.pdf` — liczba stron, `Tagged: yes` dla dokumentów dla ludzi.
4. PDF/A lub PDF/UA — `verapdf` z odpowiednim profilem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typst` · danaco-id-0464 · plik `references/skladnia-i-wzorce.md`
