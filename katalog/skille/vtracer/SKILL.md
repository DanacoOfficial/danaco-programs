---
name: vtracer
description: "Wektoryzuje kolorową bitmapę do SVG (vtracer 0.6.15): logo i sygnet z wariantu wygenerowanego modelem, ilustrację, plakat, piktogram; warstwy kolorów jako krzywe, redukcja palety (--kolory), przypięcie do dokładnych kolorów marki (--paleta) i usunięcie tła (--tlo-przezroczyste). Używaj zawsze, gdy logo, znak lub ilustracja istnieje jako PNG/JPG i ma stać się czystym wektorem w kolorze — zamiast rysowania SVG ręcznie w kodzie i zamiast osadzania bitmapy w SVG — także gdy użytkownik nie wymienia vtracer. Jeden kolor i najmniej węzłów: potrace; linia środkowa szkicu: autotrace."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/vtracer, interpreter python-druk); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1241
  program: vtracer
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.6.15"
---

# vtracer — kolorowa bitmapa do SVG

`vtracer` grupuje piksele w obszary kolorów, układa je warstwami (najpierw tło, na nim kolejne
kształty) i obrysowuje krzywymi. W odróżnieniu od `potrace` działa na pełnym kolorze, więc jednym
wywołaniem zamienia wielobarwny znak na wektor. Polecenie na serwerze to wiersz poleceń nad
biblioteką vtracer ze środowiska `python-druk`; nazwy opcji są takie jak w oficjalnym programie
(Rust), a trzy opcje dodane rozwiązują typowe problemy logo z modeli generatywnych:

| Opcja dodana | Po co |
|---|---|
| `--kolory N` | redukuje obraz do N kolorów przed wektoryzacją; szum i wygładzone krawędzie z modelu inaczej dają dziesiątki warstw |
| `--paleta '#fff,#1d4ed8,…'` | przypisuje każdy piksel najbliższemu kolorowi z listy — w SVG są dokładnie wartości z księgi znaku |
| `--tlo-przezroczyste` | usuwa pierwszą warstwę, gdy ma kolor lewego górnego piksela (białe tło planszy) |

## Miejsce w ścieżce logo

Krok 3 ścieżki pracy nad logo: warianty rastrowe z `sd-cpp` (krok 1) → ranking `ocena-estetyki`
(krok 2) → **vtracer** (albo `potrace` dla znaku jednokolorowego) → dopracowanie w `inkscape` →
logotyp słowny z prawdziwego kroju (`kroje-szukaj`, `hb-view`) → paleta i kontrast (`pastel`,
`python-kolor`, `apca-kontrast`) → mockup `blender-produkt`. Rysowanie znaku ręcznie jako SVG
w kodzie daje płaskie, przypadkowe kształty — ta ścieżka daje znak z koncepcji ocenionej
modelami i wektor gotowy do druku. Przykład całej ścieżki z liczbami:
`references/sciezka-logo.md`.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| logo, sygnet, piktogram w 2–8 kolorach z PNG/JPG (także z modelu) | **vtracer** z `--paleta` albo `--kolory` |
| ilustracja, plakat, grafika z gradientem do edycji wektorowej | **vtracer** `--preset poster` lub `photo` |
| znak jednokolorowy, podpis, pieczątka — najmniej węzłów | `potrace` |
| kolory marki znane, chcesz osobne warstwy-maski | `potrace` + skrypt warstw (paczka potrace) |
| jedna kreska wzdłuż linii (ploter, grawer) | `autotrace -centerline` |
| zdjęcie do strony | zostaw raster (`vips`, `magick`) |
| poprawki węzłów, złożenie z napisem | `inkscape` |

## Opcje

`vtracer -i wejscie.png -o wynik.svg [opcje]` — wejście PNG, JPG, WebP, BMP, GIF; przezroczystość
jest składana na białym tle. Na stderr wypisuje liczbę ścieżek i kolorów wyniku.

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--preset bw\|poster\|photo` | — | gotowe zestawy: bw (dwa kolory), poster (płaskie kolory), photo (gradienty, `-f 10 -g 48 -c 180`) |
| `--colormode color\|bw` | color | bw: binaryzacja jak w potrace |
| `--hierarchical stacked\|cutout` | stacked | stacked: kształty nakładane, mniej węzłów; cutout: kształty bez nakładania (wygodne do cięcia folii) |
| `-m spline\|polygon\|pixel` | spline | polygon: odcinki — znaki geometryczne, najmniejszy plik |
| `-f N` | 4 | pomija plamki mniejsze niż N pikseli |
| `-p N` | 6 | bity koloru (1–8); mniej = mniej warstw |
| `-g N` | 16 | krok gradientu między warstwami; więcej = mniej warstw |
| `-c N` | 60 | kąt narożnika; 90–120 dla zaokrąglonych znaków |
| `-l N`, `-s N` | 4, 45 | długość segmentu i kąt łączenia krzywych |
| `--path_precision N` | 8 | miejsca po przecinku; 2 skraca plik prawie o połowę bez widocznej różnicy |
| `--kolory N`, `--paleta`, `--tlo-przezroczyste` | — | patrz tabela wyżej |

Pomiary na znaku 400×200 z szumem i rozmyciem (koło i prostokąt w dwóch kolorach):

| Wywołanie | Ścieżki | Rozmiar |
|---|---|---|
| bez opcji | 20–23 (zależnie od szumu) | ok. 10 kB |
| `--preset photo` | 9 | 21 266 B |
| `--kolory 3 --tlo-przezroczyste` | 2 | 2413 B |
| `--paleta '#ffffff,#1d4ed8,#f59e0b' --tlo-przezroczyste` | 2 | 4743 B |
| to samo z `--path_precision 2` | 2 | 2602 B |
| `--kolory 3 --tlo-przezroczyste -m polygon` | 2 | 565 B |

## Przepisy

### 1. Logo z PNG do SVG bez tła

```bash przepis
magick -size 400x200 xc:white -fill '#1d4ed8' -draw "circle 100,100 100,30" \
  -fill '#f59e0b' -draw "rectangle 200,50 360,150" logo.png
vtracer -i logo.png -o logo.svg --tlo-przezroczyste
grep -o 'fill="#[0-9A-F]*"' logo.svg | sort | tr '\n' ' '
# oczekiwane: logo.svg: 2 ścieżek, 2 kolorów, tło usunięte
# oczekiwane: fill="#1D4ED8" fill="#F59E0B"
```

Bez `--tlo-przezroczyste` biała plansza staje się pierwszą ścieżką (`#FEFEFE` — vtracer zaokrągla
kolory), a logo nie położy się na ciemnym tle.

### 2. Wariant z modelu: szum i wygładzenie, dokładne kolory marki

Obraz z modelu ma setki odcieni na krawędziach i w „płaskich” polach. Bez redukcji powstaje
kilkanaście warstw; `--paleta` przypisuje piksele kolorom marki, więc wynik ma dokładnie te wartości.

```bash przepis
magick -size 400x200 xc:white -fill '#1d4ed8' -draw "circle 100,100 100,30" \
  -fill '#f59e0b' -draw "rectangle 200,50 360,150" -seed 7 -attenuate 0.6 +noise Gaussian -blur 0x1 wariant.png
vtracer -i wariant.png -o surowy.svg 2>&1
vtracer -i wariant.png -o marka.svg --paleta '#ffffff,#1d4ed8,#f59e0b' --tlo-przezroczyste --path_precision 2 2>&1
grep -o 'fill="#[0-9A-F]*"' marka.svg | sort | tr '\n' ' '
# oczekiwane: surowy.svg: 22 ścieżek
# oczekiwane: marka.svg: 2 ścieżek, 2 kolorów, tło usunięte
# oczekiwane: fill="#1D4ED8" fill="#F59E0B"
```

Gdy kolory marki nie są jeszcze ustalone, użyj `--kolory N` (N = kolory znaku + tło), odczytaj
wartości z wyniku i dopracuj je w kroku palety (`python-kolor`, `pastel`).

### 3. Kontrola jakości: render i porównanie z oryginałem

vtracer zapisuje wymiary w pikselach, więc render ma rozmiar źródła. Porównaj odsetek różnych
pikseli — powyżej kilku procent zgubiono kształt albo kolor.

```bash przepis
magick -size 400x200 xc:white -fill '#1d4ed8' -draw "circle 100,100 100,30" \
  -fill '#f59e0b' -draw "rectangle 200,50 360,150" ref.png
vtracer -i ref.png -o ref.svg 2>/dev/null
rsvg-convert -b white ref.svg -o render.png
roznica=$(magick compare -metric AE -fuzz 10% ref.png render.png null: 2>&1 | cut -d' ' -f1 || true)
awk -v r="$roznica" 'BEGIN { printf "różnica: %.2f%%\n", r / 80000 * 100; exit !(r / 80000 < 0.02) }'
# oczekiwane: różnica:
```

### 4. Znak geometryczny: odcinki zamiast krzywych, wycinanie folii

```bash przepis
magick -size 300x300 xc:white -fill '#0f766e' -draw "polygon 150,30 270,250 30,250" \
  -fill white -draw "polygon 150,120 200,215 100,215" znak.png
vtracer -i znak.png -o znak.svg -m polygon --hierarchical cutout --tlo-przezroczyste 2>&1
grep -c ' L' znak.svg
# oczekiwane: znak.svg:
```

`-m polygon` zachowuje ostre narożniki trójkątów i daje najmniejszy plik; `cutout` zapisuje kształty
bez nakładania, czego potrzebuje ploter tnący (wewnętrzny trójkąt jest otworem, nie białą łatą).

## Pułapki

- Biała łata zamiast otworu: w trybie `stacked` wnętrze litery „O” lub otwór w znaku bywa białą
  ścieżką położoną na wierzchu. Na kolorowym tle to widać — użyj `--hierarchical cutout` albo
  usuń białe ścieżki w `inkscape`.
- `--tlo-przezroczyste` usuwa tylko warstwę tła o kolorze lewego górnego piksela; tło z gradientem
  albo cieniem z modelu najpierw ujednolić (`--paleta` z kolorem tła) albo wyciąć w `magick`.
- Model rysuje „prawie” symetryczne kształty i drżące krawędzie; vtracer wiernie je przeniesie.
  Wyrównanie, symetria i proste odcinki to praca w `inkscape` (krok 4) — nie oczekuj ich od wektoryzacji.
- Mały obraz (poniżej 512 px) daje kanciaste krzywe; wariant z modelu wektoryzuj w 1024 px lub
  większym, ewentualnie powiększ `magick -resize 200%` przed wektoryzacją.
- Kolory w wyniku są pisane wielkimi literami (`#1D4ED8`) — przy wyszukiwaniu `grep -i`.
- Program nie jest siecią neuronową: nie „poprawia” rysunku, tylko go obrysowuje.

## Pliki paczki

- `references/sciezka-logo.md` — cała ścieżka pracy nad logo z poleceniami i wynikami próby
  z 10.10.2026; przeczytaj, zanim zaczniesz projekt logo albo identyfikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vtracer` · danaco-id-1241 · plik `SKILL.md`
