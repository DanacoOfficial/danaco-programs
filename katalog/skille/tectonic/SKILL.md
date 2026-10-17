---
name: tectonic
description: "tectonic 0.17.0 (silnik XeTeX) składa dokumenty LaTeX do PDF jednym poleceniem: sam powtarza przebiegi dla spisu treści i odsyłaczy, sam uruchamia bibtex, pakiety TeX bierze ze wspólnej pamięci podręcznej serwera, a brakujące pobiera przy pierwszym użyciu. Używaj zawsze, gdy trzeba złożyć plik .tex do PDF (praca naukowa, umowa, szablon klienta w LaTeX, dokument z dużą liczbą wzorów i bibliografią), gdy pandoc ma składać przez LaTeX (--pdf-engine=tectonic) albo gdy pada błąd kompilacji LaTeX do zdiagnozowania. Nowy dokument bez LaTeX szybciej złoży typst, PDF z HTML weasyprint, sam tekst z .tex latex2text."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0456
  program: tectonic
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "0.17.0"
---

# tectonic

LaTeX bez instalacji TeX Live. Pierwsza kompilacja nowego zestawu pakietów trwa kilkanaście sekund
(pobieranie i formaty), kolejne kilka sekund. Wynik czytaj z kodu wyjścia i pliku `.log`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tectonic` → `/danaco-nexus/danaco-programs/bin/tectonic` (plik binarny) |
| wersja | Tectonic 0.17.0, silnik XeTeX, `fontspec` i kroje OpenType z systemu |
| pamięć pakietów | `TECTONIC_CACHE_DIR=/danaco-nexus/danaco-cache/packages/tectonic` (wspólna, zapisywalna) |
| bibliografia | `bibtex` jest; `biber` nie ma — `biblatex` tylko z `backend=bibtex` |
| kody wyjścia | 0 sukces; 1 błąd składni, brak pakietu, brak zasobu przy `-C` |

Kiedy co innego: nowy raport lub oferta bez LaTeX — `typst`; Markdown do PDF — `pandoc` (silnik
`typst` albo `tectonic`); układ z CSS — `weasyprint`; tekst z `.tex` do korekty — `latex2text`;
wzór LaTeX na stronę WWW — `latex2mathml`.

## Opcje

| Zapis | Działanie |
|---|---|
| `tectonic plik.tex` | PDF obok źródła, nadpisuje istniejący, pliki pośrednie usuwa |
| `-o KATALOG` | katalog wyniku |
| `--keep-logs`, `--keep-intermediates` | zostawia `.log` (kontrola składu), pliki pośrednie |
| `-C` | tylko pamięć podręczna, bez sieci; brakujący zasób = błąd |
| `-Z paper-size=a4` | A4 bez opcji klasy |
| `-Z shell-escape` | `\write18` (np. `minted`) — tylko zaufane źródła |
| `-X new`, `-X build`, `-X watch` | projekt z `Tectonic.toml` (wiele plików wynikowych) |
| `SOURCE_DATE_EPOCH=…` | powtarzalny PDF |

## Przepisy

### Dokument po polsku z wzorca

```bash przepis
cp $SKILL_DIR/assets/wzor-polski.tex .
tectonic --keep-logs wzor-polski.tex > kompilacja.txt 2>&1; echo kod=$?
pdftotext wzor-polski.pdf - | grep -o 'Wartość 1 234 567,891, masa 3,5 kg'
pdfinfo wzor-polski.pdf | grep -E '^(Title|Page size)'
grep -c '^Overfull' wzor-polski.log || true
# oczekiwane: kod=0
# oczekiwane: Wartość 1 234 567,891, masa 3,5 kg
# oczekiwane: Title:           Raport
# oczekiwane: 595.28 x 841.89 pts (A4)
# oczekiwane: 0
# limit: 300
```

Wzorzec: `fontspec` z TeX Gyre Pagella (pełne polskie glify), `babel` polish (dzielenie wyrazów,
„Spis treści”, data), `microtype`, `siunitx` z `locale=PL`, `xurl`, metadane `hyperref`.
Twardą spację `~` po jednoliterowych spójnikach i przed jednostką wstawiasz sam — LaTeX tego nie robi.

### Rozmiar strony i bibliografia

```bash przepis
printf '\\documentclass{article}\n\\begin{document}\nX\n\\end{document}\n' > l.tex
tectonic l.tex > /dev/null 2>&1; pdfinfo l.pdf | grep 'Page size'
tectonic -Z paper-size=a4 l.tex > /dev/null 2>&1; pdfinfo l.pdf | grep 'Page size'
echo '@book{kowalski2020, author={Jan Kowalski}, title={Typografia polska}, year={2020}, publisher={PWN}}' > bib.bib
printf '\\documentclass[a4paper]{article}\n\\usepackage[backend=bibtex]{biblatex}\n\\addbibresource{bib.bib}\n\\begin{document}\nJak pisze \\cite{kowalski2020}.\n\\printbibliography\n\\end{document}\n' > c.tex
tectonic c.tex > /dev/null 2>&1; pdftotext c.pdf - | grep Kowalski
# oczekiwane: 612 x 792 pts (letter)
# oczekiwane: 595.28 x 841.89 pts (A4)
# oczekiwane: Jan Kowalski. Typografia polska. PWN, 2020.
# limit: 300
```

Bez opcji klasy strona ma format Letter. A4 daje `\documentclass[a4paper]`, pakiet `geometry`
albo `-Z paper-size=a4` — zawsze sprawdzaj `pdfinfo`. Domyślny `biblatex` (backend biber) kończy się
`Running external tool biber … No such file or directory`.

### Błędy i nierozwiązane odsyłacze

```bash przepis
printf '\\documentclass{article}\n\\begin{document}\n\\textbf{x\n\\end{document}\n' > e.tex
tectonic e.tex > e.txt 2>&1 || echo kod=$?
grep -m1 '^error: ' e.txt
printf '\\documentclass{article}\n\\begin{document}\nZob. \\ref{brak}.\n\\end{document}\n' > r.tex
tectonic --keep-logs r.tex > /dev/null 2>&1; grep -c 'LaTeX Warning: Reference' r.log
pdftotext r.pdf - | grep -o '??'
# oczekiwane: kod=1
# oczekiwane: error: !File ended while scanning use of \textbf
# oczekiwane: 1
# oczekiwane: ??
# limit: 300
```

Kod sprawdzaj z przekierowania do pliku — `tectonic … | tail` oddaje kod `tail`. Nierozwiązany
odsyłacz nie jest błędem: PDF powstaje z `??`, więc w kontroli jakości szukaj ostrzeżeń w `.log`.

### Tryb bez sieci

```bash przepis
printf '\\documentclass{article}\n\\begin{document}\nOffline.\n\\end{document}\n' > o.tex
tectonic -C o.tex > o.txt 2>&1; echo kod=$?; grep -o 'using only cached resource files' o.txt
# oczekiwane: kod=0
# oczekiwane: using only cached resource files
# limit: 300
```

`-C` działa, dopóki wszystkie zasoby są w pamięci. Nowy pakiet albo inny stopień pisma (np. opcja
`11pt` wymaga `cmsy8.tfm`) daje `not loadable: Metric (TFM) file or installed font not found` —
uruchom raz bez `-C`, żeby pobrać brakujące pliki do wspólnej pamięci.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| strona 612 × 792 | brak `a4paper` | opcja klasy, `geometry` albo `-Z paper-size=a4` |
| `Running external tool biber` | brak biber | `\usepackage[backend=bibtex]{biblatex}` |
| `Permission denied (os error 13)` przy każdym pliku | `TECTONIC_CACHE_DIR` wskazuje stary katalog | `export TECTONIC_CACHE_DIR=/danaco-nexus/danaco-cache/packages/tectonic` |
| `Package pdfx Error: CreationDate is not properly supported` | `pdfx` niezgodny z tectonic | PDF/A konwersją `gs` (references) |
| `TFM file … not found` przy `-C` | zasób spoza pamięci | jedno uruchomienie bez `-C` |
| kwadraty zamiast ogonków | krój bez polskich glifów | `fontspec` + TeX Gyre, Libertinus |
| wiele `accessing absolute path` | kroje z systemu przez `fontspec` | ostrzeżenie o przenośności, nie błąd |

## Pliki paczki

- `assets/wzor-polski.tex` — wzorzec polskiego dokumentu (A4, krój, babel, siunitx, metadane); kopiuj jako początek nowego pliku.
- `references/jakosc-skladu-i-pdfa.md` — sięgnij przed oddaniem dokumentu: kontrola Overfull, wdowy i bękarty, kroje w PDF, PDF/A przez Ghostscript, pandoc z tectonic.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tectonic` · danaco-id-0456 · plik `SKILL.md`
