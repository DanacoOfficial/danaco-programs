---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/akcje-i-zaawansowane.md
temat: "Inkscape – API akcji (`--actions`), łańcuchy w jednym procesie, porównanie z resvg"
---

# Inkscape – API akcji (`--actions`), łańcuchy w jednym procesie, porównanie z resvg

## Kiedy czytać ten plik

Czytaj ten plik, gdy trzeba łańcucha operacji `--actions` w jednym procesie (sygnet jako jeden kontur, PDF wielostronicowe, wybór silnika eksportu) albo gdy zwykłe opcje eksportu nie wystarczają.


Czytaj, gdy potrzebujesz kilku operacji w jednym wywołaniu, eksportu po warstwach/obiektach albo
wyboru silnika renderu. Sprawdzone 01.10.2026 na Inkscape 1.4.3.

## Składnia

Akcje rozdziela `;`, argument po `:`, argumenty wewnątrz – przecinkiem. Lista: `inkscape --action-list`
(1002 pozycje w tej instalacji, opisy po polsku). **Kolejność ma znaczenie**: `export-filename`,
`export-plain-svg`, `export-id-only` ustaw PRZED `export-do`.

| Akcja | Działanie (sprawdzone) |
|---|---|
| `select-all:all` | zaznacza wszystko na wszystkich warstwach (bez `:all` – tylko bieżąca warstwa) |
| `select-by-id:ID[,ID2]` | zaznacza po id |
| `select-by-selector:CSS` | zaznacza selektorem CSS (np. `.akcent`, `text`) |
| `select-clear` | czyści zaznaczenie |
| `object-to-path` | kształty i tekst → `<path>` |
| `object-stroke-to-path` | obrys → kontur wypełniony (grubość linii przestaje zależeć od skali) |
| `selection-ungroup` | rozgrupowuje |
| `path-union` / `path-difference` / `path-intersection` | operacje logiczne na ścieżkach |
| `path-simplify` | usuwa zbędne węzły (zmienia kształt – sprawdzaj RMSE) |
| `page-fit-to-selection` | strona = zaznaczenie (viewBox dopasowany) |
| `object-align:hcenter page` | wyrównanie do strony |
| `transform-scale:N` | skalowanie zaznaczenia |
| `object-set-attribute:nazwa,wartość` | ustawia atrybut zaznaczonych (działa na zaznaczonym elemencie, nie na dzieciach) |
| `export-filename:PLIK`, `export-plain-svg`, `export-id-only`, `export-do` | eksport |
| `export-overwrite` | zezwala na nadpisanie |

## Łańcuchy sprawdzone na serwerze

Sygnet jako JEDEN kontur (ikona do fontu ikon, grawer, wycinarka, maska CSS):
```bash
inkscape logo.svg --actions="select-by-id:sygnet;object-stroke-to-path;select-by-id:sygnet;\
selection-ungroup;path-union;export-id-only;page-fit-to-selection;\
export-filename:sygnet-kontur.svg;export-plain-svg;export-do"
```
Wynik (przykładowe logo): 1 `<path>`, 0 atrybutów `stroke`, `viewBox="0 0 60.04 104"`, 0,15 s.
Uwaga: suma pochłania detale w innej barwie (biała żyłka liścia znika) – jeśli detal ma zostać
wycięty, zamiast `path-union` zaznacz kształt i detal i użyj `path-difference` (detal musi być na
wierzchu).

Spłaszczenie wszystkiego do `<path>`:
```bash
inkscape wej.svg --actions="select-all:all;object-to-path;export-filename:wyj.svg;export-plain-svg;export-do"
```

Atrybut na wybranym obiekcie:
```bash
inkscape logo.svg --actions="select-by-id:logotyp;object-set-attribute:opacity,0.5;export-filename:a.svg;export-plain-svg;export-do"
```
(1 element z `opacity="0.5"`, 0,15 s). Masowa zmiana barw akcjami NIE działa (patrz `bledy.md`) –
użyj `scripts/warianty-logo.py`.

## Eksport wielu formatów naraz

`inkscape logo.svg --export-type=png,pdf -o logo.dat` tworzy `logo.png` i `logo.pdf` (rozszerzenie
niepasujące do typów jest ignorowane z ostrzeżeniem `Ignoring extension of export filename`).

## Dokumenty wielostronicowe (Inkscape 1.2+)

`--export-page=all|N|a-b` wybiera strony; `--pages=N` przy imporcie PDF wybiera stronę wejścia
(np. wyciągnięcie logo z PDF klienta: `inkscape klient.pdf --pages=2 --export-plain-svg -o str2.svg`
– tekst z PDF przychodzi jako `<text>` albo krzywe, zależnie od PDF). Sprawdzone na PDF CMYK
z `druk-cmyk.sh`: 6 `<path>` + 1 `<image>` (gradient zrastrowany wcześniej przez Ghostscript) –
z PDF „po drukarni” nie odzyskasz czystego wektora, proś klienta o źródło (SVG/AI/PDF z programu).

## Import rastra to NIE wektoryzacja

`inkscape logo.png --export-type=svg -o x.svg` daje SVG z jednym `<image>` base64 (narzut ~44% na
rozmiarze) i zero `<path>`. Wektoryzacja: `scripts/wektoryzuj.sh` (jedna barwa) albo
`scripts/wektoryzuj-kolory.sh` (paleta marki). Akcja `object-trace` crashuje (SIGABRT, kod 134 –
sprawdzone ponownie 01.10.2026).

## Wydajność

Start procesu Inkscape z renderem logo 480 px: 0,14 s (3 pomiary). resvg i rsvg-convert: 0,03 s.
Przy setkach plików: renderuj resvg, a Inkscape tylko tam, gdzie potrzebna edycja; równolegle
`xargs -P 4` (proces jednowątkowy, bezstanowy – instancje się nie blokują).

## Inkscape vs resvg vs rsvg-convert

| Zadanie | Wybór | Dlaczego |
|---|---|---|
| prosty render SVG→PNG | `resvg` | najbliżej przeglądarki, 5× szybciej |
| tysiące ikon | `resvg` w pętli / `vips` | brak narzutu GTK |
| text-to-path, przycięcie do rysunku, eksport po id, operacje na ścieżkach | `inkscape` | jedyny z silnikiem edycji |
| PDF/EPS/PS wektorowy | `inkscape` (albo `rsvg-convert -f pdf` dla prostych plików) | |
| porównanie wierności przed/po | ten sam silnik po obu stronach | silniki różnią się między sobą o ~3% RMSE |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/akcje-i-zaawansowane.md`