---
skill: scribus
danaco-id: danaco-id-0607
program: scribus
plik: references/integrations.md
temat: "Współpraca Scribusa z inkscape, magick, transicc, tificc, libreoffice, pdfcpu, qpdf, gs, verapdf i weasyprint"
---

# Integracje w potoku druku

## Kiedy czytać ten plik

Gdy materiał wchodzi do Scribusa z innego narzędzia albo plik z niego wymaga dalszej obróbki. Tu zasady współpracy; szczegóły
są w paczkach wymienionych programów (nie powtarzamy ich).

| Etap | Program | Rola |
|---|---|---|
| logo, znak, ilustracja | `inkscape` | PDF wektorowy albo SVG jako obraz ramki; tekst na krzywe; opis druku w `references/druk.md` paczki inkscape |
| zdjęcia: kadr, rozmiar, ostrość | `magick` | przytnij na proporcję ramki, wymiary px ≥ mm × 11,8 |
| zdjęcia: konwersja do CMYK | `tificc`, `transicc` | profil ISO Coated v2; `transicc` przelicza kolor marki z RGB na CMYK i sprawdza gamut |
| materiał wejściowy od klienta | `libreoffice` | DOCX/ODT do PDF lub tekstu; źródło treści do JSON |
| skład | `scribus` | ta paczka |
| kontrola | `danaco-preflight`, `pdffonts`, `pdfinfo -box` | spad, kroje, TAC, ppi, profil |
| kontrola archiwizacji | `verapdf` | tylko gdy wymagany PDF/A lub PDF/UA |
| obróbka po składzie | `pdfcpu`, `qpdf` | łączenie okładki z blokiem, impozycja, strony, metadane |
| inny profil lub PDF/X drukarni | `gs` | konwersja gotowego pliku |
| dokument z HTML | `weasyprint` | gdy układ jest płynny i nie wymaga ścisłej siatki |

## Logo z inkscape w ramce obrazu

Kolor marki w druku musi być z palety CMYK dokumentu. Najpewniej odtwórz prosty znak w Scribusie prostokątami
i tekstem kolorem z palety (wizytówka robi to z literą znaku); złożony znak wstaw jako PNG 300 ppi lub więcej
wyeksportowany z `inkscape`, po obejrzeniu kolorów w podglądzie.

## Zdjęcia od klienta

1. `magick identify -format '%w x %h %[colorspace] %x' zdjecie.jpg`: piksele, przestrzeń, rozdzielczość.
2. Przytnij do proporcji ramki, nie dopuszczaj skalowania Scribusa powyżej 100%.
3. RGB do CMYK: `tificc` (lub `magick -profile`) z ISO Coated v2; zdjęcia już CMYK nie konwertuj ponownie.
4. Po składzie `pdfimages -list wynik.pdf`: kolumna `x-ppi` ≥ 300, `color` = cmyk.

## Po składzie

Łączenie okładki z blokiem lub dopisanie stron: `pdfcpu merge` albo `qpdf --empty --pages …`; zmieniają one plik i mogą
usunąć OutputIntent, więc ponów `danaco-preflight`. Impozycja arkuszy drukarskich to zwykle robota drukarni; plik wysyłaj
w stronach pojedynczych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scribus` · danaco-id-0607 · plik `references/integrations.md`
