---
skill: rembg
danaco-id: danaco-id-0991
program: rembg
plik: references/zdjecia-produktowe.md
temat: "rembg: zdjęcie produktu do sklepu i kompozycje"
---

# rembg: zdjęcie produktu do sklepu i kompozycje

Kiedy czytać ten plik: przygotowujesz zdjęcia produktów na białym tle do sklepu lub marketplace,
dodajesz cień pod wyciętym obiektem albo składasz wycinek na nowym tle.

## Kwadrat 1000×1000 z cieniem

```bash
rembg i -m isnet-general-use kubek.jpg kubek.png
magick kubek.png -trim +repage -resize '800x800>' \
  \( +clone -background black -shadow 40x12+0+18 \) +swap -background none -layers merge +repage \
  -background white -gravity center -extent 1000x1000 -flatten produkt_1000.jpg
```

`-trim` przycina do obiektu, `-shadow 40x12+0+18` daje miękki cień 40% pod spodem, `-extent`
centruje na kwadracie (większość platform wymaga białego tła i obiektu na około 80% kadru). Znak `>`
w `-resize '800x800>'` jest ważny — bez niego mały wycinek (około 230 px) został powiększony do 800 px
i był wyraźnie rozmyty. Usuwanie tła zabiera też naturalny cień na stole, dlatego cień dodaje się
sztucznie. Do sklepu potrzebne jest źródło w wysokiej rozdzielczości albo powiększenie przed
wycinaniem (`realesrgan`).

## Nowe tło

```bash
rembg i -m isnet-general-use -bgc 124 58 237 255 produkt.jpg produkt-fiolet.png
magick tlo.jpg \( produkt.png -resize 60% \) -gravity center -composite wynik.jpg
```

`-bgc R G B A` wstawia jednolity kolor zamiast przezroczystości (wynik nadal ma kanał alfa).

## Kontrola krawędzi

Obejrzyj wynik na kontrastowym tle, np. `magick wynik.png -background '#3366cc' -flatten kontrola.jpg`
— na białym błędy krawędzi są niewidoczne. Sprawdź otwory (ucho kubka, szprychy, przestrzenie między
palcami) w powiększeniu. Maska (`-om`) to obraz w skali szarości: biały obiekt, czarne tło.

## Integracje

- `rembg -om` → maska warstwy w GIMP, Kricie, Blenderze albo kanał alfa w kompozycji wideo.
- Wynik PNG → `oxipng` przed wdrożeniem, albo `cwebp`/`avifenc` z przezroczystością.
- Klatki filmu z osobą → `rvm` (spójność w czasie), maska obiektu wskazanego punktem → `sam3`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rembg` · danaco-id-0991 · plik `references/zdjecia-produktowe.md`
