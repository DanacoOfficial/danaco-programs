---
skill: pagedjs-cli
danaco-id: danaco-id-0426
program: pagedjs-cli
plik: references/css-paged-media.md
temat: "CSS Paged Media w pagedjs-cli: obsługiwane cechy, porównanie z vivliostyle, krój i dzielenie wyrazów, łańcuch księgi znaku, kontrola wyniku"
---

# CSS druku w pagedjs-cli

Kiedy czytać ten plik: gdy projektujesz arkusz stylu dokumentu do druku (strony, marginalia,
liczniki, spis treści, przypisy, tabele), wybierasz między pagedjs-cli a vivliostyle albo sprawdzasz
złożony PDF przed oddaniem.

## Cechy CSS — co działa

Porównanie na tym samym dokumencie testowym (A4, nagłówek bieżący, „Strona X z Y”, spis treści,
przypis, tabela na kilka stron, `lang="pl"`); stan pagedjs-cli potwierdzony 10.10.2026 na
`assets/raport.html`, vivliostyle według pomiaru z 01.10.2026.

| Cecha | pagedjs-cli | vivliostyle |
|---|---|---|
| `@page { size; margin }`, `@page :first`, `:left`/`:right` | tak | tak |
| `counter(page)`, `counter(pages)` w marginaliach | tak | tak |
| nagłówek bieżący `string-set` i `string()` | tak | tak |
| `target-counter(attr(href), page)` w spisie treści | tak | tak |
| `leader('.')` (kropki prowadzące) | **nie** — unieważnia całą deklarację | tak |
| przypis `float: footnote` | tak, numerowany, na dole strony | tak, z kreską oddzielającą |
| powtarzanie `thead` na kolejnych stronach | **nie** | tak |
| `text-align: justify` dziedziczony w komórkach | rozciąga zawartość komórek | poprawnie |
| `hyphens: auto` po polsku | nie dzieli | nie dzieli |
| czas (5 stron) | ok. 1,6 s | ok. 3,1 s |

Wybór: księga znaku, broszura, krótki raport — pagedjs-cli (szybciej, przewidywalnie); raport
z długimi tabelami i spisem z kropkami — vivliostyle.

## Krój i polskie znaki

- Podawaj krój z polskimi znakami jawnie (`font-family: "DejaVu Serif", serif`) albo osadź własny
  przez `@font-face`; krój bez polskich glifów da znaki zastępcze z innego kroju.
- Kontrola: `pdffonts plik.pdf` — wszystkie kroje `emb yes`; `pdftotext` — polskie litery obecne.

## Dzielenie wyrazów

Chromium nie ma polskich wzorców przenoszenia, więc `hyphens: auto` nic nie robi, a justowanie daje
szerokie odstępy. Wstaw miękkie dywizy przed składem: `dziel-wyrazy plik.html > plik-dz.html` (znaki
U+00AD), albo składaj z `text-align: left`.

## Łańcuch księgi znaku

1. Szablon HTML i CSS z tokenami marki (kolory, kroje) — `assets/ksiega.html` jako szkielet.
2. `env -u DISPLAY pagedjs-cli ksiega.html -o ksiega.pdf -t 60000`.
3. `python3 $SKILL_DIR/scripts/sprawdz-pdf.py ksiega.pdf` — strony, format, zakładki.
4. `pdftotext -layout` — numeracja, spis treści z numerami, nagłówki bieżące.
5. `pdftoppm -r 50 -png ksiega.pdf podglad` — oględziny stron z tabelami i okładki.
6. Druk w drukarni: spady i PDF/X przygotowuje `gs`/`danaco-preflight`, nie pagedjs-cli.

## Diagnoza układu

- Element na złej stronie: `-x` i obejrzenie wyniku w przeglądarce (kontenery `.pagedjs_page`,
  `.pagedjs_area`); szukaj `break-before`, `break-inside: avoid` i dużych obrazów.
- Pusta strona po okładce: `break-after: page` na okładce i `break-before: page` na pierwszym `h1` —
  zostaw jedno z nich (szkielet wyłącza `break-before` dla `h1` w okładce).
- Treść wychodzi poza margines: szerokie tabele i obrazy ogranicz `max-width: 100%`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pagedjs-cli` · danaco-id-0426 · plik `references/css-paged-media.md`
