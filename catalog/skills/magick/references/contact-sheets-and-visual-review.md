---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/contact-sheets-and-visual-review.md
temat: "Arkusze porównawcze (montage) i oglądanie wyniku: jak patrzeć, żeby coś zobaczyć"
---
# Arkusze i ocena wzrokiem

Kiedy czytać ten plik: porównujesz warianty (kadry, jakość, kolory, kodery) albo kończysz pracę i musisz obejrzeć wynik. Miara nie zastąpi oka, a oko bez przygotowania niczego nie wychwyci.

## Dlaczego arkusz

Pojedyncze pliki oglądane po kolei porównują się „z pamięci”, a pamięć wzrokowa ocenia różnice gorzej niż sąsiedztwo. Arkusz kładzie warianty obok siebie, z podpisem (nazwa, wymiary, rozmiar pliku), na ciemnym tle, które nie zafałszowuje jasności.

```bash
bash $SKILL_DIR/scripts/arkusz-porownawczy.sh arkusz.png oryginal.png wariant-a.jpg wariant-b.webp
KOLUMNY=3 SZER=360 WYCINEK=200x150+300+200 ROZNICE=1 bash $SKILL_DIR/scripts/arkusz-porownawczy.sh arkusz.png oryginal.png a.jpg b.jpg
```

Potem `Read` na `arkusz.png`. Zmienne: `KOLUMNY`, `SZER` (szerokość pola), `WYCINEK` (wycinek 100% w współrzędnych pierwszego pliku, powiększony metodą najbliższego piksela), `ROZNICE=1` (drugi rząd: mapa różnic względem pierwszego pliku, wzmocniona ×8).

## Jak patrzeć (cztery przejścia)

1. **Całość w małym rozmiarze** (pole 300–400 px): kompozycja, kadr, rozkład jasności, czy punkt zainteresowania „czyta się”. Tu widać błąd kadru, który w dużym rozmiarze ginie.
2. **Wycinek w 100%** (`WYCINEK` na obszar z fakturą i krawędziami): artefakty kompresji (bloki 8×8 w JPEG, rozmycie barw w WebP/AVIF, pierścienie wokół krawędzi), szum, ostrość. Przy skali „dopasuj do ekranu” przeglądarka ukrywa większość tych wad.
3. **Mapa różnic ×8**: ciemne ślady pokazują, gdzie koder oszczędza (krawędzie i faktura wyglądają zwykle jak cienki zarys; różnica rozłożona równomiernie w gładkim niebie oznacza pasy). Mapa nie mówi, czy różnica jest widoczna: o tym decyduje oko i miara percepcyjna.
4. **Zdanie werdyktu**: wybierz wariant i napisz, co go wyróżnia („b: o 30% mniejszy, w wycinku ma lekkie rozmycie czerwieni, poza tym nieodróżnialny”). Werdykt bez uzasadnienia jest zgadywaniem.

## Co sprawdzić w każdym arkuszu

| Obszar | Pytanie |
|---|---|
| gładkie gradienty (niebo, ściana) | pasy zamiast płynnego przejścia |
| krawędzie i napisy | pierścienie, rozmycie, ząbkowanie |
| barwy nasycone (czerwień, błękit) | wyblakłe w WebP/AVIF bez `-sharp_yuv` albo przy niskim q |
| ciemne partie | blokowanie, utrata detalu |
| skóra | wygładzenie do plastiku (zbyt niska jakość) |
| skala szarości | przebarwienia (profil) |

## Wymiary arkusza i `Read`

Duże obrazy bywają zmniejszane przy odczycie przez `Read`, więc arkusz bardzo szeroki traci drobne szczegóły. Arkusz do oceny ma 900–1400 px szerokości, a szczegół oglądasz osobno wycinkiem. Dla arkusza 3×2 pól po 360 px dostajesz wynik dobrze czytelny, z podpisami.

## Zwykłe `montage`

```bash
magick montage -label '%f\n%wx%h' wy/*.jpg -tile 4x -geometry 300x300+8+8 -background '#1d1f24' -fill '#e8e8e8' -font DejaVu-Sans -pointsize 14 arkusz.png
```

`-label` musi stać przed plikami, a `-geometry` po nich; format `%f` to nazwa pliku, `%wx%h` wymiary. Bez `-tile` montage układa jedną kolumnę lub wiersz według własnej heurystyki. Przy plikach o różnych proporcjach dodaj `-geometry 300x300+8+8` (zmieści, nie wykadruje) zamiast `300x300^`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/contact-sheets-and-visual-review.md`
