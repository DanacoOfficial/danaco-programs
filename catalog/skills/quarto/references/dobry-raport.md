---
skill: quarto
danaco-id: danaco-id-0445
program: quarto
plik: references/dobry-raport.md
temat: "Raport z danymi dla klienta: treść, wykresy, dostępność, raport cykliczny, slajdy, projekty, kontrola wyniku"
---

# Dobry raport w Quarto

Kiedy czytać ten plik: przygotowujesz raport albo case study z danymi dla klienta, raport
cykliczny, slajdy z wykresami albo stronę z wielu plików i chcesz, żeby wynik był czytelny,
uczciwy i sprawdzony.

## Co odróżnia dobry raport

1. Wniosek na początku: pierwszy akapit odpowiada liczbą na pytanie zleceniodawcy
   („Sprzedaż wzrosła o 12%”), szczegóły dalej.
2. Każdy wykres i tabela ma podpis i odsyłacz (`@fig-…`, `@tbl-…`); tekst mówi, co czytelnik ma
   na nich zobaczyć.
3. Liczby z jednostką, okresem i datą stanu danych; liczby w tekście pochodzą z kodu
   (`` `{python} zmienna` ``).
4. Oś Y wykresu słupkowego od zera (`plt.ylim(0, None)`); wzrost 120→134 na osi od 120 wygląda na
   kilkukrotny.
5. `fig-alt` z treścią wykresu — bez niego walidator HTML zgłasza obraz bez dostępnej nazwy.
6. Kod ukryty dla klienta (`execute: { echo: false, warning: false }`), zwijany dla zespołu
   analitycznego (`code-fold: true`).
7. Dane wczytywane z pliku w repozytorium, parametry w komórce `parameters`, jedno polecenie
   odtwarza wszystkie formaty.

## YAML wzorca

```yaml
lang: pl
date-format: long
format:
  html:  { toc: true, number-sections: true, embed-resources: true }
  typst: { toc: true, number-sections: true, papersize: a4 }
  docx: default
execute: { echo: false, warning: false }
jupyter: python3
```

`embed-resources: true` daje jeden plik HTML (ok. 1,2 MB z Bootstrapem i obrazami); bez tej opcji
powstaje katalog `raport_files/`, który trzeba wysłać razem z HTML.

## Tabele z pandas

Oddawaj tabelę jako Markdown (`IPython.display.Markdown` z funkcją `tabela_md` ze wzorca). Tabela
z `df.to_html()` w PDF przez Typst spłaszcza się do jednego wiersza tekstu. `df.to_markdown()` nie
działa — w środowiskach serwera nie ma pakietu `tabulate`.

## Raport cykliczny

```bash
for m in lipiec sierpień wrzesień; do
  quarto render raport.qmd --to html -P miesiac:$m --output raport-$m.html
done
```

Długie obliczenia: w projekcie `execute: { freeze: auto }` — wyniki trafiają do `_freeze/`
i liczą się ponownie tylko po zmianie kodu.

## Slajdy, projekty, konwersje

| Polecenie | Wynik |
|---|---|
| `quarto render raport.qmd --to revealjs -o slajdy.html` | slajdy, nagłówek `##` = slajd |
| `quarto create project website strona --no-open` | strona z `_quarto.yml`, wynik w `_site/` |
| `quarto create project default proj` | projekt wielu plików, wyniki obok źródeł |
| `quarto convert raport.qmd` | notatnik `raport.ipynb` (i odwrotnie) |
| `quarto render notatnik.ipynb --to html` | notatnik z zapisanymi wynikami bez ponownego liczenia |
| `quarto pandoc …`, `quarto typst …` | wbudowane narzędzia w wersjach Quarto |

`quarto publish` wymaga konta u dostawcy hostingu — wykonuje je użytkownik.

## Kontrola wyniku

| Kontrola | Polecenie | Oczekiwane |
|---|---|---|
| kod wyjścia | `quarto render … > log.txt 2>&1; echo $?` | 0 |
| błędy kodu | `grep -E 'Error\|Traceback' log.txt` | brak |
| treść PDF | `pdftotext -layout raport.pdf - \| head -40` | tytuł, data słowna, „Rysunek 1”, tabela w wierszach |
| podgląd | `pdftoppm -r 50 -png raport.pdf pg` | wykres, tabela, numeracja |
| HTML | `vnu --errors-only raport.html` | brak błędów obrazów |
| strona i kroje | `pdfinfo raport.pdf`, `pdffonts raport.pdf` | A4, kroje osadzone |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quarto` · danaco-id-0445 · plik `references/dobry-raport.md`
