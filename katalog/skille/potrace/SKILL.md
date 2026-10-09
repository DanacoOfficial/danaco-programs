---
name: potrace
description: "Potrace 1.16 (z mkbitmap) — wektoryzacja czarno-białej bitmapy gładkimi krzywymi Béziera: logo ze skanu lub zrzutu, podpis odręczny, rysunek kreskowy, pieczątka, tekst ze starego druku; wyjście SVG, PDF (także strona A4), EPS/PS, DXF (ploter, laser, CNC), GeoJSON, PGM, ścieżka GIMP. Czyta tylko PBM/PGM/PPM/BMP (PGM progowany opcją -k); mkbitmap wyrównuje nierówne oświetlenie skanu. Użyj, gdy pada „zwektoryzuj logo z PNG”, „podpis ze skanu do SVG”, „rysunek do DXF dla lasera/plotera”, „wyczyść skan z plamek przed wektoryzacją”, „logo w kolorze firmowym jako SVG”. Logo wielokolorowe → vtracer (python-druk); linie środkowe szkicu (jedna kreska zamiast obrysu) → autotrace -centerline; zdjęcia → zostaw raster (vips)."
---

# potrace — bitmapa czarno-biała → wektor

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`potrace` dzieli bitmapę na obszary „tuszu” i tła, śledzi ich kontury i zamienia je na gładkie krzywe
Béziera z wykrywaniem narożników. Wynik skaluje się bez utraty jakości i da się edytować w Inkscape.
Towarzyszący `mkbitmap` przygotowuje bitmapę ze skanu w odcieniach szarości: filtr górnoprzepustowy
usuwa nierówne oświetlenie, powiększa obraz i proguje go.

Kiedy sięgać:
- logo lub znak graficzny dostępny tylko jako raster (PNG, JPG, zrzut ekranu, skan);
- podpis, pieczątka, rysunek kreskowy, piktogram do dokumentów i druku;
- kształty dla plotera tnącego, lasera, frezarki (DXF) albo map (GeoJSON);
- tekst lub ornamenty ze starych druków jako grafika wektorowa.

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Uwagi (sprawdzone 29.09.2026) |
|---|---|---|
| logo wielokolorowe | `vtracer` 0.6.15 w `python-druk` (przepis 13) | z dwukolorowego PNG dał SVG z trzema wypełnieniami (dwa kolory + tło) |
| szkic linii, rysunek techniczny — jedna kreska zamiast obrysu | `autotrace -centerline` (AutoTrace 0.31.10) | łuk o grubości 3 px: potrace 761 B wypełniony obrys, autotrace 251 B `stroke`, `fill:none` |
| zdjęcia, gradienty, cienie | raster: `vips` (WebP/AVIF) | wektoryzacja tylko uprości obraz do plam |
| ręczna poprawka węzłów | `inkscape` | po automacie |
| optymalizacja SVG na stronę | `svgo` 4.1.0 | ok. 6% mniej na wyniku potrace |
| render SVG do kontroli | `rsvg-convert`, `resvg` | przepis 11 |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenia | `/usr/bin/potrace`, `/usr/bin/mkbitmap` (pakiet systemowy `potrace`) |
| Wersja | `potrace --version` → `potrace 1.16 … Library version: potracelib 1.16`, domyślna jednostka: cale |
| Wejście | tylko `pnm` (`pbm`, `pgm`, `ppm`) i `bmp` — PNG/JPG trzeba przekonwertować |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, `"polecenie": "potrace"`; `kiedy_NIE_uzywac`: logo kolorowe → vtracer, linie środkowe → autotrace |
| Wywołanie z rejestru | `magick logo.png -threshold 50% logo.pbm && potrace logo.pbm -s --tight -o logo.svg` |
| Narzędzia obok | `vtracer` (`python-druk -c "import vtracer"`), `/danaco-nexus/danaco-programs/bin/autotrace`, `/usr/bin/magick`, `vips`, `/danaco-nexus/danaco-programs/kod/node/bin/svgo`, `/usr/bin/rsvg-convert`, `/danaco-nexus/danaco-programs/bin/inkscape` |

## 3. Pliki tymczasowe i cache

`potrace` i `mkbitmap` czytają wejście i zapisują tylko wskazany plik (`-o`) — nie mają cache ani
plików tymczasowych. Bitmapy pośrednie (PGM/PBM) bywają duże: PGM 2050×560 ma 1,1 MB, a `mkbitmap`
domyślnie powiększa obraz 2× (4× więcej pikseli), więc przy skanach A4 w 600 dpi pośrednie pliki mają
dziesiątki–setki MB. Trzymaj je w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (czyszczony po 2 dniach),
a w projekcie zostawiaj tylko źródło i wynik SVG/PDF/DXF.

## 4. Przegląd opcji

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

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Katalog prób: `P="$TMPDIR/potrace-proba"; mkdir -p "$P"; cd "$P"`. Materiał testowy — symulowany skan
napisu z nierównym oświetleniem, szumem i plamkami:

```bash
vips text napis.v "Danaco" --font "Serif Bold 120" --dpi 300
vips invert napis.v odwr.v && vips embed odwr.v tlo.v 100 100 2050 560 --extend white
vips xyz xyz.v 2050 560 && vips extract_band xyz.v x.v 0 && vips linear x.v gr.v 0.04 0
vips subtract tlo.v gr.v s1.v && vips gaussnoise szum.v 2050 560 --sigma 18 --mean 0
vips add s1.v szum.v s2.v && vips cast s2.v s3.v uchar && vips gaussblur s3.v skan.v 1.2 && vips copy skan.v skan.png
magick skan.png -fill black -draw "circle 1900,60 1902,62" -draw "circle 1800,500 1801,501" -draw "circle 60,480 63,483" skan-plamki.png
magick skan-plamki.png skan-plamki.pgm
```

### Przepis 1. Wejście: PNG nie, PGM tak

```bash
potrace skan.png -s -o x.svg
# potrace: skan.png: file format not recognized
# Possible input file formats are: pnm (pbm, pgm, ppm), bmp.
potrace skan-plamki.pgm -s -o a.svg          # 0,00 s, 4889 B, 9 ścieżek (6 liter + 3 plamki)
magick skan-plamki.png -threshold 50% skan-50.pbm && potrace skan-50.pbm -s -o b.svg   # identycznie: 4889 B
vips copy skan.png skan.pgm                  # szybka konwersja PNG → PGM przez vips
```

PGM progowany opcją `-k` (domyślnie 0,5) daje ten sam wynik co `magick -threshold 50%`, bez pliku
pośredniego PBM. Kolorowe PNG najpierw do szarości (`vips colourspace … b-w` albo `magick -colorspace Gray`).

### Przepis 2. Plamki i kurz: `--turdsize`

```bash
potrace skan-plamki.pgm -s -o a.svg          # -t 2 (domyślnie): 9 ścieżek
potrace skan-plamki.pgm -s -t 30 -o d30.svg  # 8 ścieżek, 4794 B — drobne plamki usunięte
```

`-t` usuwa obszary do podanej liczby pikseli **powierzchni** (plamka o promieniu 3 px to ok. 30 px).
Dobierz próg mniejszy niż najmniejszy zamierzony element (kropka nad „i”, przecinek).

### Przepis 3. Nierówne oświetlenie skanu: `mkbitmap`

```bash
vips linear x.v gr2.v 0.09 0 && vips subtract tlo.v gr2.v c1.v && vips add c1.v szum.v c2.v && vips cast c2.v c3.v uchar && vips copy c3.v cien.pgm
potrace cien.pgm -s -t 30 -o cien-prog.svg            # 227 072 B, 111 ścieżek — prawa, ciemna strona zalana czernią
mkbitmap -f 32 -b 1 cien.pgm -o cien-mk.pbm           # filtr górnoprzepustowy + rozmycie, obraz powiększony 2×
potrace cien-mk.pbm -s -t 30 -o cien-mk.svg           # 14 025 B, 27 ścieżek — czytelny napis
```

Porównanie wyrenderowanych wyników potwierdziło: zwykły próg zniszczył prawą połowę napisu, `mkbitmap`
ją odtworzył. Domyślny `mkbitmap` (`-f 4`) na zaszumionym skanie wzmacniał szum (19 575 B, 21 ścieżek) —
przy zdjęciach telefonem i skanach z cieniem zaczynaj od `-f 16`–`32` i `-b 1`, a `-s 1`, jeśli nie
potrzebujesz powiększenia.

### Przepis 4. Charakter krzywych: `-a`, `-O`, `-n`, `-u`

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

### Przepis 5. Wymiary fizyczne, przycięcie, obrót

```bash
potrace skan-plamki.pgm -s -t 30 -o bez.svg        # width="2050pt" height="560pt" (1 piksel = 1 pt)
potrace skan-plamki.pgm -s -t 30 --tight -o t.svg  # width="1895.707306pt" height="427.844379pt" — bez białego marginesu
potrace skan-plamki.pgm -s -t 30 -W 12cm -o w.svg  # width="340.157480pt" (12 cm)
potrace skan-plamki.pgm -s -t 30 -r 300 -o r.svg   # width="492pt" — skan 300 dpi w rzeczywistym rozmiarze
potrace skan-plamki.pgm -s -t 30 -A 90 -o o.svg    # width="560pt" height="2050pt"
```

Do druku i plotera podawaj `-r` równe rozdzielczości skanu albo `-W`/`-H` z jednostką.

### Przepis 6. PDF i EPS do druku

```bash
potrace skan-plamki.pgm -t 30 -b pdf -o w.pdf                # strona dopasowana: 2050 x 560 pts
potrace skan-plamki.pgm -t 30 -b pdfpage -P a4 -o w-a4.pdf   # strona A4: 595 x 842 pts, grafika wyśrodkowana
potrace skan-plamki.pgm -t 30 -e -o w.eps                    # EPS dla starszych programów DTP
```

`pdfinfo` potwierdził rozmiary stron. PDF z potrace wstawia się do Scribusa, Typsta i LaTeX-a jako
grafikę wektorową.

### Przepis 7. DXF dla plotera i lasera, GeoJSON dla map

```bash
potrace skan-plamki.pgm -t 30 -b dxf -o w.dxf
grep -oE '^(LINE|SPLINE|LWPOLYLINE|POLYLINE)$' w.dxf | sort | uniq -c    # 12 POLYLINE
potrace skan-plamki.pgm -t 30 -b geojson -o w.geojson
jq -c '{typ: .type, obiektow: (.features|length)}' w.geojson             # {"typ":"FeatureCollection","obiektow":8}
```

DXF zawiera zamknięte polilinie (jednostka: piksel — skaluj w programie maszyny albo przez `-x`).
GeoJSON (wielokąty) przydaje się do nanoszenia kształtów na mapę lub dalszej analizy w QGIS.

### Przepis 8. Kolor firmowy, wypełnienie dziur, grupowanie

```bash
potrace skan-plamki.pgm -s -t 30 -C '#6c5ce7' --fillcolor '#fff3b0' --opaque -o kol.svg
grep -oE 'fill="[^"]*"' kol.svg | sort | uniq -c        # 9 × #6c5ce7, 4 × #fff3b0 (środki liter)
potrace skan-plamki.pgm -s -t 30 --group -o g.svg       # 9 <g>, 8 <path> — każdy kształt osobno
potrace skan-plamki.pgm -s -t 30 --flat -o f.svg        # 1 <path> — cały obraz jedną ścieżką
```

`--group` ułatwia edycję pojedynczych liter w Inkscape; `--flat` daje najprostszy plik do ikon i CSS.

### Przepis 9. Jasny tusz na ciemnym tle (tablica, negatyw)

```bash
vips invert skan-plamki.pgm tablica.pgm
potrace tablica.pgm -s -t 30 -o zle.svg        # 4868 B — śledzi ciemne tło: prostokąt z otworami w miejscu liter
potrace tablica.pgm -s -t 30 -i -o ok.svg      # 4794 B — jak w zwykłym przypadku
```

### Przepis 10. Podgląd antyaliasowany i ścieżka dla GIMP-a

```bash
potrace skan-plamki.pgm -t 30 -g -G 2.2 -x 0.5 -o podglad.pgm   # 1025x280 — raster wygładzony z wektora
potrace skan-plamki.pgm -t 30 -b gimppath -o sciezka.gimppath    # import jako ścieżka w GIMP
```

### Przepis 11. Kontrola jakości: render i porównanie z oryginałem

```bash
rsvg-convert -w 2050 -h 560 -b white d30.svg -o render.png
magick skan-50.pbm ref.png
magick compare -metric AE ref.png render.png roznica.png          # 10713 (0,93% pikseli)
magick compare -metric AE -fuzz 10% ref.png render.png null:      # 6862 (0,60%)
```

Różnice skupiają się na krawędziach (wygładzenie). Nagły wzrost (kilka–kilkanaście procent) oznacza
zgubione elementy albo zalane tło — wróć do progowania (przepisy 2–3). `roznica.png` pokazuje miejsca.

### Przepis 12. Optymalizacja SVG na stronę

```bash
svgo d30.svg -o d30.min.svg      # Done in 13 ms! 4.682 KiB - 6.2% = 4.394 KiB
```

Wynik potrace jest już zwarty (współrzędne względne, kwantyzacja `-u 10`); większy zysk daje `-O 0.5`–`1`
lub `-u 1` na etapie wektoryzacji.

### Przepis 13. Logo w kilku kolorach: vtracer zamiast potrace

```bash
magick -size 400x200 xc:white -fill '#6c5ce7' -draw "circle 100,100 100,30" -fill '#e17055' -draw "rectangle 200,50 360,150" logo-kolor.png
python-druk -c "
import vtracer
vtracer.convert_image_to_svg_py('logo-kolor.png', 'logo-vtracer.svg', colormode='color', mode='spline', filter_speckle=4, color_precision=6)
"
grep -oE 'fill="#[0-9A-Fa-f]{6}"' logo-vtracer.svg | sort | uniq -c   # #6C5CE7, #E17055, #FEFEFE — 1527 B
```

Potrace wymaga ręcznego podziału na maski kolorów (`magick … -fill white -opaque KOLOR …`, osobny przebieg
z `-C` dla każdej warstwy, sklejenie ścieżek). Przy 2–4 płaskich kolorach vtracer robi to w jednym kroku.

### Przepis 14. Rysunek liniowy: linia środkowa zamiast obrysu

```bash
magick -size 300x150 xc:white -stroke black -strokewidth 3 -fill none -draw "path 'M 20,120 Q 150,10 280,120'" linia.png
magick linia.png -threshold 50% linia.pbm
potrace linia.pbm -s -o linia-potrace.svg                                  # 761 B: fill="#000000" — obrys kreski
autotrace -centerline -output-format svg -output-file linia-autotrace.svg linia.pbm   # 251 B: stroke, fill:none
```

Do plotera piszącego/grawerki (jedna ścieżka narzędzia wzdłuż kreski) potrzebna jest linia środkowa;
potrace zawsze daje zamknięte obrysy (dwie krawędzie kreski).

### Przepis 15. Logo w dokładnych kolorach marki: warstwy z masek (potrace + `-C`)

```bash
for kol in 6c5ce7 e17055; do
  magick logo-kolor.png -fuzz 10% -fill black -opaque "#$kol" -fill white +opaque black maska-$kol.pbm
  potrace maska-$kol.pbm -s -C "#$kol" -o warstwa-$kol.svg
done
/usr/bin/python3 - <<'PY'
import re
czesci = []
for kol in ["6c5ce7", "e17055"]:
    t = open(f"warstwa-{kol}.svg", encoding="utf-8").read()
    naglowek = re.search(r'<svg[^>]*>', t, re.S).group(0)
    czesci.append(re.search(r'<g transform.*?</g>', t, re.S).group(0))
open("logo-warstwy.svg", "w", encoding="utf-8").write(naglowek + "\n" + "\n".join(czesci) + "\n</svg>\n")
PY
grep -oE 'fill="#[0-9a-f]{6}"' logo-warstwy.svg | sort | uniq -c     # 1 × #6c5ce7, 1 × #e17055
rsvg-convert -w 400 logo-warstwy.svg -b white -o logo-warstwy.png    # koło i prostokąt w kolorach marki
```

W odróżnieniu od vtracera (który przybliża kolory z pikseli, tu `#6C5CE7`, `#E17055`, `#FEFEFE` tła)
każda warstwa dostaje **dokładny** kolor z księgi znaku, a tło nie staje się osobną ścieżką.
`-fuzz` dobierz do jakości źródła (JPG z artefaktami: 15–25%).

### Przepis 16. Wsad: seria znaków, ikon, pieczątek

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

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `vips` | szybka konwersja PNG/JPG → PGM, odwracanie, podgląd; 45 Mpx PGM przygotujesz w ułamku sekundy |
| `magick` | progowanie i maski kolorów (`-threshold`, `-opaque`), porównanie `compare` |
| `mkbitmap` | skany z cieniem (przepis 3) |
| `vtracer` (`python-druk`) | wektoryzacja kolorowa (przepis 13) |
| `autotrace` | linie środkowe (przepis 14) |
| `svgo` | optymalizacja SVG na stronę |
| `rsvg-convert`, `resvg` | render kontrolny, eksport PNG w dowolnym rozmiarze |
| `inkscape` | ręczna edycja węzłów, łączenie warstw kolorów |
| `fd` | wsad: `fd -e pgm -x potrace {} -s -t 30 -o {.}.svg` |
| `bramka` | nie dotyczy (to nie narzędzie do kodu) |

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

## 8. Typowe błędy: objaw → przyczyna → naprawa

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

## 9. Checklista

- [ ] Źródło w najwyższej dostępnej rozdzielczości; kolor → szarość; PNG → PGM.
- [ ] Próg: `-k` / `mkbitmap` przy cieniu; plamki: `-t`.
- [ ] Charakter krzywych: `-a` (narożniki), `-O` (uproszczenie).
- [ ] Wymiary: `--tight`, `-r`/`-W`/`-H`; format do celu (SVG web, PDF druk, DXF maszyna).
- [ ] Kolor marki `-C`, ewentualnie `--group` dla edycji.
- [ ] Kontrola: render `rsvg-convert` + `magick compare`, obejrzenie w powiększeniu.
- [ ] SVG na stronę przez `svgo`; pliki pośrednie w `$TMPDIR`.

## 10. Ścieżka nauki

1. **Podstawy (15 min).** Przepisy 1–2: formaty wejścia, próg, plamki.
2. **Skany z życia.** Przepis 3: `mkbitmap` i porównanie z prostym progiem; własne zdjęcie telefonem.
3. **Kształt i rozmiar.** Przepisy 4–5, 12: `-a`, `-O`, `-u`, `--tight`, `-r`, `svgo`.
4. **Formaty docelowe.** Przepisy 6–10: PDF/EPS, DXF/GeoJSON, kolory, grupy, odwrócenie, PGM, GIMP.
5. **Jakość.** Przepis 11: porównanie z oryginałem, progi akceptacji dla materiałów marki.
6. **Poza potrace.** Przepisy 13–14: vtracer (kolor), autotrace (linie środkowe); edycja w Inkscape
   i wsad `fd -x` dla serii znaków lub ikon.

## 11. Licencja

Potrace i mkbitmap — GPL 2 lub nowsza (`potrace --license`). Wynik wektoryzacji należy do właściciela
grafiki źródłowej — wektoryzacja cudzego logo nie zmienia praw do znaku.
