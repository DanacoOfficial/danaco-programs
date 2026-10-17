---
name: didder
description: "Rastruje obraz ditheringiem do zadanej palety (didder 1.3.0): rozpraszanie błędu (Floyd-Steinberg, Atkinson, Jarvis-Judice-Ninke, Stucki), macierze Bayera, siatki ClusteredDot jak w druku offsetowym i szum losowy; paleta marki zamiast czerni i bieli, skalowanie przed rastrem, powiększenie bez rozmycia. Używaj zawsze, gdy pada: styl risografii lub gazety, efekt 1-bit, retro, piksel, dithering, raster, grafika pod e-papier, grawer laserowy, termodrukarkę albo plakat w dwóch–trzech kolorach marki. Zwykła redukcja kolorów bez faktury to magick lub pngquant, kompresja zdjęć bez zmiany wyglądu to oxipng i cwebp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0544
  program: didder
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.3.0"
---

# didder — dithering do palety

Dithering zamienia płynne tony na wzór kropek z kilku kolorów; z odległości oko składa je z powrotem
w gradient. To świadomy zabieg stylistyczny (risografia, gazeta, grafika 1-bit) albo konieczność
urządzenia (e-papier, termodrukarka, grawer). `didder` robi tylko to, ale z pełną kontrolą algorytmu
i palety.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `didder` → binarny program Go, `didder 1.3.0` |
| wejście | PNG, JPEG, GIF (pierwsza klatka — animację rozbij na klatki, przepis 4) |
| wyjście | PNG (domyślnie) albo `-f gif` |
| czas | ułamki sekundy na zdjęcie 640 px |

## Składnia

`didder [opcje globalne] METODA [opcje metody] ARGUMENT` — kolejność ma znaczenie: opcje globalne
przed nazwą metody, `--serpentine` metody `edm` między metodą a nazwą macierzy.

| Opcja globalna | Działanie |
|---|---|
| `-p "k1 k2 …"` | **wymagana** paleta: nazwy SVG, `#rrggbb` albo 0–255, oddzielone **spacją** w jednym argumencie |
| `-g` | najpierw do skali szarości (paleta nadal wymagana) |
| `-x N`, `-y N` | skalowanie **przed** rastrem (jeden wymiar zachowuje proporcje) |
| `-u N` | powiększenie wyniku N razy bez rozmycia (piksele zostają ostre) |
| `-s N` | siła rozpraszania (np. `0.6` — spokojniejszy wzór) |
| `--contrast`, `--brightness`, `--saturation` | korekta źródła przed rastrem |
| `-r "k1 k2 …"` | podmiana kolorów wyniku (tyle kolorów co w `-p`) |
| `-f gif\|png` | format wyjścia niezależnie od rozszerzenia |

| Metoda | Argument | Charakter |
|---|---|---|
| `edm` | `FloydSteinberg`, `Atkinson`, `JarvisJudiceNinke`, `Stucki`, `Burkes`, `Sierra` … | organiczny, najwięcej detalu |
| `bayer` | `4x4`, `8x8`, `16x16` | regularna kratka, stabilna w animacji |
| `odm` | `ClusteredDot4x4`, `ClusteredDot8x8` … | skupiska kropek jak raster offsetowy |
| `random` | 2 liczby (skala szarości) albo 6 (R, G, B) | ziarno, styl VHS |

## Który algorytm

Pomiar 01.10.2026 na zdjęciu 600×400, paleta czarno-biała; wierność tonów jako PSNR po rozmyciu
`-blur 0x1.5` (tak widzi oko z odległości):

| Wywołanie | PSNR | Kiedy |
|---|---|---|
| `bayer 4x4` | 16,1 dB | animacja, GIF, e-papier odświeżany — wzór nie migocze między klatkami |
| `edm FloydSteinberg` | 14,6 dB | zdjęcie do druku 1-bit, grawer — najlepsze krawędzie i faktury |
| `edm JarvisJudiceNinke` | 14,4 dB | jak wyżej, gładsze przejścia |
| `edm Atkinson` | 13,1 dB | ilustracja, ikony, styl wczesnego Macintosha — kontrast kosztem skrajnych tonów |
| `random -0.2 0.2` | 12,0 dB | tylko efekt ziarna |

Paleta marki musi mieć duży rozstęp jasności między najciemniejszym i najjaśniejszym kolorem
(`apca-kontrast` |Lc| ≥ 60) — dwa kolory o podobnej jasności dają szarą plamę przy każdym algorytmie.

## Przepisy

### 1. Zdjęcie 1-bit i kontrola liczby kolorów

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
didder -i foto.jpg -o fs.png -p "black white" -g edm FloydSteinberg
magick identify -format '%wx%h kolorów: %k\n' fs.png
# oczekiwane: 640x427 kolorów: 2
```

`%k` (liczba kolorów wyniku) to automatyczna kontrola: musi równać się liczbie kolorów palety.

### 2. Plakat w trzech kolorach marki, skalowanie przed rastrem

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
# opcja-spoza-pomocy: --serpentine — didder edm --help (pomoc podpolecenia)
didder -i foto.jpg -o plakat.png -x 320 --contrast 0.2 -p "#0B0D14 #E8E6F0 #E0662A" edm --serpentine Atkinson
magick identify -format '%wx%h kolorów: %k\n' plakat.png
didder -i foto.jpg -o zle.png -p "black,white" bayer 4x4 2>&1 || true
# oczekiwane: 320x214 kolorów: 3
# oczekiwane: not recognized as an RGB tuple
```

Skaluj w `didder` (`-x`) albo wcześniej w `magick`, nigdy po rastrze — przeskalowany wzór daje mory.
Przecinek w palecie to błąd; tylko spacje.

### 3. Grafika pikselowa: mały raster powiększony bez rozmycia

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/00lywQVV1S8.jpg foto.jpg
didder -i foto.jpg -o piksel.png -x 160 -u 4 -p "black white" -g bayer 8x8
magick identify -format '%wx%h kolorów: %k\n' piksel.png
# oczekiwane: 640x428 kolorów: 2
```

`-u` powiększa metodą najbliższego sąsiada — każdy piksel rastra staje się kwadratem 4×4, co daje
czytelną estetykę pikselową na dużym ekranie.

### 4. Animacja GIF klatka po klatce

```bash przepis
magick -size 64x64 -delay 10 gradient:red-blue gradient:blue-green -loop 0 anim.gif
didder -i anim.gif -o jedna.gif -f gif -p "black white" bayer 4x4
echo "didder bezpośrednio: $(magick identify jedna.gif | wc -l) klatka"
magick anim.gif -coalesce klatka-%02d.png
for k in klatka-*.png; do didder -i "$k" -o "r-$k" -p "black white" bayer 4x4; done
magick -delay 10 -loop 0 r-klatka-*.png wynik.gif
echo "po klatkach: $(magick identify wynik.gif | wc -l) klatki"
# oczekiwane: didder bezpośrednio: 1 klatka
# oczekiwane: po klatkach: 2 klatki
```

`didder` 1.3.0 z animowanego GIF zapisuje tylko pierwszą klatkę. Do animacji używaj `bayer` — dyfuzja
błędu przestawia piksele przy najmniejszej zmianie obrazu i animacja migocze.

## Pułapki

- `edm FloydSteinberg -s` kończy się „edm only accepts one argument”: `--serpentine` stoi przed nazwą
  macierzy, a globalne `-s` (siła) przed nazwą metody.
- Nieznana nazwa macierzy daje „couldn't process argument as matrix name” — zamiast nazwy można podać
  własną macierz jako JSON (plik albo napis).
- `random` bez liczb: „random needs 2 or 6 arguments”.
- Płaskie źródło daje mdły wynik — dithering nie doda kontrastu; podnieś go `--contrast` albo w `magick`.
- Drobny tekst na gradiencie po rastrze bywa nieczytelny; napisy nakładaj po ditheringu.
- PNG po rastrze bywa duży (wzór EDM słabo się kompresuje): `oxipng -o 4` albo `bayer`, gdy liczy się waga.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `didder` · danaco-id-0544 · plik `SKILL.md`
