---
name: tectonic
description: "Składa dokumenty LaTeX do PDF bez ręcznego zarządzania pakietami TeX — pobiera brakujące pakiety automatycznie przy pierwszym użyciu i buforuje je we współdzielonej pamięci podręcznej serwera. Sięgaj po ten skill, gdy trzeba złożyć dokument z kodu LaTeX (.tex) do PDF — raport, umowa, materiał ze wzorami matematycznymi, dokument wygenerowany przez `pandoc` z Markdown — na serwerze bez pełnej, wielogigabajtowej instalacji TeX Live. To silnik PDF domyślny dla `pandoc --pdf-engine` na tym serwerze. Wyzwalacze: „złóż LaTeX do PDF\", „PDF z pliku .tex bez TeX Live\", „silnik PDF dla pandoc\", „error: Permission denied os error 13 tectonic\". Nie do prostych dokumentów tekstowych bez wzorów/precyzyjnego składu — tam szybszy jest `typst` albo `weasyprint` (HTML→PDF)."
---

# tectonic — LaTeX do PDF z poprawną polską typografią i kontrolą składu

Tectonic 0.17.0 (`/danaco-nexus/danaco-programs/bin/tectonic`, silnik XeTeX): sam pobiera pakiety i trzyma je w
`TECTONIC_CACHE_DIR=/danaco-nexus/danaco-cache/tectonic` (wspólna, rozgrzana pamięć), wykonuje tyle przebiegów,
ile potrzeba (spis treści, odsyłacze), sam uruchamia `bibtex`. Sprawdzone 02.10.2026 na danaco-nexus.

## 1. Kiedy LaTeX/tectonic, kiedy coś innego

| Dokument | Narzędzie |
|---|---|
| dużo wzorów, twierdzenia, bibliografia, praca naukowa, szablon klienta w LaTeX | **tectonic** |
| raport/oferta z Markdown, szybko | `typst` (szybszy, prostszy) albo `quarto` (format typst) |
| układ z CSS, strona → PDF | `weasyprint`, `pagedjs-cli` |
| Markdown → PDF przez LaTeX | `pandoc --pdf-engine=tectonic -V geometry:a4paper` |

## 2. Wzorzec dokumentu polskiego (sprawdzony)

```latex
\documentclass{article}
\usepackage[a4paper,margin=2.5cm]{geometry}   % A4 tylko przez geometry albo -Z paper-size=a4
\usepackage{fontspec}
\setmainfont{TeX Gyre Pagella}                % krój z pełnymi polskimi znakami (OTF)
\usepackage[polish]{babel}                    % dzielenie wyrazów, „Spis treści”, \today po polsku
\usepackage{microtype}                        % mikrotypografia: mniej przepełnień, równiejsza szpalta
\usepackage[locale=PL]{siunitx}               % \num{1234567.891} → 1 234 567,891; \SI{3.5}{\kilo\gram} → 3,5 kg
\usepackage[hidelinks,pdftitle={Raport},pdfauthor={Danaco},pdflang={pl-PL}]{hyperref}
\begin{document}
…
\end{document}
```
Wynik (4,7 s, z ciepłej pamięci): A4 595,28 × 841,89 pt, „2 października 2026”, `1 234 567,891`,
`3,5 kg`, cudzysłów „…”, półpauza z `--`, metadane Title/Author w PDF, wszystkie kroje osadzone.

Zasady polskiej typografii w LaTeX:
- cudzysłowy wpisuj wprost jako „…” (UTF-8) albo `,,…''` z babel; nie `"…"`;
- `--` półpauza (zakresy, wtrącenia ze spacjami), `---` pauza; dywiz `-` tylko w wyrazach;
- twarda spacja `~` po jednoliterowych spójnikach i przyimkach (`w~domu`, `i~tak`) oraz przed
  jednostką i numerem (`5~kg`, `s.~12`, `nr~5`) — LaTeX tego nie robi sam;
- liczby i jednostki przez `siunitx` z `locale=PL` (przecinek dziesiętny, spacja tysięcy);
- krój musi mieć polskie znaki z ogonkami jako glify (TeX Gyre, Latin Modern, Libertinus, kroje z
  `/danaco-nexus/danaco-programs/zasoby/kroje` przez `fontspec` i ścieżkę `Path=`); ogonki „sklejane”
  ze starych krojów Type 1 wyglądają źle i psują wyszukiwanie w PDF.

## 3. Kompilacja i kody wyjścia

```bash
tectonic dokument.tex                         # → dokument.pdf; .log i pliki pośrednie usuwane
tectonic --keep-logs -o wynik/ dokument.tex   # PDF i log do katalogu wynik/
tectonic -C dokument.tex                      # tylko z pamięci podręcznej (bez sieci)
tectonic -Z paper-size=a4 dokument.tex        # A4 bez geometry
tectonic -Z shell-escape dokument.tex         # \write18 (np. minted) — tylko zaufane źródła
SOURCE_DATE_EPOCH=0 tectonic dokument.tex     # powtarzalny PDF (bez zmiennej daty)
```
- Błąd składni → kod 1 i komunikat `error: …` z linią. Przy `tectonic … | tail; echo $?` widzisz kod
  `tail` (0) — sprawdzaj `tectonic … > log 2>&1; echo $?`.
- Klasyczne wywołanie przyjmuje jeden plik; wiele — pętla albo projekt `tectonic -X new` +
  `tectonic -X build` (`Tectonic.toml`), podgląd zmian `tectonic -X watch`.
- Pierwsza kompilacja pakietu, którego nie ma w pamięci, pobiera go z sieci (kilka–kilkanaście s);
  potem `-C` działa offline.

## 4. Kontrola jakości składu

```bash
tectonic --keep-logs dokument.tex > kompilacja.txt 2>&1; echo "kod=$?"
grep -cE '^Overfull' dokument.log          # wiersze wystające poza szpaltę — cel: 0
grep -E '^(Overfull|Underfull)' dokument.log | head
grep -E 'LaTeX Warning: (Reference|Citation)' dokument.log   # nierozwiązane odsyłacze — cel: 0
pdfinfo dokument.pdf | grep -E 'Pages|Page size|Title'
pdffonts dokument.pdf                      # emb=yes dla wszystkich krojów
pdftotext dokument.pdf - | grep -c '[ąęłńóśźż]'               # polskie znaki wyciągalne z PDF
```
Sprawdzone na wąskiej szpalcie z długim adresem URL i długim wyrazem: 2 × `Overfull \hbox`
(227 pt i 2,6 pt); po dodaniu `microtype`, `xurl` (łamanie adresów) i `\emergencystretch=2em` —
1 (wyraz bez miejsc podziału). Ostatnie naprawiasz ręcznie: `\-` (miejsce podziału),
`\hyphenation{…}` albo przeredagowanie zdania. Overfull to błąd widoczny w druku; Underfull
(rozstrzelony wiersz) — kosmetyka, ale w tabelach i nagłówkach też popraw.

Dodatkowo obejrzyj strony (`pdftoppm -r 60 -png dokument.pdf podglad`): bękarty i wdowy (pojedynczy
wiersz akapitu na górze/dole strony — `\widowpenalty=10000 \clubpenalty=10000`), tabele i rysunki
przy właściwym tekście, nagłówki nie na dole strony.

## 5. PDF/A do archiwum

Pakiet `pdfx` w tectonic **nie działa** — sprawdzone: `Package pdfx Error: CreationDate is not
properly supported`, kod 1. Działa konwersja gotowego PDF Ghostscriptem (przepis 4 skilla `gs`):
```bash
sed -e 's#(srgb.icc)#(/usr/share/color/icc/ghostscript/srgb.icc)#' -e 's#/Title (Title)#/Title (Raport)#' \
  /usr/share/ghostscript/10.06.0/lib/PDFA_def.ps > PDFA_def_pl.ps
gs -q -dPDFA=2 -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=RGB -sDEVICE=pdfwrite \
  "--permit-file-read=/usr/share/color/icc/*" -o raport-pdfa.pdf PDFA_def_pl.ps raport.pdf
verapdf -f 2b --format text raport-pdfa.pdf    # sprawdzone: PASS (przed konwersją: FAIL)
```

## 6. Pułapki sprawdzone na tym serwerze

- **A4:** `\documentclass[a4paper]{article}` daje **Letter** (612 × 792) — silnik startuje z
  rozmiarem `letter`. A4 tylko `\usepackage[a4paper]{geometry}` albo `-Z paper-size=a4`. Pandoc:
  `-V geometry:a4paper`. Zawsze `pdfinfo`.
- **Bibliografia:** `biber` nie jest zainstalowany — `biblatex` z domyślnym `backend=biber` kończy
  się `Running external tool biber … No such file or directory`. Używaj
  `\usepackage[backend=bibtex]{biblatex}` (tectonic uruchamia `/usr/bin/bibtex` sam) albo klasycznego
  `\bibliography{}`.
- **Pamięć pakietów:** obecnie `TECTONIC_CACHE_DIR=/danaco-nexus/danaco-cache/tectonic` jest w środowisku sesji.
  Jeśli każde wywołanie kończy się `error: Permission denied (os error 13)` — zmienna wskazuje
  nieistniejący katalog (stare sesje): `export TECTONIC_CACHE_DIR=/danaco-nexus/danaco-cache/tectonic`.
- **pdfx/PDF/A** — sekcja 5.
- `-Z deterministic-mode` łamie SyncTeX; do powtarzalności wystarcza `SOURCE_DATE_EPOCH`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona 612 × 792 | opcja klasy `a4paper` ignorowana | `geometry` lub `-Z paper-size=a4` |
| `Running external tool biber` | brak biber | `backend=bibtex` |
| `Permission denied (os error 13)` przy każdym pliku | zła `TECTONIC_CACHE_DIR` | `/danaco-nexus/danaco-cache/tectonic` |
| `Package pdfx Error: CreationDate` | pdfx niezgodny z tectonic | PDF/A przez `gs` |
| kwadraty zamiast ogonków | krój bez polskich glifów | `fontspec` + TeX Gyre / Libertinus |
| liczby `1,234.5` | brak `siunitx` z `locale=PL` | `\usepackage[locale=PL]{siunitx}` |
| tekst wystaje za margines | Overfull \hbox | `microtype`, `xurl`, `\emergencystretch`, ręczny podział |
| `?? ` zamiast numeru odsyłacza | brak etykiety / literówka w `\ref` | `grep 'LaTeX Warning: Reference' *.log` |
| `unexpected argument` przy dwóch plikach | jeden plik na wywołanie | pętla albo `-X build` |

## 8. Łączenie z innymi programami

`pandoc` (Markdown → LaTeX → PDF), `latex2mathml` (te same wzory na stronę WWW, skill
`dokumenty-narzedzia`), `gs` + `verapdf` (PDF/A), `pdffonts`/`pdfinfo`/`pdftoppm` (kontrola),
`pdfimpose` (broszura z gotowego PDF), `typst` (alternatywa bez LaTeX-a).

Licencja: Tectonic — MIT; pakiety TeX — własne licencje (głównie LPPL, wolne); dokumenty wynikowe
nie podlegają licencji narzędzia.
