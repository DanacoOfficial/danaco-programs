---
skill: dssim
danaco-id: danaco-id-0961
program: dssim
plik: references/mapy-roznic.md
temat: "Mapy różnic dssim: pięć skal, czytanie map, zestawienie z oryginałem i lokalizacja zmian"
---
# Mapy różnic

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy liczba dssim jest wysoka i trzeba ustalić, w którym miejscu obrazy się różnią, albo gdy mapa ma trafić do
raportu dla klienta.

## Co zapisuje `-o`

`dssim -o mapa.png oryginal.png wariant.png` zapisuje pięć plików PNG: `mapa.png-0.png` (pełny rozmiar) oraz kolejne skale o połowę
mniejsze (`-1` 300 × 375 dla wzorca 600 × 750, `-2` 150 × 187, `-3` 75 × 93, `-4` 37 × 46). Skala 0 pokazuje drobne różnice szczegółów,
a skale grube różnice w dużych obszarach. W mapie czarny kolor oznacza brak różnicy, a jasny miejsce różnicy.

Mapy zapisuje tylko porównanie z jednym wariantem; przy kilku wariantach wywołaj dssim osobno dla każdego.

## Zestawienie do raportu

```bash
scripts/mapa-roznic.sh oryginal.png wariant.png zestawienie.png
```

Skrypt zapisuje obok siebie oryginał, wariant i mapę skali 0 (wszystkie w pełnym rozmiarze) oraz drukuje wartość dssim.
Zestawienie obejrzyj narzędziem do podglądu obrazów, a nie liczbą; mapa pokazuje, czy różnica jest rozproszona (kompresja),
skupiona w jednym miejscu (zmiana treści) czy wzdłuż krawędzi (przesunięcie lub rozmycie).

## Interpretacja kształtu

| Obraz mapy | Znaczenie |
|---|---|
| jasne punkty rozproszone po całym obrazie | szum kompresji (blokowość JPEG, artefakty AVIF) |
| jasny prostokąt lub plama | zmieniona treść (element dodany, usunięty, inny kolor) |
| jasne linie wzdłuż krawędzi | przesunięcie lub rozmycie |
| jasne obszary w cieniach i gradientach | pasma (banding) po ograniczeniu palety |

W próbie czerwony kwadrat 40 × 40 px na zdjęciu 600 × 750 dał na skali 0 jasny, wyraźnie ograniczony prostokąt na czarnym tle.

## Lokalizacja zmiany liczbowo

Prostokąt obejmujący wszystkie różniące się piksele (dla obrazów PNG o tych samych wymiarach):

```bash
magick oryginal.png wariant.png -compose difference -composite -threshold 0 -trim -format '%wx%h%O\n' info:
```

Wynik `41x41+100+100` oznacza obszar 41 × 41 pikseli o lewym górnym rogu w punkcie (100,100) (dla kwadratu narysowanego od 100,100 do 140,140). Wycinek do raportu:
`magick wariant.png -crop 80x80+80+80 +repage wycinek.png`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dssim` · danaco-id-0961 · plik `references/mapy-roznic.md`
