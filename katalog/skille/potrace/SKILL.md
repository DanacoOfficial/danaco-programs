---
name: potrace
description: "Wektoryzuje czarno-białą bitmapę gładkimi krzywymi Béziera (Potrace 1.16 z mkbitmap): logo jednokolorowe ze skanu lub PNG, znak z wariantu wygenerowanego modelem, podpis, pieczątka, rysunek kreskowy; wyjście SVG, PDF, EPS, DXF dla plotera i lasera, GeoJSON. Skrypt warstw daje logo wielokolorowe w dokładnych kolorach z księgi znaku. Używaj zawsze, gdy trzeba zamienić raster logo lub znaku na czysty wektor o małej liczbie węzłów, wyczyścić skan z plamek albo przygotować kształt do cięcia, także gdy użytkownik nie wymienia potrace. Kolorowe ilustracje i gradienty: vtracer; linia środkowa szkicu: autotrace."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/usr/bin/potrace, /usr/bin/mkbitmap); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0593
  program: potrace
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.16"
---

# potrace — bitmapa czarno-biała do wektora

`potrace` dzieli bitmapę na „tusz” i tło, śledzi kontury i zamienia je na krzywe Béziera
z wykrywaniem narożników. Wynik ma mało węzłów, skaluje się bez strat i da się dopracować
w Inkscape. `mkbitmap` z tego samego pakietu przygotowuje skan: wyrównuje oświetlenie,
powiększa i proguje.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| logo lub znak w jednym kolorze, sygnet, piktogram, podpis, pieczątka | **potrace** |
| logo w 2–5 płaskich kolorach, kolory muszą być dokładnie z księgi znaku | **potrace** + `scripts/warstwy-kolorow.sh` |
| ilustracja wielobarwna, cieniowanie, wariant z modelu z wieloma tonami | `vtracer` (kolorowa wektoryzacja z klastrowaniem) |
| szkic, rysunek techniczny — jedna kreska zamiast obrysu (ploter piszący, grawer) | `autotrace -centerline` |
| zdjęcie, gradient | zostaw raster (`vips`, `magick`) — wektoryzacja zrobi z niego plamy |
| ręczne poprawki węzłów, łączenie z napisem | `inkscape` |
| optymalizacja SVG na stronę | `svgo` |

W ścieżce pracy nad logo potrace jest drugim krokiem: wariant rastrowy (z modelu `sd-cpp`
albo szkic klienta) → **potrace / vtracer** → dopracowanie w `inkscape` → logotyp słowny
z prawdziwego kroju (`hb-view`, `fonttools`) → paleta i kontrast (`pastel`, `apca-kontrast`).

## Najważniejsze opcje

`potrace [OPCJE] plik.pbm|pgm|ppm|bmp -o wynik`

| Opcja | Znaczenie |
|---|---|
| `-s`, `-b pdf`, `-b pdfpage -P a4`, `-e`, `-b dxf`, `-b geojson` | format: SVG, PDF, PDF na stronie A4, EPS, DXF, GeoJSON |
| `-k N` | próg czerni dla PGM/PPM (domyślnie 0,5) — progowanie bez pliku pośredniego |
| `-t N` | usuń plamki do N pikseli powierzchni (domyślnie 2) |
| `-a N` | narożniki: 0 = wielokąty, 1 = domyślnie, 1,3334 = same łuki |
| `-O N` | tolerancja łączenia krzywych (domyślnie 0,2; więcej = mniej węzłów) |
| `-C #rrggbb`, `--fillcolor`, `--opaque` | kolor kształtów i wypełnienie „dziur” |
| `--tight`, `-W`, `-H`, `-r DPI` | przycięcie do kształtu, wymiary fizyczne |
| `--group`, `--flat` | SVG: każdy kształt w osobnej grupie / całość jedną ścieżką |
| `-i` | odwrócenie (jasny znak na ciemnym tle) |

`mkbitmap plik.pgm -o wynik.pbm` — domyślnie `-f 4 -s 2 -3 -t 0.45`; przy skanach i zdjęciach
telefonem zacznij od `-f 32 -b 1 -s 1`. `-x` wyłącza **wszystkie** domyślne opcje.

## Przepisy

Dane wejściowe przepisy tworzą same przez `magick`.

### 1. Logo jednokolorowe z PNG do SVG

PNG i JPG nie są czytane — najpierw próg do PBM. `--tight` zdejmuje biały margines,
`-t` usuwa kurz, który inaczej staje się osobnymi ścieżkami.

```bash przepis
magick -size 400x200 xc:white -fill black -draw "circle 100,100 100,30" \
  -draw "rectangle 200,50 360,150" -fill white -draw "circle 280,100 280,80" \
  -fill black -draw "rectangle 380,10 381,11" logo.png
magick logo.png -threshold 50% logo.pbm
potrace logo.pbm -s --tight -t 10 --flat -o logo.svg
echo "ścieżek: $(grep -c '<path' logo.svg)"
# oczekiwane: ścieżek: 1
```

Bez `-t 10` dwupikselowa plamka w rogu zostaje osobnym kształtem; bez `--flat` każdy kształt
dostaje własną ścieżkę (`--group` ułatwia potem edycję w Inkscape).

### 2. Logo w dokładnych kolorach marki — warstwy

vtracer przybliża kolory z pikseli (a tło zapisuje jako kolejną ścieżkę); skrypt robi maskę dla
każdego koloru z księgi znaku i wektoryzuje ją z `-C`, więc w SVG są dokładnie te wartości.

```bash przepis
magick -size 400x200 xc:white -fill '#1d4ed8' -draw "circle 100,100 100,30" \
  -fill '#f59e0b' -draw "rectangle 200,50 360,150" kolor.png
"$SKILL_DIR/scripts/warstwy-kolorow.sh" kolor.png logo-warstwy.svg '#1d4ed8' '#f59e0b'
grep -o 'fill="#[0-9a-f]*"' logo-warstwy.svg | sort -u | tr '\n' ' '
# oczekiwane: logo-warstwy.svg: 2 warstw kolorów
# oczekiwane: fill="#1d4ed8" fill="#f59e0b"
```

`FUZZ=20%` przy źródle JPG z artefaktami albo wariancie z modelu (kolory „pływają” o kilka
jednostek); `TURD=30` przy szumie.

### 3. Skan z cieniem: mkbitmap zamiast stałego progu

Stały próg zalewa ciemną część skanu czernią (setki ścieżek); filtr górnoprzepustowy `mkbitmap`
wyrównuje oświetlenie.

```bash przepis
magick -size 600x200 xc:white -stroke black -strokewidth 10 -draw "line 50,40 550,40" \
  -draw "line 50,100 550,100" -draw "line 50,160 550,160" \
  \( -size 200x600 gradient:white-gray20 -rotate 90 \) -compose multiply -composite cien.pgm
potrace cien.pgm -s --group -o prog.svg
mkbitmap -f 32 -s 1 cien.pgm -o cien.pbm
potrace cien.pbm -s --group -o mk.svg
echo "stały próg: $(grep -c '<path' prog.svg), mkbitmap: $(grep -c '<path' mk.svg)"
# oczekiwane: stały próg: 1, mkbitmap: 3
```

Trzy kreski na tle ciemniejącym w prawo: stały próg skleja je z tłem w jedną plamę, `mkbitmap`
odzyskuje trzy osobne kształty. Filtr `-f` działa na detale cieńsze niż jego promień — duże
pełne płaszczyzny (gruby sygnet) wektoryzuj ze zwykłym progiem `-k`.

### 4. Kolor, PDF i DXF do produkcji

```bash przepis
magick -size 300x300 xc:white -fill black -draw "circle 150,150 150,40" znak.png
magick znak.png -threshold 50% znak.pbm
potrace znak.pbm -s -C '#0f766e' -o znak.svg
potrace znak.pbm -b pdf -o znak.pdf
potrace znak.pbm -b dxf -o znak.dxf
grep -o 'fill="#0f766e"' znak.svg; head -c 5 znak.pdf; echo; grep -c POLYLINE znak.dxf
# oczekiwane: fill="#0f766e"
# oczekiwane: %PDF-
```

DXF ma jednostkę piksela — skaluj w programie maszyny albo `-x`. Do druku podawaj `-r` równe
rozdzielczości skanu albo `-W 40mm`, bo domyślnie 1 piksel = 1 pt.

### 5. Kontrola: render i porównanie z oryginałem

Potrace zapisuje wymiary w punktach (`width="400pt"`), więc render bez `-w` jest 1,33 raza
większy. Renderuj w rozmiarze oryginału i porównaj liczbę różnych pikseli.

```bash przepis
magick -size 400x200 xc:white -fill black -draw "circle 100,100 100,30" -draw "rectangle 200,50 360,150" ref.png
magick ref.png -threshold 50% ref.pbm
potrace ref.pbm -s -o ref.svg
rsvg-convert -w 400 -h 200 -b white ref.svg -o render.png
roznica=$(magick compare -metric AE -fuzz 25% ref.png render.png null: 2>&1 | cut -d' ' -f1 || true)
awk -v r="$roznica" 'BEGIN { printf "różnica: %.2f%%\n", r / 80000 * 100; exit !(r / 80000 < 0.01) }'
# oczekiwane: różnica:
```

Różnica poniżej 1% to wygładzenie krawędzi; kilka procent oznacza zgubione elementy albo zalane
tło — wróć do progu (`-k`, `mkbitmap`).

## Pułapki

- `file format not recognized` — podano PNG/JPG; konwersja `magick plik.png -threshold 50% plik.pbm`
  albo `vips copy plik.png plik.pgm` i próg `-k`.
- Kolorowe PNG z przezroczystością: `-alpha remove` przed progiem, inaczej przezroczyste tło staje
  się czarne.
- Za duże `-t` zjada kropki nad „i” i przecinki; dobierz mniejsze niż najmniejszy zamierzony detal.
- Ciemne tło z jasnym znakiem daje prostokąt z dziurami — dodaj `-i`.
- Zaokrąglone narożniki liter i geometrycznych sygnetów: `-a 0.5`; organiczne kształty: `-a 1.2`.
- Wynik potrace ma `transform` i współrzędne względne — przed edycją ręczną albo animacją przepuść
  przez `inkscape` (Ścieżka → Połącz, „Zastosuj transformację”) lub `svgo`.
- Wektoryzacja cudzego logo nie zmienia praw do znaku.

## Pliki paczki

- `scripts/warstwy-kolorow.sh` — logo wielokolorowe w dokładnych kolorach marki (przepis 2);
  użyj, gdy kolory są znane i płaskie.
- `references/opcje-i-przepisy.md` — pełna lista opcji, charakter krzywych w liczbach, formaty
  wyjścia, linia środkowa, wsady i wydajność; sięgnij przy nietypowym źródle albo formacie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `potrace` · danaco-id-0593 · plik `SKILL.md`
