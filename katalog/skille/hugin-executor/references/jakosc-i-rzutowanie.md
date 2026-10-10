---
skill: hugin-executor
danaco-id: danaco-id-0970
program: hugin_executor
plik: references/jakosc-i-rzutowanie.md
temat: "Panorama z prawdziwych zdjęć: zakładka, paralaksa, ekspozycja, dobór rzutowania, progi checkpto, kontrola szwów i publikacja"
---

# Jakość panoramy i rzutowanie

## Kiedy czytać ten plik

Przed sklejaniem prawdziwej serii zdjęć klienta (wnętrze, krajobraz, skany dużego formatu), gdy
`checkpto` pokazuje duży błąd albo niepołączone kadry, przy wyborze rzutowania i przed oddaniem wyniku.

## Co decyduje o jakości, zanim cokolwiek uruchomisz

- **Zakładka 25–40%** między sąsiednimi kadrami. Poniżej ok. 20% `cpfind` znajduje za mało punktów,
  powyżej 50% rośnie liczba szwów bez zysku.
- **Paralaksa** — aparat obracany w ręku, nie wokół punktu nodalnego, przesuwa bliskie obiekty względem
  tła; szwy pękają na pierwszym planie (błąd punktów ponad 5 px skupiony na framugach, meblach).
  Ratunek: usunąć punkty z pierwszego planu albo przyjąć szew na jednolitej powierzchni.
- **Stała ekspozycja i balans bieli**; różnice wyrównuje fotometria `autooptimiser -m`, resztę
  maskuje mieszanie `enblend`.
- **Ruchome obiekty** dają duchy na szwach; chmury — fałszywe punkty, dla nieba `cpfind --celeste`.
- **Kąt widzenia**: bez EXIF obiektywu `pto_gen` przyjmuje 50° (`Assuming a HFOV of 50 degrees`).
  Podaj realny `-f`: telefon, główny obiektyw ok. 65–75°, 50 mm na pełnej klatce ok. 40°. Zły kąt
  wygina linie i podnosi błąd optymalizacji.

## Rzutowanie (`pano_modify --projection=N`)

| Kąt poziomy całości | Projekcja | Dlaczego |
|---|---|---|
| poniżej ok. 100° | 0 — prostoliniowa | proste linie zostają proste (architektura) |
| 100–360°, mały kąt pionowy | 1 — cylindryczna | brak rozciągania krawędzi, pion zachowany |
| pełna sfera 360×180° | 2 — równoodległościowa | przeglądarki 360° i VR |
| szeroko z dużym kątem pionowym | 5 — Mercator, 12 — Panini | kompromis dla szerokich wnętrz |

## Progi `checkpto`

| Wskaźnik | Dobrze | Do poprawki |
|---|---|---|
| połączenie | `All images are connected.` | niepołączony kadr — dodaj punkty, zmień kolejność |
| średni błąd | poniżej 1–2 px na dobrej serii | ponad 3 px: paralaksa, zły kąt, fałszywe punkty |
| maksimum | poniżej ok. 3× średniej | `cpclean -n 1.5` (ostrzejszy próg) |
| punkty na parę | 20–50 | poniżej 5 — geometria niepewna |

Wycinki z jednego płaskiego obrazu nie mają zniekształceń obiektywu, a `-a` i tak je dopasowuje,
stąd średnio ok. 2,6 px; dla takich wycinków wystarczy `autooptimiser -p` (same położenia).
Wiele rzędów (siatka kadrów): `cpfind --multirow` zamiast `--linearmatch`.

## Kontrola wyniku i publikacja

- Podgląd 20–25% szerokości (`magick wynik.tif -resize 25% podglad.jpg`) i wycinki szwów w 100%:
  podwojone krawędzie, ucięte obiekty, „schodki” horyzontu.
- Puste pola: `magick wynik.tif -alpha extract -format "%[fx:mean]" info:` — 1 oznacza brak.
- Publikacja: `magick wynik.tif -background white -flatten -quality 88 wynik.jpg` — bez spłaszczenia
  przezroczyste rogi stają się czarne.
- Prawdziwe serie (dziesiątki zdjęć 24 Mpx): `nice -n 10`, `timeout 1800`, jeden taki proces naraz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hugin-executor` · danaco-id-0970 · plik `references/jakosc-i-rzutowanie.md`
