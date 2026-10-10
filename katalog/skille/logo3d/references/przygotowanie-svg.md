---
skill: logo3d
danaco-id: danaco-id-0021
program: logo3d
plik: references/przygotowanie-svg.md
temat: "Przygotowanie SVG do wyciągnięcia w 3D"
---

# Przygotowanie SVG do 3D

## Kiedy czytać ten plik

Czytaj, gdy wejściem jest plik SVG klienta: tekst, obrysy, nakładające się kształty, otwory liter i wybór kroju dla napisu.

Importer SVG Blendera bierze **tylko wypełnienia ścieżek**. Wszystko inne trzeba przygotować:

| Element w SVG | Co robi importer | Przygotowanie |
|---|---|---|
| `<text>` | pomija | `inkscape -T` (tekst → krzywe); bez tego: „SVG nie zawiera ścieżek” |
| obrys (`stroke`) | pomija | `object-stroke-to-path` (Inkscape) – `scripts/przygotuj-svg-3d.sh` robi to dla wszystkiego |
| gradient, maska, filtr | pomija (jeden materiał) | wielobarwne logo: osobne SVG na barwę i osobne rendery/materiały w `.blend` |
| `<image>` | pomija | wektoryzacja (skill `inkscape`, `wektoryzuj-kolory.sh`) |
| kształty nałożone (biały detal na znaku, trzonek pod liściem) | dwie współpłaszczyznowe bryły – migotanie, „brudne” krawędzie | `path-union` (suma) lub `path-difference` (wycięcie detalu) |
| otwory liter jako osobne białe kształty | biała bryła zamiast otworu | ścieżka złożona `fill-rule="evenodd"` / różnica |
| transformacja `scale(-1,1)` | lustrzane odbicie | zastosuj transformacje (Inkscape eksport plain SVG je spłaszcza) |
| detale < 1% szerokości | giną pod fazą | pogrub w wektorze albo `--bevel 0.004–0.008` |

## Sprawdzony przepis (przykładowe logo „Brzoza”)

Liść z białą żyłką (obrys) i trzonkiem nachodzącym na liść. Cel: jedna bryła z wyciętą żyłką.
```bash
A="select-by-id:rect3,path3;path-union;select-by-id:path4;object-stroke-to-path;select-by-id:rect3,path4;path-difference"
inkscape logo.svg --actions="$A;export-filename:logo-3d.svg;export-plain-svg;export-text-to-path;export-area-drawing;export-do"
bash scripts/przygotuj-svg-3d.sh logo-3d.svg logo-3d-spr.svg
```
Wynik: `ścieżki: 2 | <text>: 0 | obrysy: 0 | … OK: brak nakładających się elementów`.
Ten sam SVG bez przygotowania: `przygotuj-svg-3d.sh` wypisał 3 pary nakładających się elementów
(rect3/path3, rect3/path4, path3/path4). Kolejność w `path-difference`: obiekt na wierzchu (żyłka)
jest odejmowany od spodniego. Po sumie wynik dostaje id pierwszego zaznaczonego (`rect3`).
Gotowe pliki: `assets/logo-3d.svg`, `assets/sygnet-3d.svg`.

## Decyzje projektowe przed 3D

- **Deskryptor (drobny tekst) zwykle usuń** – w 3/4 litery 20 px przy 480 px szerokości logo dają
  wysokie boki i nachodzą na siebie (pierwszy próbny render). Logo 3D = sygnet + nazwa.
- **Ciężkie kroje** wyglądają w 3D najlepiej (więcej powierzchni na odbicia). Od 10.10.2026
  nakładka `logo3d` przy `--tekst` bez `--font` sama bierze DINish Expanded Black (zmienna
  `LOGO3D_FONT` zmienia domyślny krój); inne mocne kroje: The Neue Black, Panamera Black (`/danaco-nexus/danaco-programs/zasoby/kroje`).
- **Sygnet osobno** (`sygnet-3d.svg`) – do favicon 3D, awatara, animacji obrotu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `logo3d` · danaco-id-0021 · plik `references/przygotowanie-svg.md`
