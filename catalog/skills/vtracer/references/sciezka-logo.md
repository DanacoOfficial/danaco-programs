---
skill: vtracer
danaco-id: danaco-id-1241
program: vtracer
plik: references/sciezka-logo.md
temat: "Ścieżka pracy nad logo i identyfikacją: koncepcja z modelu, ranking, wektoryzacja, logotyp z kroju, paleta, mockup"
---

# Ścieżka pracy nad logo i identyfikacją wizualną

Kiedy czytać ten plik: przed każdym zleceniem „zaprojektuj logo”, „znak firmowy”, „identyfikacja
wizualna”, „sygnet”, „logotyp”, „odśwież logo” — zanim napiszesz choć jedną linię SVG. Plik mówi,
w jakiej kolejności użyć programów serwera i co przekazać między krokami.

## Dlaczego nie rysować SVG w kodzie

Znak narysowany ręcznie jako SVG w kodzie to zwykle kilka prymitywów (koło, prostokąt, napis
krojem systemowym) bez koncepcji, optycznych korekt i kerningu. Ścieżka niżej daje: kilka różnych
koncepcji z modelu obrazu, wybór poparty oceną estetyki, wektor z prawdziwego rysunku, napis
z prawdziwego kroju i paletę sprawdzoną pod kontrast.

## Kroki

| Krok | Program | Wejście → wyjście |
|---|---|---|
| 1. Koncepcje | `sd-cpp` (Qwen-Image 2512 z LoRA Lightning; Z-Image Turbo) | opis marki → 4–8 wariantów PNG 1024×1024 |
| 2. Ranking | `ocena-estetyki` | warianty PNG → tabela ocen; wybierz 1–2 i obejrzyj |
| 3. Wektoryzacja | `vtracer` (kolor), `potrace` (jeden kolor, warstwy marki) | PNG → SVG bez tła |
| 4. Logotyp słowny | `kroje-szukaj` → `hb-view --output-format=svg` / `fonttools` | nazwa marki → SVG napisu na krzywych |
| 5. Złożenie | `inkscape` (CLI `--actions`), `svgo` | znak + napis → logo poziome, pionowe, sygnet |
| 6. Paleta i kontrast | `python-kolor` (OKLCh), `pastel`, `apca-kontrast`, `transicc` (CMYK) | kolory z wektora → paleta marki z kontrastem |
| 7. Mockup | `blender-produkt` | SVG/PNG logo → render na produkcie |

## Wskazówki do kroków

1. Prompt opisuje znak, nie plakat: „flat vector logo mark, simple geometric shapes, solid colors,
   white background, centered, no text, no shadow, no gradient”. Napis dochodzi w kroku 4 —
   modele obrazu psują litery, szczególnie polskie znaki. Generuj różne kierunki (np. monogram,
   symbol, abstrakcja), nie tylko inne seedy.
2. Ocena modelem porządkuje warianty, ale nie zastępuje oglądu: odrzuć warianty z napisami,
   cieniami, perspektywą i szczegółami nie do utrzymania w 16 px.
3. `vtracer -i wariant.png -o znak.svg --kolory N --tlo-przezroczyste --path_precision 2`, gdzie N to
   kolory znaku + tło; gdy kolory marki są znane — `--paleta`. Sprawdź render (`rsvg-convert`)
   i liczbę ścieżek.
4. Krój: `kroje-szukaj --pl --kategoria sans --pliki`; napis: `hb-view krój.ttf
   "Nazwa" --output-format=svg -o napis.svg` (glify jako ścieżki, kerning z kroju).
5. W `inkscape`: wyrównanie, odstęp znak–napis, zastosowanie transformacji, tekst na krzywe,
   eksport PDF/EPS/PNG; potem `svgo` na wersję WWW.
6. Paleta z kolorów wektora: skala OKLCh 50–950, kontrast napisu na tle (APCA Lc ≥ 60 dla tekstu
   podstawowego, ≥ 45 dla dużego), CMYK do druku przez `transicc`.
7. Mockup tylko z gotowego wektora, nie z wariantu rastrowego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vtracer` · danaco-id-1241 · plik `references/sciezka-logo.md`
