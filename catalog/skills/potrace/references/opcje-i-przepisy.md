---
skill: potrace
danaco-id: danaco-id-0593
program: potrace
plik: references/opcje-i-przepisy.md
temat: "Pełne opcje potrace i mkbitmap, charakter krzywych, formaty wyjścia, linia środkowa, wsady, wydajność, błędy"
---

# potrace — opcje i przepisy rozszerzone

Kiedy czytać ten plik: gdy przepisy z `SKILL.md` nie wystarczają — skan z życia (cień, szum,
plamki), dobór charakteru krzywych i rozmiaru pliku, wymiary fizyczne, formaty PDF/EPS/DXF/GeoJSON,
grafika do GIMP-a, linia środkowa zamiast obrysu, wsad wielu plików albo diagnoza błędu.
Liczby pochodzą z prób na serwerze z 29.09.2026 (symulowany skan napisu 2050×560 z szumem,
cieniem i plamkami).

## Spis treści

1. Pełna lista opcji
2. Charakter krzywych i rozmiar pliku
3. Wymiary fizyczne, przycięcie, obrót
4. PDF, EPS, DXF, GeoJSON
5. Kolor, grupy, odwrócenie, podgląd
6. Linia środkowa i wsad
7. Wydajność
8. Typowe błędy

W przykładach `skan-plamki.pgm` to taki skan z trzema plamkami, `cien.pgm` — ten sam napis
z mocnym cieniem po prawej, `tablica.pgm` — negatyw.

## 1. Pełna lista opcji
`potrace [OPCJE] plik.pbm|pgm|ppm|bmp -o wynik`

| Opcja | Znaczenie |
|---|---|
| `-s` / `-b svg`, `-b pdf`, `-b pdfpage -P a4`, `-e` (EPS, domyślny), `-p` (PS), `-b dxf`, `-b geojson`, `-g` (PGM), `-b gimppath`, `-b xfig` | format wyjścia |
| `-k, --blacklevel N` | próg czerni dla PGM/PPM (domyślnie 0,5) — pozwala pominąć osobne progowanie |
| `-i, --invert` | odwróć bitmapę (jasny tusz na ciemnym tle) |
| `-t, --turdsize N` | usuń plamki do N pikseli powierzchni (domyślnie 2) |
| `-a, --alphamax N` | próg narożników: 0 = same narożniki (wielokąty), 1 = domyślnie, 1,3334 = brak narożników |
| `-O, --opttolerance N` | tolerancja łączenia krzywych (domyślnie 0,2; więcej = mniejszy plik, mniej wierności) |
| `-n, --longcurve` | **wyłącz** optymalizację krzywych (większy plik) |
| `-u, --unit N` | kwantyzacja współrzędnych do 1/N piksela (domyślnie 10) |
| `-z, --turnpolicy P` | rozstrzyganie niejednoznacznych pikseli (`black`, `white`, `left`, `right`, `minority`, `majority`, `random`) |
| `-W`, `-H`, `-r DPI`, `-x SKALA`, `-S`, `-A KĄT`, `-M/-L/-R/-T/-B MARGINES`, `--tight`, `-P ROZMIAR` | wymiary, rozdzielczość, obrót, marginesy, strona (jednostki `in`, `cm`, `mm`, `pt`) |
| `-C #rrggbb`, `--fillcolor #rrggbb`, `--opaque` | kolor kształtów, kolor wypełnienia „dziur”, nieprzezroczyste białe kształty |
| `--group`, `--flat` | SVG: grupy powiązanych ścieżek / cały obraz jako jedna ścieżka |
| `-c`, `-2`, `-3`, `-q` | PS/EPS/PDF: bez kompresji, poziom 2/3, bez optymalizacji rozmiaru |
| `-G GAMMA` | PGM: gamma wygładzania |
| `--progress` | pasek postępu |

`mkbitmap [OPCJE] plik.pgm -o wynik.pbm` — domyślnie `-f 4 -s 2 -3 -t 0.45`:
`-f N` filtr górnoprzepustowy (wyrównuje oświetlenie), `-n` bez filtra, `-b N` rozmycie (odszumianie),
`-s N` powiększenie całkowite, `-1`/`-3` interpolacja liniowa/sześcienna, `-t N` próg, `-g` wynik
w szarości, `-i` odwrócenie, **`-x` wyłącza wszystkie domyślne opcje** (nie oznacza „skali 1:1”).


## 2. Charakter krzywych i rozmiar pliku

| Wywołanie (na `skan-plamki.pgm -t 30`) | Rozmiar SVG |
|---|---|
| `-a 0` (same narożniki, wielokąty) | 7155 B |
| `-a 1` (domyślnie) | 4794 B |
| `-a 1.33` (bez narożników) | 4910 B |
| `-O 1` (mocniejsze łączenie krzywych) | 3515 B |
| `-n` (bez optymalizacji krzywych) | 10 611 B |
| `-u 1` / `-u 100` (kwantyzacja do 1 / 0,01 piksela) | 3863 B / 5805 B |

Litery i geometryczne logo: `-a 0.5`–`1`; kształty organiczne: `-a 1`–`1.33`; do dalszej edycji
w Inkscape mniej węzłów (`-O 0.5`–`1`) bywa wygodniejsze niż maksymalna wierność.
`-z` (turnpolicy: `minority` domyślnie, `black`, `white`, `majority`) rozstrzyga tylko niejednoznaczne
styki pikseli po przekątnej — na tym skanie wszystkie warianty dały identyczne 4794 B; ma znaczenie przy
bardzo cienkich liniach i siatkach pikseli (np. wektoryzacja grafiki pixel-art).

## 3. Wymiary fizyczne, przycięcie, obrót

```bash
potrace skan-plamki.pgm -s -t 30 -o bez.svg        # width="2050pt" height="560pt" (1 piksel = 1 pt)
potrace skan-plamki.pgm -s -t 30 --tight -o t.svg  # width="1895.707306pt" height="427.844379pt" — bez białego marginesu
potrace skan-plamki.pgm -s -t 30 -W 12cm -o w.svg  # width="340.157480pt" (12 cm)
potrace skan-plamki.pgm -s -t 30 -r 300 -o r.svg   # width="492pt" — skan 300 dpi w rzeczywistym rozmiarze
potrace skan-plamki.pgm -s -t 30 -A 90 -o o.svg    # width="560pt" height="2050pt"
```

Do druku i plotera podawaj `-r` równe rozdzielczości skanu albo `-W`/`-H` z jednostką.

## 4. PDF, EPS, DXF, GeoJSON

```bash
potrace skan-plamki.pgm -t 30 -b pdf -o w.pdf                # strona dopasowana: 2050 x 560 pts
potrace skan-plamki.pgm -t 30 -b pdfpage -P a4 -o w-a4.pdf   # strona A4: 595 x 842 pts, grafika wyśrodkowana
potrace skan-plamki.pgm -t 30 -e -o w.eps                    # EPS dla starszych programów DTP
```

`pdfinfo` potwierdził rozmiary stron. PDF z potrace wstawia się do Scribusa, Typsta i LaTeX-a jako
grafikę wektorową.

### DXF dla plotera i lasera, GeoJSON dla map

```bash
potrace skan-plamki.pgm -t 30 -b dxf -o w.dxf
grep -oE '^(LINE|SPLINE|LWPOLYLINE|POLYLINE)$' w.dxf | sort | uniq -c    # 12 POLYLINE
potrace skan-plamki.pgm -t 30 -b geojson -o w.geojson
jq -c '{typ: .type, obiektow: (.features|length)}' w.geojson             # {"typ":"FeatureCollection","obiektow":8}
```

DXF zawiera zamknięte polilinie (jednostka: piksel — skaluj w programie maszyny albo przez `-x`).
GeoJSON (wielokąty) przydaje się do nanoszenia kształtów na mapę lub dalszej analizy w QGIS.

## 5. Kolor, grupy, odwrócenie, podgląd

```bash
potrace skan-plamki.pgm -s -t 30 -C '#6c5ce7' --fillcolor '#fff3b0' --opaque -o kol.svg
grep -oE 'fill="[^"]*"' kol.svg | sort | uniq -c        # 9 × #6c5ce7, 4 × #fff3b0 (środki liter)
potrace skan-plamki.pgm -s -t 30 --group -o g.svg       # 9 <g>, 8 <path> — każdy kształt osobno
potrace skan-plamki.pgm -s -t 30 --flat -o f.svg        # 1 <path> — cały obraz jedną ścieżką
```

`--group` ułatwia edycję pojedynczych liter w Inkscape; `--flat` daje najprostszy plik do ikon i CSS.

### Jasny tusz na ciemnym tle (tablica, negatyw)

```bash
vips invert skan-plamki.pgm tablica.pgm
potrace tablica.pgm -s -t 30 -o zle.svg        # 4868 B — śledzi ciemne tło: prostokąt z otworami w miejscu liter
potrace tablica.pgm -s -t 30 -i -o ok.svg      # 4794 B — jak w zwykłym przypadku
```

### Podgląd antyaliasowany i ścieżka dla GIMP-a

```bash
potrace skan-plamki.pgm -t 30 -g -G 2.2 -x 0.5 -o podglad.pgm   # 1025x280 — raster wygładzony z wektora
potrace skan-plamki.pgm -t 30 -b gimppath -o sciezka.gimppath    # import jako ścieżka w GIMP
```

## 6. Linia środkowa i wsad

```bash
magick -size 300x150 xc:white -stroke black -strokewidth 3 -fill none -draw "path 'M 20,120 Q 150,10 280,120'" linia.png
magick linia.png -threshold 50% linia.pbm
potrace linia.pbm -s -o linia-potrace.svg                                  # 761 B: fill="#000000" — obrys kreski
autotrace -centerline -output-format svg -output-file linia-autotrace.svg linia.pbm   # 251 B: stroke, fill:none
```

Do plotera piszącego/grawerki (jedna ścieżka narzędzia wzdłuż kreski) potrzebna jest linia środkowa;
potrace zawsze daje zamknięte obrysy (dwie krawędzie kreski).


```bash
mkdir -p wsad && cp skan-plamki.pgm wsad/a.pgm && cp tablica.pgm wsad/b.pgm
fd -e pgm . wsad -x potrace {} -s -t 30 -o {.}.svg
ls wsad        # a.pgm a.svg b.pgm b.svg
fd -e png . zrodla -x sh -c 'vips copy "$1" "${1%.png}.pgm" && potrace "${1%.png}.pgm" -s -t 30 --tight -o "${1%.png}.svg"' _ {}
```

`fd -x` uruchamia przebiegi równolegle; ustawienia (`-t`, `-a`, `-k`) dobierz najpierw na 2–3
reprezentatywnych plikach, potem puść całość i obejrzyj kilka wyników losowo. Sprawdzone: z dwóch PNG
powstały `x1.svg` i `x2.svg`; PNG 16-bitowy (z ImageMagick) daje PGM 16-bitowy (`ushort`, `grey16`),
który potrace czyta bez konwersji. Pliki PGM usuń po wsadzie — to tylko półprodukt.

## 7. Wydajność

| Pomiar (bitmapa 6150×7280 = 45 Mpx) | Czas | Pamięć |
|---|---|---|
| `potrace duzy.pgm -s -t 30` (progowanie `-k` wbudowane) | 0,19 s | 37 MB |
| `mkbitmap -f 32 -b 1` (wynik 12 300×14 560) | 1,91 s | 176 MB |
| `potrace` na wyniku `mkbitmap` (180 Mpx) | 0,27 s | 93 MB |
| `magick duzy.pgm -threshold 50% duzy.pbm` | 3,58 s | 408 MB |

- Samo śledzenie jest bardzo szybkie; czas i pamięć zjada przygotowanie bitmapy. Jeśli wystarcza próg,
  podawaj PGM prosto do potrace (`-k`) zamiast progować w ImageMagick.
- `mkbitmap` powiększa domyślnie 2× — przy dużych skanach dodaj `-s 1`, jeśli jakość krawędzi wystarcza.
- Rozmiar wyniku rośnie z liczbą plamek i szczegółów: `-t`, `-O`, `-u` to trzy dźwignie rozmiaru SVG.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `file format not recognized. Possible input file formats are: pnm (pbm, pgm, ppm), bmp.` | PNG/JPG/WebP na wejściu | `vips copy plik.png plik.pgm` lub `magick … plik.pbm` |
| połowa obrazu zalana czernią, setki ścieżek | nierówne oświetlenie, stały próg | `mkbitmap -f 32 -b 1` (przepis 3) |
| setki drobnych ścieżek, duży SVG | szum i kurz | `-t 10`–`50`, `mkbitmap -b 1` |
| zniknęły kropki nad „i” | zbyt duży `-t` | zmniejsz próg `-t` |
| zaokrąglone narożniki liter | `-a` za duże | `-a 0.5` |
| wynik to obrys tła (prostokąt z „dziurami”) | jasny tusz na ciemnym tle | `-i` |
| kreska rysunku jako podwójna linia | potrace śledzi obie krawędzie | `autotrace -centerline` |
| kolory zniknęły | potrace pracuje na jednym kolorze | vtracer lub warstwy z `-C` |
| rozmiar druku nie zgadza się | domyślnie 72 dpi (1 piksel = 1 pt) | `-r DPI_SKANU` albo `-W`/`-H` |
| białe marginesy w SVG | domyślnie zachowany cały obszar bitmapy | `--tight` |
| `mkbitmap -x` dał dziwny wynik | `-x` wyłącza wszystkie domyślne opcje (także filtr i próg) | podaj jawnie `-s`, `-t`, `-f` |
| `--longcurve` powiększył plik | `-n` wyłącza optymalizację krzywych | pomiń; mniejszy plik daje `-O` |
---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `potrace` · danaco-id-0593 · plik `references/opcje-i-przepisy.md`
