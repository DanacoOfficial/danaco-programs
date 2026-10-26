---
skill: tectonic
danaco-id: danaco-id-0456
program: tectonic
plik: references/jakosc-skladu-i-pdfa.md
temat: "Kontrola jakości składu LaTeX, PDF/A przez Ghostscript, pandoc z tectonic"
---

# Jakość składu, PDF/A i pandoc

Kiedy czytać ten plik: dokument złożył się bez błędu i ma trafić do klienta, do druku albo do
archiwum — trzeba sprawdzić skład, osadzenie krojów, zgodność PDF/A albo złożyć Markdown przez
LaTeX.

## Kontrola składu

```bash
tectonic --keep-logs dokument.tex > kompilacja.txt 2>&1; echo "kod=$?"
grep -cE '^Overfull' dokument.log                                # wiersze wystające za szpaltę — cel 0
grep -E 'LaTeX Warning: (Reference|Citation)' dokument.log      # nierozwiązane odsyłacze — cel 0
pdfinfo dokument.pdf | grep -E 'Pages|Page size|Title'
pdffonts dokument.pdf                                            # emb = yes dla każdego kroju
pdftotext dokument.pdf - | grep -c '[ąęłńóśźż]'                  # polskie znaki wyciągalne z PDF
```

`Overfull \hbox` to błąd widoczny w druku (sprawdzone: wąska szpalta z długim adresem URL daje
jedno ostrzeżenie). Naprawa po kolei: `microtype`, `xurl` (łamanie adresów), `\emergencystretch=2em`,
na końcu ręcznie: `\-` (miejsce podziału), `\hyphenation{…}` albo przeredagowanie zdania.
`Underfull` (rozstrzelony wiersz) to kosmetyka, ale w tabelach i nagłówkach też popraw.

Obejrzyj strony (`pdftoppm -r 60 -png dokument.pdf podglad`): pojedynczy wiersz akapitu na górze
albo dole strony usuwa `\widowpenalty=10000 \clubpenalty=10000` (są we wzorcu paczki), nagłówek
nie może kończyć strony, rysunek i tabela stoją przy tekście, który je omawia.

## Polska typografia w LaTeX

- Cudzysłowy wpisuj wprost jako „…” (UTF-8), nie `"…"`.
- `--` półpauza (zakresy 10--12, wtrącenia ze spacjami), `---` pauza, `-` tylko w wyrazach.
- `~` po jednoliterowych spójnikach i przyimkach (`w~domu`) oraz przed jednostką i numerem
  (`5~kg`, `s.~12`).
- Liczby i jednostki przez `siunitx` z `locale=PL`: `\num{1234567.891}` → 1 234 567,891.
- Krój z polskimi glifami: TeX Gyre (Pagella, Termes, Heros), Libertinus, Latin Modern; kroje marki
  z `/danaco-nexus/danaco-programs/assets/kroje` przez `\setmainfont{…}[Path=…]`.

## PDF/A do archiwum

Pakiet `pdfx` w tectonic 0.17 nie działa (sprawdzone 10.10.2026: `Package pdfx Error: CreationDate
is not properly supported`, kod 1). PDF/A uzyskasz konwersją gotowego PDF Ghostscriptem:

```bash
sed -e 's#(srgb.icc)#(/usr/share/color/icc/ghostscript/srgb.icc)#' -e 's#/Title (Title)#/Title (Raport)#' \
  /usr/share/ghostscript/10.06.0/lib/PDFA_def.ps > PDFA_def_pl.ps
gs -q -dPDFA=2 -dPDFACompatibilityPolicy=1 -sColorConversionStrategy=RGB -sDEVICE=pdfwrite \
  "--permit-file-read=/usr/share/color/icc/*" -o raport-pdfa.pdf PDFA_def_pl.ps raport.pdf
verapdf --flavour 2b --format text raport-pdfa.pdf
```

Oba pliki (`PDFA_def.ps`, `srgb.icc`) istnieją na serwerze. Ghostscript przelicza kolory
i przekodowuje obrazy — po konwersji zawsze waliduj `verapdf` i obejrzyj zdjęcia. Gdy dokument
nie musi być w LaTeX, prościej złożyć go od razu jako PDF/A w `typst --pdf-standard a-2b`.

## Markdown przez LaTeX

```bash
pandoc raport.md -o raport.pdf --pdf-engine=tectonic -V geometry:a4paper -V lang=pl
```

Sprawdzone: A4, polskie znaki, wzór `$x^2$`, ok. 3 s. Bez `-V geometry:a4paper` strona ma format
Letter. Własny wzorzec LaTeX dla pandoc podasz przez `--template`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tectonic` · danaco-id-0456 · plik `references/jakosc-skladu-i-pdfa.md`
