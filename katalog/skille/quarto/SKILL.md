---
name: quarto
description: "quarto 1.10.18 publikuje dokumenty z Markdown rozszerzonego (.qmd) i notatników Jupyter do HTML, PDF przez Typst, DOCX i slajdów Reveal.js z jednego źródła, wykonując bloki kodu Pythona (wykresy, tabele, liczby w tekście) i przyjmując parametry z wiersza poleceń. Używaj zawsze, gdy pada: raport z danymi i wykresami dla klienta, case study w HTML i PDF naraz, raport miesięczny z parametrem, notatnik Jupyter do HTML lub PDF, prezentacja z Markdown z wykresami, strona lub książka z wielu plików. Sam dokument bez kodu złożysz szybciej w typst albo pandoc, slajdy bez kodu w marp lub slidev."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0445
  program: quarto
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.10.18"
---

# quarto

Odtwarzalny raport: dane, kod i tekst w jednym pliku, każdy format jednym poleceniem. Większość
czasu renderu to start jądra Jupyter (kilka do kilkudziesięciu sekund); dokument bez kodu — 3 s.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `quarto` → nakładka ustawiająca `QUARTO_PYTHON` na środowisko `python-notatniki` |
| wersja | Quarto 1.10.18 z wbudowanym Pandoc 3.10, Typst 0.15.1, Dart Sass, Deno |
| formaty działające | `html`, `typst` (PDF), `docx`, `revealjs` |
| PDF przez LaTeX (`--to pdf`) | nie działa: `LaTeX Error: File 'scrartcl.cls' not found` |
| biblioteki w jądrze | bez pandas i matplotlib; dodaj `PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages` |
| bloki `{r}` | nie działają (brak knitr) |

Kiedy co innego: dokument bez kodu — `typst` albo `pandoc`; slajdy bez kodu — `marp`, `slidev`;
notatnik z parametrami uruchamiany wsadowo — `python-notatniki` (papermill), wynik renderuj tutaj.
Nie uruchamiaj `quarto install` — zmienia wspólną instalację.

## Przepisy

### Dokument bez kodu do PDF i DOCX

```bash przepis
printf -- '---\ntitle: "Notatka"\nlang: pl\ndate: 2026-10-10\ndate-format: long\n---\n\n## Wstęp\n\nZażółć gęślą jaźń.\n' > n.qmd
quarto render n.qmd --to typst > l.txt 2>&1; echo kod=$?
pdftotext n.pdf - | head -2
quarto render n.qmd --to docx > /dev/null 2>&1 && ls n.docx
# oczekiwane: kod=0
# oczekiwane: 10 października 2026
# oczekiwane: n.docx
# limit: 300
```

`lang: pl` daje polskie podpisy („Rysunek 1”, „Tabela 1”, „Spis treści”), `date-format: long` —
datę słowną. PDF zawsze przez `--to typst` (w YAML: `format: typst`).

### PDF przez LaTeX nie działa i kasuje stary wynik

```bash przepis
printf -- '---\ntitle: "T"\n---\n\nTekst.\n' > t.qmd
quarto render t.qmd --to typst > /dev/null 2>&1 && ls t.pdf
quarto render t.qmd --to pdf > l.txt 2>&1 || echo kod=$?
grep -o "File \`scrartcl.cls' not found" l.txt; ls t.pdf > b.txt 2>&1 || grep -o 'No such file' b.txt
# oczekiwane: t.pdf
# oczekiwane: kod=1
# oczekiwane: scrartcl.cls' not found
# oczekiwane: No such file
# limit: 300
```

Nieudany render LaTeX usuwa wcześniejszy `t.pdf` o tej samej nazwie. Przy próbach podawaj
`-o inna-nazwa.pdf`.

### Parametr z wiersza poleceń i wartość z kodu w tekście

```bash przepis
F='```'
printf -- '---\ntitle: "Raport"\nlang: pl\nexecute: { echo: false }\njupyter: python3\n---\n\n' > p.qmd
printf '%s\n' "${F}{python}" '#| tags: [parameters]' 'miesiac = "lipiec"' "$F" '' 'Raport za miesiąc: `{python} miesiac`. Suma: `{python} 2+3`.' >> p.qmd
quarto render p.qmd --to html -P miesiac:wrzesień > l.txt 2>&1; echo kod=$?
grep -o 'Raport za miesiąc: wrzesień. Suma: 5.' p.html
# oczekiwane: kod=0
# oczekiwane: Raport za miesiąc: wrzesień. Suma: 5.
# limit: 600
```

Komórka z `tags: [parameters]` trzyma wartości domyślne, `-P nazwa:wartość` je nadpisuje. Liczby
w tekście wstawiaj przez `` `{python} zmienna` ``, nie przepisuj ich ręcznie.

### Raport z wykresem i tabelą w PDF

```bash przepis
cp $SKILL_DIR/assets/raport-wzor.qmd raport.qmd
export PYTHONPATH=/danaco-nexus/danaco-programs/kod/python/srodowiska/dane/lib/python3.13/site-packages
quarto render raport.qmd --to typst > l.txt 2>&1; echo kod=$?
pdftotext -layout raport.pdf - | grep -oE 'Rysunek 1: Sprzedaż miesięczna|Tabela 1: Sprzedaż według regionów|Południe +180'
pdfinfo raport.pdf | grep 'Page size'
# oczekiwane: kod=0
# oczekiwane: Rysunek 1: Sprzedaż miesięczna
# oczekiwane: Tabela 1: Sprzedaż według regionów
# oczekiwane: (A4)
# limit: 900
```

Bez `PYTHONPATH` blok z `import pandas` kończy się `ModuleNotFoundError` i kodem 1. Wzorzec
w `assets/raport-wzor.qmd` renderuje bez zmian do `html` (jeden plik dzięki `embed-resources`),
`typst` i `docx` jednym `quarto render raport.qmd`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ModuleNotFoundError: pandas` | jądro `python-notatniki` bez bibliotek danych | `PYTHONPATH` środowiska `dane` |
| `scrartcl.cls not found`, zniknął PDF | `--to pdf` przez niepełny LaTeX | `--to typst` |
| tabela w PDF spłaszczona do jednego wiersza | tabela oddana jako HTML (`df.to_html()`) | tabela Markdown (funkcja `tabela_md` we wzorcu) |
| „Figure 1”, data „2026-10-10” | brak `lang: pl`, `date-format: long` | dodaj do YAML |
| HTML bez obrazów u odbiorcy | wysłany bez katalogu `*_files/` | `embed-resources: true` |
| kod wyjścia 0 w potoku mimo błędu | `quarto … \| tail` oddaje kod `tail` | przekierowanie do pliku i `echo $?` |
| ostrzeżenie `IPython parent … not a writable location` | katalog domowy zamknięty do zapisu | nieszkodliwe |

## Pliki paczki

- `assets/raport-wzor.qmd` — wzorzec raportu: wniosek na początku, wykres z `fig-alt`, tabela Markdown z pandas, trzy formaty; kopiuj jako początek raportu z danymi.
- `references/dobry-raport.md` — sięgnij przy projektowaniu raportu dla klienta: zasady treści, wykresów i dostępności, raport miesięczny, slajdy, projekty stron, kontrola wyniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quarto` · danaco-id-0445 · plik `SKILL.md`
