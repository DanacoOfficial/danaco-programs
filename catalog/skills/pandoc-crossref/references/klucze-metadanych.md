---
skill: pandoc-crossref
danaco-id: danaco-id-0428
program: pandoc-crossref
plik: references/klucze-metadanych.md
temat: "Klucze metadanych pandoc-crossref: podpisy, przedrostki, numeracja rozdziałami, szablony, warianty odsyłaczy"
---

# Klucze metadanych i warianty odsyłaczy

## Kiedy czytać ten plik

Gdy trzeba zmienić wygląd podpisów lub odsyłaczy poza ustawieniami z `assets/polski.yaml`,
numerować rysunki rozdziałami albo zdiagnozować filtr krok po kroku.

## Podpisy i przedrostki

| Klucz | Domyślnie | Po polsku |
|---|---|---|
| `figureTitle`, `tableTitle`, `listingTitle` | `Figure`, `Table`, `Listing` | `Rysunek`, `Tabela`, `Listing` |
| `figPrefix`, `tblPrefix`, `eqnPrefix`, `lstPrefix`, `secPrefix` | `fig.`, `tbl.`, `eq.`, `lst.`, `sec.` | `rys.`, `tab.`, `wzór`, `listing`, `rozdz.` |
| `titleDelim` | `:` | `:` albo `.` |
| `figureTemplate`, `tableTemplate` | `$$figureTitle$$ $$i$$$$titleDelim$$ $$t$$` | `$$t$$` przy typst (`assets/typst-podpisy.yaml`) |

Szablony (`*Template`) zawierają zmienne w zapisie `$$…$$` — podawaj je w pliku YAML; z wiersza
poleceń `-M figureTemplate=…` trafiają jako zwykły tekst i w podpisie pojawia się dosłownie `$$t$$`.
Przedrostek może być listą `[liczba pojedyncza, liczba mnoga]`; po polsku wystarcza jedna wartość.

## Numeracja rozdziałami i sekcje

| Klucz | Działanie (sprawdzone 10.10.2026) |
|---|---|
| `chapters: true` | numer rysunku z przedrostkiem rozdziału: `Rysunek 2.1` |
| `chaptersDepth` | poziom nagłówka liczony jako rozdział (domyślnie 1) |
| `numberSections: true` | numeruje nagłówki (`1 Wstęp`, `2 Wyniki`) |
| `autoSectionLabels: true` | etykiety `sec:` dla nagłówków bez ręcznego `{#sec:…}`; odsyłacz `@sec:wyniki` → `rozdz. 2` |
| `linkReferences: true` | odsyłacz jest hiperłączem (HTML, DOCX, PDF) |
| `nameInLink: true` | w łączu także przedrostek, nie tylko numer |

## Warianty odsyłaczy

| Zapis | Wynik przy ustawieniach polskich |
|---|---|
| `@fig:a` | `rys. 1` |
| `[@fig:a]` | `rys. 1` (bez nawiasów) |
| `[@fig:a; @fig:b]` | `rys. 1, 2` |
| `[-@fig:b]` | `2` (sam numer) |
| `@Fig:a` | `Rys. 1` — przedrostek wielką literą na początku zdania |

## Ograniczenia filtra

- Etykietę `{#eq:…}` może mieć tylko równanie blokowe `$$…$$`; równanie w tekście `$…$` nie jest
  numerowane.
- Filtr jest projektowany dla wejścia Markdown; przetwarzanie DOCX → DOCX nie jest wspierane.
- Do HTML równania wymagają `--mathjax` albo `--mathml`, inaczej pandoc zostawia zapis TeX
  (`Could not convert TeX math`).
- Diagnoza krok po kroku: `pandoc plik.md -t json | pandoc-crossref --pipe html | pandoc -f json -t html` (bez `--pipe` działa z ostrzeżeniem o przestarzałym trybie).
- Pełny podręcznik offline: `pandoc-crossref --man`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pandoc-crossref` · danaco-id-0428 · plik `references/klucze-metadanych.md`
