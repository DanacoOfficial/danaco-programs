---
skill: psicc
danaco-id: danaco-id-0595
program: psicc
plik: references/csa-crd-postscript.md
temat: "CSA i CRD z profilu ICC dla przepływów PostScript"
---

# CSA i CRD z profilu ICC dla przepływów PostScript

## Kiedy czytać ten plik

Czytaj go, gdy interpreter PostScript (RIP, `gs`, starszy przepływ druku) ma dostać zasoby koloru wyprowadzone z profilu ICC: opis przestrzeni wejściowej (CSA) albo słownik renderowania
na urządzeniu wyjściowym (CRD). Do zwykłych PDF-ów dla drukarni to zbędne: wystarczy PDF/X z `gs` lub `scribus`, a obrazy i kolory przelicza `tificc`, `jpgicc`, `transicc`.

## Spis treści

- Co generuje psicc
- Opcje
- CSA: przestrzeń wejściowa
- CRD: słownik renderowania
- Weryfikacja i użycie

## Co generuje psicc

PostScript Level 2 i 3 opisuje kolor przez dwa zasoby. CSA (Color Space Array) mówi interpreterowi, jak rozumieć kolory dokumentu: `[ /CIEBasedABC … ]` dla profilu RGB i `[ /CIEBasedDEFG … ]` dla CMYK,
z tablicą przeliczeń z profilu. CRD (Color Rendering Dictionary) mówi, jak odtworzyć kolory CIE na konkretnym urządzeniu: słownik z punktem bieli, punktem czerni i tablicami.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-i<profil>` | profil wejściowy: generuje CSA |
| `-o<profil>` | profil wyjściowy: generuje CRD |
| `-t<0..3>` | intencja: percepcyjna, kolorymetryczna, nasycenie, absolutna |
| `-b` | kompensacja czarnego punktu (tylko CRD) |
| `-u` | bez nazwy zasobu CRD |
| `-c<0,1,2>`, `-n<punkty>` | precyzja CRD: mała, normalna (domyślna), wysoka; albo liczba punktów siatki |
| `PLIK` | plik wyjściowy; bez niego wynik idzie na stdout, a baner na stderr |

Opcje są sklejone z wartością bez spacji (`-i/usr/share/color/icc/ISOcoated_v2_bas.ICC`). Program kończy się kodem 0 także przy braku profilu (`[psicc]: File '…' not found`), więc po wywołaniu sprawdzaj plik.

## CSA: przestrzeń wejściowa

`psicc -i/usr/share/color/icc/ISOcoated_v2_bas.ICC csa.ps` daje 510 KB z `/CIEBasedDEFG` (CMYK, tablica 17×17×17×17). Dla `sRGB.icc` powstaje krótszy `/CIEBasedABC` z krzywymi dekodowania.
CSA opisuje źródło koloru, więc dla obrazu RGB użyj profilu RGB obrazu, dla CMYK profilu CMYK.

## CRD: słownik renderowania

`psicc -o/usr/share/color/icc/ISOcoated_v2_bas.ICC -t1 -b crd.ps` daje 294 KB z blokiem `%%BeginResource`, `/ColorRenderingType 1`, `/BlackPoint` i `/WhitePoint`. CRD wymaga profilu wyjściowego drukarki;
z `-u` zasób nie ma nazwy do wskazania z poziomu dokumentu. Oba zasoby w jednym pliku: `psicc -i sRGB.icc -o ISOcoated… -t1 -b oba.ps` (sklejone opcje), 300 KB.

## Weryfikacja i użycie

`gs -q -dNODISPLAY -dBATCH -dNOPAUSE -dSAFER plik.ps` wczytuje zasób; brak komunikatów i kod 0 oznaczają poprawny PostScript. Dalej CSA wstawia się do definicji przestrzeni obrazu lub koloru
w dokumencie, a CRD do `setcolorrendering` w przepływie wyjściowym RIP-a. Dobór profilu drukarni: tabela papierów w paczce programu `transicc` (kreda `ISOcoated_v2_bas.ICC`,
niepowlekany `PSO_Uncoated_ISO12647_bas.ICC`, gazeta `ISOnewspaper_v4_26_bas.ICC`); profil od drukarni ma pierwszeństwo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `psicc` · danaco-id-0595 · plik `references/csa-crd-postscript.md`
