---
name: quarto
description: "quarto — system publikacji dokumentów naukowo-biznesowych z Markdown rozszerzonego (.qmd) i notatników Jupyter do HTML, PDF, DOCX i prezentacji (revealjs), z jednym motywem współdzielonym między formatami; wbudowuje własne kopie Pandoc 3.10, Typst 0.15 i Dart Sass. Sięgaj po ten skill przy „zrób raport/case study z danymi w kilku formatach naraz\", „strona/projekt wielostronicowy z jednym motywem\", „PDF z Markdown bez LaTeX-a\" (przez Typst), „raport z kodem Python, wykresami i tabelami, odtwarzalny z parametrami\"."
license: Quarto (Posit/RStudio) — licencja MIT dla samego CLI; wbudowane składniki własne licencje (Pandoc GPL 2+, Typst Apache 2.0) — szczegóły w sekcji 9.
---

# quarto — odtwarzalny raport z danymi: HTML, PDF (Typst), DOCX, prezentacja

Quarto 1.10.18 (`/danaco-nexus/danaco-programs/bin/quarto`) zamienia `.qmd` (Markdown + YAML + bloki kodu) i
`.ipynb` na HTML, PDF, DOCX, revealjs, strony i książki. Wbudowane: Pandoc 3.10.0, Typst 0.15.1,
Dart Sass, Deno. Sprawdzone 02.10.2026 na danaco-nexus na wzorze raportu
`references/raport-wzor.qmd` (wykres matplotlib, tabela, odsyłacze, polskie etykiety).

## 1. Środowisko na tym serwerze — co działa

| Element | Stan (`quarto check`, 02.10.2026) | Konsekwencja |
|---|---|---|
| HTML, DOCX, revealjs, Typst-PDF | działa | podstawowe formaty |
| PDF przez LaTeX (`--to pdf`) | **nie działa** — TeX Live 2025 z `/usr/bin` bez `scrartcl.cls` | zawsze `format: typst` |
| Jupyter | działa — jądro `python3` z `/danaco-nexus/danaco-programs/kod/python-notatniki/srodowisko` | kod Python wykonywalny |
| pandas, matplotlib w jądrze | **brak** w środowisku notatników; są w środowisku `dane` | `PYTHONPATH` (niżej) |
| R knitr/rmarkdown | brak | bloki `{r}` nie działają |
| Chrome Headless, TinyTeX, veraPDF Quarto | niezainstalowane | nie instaluj (`quarto install` zmienia wspólną instalację) |

Oba środowiska stoją na tym samym CPython 3.13.15, więc jądro notatników widzi biblioteki
środowiska `dane` po dodaniu ścieżki:
```bash
export PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages
quarto render raport.qmd --to html      # bez tej zmiennej: ModuleNotFoundError: No module named 'matplotlib'
```
`tabulate` nie ma w żadnym środowisku — `df.to_markdown()` nie działa (wzór ma własną funkcję
`tabela_md`). Ostrzeżenie `IPython parent … is not a writable location` jest nieszkodliwe (katalog
domowy zamknięty do zapisu).

Czasy wzoru (1 wykres, 1 tabela): HTML 5,2 s, Typst-PDF 3,4 s, DOCX 3,2 s, revealjs 2,7 s —
większość to start jądra Jupyter; dokument bez kodu: < 1,3 s.

## 2. Co odróżnia dobry raport od przeciętnego

1. **Wniosek na początku.** Pierwszy akapit odpowiada na pytanie zleceniodawcy liczbą
   („Sprzedaż wzrosła o 12%”), dopiero potem szczegóły.
2. **Każdy wykres i tabela ma podpis i odsyłacz** (`@fig-…`, `@tbl-…`) — tekst mówi, co czytelnik
   ma na nim zobaczyć. Z `lang: pl` podpisy to „Rysunek 1”, „Tabela 1”, spis — „Spis treści”
   (sprawdzone).
3. **Liczby z jednostką i źródłem**, okres, data stanu danych. Daty po polsku: `date-format: long` →
   „2 października 2026” (bez tego „2026-10-02”).
4. **Uczciwe wykresy**: oś Y wykresu słupkowego od zera; linia może zaczynać się wyżej, ale wtedy
   podpisz skalę. W wzorze pierwsza wersja miała oś od 120 — wzrost 120→134 wyglądał na kilkukrotny
   (`plt.ylim(0, None)` naprawia). Kolory i formy wykresów — skill `dataviz`.
5. **Dostępność HTML**: `fig-alt` z treścią wykresu. Sprawdzone `vnu`: bez `fig-alt` błąd „An img
   element with a role attribute must also have an accessible name”; z `fig-alt` — 0 błędów obrazu.
6. **Kod ukryty w raporcie dla klienta** (`execute: echo: false`, `warning: false`); dla zespołu
   analitycznego — `code-fold: true`.
7. **Odtwarzalność**: dane wczytywane z pliku w repozytorium, parametry w komórce `parameters`,
   jedno polecenie odtwarza wszystkie formaty.

## 3. Przepis główny — raport w trzech formatach

```bash
cp /danaco-nexus/danaco-programs/katalog/skille/quarto/references/raport-wzor.qmd raport.qmd   # edytuj treść i dane
export PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages
quarto render raport.qmd                 # wszystkie formaty z YAML: html, typst (PDF), docx
```
Kluczowe fragmenty wzoru:
```yaml
lang: pl
date-format: long
format:
  html:  { toc: true, number-sections: true, embed-resources: true }   # jeden plik HTML do wysłania
  typst: { toc: true, number-sections: true, papersize: a4 }           # PDF bez LaTeX
  docx: default                                                         # do edycji przez klienta
execute: { echo: false, warning: false }
jupyter: python3
```
```python
#| label: fig-sprzedaz
#| fig-cap: "Sprzedaż miesięczna w tys. zł"
#| fig-alt: "Wykres liniowy: lipiec 120, sierpień 128, wrzesień 134 tys. zł"
```
Tabele z pandas: **wynik jako tabela Markdown** (`Markdown(…)` z `tabela_md`). Sprawdzone: tabela
oddana jako `df.to_html()` w Typst-PDF spłaszcza się do jednego wiersza tekstu („Region Sprzedaż
[tys. zł] Południe 180 …”); tabela Markdown — poprawna, liczby wyrównane do prawej.

`embed-resources: true` daje samodzielny HTML (1,2 MB — Bootstrap i obrazy w środku); bez tej opcji
powstaje `raport_files/`, który trzeba wysyłać razem z HTML.

## 4. Raport z parametrami (co miesiąc ten sam, inne dane)

```python
#| tags: [parameters]
miesiac = "lipiec"
```
Tekst: `` Raport za miesiąc: `{python} miesiac`. `` — render z nadpisaniem:
```bash
quarto render raport.qmd --to html -P miesiac:wrzesień     # → „Raport za miesiąc: wrzesień.” (sprawdzone)
```
Dla wielu wariantów — pętla po parametrach z `--output raport-$m.html`. Obliczenia długie: `execute:
freeze: auto` w projekcie (wyniki zapisane w `_freeze/`, ponowne liczenie tylko po zmianie kodu).

## 5. Inne formaty i projekty

```bash
quarto render raport.qmd --to revealjs -o prezentacja.html    # nagłówki ## = slajdy
quarto create project website strona --no-open   # _quarto.yml z type: website → wynik w _site/ (z search.json)
quarto create project default proj    # bez type → wyniki obok źródeł
quarto convert raport.qmd               # → raport.ipynb (i odwrotnie)
quarto render notatnik.ipynb --to html  # notatnik z zapisanymi wynikami renderuje się bez ponownego liczenia
quarto pandoc …  /  quarto typst …      # wbudowane narzędzia bez osobnej instalacji
```
Motyw HTML: `theme: cosmo` (lub własny `.scss`); w Typst — kroje i kolory przez `mainfont`,
`fontsize`, własny szablon `template-partials`. Plik `_brand.yml` w projekcie ma ustawiać kolory i logo
wspólnie dla HTML, Typst i revealjs (funkcja Quarto ≥ 1.6; na serwerze nie sprawdzona).

`quarto publish` wymaga konta u dostawcy (GitHub Pages, Netlify, Quarto Pub) — robi to użytkownik.

## 6. Kontrola wyniku

| Kontrola | Polecenie | Oczekiwane |
|---|---|---|
| kod wyjścia | `quarto render … > log.txt 2>&1; echo $?` (bez potoku do `tail`) | 0 |
| błędy kodu w logu | `grep -E 'Error\|Traceback' log.txt` | brak |
| treść PDF | `pdftotext -layout raport.pdf - \| head -40` | tytuł, data po polsku, „Rysunek 1”, tabela w wierszach |
| podgląd PDF | `pdftoppm -r 50 -png raport.pdf pg` i obejrzenie | wykres, tabela, numeracja |
| HTML | `vnu --errors-only raport.html` | brak błędów `img`; błąd `append-hash` na `<link>` pochodzi z Quarto — ignoruj |
| formaty | `pdfinfo raport.pdf` | A4, kroje osadzone (`pdffonts`) |
| liczby | porównaj liczby w tekście z danymi | tekst generowany z danych (`{python} zmienna`), nie przepisany ręcznie |

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: matplotlib/pandas` | jądro notatników bez bibliotek | `PYTHONPATH` środowiska `dane` |
| `--to pdf` kończy się błędem LaTeX | niepełny TeX Live | `--to typst` |
| **zniknął wcześniejszy `raport.pdf`** | nieudany render LaTeX usuwa plik o tej samej nazwie (sprawdzone) | Typst; przy eksperymentach `-o inna-nazwa.pdf` |
| tabela w PDF w jednym wierszu | tabela jako HTML | tabela Markdown |
| data „2026-10-02” | brak `date-format` | `date-format: long` + `lang: pl` |
| „Figure 1” zamiast „Rysunek 1” | brak `lang: pl` | `lang: pl` |
| obraz bez opisu (vnu) | brak `fig-alt` | `#| fig-alt:` |
| HTML bez obrazów u odbiorcy | wysłany bez `raport_files/` | `embed-resources: true` |
| bloki `{r}` nie wykonują się | brak knitr | Python albo wyniki statyczne |

## 8. Łączenie z innymi programami

- `python-dane` — przygotowanie danych i wykresów; `duckdb` — zapytania do dużych plików.
- `python-notatniki` (`papermill`) — raport jako notatnik z parametrami; Quarto renderuje wynikowy `.ipynb`.
- `typst` (skill) — własne szablony PDF; `verapdf` — gdy PDF ma trafić do archiwum (PDF/A).
- `vnu`, `pa11y` — walidacja i dostępność HTML; `dataviz` (skill) — projekt wykresów.
- `narzedzia-tekstu-pl`, `languagetool` — korekta treści przed renderem.

## 9. Licencja

Quarto CLI — MIT. Pandoc — GPL-2.0+, Typst — Apache-2.0, Dart Sass — MIT. Dokumenty wynikowe nie
dziedziczą licencji narzędzi.
