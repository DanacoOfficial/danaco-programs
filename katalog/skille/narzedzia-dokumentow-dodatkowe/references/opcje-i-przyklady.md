# Materiały uzupełniające — narzedzia-dokumentow-dodatkowe

## pandoc-crossref — pełna tabela kluczy metadanych YAML

Wszystkie klucze poniżej trafiają albo do nagłówka YAML dokumentu Markdown, albo jako
`-M klucz=wartość` w wierszu poleceń pandoc (wiersz poleceń nadpisuje YAML — potwierdzone testem w
`SKILL.md`, przepis 5.4). Domyślne wartości są angielskie; dla dokumentów po polsku warto ustawić
przynajmniej sekcję „Podstawowe” poniżej.

### Podstawowe (nazwy i przedrostki)

| Klucz | Znaczenie | Domyślnie | Przykład polski |
|---|---|---|---|
| `figureTitle` | słowo w podpisie pod rysunkiem | `Figure` | `Rysunek` |
| `tableTitle` | słowo w podpisie nad/pod tabelą | `Table` | `Tabela` |
| `listingTitle` | słowo w podpisie listingu kodu | `Listing` | `Listing` (zwykle zostawia się bez zmian) |
| `figPrefix` | słowo w odsyłaczu inline do rysunku | `fig.` | `rys.` |
| `tblPrefix` | słowo w odsyłaczu inline do tabeli | `tbl.` | `tab.` |
| `eqnPrefix` | słowo w odsyłaczu inline do równania | `eq.` | `wzór` |
| `lstPrefix` | słowo w odsyłaczu inline do listingu | `lst.` | `listing` |
| `secPrefix` | słowo w odsyłaczu inline do sekcji (wymaga `autoSectionLabels`) | `sec.` | `rozdz.` |

Każdy z kluczy `*Prefix` może być też **parą liczba pojedyncza/mnoga** w formie listy YAML:
```yaml
figPrefix:
  - "rys."
  - "rys."
```
(dla polskiego przedrostek nie odmienia się przez liczbę, więc pojedyncza wartość tekstowa
wystarcza — potwierdzone działające w testach; para ma sens głównie dla języków z odmianą typu
angielskie `figure`/`figures`).

### Numeracja wieloczęściowa (rozdziałami)

| Klucz | Znaczenie | Domyślnie |
|---|---|---|
| `chapters` | traktuj nagłówki najwyższego poziomu (`#`) jako „rozdziały” do numeracji przedrostkowej | `false` |
| `chaptersDepth` | który poziom nagłówka liczy się jako „rozdział” (1 = `#`, 2 = `##`...) | `1` |
| `numberSections` | numeruj rysunki/tabele/równania przedrostkiem numeru sekcji zamiast liczby ciągłej: `Rysunek 2.1` zamiast `Rysunek 3` | `false` |
| `sectionsDepth` | do jakiej głębokości nagłówków sięga numeracja sekcji przy `numberSections` | (zależne od dokumentu) |

Włączenie `chapters: true` w dłuższej pracy (kilka rozdziałów, każdy z własnymi rysunkami) daje
numerację czytelniejszą przy nawigacji („Rysunek 3.2” jednoznacznie wskazuje rozdział), kosztem
utraty prostoty przy dokumentach jednorozdziałowych — dla krótkich raportów (jak przykład w
`SKILL.md`) zwykła numeracja ciągła jest czytelniejsza.

### Odsyłacze — warianty składni

| Składnia | Wynik (przykładowo, polskie ustawienia) |
|---|---|
| `@fig:sprzedaz` | `rys. 1` (mały przedrostek, forma „inline”) |
| `[@fig:sprzedaz]` | `(rys. 1)` (w nawiasie, forma „przywołanie”) |
| `[@fig:a; @fig:b]` | `(rys. 1, 2)` — grupowanie wielu odsyłaczy w jednym nawiasie, pandoc-crossref sam łączy listę zamiast dwóch osobnych nawiasów |
| `[-@fig:sprzedaz]` | `1` (sam numer, bez przedrostka — przydatne w zdaniu typu „patrz tabele 1–3”) |

| Klucz | Znaczenie | Domyślnie |
|---|---|---|
| `linkReferences` | czy odsyłacz ma być klikalnym hiperłączem do obiektu (działa w HTML i w PDF z zakładkami, np. przez `typst`/`xelatex`) | `false` |
| `nameInLink` | przy `linkReferences: true`, czy cały tekst odsyłacza (łącznie z przedrostkiem) ma być linkiem, czy tylko numer | `false` |
| `autoSectionLabels` | automatycznie nadaje etykiety `sec:` każdemu nagłówkowi, bez ręcznego `{#sec:...}` | `false` |

### Ostrzeżenia i ograniczenia własne filtra (z `pandoc-crossref --man`)

- Filtr projektowany jest pod kątem **wejścia Markdown** — inne formaty wejściowe pandoc (np. wczytanie
  istniejącego DOCX i ponowny zapis) mogą „przypadkiem” zadziałać, ale nie jest to oficjalnie
  wspierane ani testowane przez autora filtra.
- Znak `$$...$$` dla równań musi być **blokowy** (własny akapit) — równanie inline (`$x=1$`) nie może
  mieć etykiety `{#eq:...}` i nie będzie numerowane.
- Filtr działa jako osobny proces w potoku pandoc (`pandoc -F pandoc-crossref` uruchamia
  `pandoc-crossref` z trybem `-p`/`--pipe`: JSON AST na wejściu, zmodyfikowany JSON AST na wyjściu) —
  da się go też wywołać ręcznie w tym trybie do debugowania: `pandoc plik.md -t json | pandoc-crossref
  --pipe html | pandoc -f json -t html`, rozbijając jeden krok na trzy, gdy trzeba sprawdzić, czy
  problem leży w samym filtrze czy w kroku przed/po nim.

## diff-pdf — pełna lista opcji (`diff-pdf --help`)

```
Usage: diff-pdf [-h] [-v] [-s] [-m] [-g] [--output-diff <str>] [--channel-tolerance <num>]
                 [--per-page-pixel-tolerance <num>] [--dpi <num>] [--view] file1.pdf file2.pdf
  -h, --help                       show this help message
  -v, --verbose                    be verbose
  -s, --skip-identical             only output pages with differences
  -m, --mark-differences           additionally mark differences on left side
  -g, --grayscale                  only differences will be in color, unchanged parts will show as gray
  --output-diff=<str>              output differences to given PDF file
  --channel-tolerance=<num>        consider channel values to be equal if within specified tolerance
  --per-page-pixel-tolerance=<num> total number of pixels allowed to be different per page before
                                    specifying the page is different
  --dpi=<num>                      rasterization resolution (default: 300 dpi)
  --view                           view the differences in a window
```

Uwaga do `--per-page-pixel-tolerance`: to próg na **całą stronę**, nie na piksel — przy stronie A4
zrenderowanej w 300 dpi liczba pikseli sięga milionów, więc wartości rzędu kilkudziesięciu/kilkuset
pikseli różnicy (typowy szum antyaliasingu w rogu litery) praktycznie nie wpływają na wynik; do
realnego filtrowania szumu renderowania częściej przydatny jest `--channel-tolerance` (próg na
**wartość koloru** każdego różniącego się piksela) niż ten parametr.
