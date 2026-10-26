---
skill: weasyprint
danaco-id: danaco-id-0471
program: weasyprint
plik: references/szablony-i-druk.md
temat: "Szablony HTML z danymi, CSS do druku, kroje, PDF dla drukarni i kontrola wyniku"
---

# Szablony, CSS do druku i PDF dla drukarni

Kiedy czytać ten plik: generujesz wiele dokumentów z danych, piszesz CSS dokumentu drukowanego,
osadzasz krój marki albo przygotowujesz PDF, który ma przejść preflight drukarni.

## API Pythona

```python
import weasyprint
weasyprint.HTML(filename="oferta.html").write_pdf("oferta.pdf")
weasyprint.HTML(string=html, base_url="/katalog/szablonu").write_pdf("x.pdf", pdf_variant="pdf/a-3b")
```

Uruchamiaj interpreterem `/danaco-nexus/danaco-programs/graphics/python-druk/srodowisko/bin/python`
(WeasyPrint 70.0, Jinja2 3.1.6). `base_url` jest potrzebne, gdy HTML pochodzi z napisu, a szablon
odwołuje się do obrazów i arkuszy ścieżkami względnymi. Gotowa seria z danych JSON:
`scripts/generuj-pdf.py`.

## CSS do druku

```css
@page { size: A4; margin: 20mm;
  @top-right { content: string(tytul); }
  @bottom-center { content: "Strona " counter(page) " z " counter(pages); } }
@page :first { @top-right { content: none; } }
h1 { string-set: tytul content(); }
h2 { break-before: page; }        tr, figure { break-inside: avoid; }
thead { display: table-header-group; }
@font-face { font-family: Marka; src: url(/danaco-nexus/danaco-programs/assets/kroje/…/plik.ttf); }
```

Krój marki deklaruj przez `@font-face` z lokalnej ścieżki; bez tego WeasyPrint dobierze krój
zastępczy przez fontconfig (tekst zostaje czytelny, ale to nie jest krój marki). Kontrola osadzenia:
`pdffonts wynik.pdf`.

## PDF dla drukarni

| Wymóg | Stan po WeasyPrint | Co zrobić |
|---|---|---|
| spad i znaczniki | `@page { bleed: 3mm; marks: crop; }` daje BleedBox i TrimBox | gotowe |
| fonty osadzone | zawsze (podzbiory) | `pdffonts` |
| obrazy 300 ppi | WeasyPrint nie zmienia rozdzielczości poza `-D` | przygotuj zdjęcia w docelowym rozmiarze |
| CMYK z profilem drukarni | kolory zostają RGB | konwersja `gs` z profilem (np. FOGRA39) |
| PDF/X z OutputIntent | `--pdf-variant pdf/x-*` to etykieta; profil tylko z `--output-intent`, a kolory dalej RGB | `gs -dPDFX=4` z plikiem definicji PDF/X |

Po konwersji do PDF/X sprawdź wynik preflightem (`danaco-preflight`) i obejrzyj stronę — konwersja
`-dPDFX` (X-3) potrafi zamienić całą stronę na bitmapę; X-4 zostawia tekst wektorowy.

## Kontrola wyniku

| Kontrola | Polecenie |
|---|---|
| tytuł, strony, rozmiar | `pdfinfo wynik.pdf` |
| tekst i polskie znaki | `pdftotext -layout wynik.pdf -` |
| ramki strony | `pdfinfo -box wynik.pdf` |
| PDF/A, PDF/UA | `verapdf --flavour 3b` / `--flavour ua1` |
| błędy zasobów | `weasyprint … 2> log.txt; grep -E '^(ERROR\|WARNING)' log.txt` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `weasyprint` · danaco-id-0471 · plik `references/szablony-i-druk.md`
