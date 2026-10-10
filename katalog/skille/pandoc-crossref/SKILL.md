---
name: pandoc-crossref
description: "pandoc-crossref 0.3.24 to filtr pandoc (-F pandoc-crossref), który numeruje rysunki, tabele, równania, listingi i sekcje w dokumencie Markdown i zamienia odsyłacze @fig:, @tbl:, @eq:, @sec: na teksty typu rys. 1, tab. 2, wzór 3 w każdym formacie wyjścia pandoc (DOCX, PDF przez typst, HTML, EPUB); polskie podpisy i przedrostki z pliku metadanych, numeracja rozdziałami, grupowanie odsyłaczy. Używaj, gdy pada: ponumeruj rysunki i tabele w raporcie, dodaj odsyłacz zob. rys. 3, praca dyplomowa lub dokumentacja z numeracją, podwójny podpis Rysunek 1: Rysunek 1 w PDF. Sama konwersja bez numeracji to pandoc; quarto i typst mają własne odsyłacze."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie jako filtr pandoc; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0428
  program: pandoc-crossref
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.3.24"
---

# pandoc-crossref

Pandoc sam nie numeruje rysunków ani nie rozwiązuje odsyłaczy. Filtr robi to w drzewie dokumentu
przed zapisem, więc numery są spójne w każdym formacie i przeliczają się przy każdej edycji źródła —
ręczna numeracja rozjeżdża się przy pierwszym wstawionym rysunku.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pandoc-crossref` → `dokumenty/pandoc-crossref/program/pandoc-crossref` |
| wersja | 0.3.24, zbudowany z pandoc 3.9.0.2; pandoc na serwerze: 3.9 |
| ostrzeżenie przy każdym wywołaniu | `pandoc-crossref was compiled with pandoc 3.9.0.2 but is being run through 3.9` — wyniki prób poprawne, mimo to sprawdzaj numerację w wyniku |
| podręcznik | `pandoc-crossref --man` (offline) |

Kiedy co innego: konwersja bez numeracji — `pandoc`; raport z kodem i danymi — `quarto` (własne
odsyłacze); skład od zera w typst — natywne etykiety `<fig:x>` i `@fig:x`.

## Składnia w źródle

| Obiekt | Zapis | Odsyłacz |
|---|---|---|
| rysunek | obrazek Markdown z atrybutem `{#fig:wykres}` za nawiasem ze ścieżką | `@fig:wykres` |
| tabela | tabela, a pod nią `: Podpis {#tbl:faktury}` | `@tbl:faktury` |
| równanie | `$$ m = \frac{p-k}{p} $$ {#eq:marza}` (tylko blokowe) | `@eq:marza` |
| sekcja | `# Wyniki {#sec:wyniki}` albo `autoSectionLabels: true` | `@sec:wyniki` |
| listing | blok kodu z `{#lst:nazwa caption="Podpis"}` | `@lst:nazwa` |

Polskie podpisy i przedrostki: `--metadata-file="$SKILL_DIR/assets/polski.yaml"` (Rysunek, Tabela,
rys., tab., wzór, rozdz.). Pozostałe klucze: `references/klucze-metadanych.md`.

## Kolejność w poleceniu

`pandoc -F pandoc-crossref --citeproc …` — filtr przed `--citeproc`. Odwrotnie citeproc bierze
`@fig:x` za cytowania (`Citeproc: citation fig:x not found`) i odsyłacze znikają.

## Przepisy

### Raport po polsku: numeracja i odsyłacze

```bash przepis
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > w.png
printf '# Sprzedaż\n\nJak pokazuje @fig:wykres, szczegóły są w @tbl:faktury, a marżę liczy @eq:marza.\n\n![Sprzedaż w kwartale](w.png){#fig:wykres}\n\n| Miesiąc | Kwota |\n|---|---|\n| lipiec | 100 |\n\n: Faktury {#tbl:faktury}\n\n$$ m = p - k $$ {#eq:marza}\n' > r.md
pandoc -F pandoc-crossref --metadata-file="$SKILL_DIR/assets/polski.yaml" r.md -t plain 2>/dev/null | sed 's/\xc2\xa0/ /g'
# oczekiwane: Jak pokazuje rys. 1, szczegóły są w tab. 1, a marżę liczy wzór 1.
# oczekiwane: [Rysunek 1: Sprzedaż w kwartale]
```

Bez pliku metadanych podpisy i przedrostki są angielskie (`Figure 1`, `fig. 1`). Między przedrostkiem
a numerem filtr wstawia twardą spację (U+00A0), żeby „rys.” i „1” nie rozdzieliło złamanie wiersza —
`sed` w przepisie zamienia ją na zwykłą tylko na potrzeby porównania.

### PDF przez typst bez podwójnego podpisu

```bash przepis
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > w.png
printf '# A\n\nZob. @fig:a i @tbl:t.\n\n![Wykres](w.png){#fig:a}\n\n| x |\n|---|\n| 1 |\n\n: Dane {#tbl:t}\n' > t.md
P="$SKILL_DIR/assets/polski.yaml"
pandoc -F pandoc-crossref --metadata-file="$P" t.md -o zle.pdf --pdf-engine=typst 2>/dev/null
pandoc -F pandoc-crossref --metadata-file="$P" --metadata-file="$SKILL_DIR/assets/typst-podpisy.yaml" t.md -o dobre.pdf --pdf-engine=typst 2>/dev/null
pdftotext zle.pdf - | grep -m1 Rysunek
pdftotext dobre.pdf - | grep -E 'Zob|Rysunek'
# oczekiwane: Rysunek 1: Rysunek 1: Wykres
# oczekiwane: Zob. rys. 1 i tab. 1.
# oczekiwane: Rysunek 1: Wykres
```

Typst sam dopisuje „Rysunek 1:” i „Tabela 1:” do każdej ryciny z podpisem, a filtr wstawił numer
już w tekst podpisu. `assets/typst-podpisy.yaml` zostawia w podpisie sam tekst; odsyłacze w zdaniu
pozostają z filtra. Do DOCX, HTML i EPUB tego pliku nie dodawaj — tam podpis bez numeru zostałby
bez numeru.

### Numeracja rozdziałami i warianty odsyłaczy

```bash przepis
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > w.png
printf '# Wstęp\n\n![A](w.png){#fig:a}\n\n# Wyniki {#sec:wyniki}\n\nZob. [@fig:a; @fig:b], [-@fig:b] oraz @sec:wyniki.\n\n![B](w.png){#fig:b}\n' > c.md
pandoc -F pandoc-crossref --metadata-file="$SKILL_DIR/assets/polski.yaml" \
  -M chapters=true -M numberSections=true c.md -t plain 2>/dev/null | sed 's/\xc2\xa0/ /g'
# oczekiwane: [Rysunek 1.1: A]
# oczekiwane: Zob. rys. 1.1, 2.1, 2.1 oraz rozdz. 2.
```

### Filtr przed --citeproc

```bash przepis
printf 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==' | base64 -d > w.png
printf 'Zob. @fig:a.\n\n![A](w.png){#fig:a}\n' > k.md
pandoc --citeproc -F pandoc-crossref k.md -t plain > zle.txt 2> ostrzezenia.txt || true
grep -o 'Citeproc: citation fig:a not found' ostrzezenia.txt | sort -u
pandoc -F pandoc-crossref --citeproc -M figPrefix=rys. k.md -t plain 2>/dev/null | sed 's/\xc2\xa0/ /g' > dobre.txt
grep Zob dobre.txt
# oczekiwane: Citeproc: citation fig:a not found
# oczekiwane: Zob. rys. 1.
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Figure 1`, `fig. 1` w polskim dokumencie | brak polskich metadanych | `assets/polski.yaml` |
| `Rysunek 1: Rysunek 1:` w PDF | typst numeruje ryciny sam | `assets/typst-podpisy.yaml` tylko dla typst |
| w podpisie dosłownie `$$t$$` | szablon podany przez `-M` | szablony wyłącznie w pliku YAML |
| `citation fig:x not found`, odsyłacz znika | `--citeproc` przed filtrem | `-F pandoc-crossref --citeproc` |
| `Could not convert TeX math` w HTML | brak silnika matematyki | `--mathjax` albo `--mathml`; w PDF typst wzory składają się same |
| `grep 'rys. 1'` nic nie znajduje w HTML | między przedrostkiem a numerem jest twarda spacja U+00A0 | `grep -P 'rys\.\xa01'` albo kontrola w tekście z PDF |
| równanie bez numeru | etykieta przy `$…$` w tekście | równanie blokowe `$$…$$` |
| ostrzeżenie o wersji 3.9.0.2 | filtr zbudowany z nowszego wydania pandoc 3.9 | sprawdź numerację w wyniku; po zmianie pandoc przebuduj filtr |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/polski.yaml` | w każdym dokumencie po polsku: podpisy, przedrostki i odsyłacze jako łącza |
| `assets/typst-podpisy.yaml` | tylko przy `--pdf-engine=typst`, żeby podpis nie miał numeru dwa razy |
| `references/klucze-metadanych.md` | przy zmianie szablonów podpisów, numeracji rozdziałami, sekcjach i diagnozie filtra |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pandoc-crossref` · danaco-id-0428 · plik `SKILL.md`
