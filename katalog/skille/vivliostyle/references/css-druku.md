---
skill: vivliostyle
danaco-id: danaco-id-0470
program: vivliostyle
plik: references/css-druku.md
temat: "CSS Paged Media w vivliostyle: reguły strony, porównanie z pagedjs-cli, dzielenie wyrazów, projekt wieloplikowy, kontrola wyniku"
---

# CSS do druku w vivliostyle

Kiedy czytać ten plik: piszesz albo poprawiasz CSS dokumentu do druku, wybierasz między
vivliostyle a pagedjs-cli, składasz książkę z wielu plików albo sprawdzasz PDF przed wysłaniem.

## Reguły strony

```css
@page { size: A4; margin: 25mm 20mm;
  @top-center { content: string(rozdzial); }
  @bottom-right { content: "Strona " counter(page) " z " counter(pages); } }
@page :first { @top-center { content: none; } }
h1 { string-set: rozdzial content(); break-before: page; }
nav a::after { content: leader('.') target-counter(attr(href), page); }
.przypis { float: footnote; }
thead { display: table-header-group; }   tr { break-inside: avoid; }
body { orphans: 3; widows: 3; }
```

Pełny działający przykład jest w `assets/raport-paged.html`.

## vivliostyle a pagedjs-cli (ten sam plik, sprawdzone)

| Funkcja | pagedjs-cli | vivliostyle |
|---|---|---|
| `@page`, `:first`, „Strona X z Y”, `string-set` | tak | tak |
| spis treści `leader('.') target-counter()` | nie — `leader()` unieważnia deklarację | tak |
| przypis `float: footnote` | tak | tak, z kreską oddzielającą |
| nagłówek tabeli na kolejnych stronach | nie | tak |
| `text-align: justify` w komórkach tabeli | rozciąga zawartość | poprawnie |
| `hyphens: auto` dla polskiego | nie dzieli | nie dzieli |
| czas (5 stron) | ok. 1,6 s | ok. 3–8 s |

Raport ze spisem treści z kropkami, długimi tabelami i przypisami — vivliostyle. Krótki dokument
bez tabel wielostronicowych, gdy liczy się czas — pagedjs-cli.

## Polskie dzielenie wyrazów

Chrome nie ma polskich wzorców przenoszenia, więc `hyphens: auto` nic nie daje, a justowany tekst
ma szerokie odstępy. Przed składem wstaw miękkie dywizy (U+00AD) programem `dziel-wyrazy`, albo
składaj z `text-align: left`.

## Projekt wieloplikowy

```bash
vivliostyle init --title "Księga znaku" --author "Danaco" -l pl -s A4   # vivliostyle.config.js
env -u DISPLAY vivliostyle build                                       # wynik: „Księga Znaku.pdf”
```

`init` zapisuje tytuł z wielkimi literami w każdym wyrazie („Księga Znaku”) i ustawia
`entry: ["manuscript.md"]`; listę rozdziałów i motyw zmieniasz w `vivliostyle.config.js`. Bez `-o`
nazwa pliku pochodzi z tytułu — w automatyzacji podawaj `-o`. Motyw wielokrotnego użytku dla marki:
`vivliostyle theme create`, użycie `-T katalog-motywu`.

## Kontrola wyniku

| Kontrola | Polecenie |
|---|---|
| liczba stron, rozmiar, tytuł | `pdfinfo wynik.pdf` |
| numeracja, spis treści z numerami | `pdftotext -layout wynik.pdf - \| head -40` |
| nagłówek tabeli na kolejnej stronie | `pdftotext -f N -l N -layout wynik.pdf -` |
| osadzone kroje | `pdffonts wynik.pdf` |
| podgląd stron | `pdftoppm -r 50 -png wynik.pdf podglad` |

PDF/X dla drukarni: zwykły PDF z vivliostyle, potem konwersja `gs` z profilem CMYK i kontrola
w `verapdf` lub preflight drukarni (`danaco-preflight`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vivliostyle` · danaco-id-0470 · plik `references/css-druku.md`
