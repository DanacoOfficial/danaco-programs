---
name: autotrace
description: "Wektoryzuje bitmapę programem AutoTrace 0.31.10, a jego jedyna mocna strona to tryb linii środkowej (-centerline): szkic odręczny, podpis, rysunek kreskowy albo ścieżka dla plotera, grawera i wycinarki jako pojedyncze kreski zamiast obrysu obu krawędzi; zapis do SVG, EPS, PDF, DXF, PLT. Używaj zawsze, gdy pada: zwektoryzuj podpis, szkic do SVG, linia środkowa, ścieżka dla plotera lub lasera, DXF z rysunku, także gdy użytkownik nie wymienia autotrace. Logo i wypełnione kształty wektoryzuj vtracer (kolor) albo potrace (jeden kolor) — autotrace robi je gorzej."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0538
  program: autotrace
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.31.10"
---

# autotrace — linia środkowa szkicu i podpisu

AutoTrace dopasowuje krzywe Béziera do bitmapy w dwóch trybach. Tryb konturowy (domyślny) obrysowuje
obszary koloru — tu wygrywają z nim `vtracer` i `potrace`. Tryb `-centerline` prowadzi jedną ścieżkę
środkiem kreski; tego nie potrafi żaden inny wektoryzator na serwerze, a właśnie tego potrzebują podpis,
szkic kreskowy, ploter, grawer laserowy i wycinarka (narzędzie jedzie po linii, nie po obrysie).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `autotrace` (pakiet systemowy), `AutoTrace version 0.31.10.` |
| wejście | tylko PNG, BMP, PNM/PBM/PGM, TGA, GF — JPEG daje `Unsupported input format` i kod 1 |
| wyjście | `-output-format svg\|eps\|pdf\|dxf\|plt\|ai\|emf…` (`-list-output-formats`); bez `-output-file` na stdout |
| czas | dziesiątki milisekund na obraz 300×200 — parametry dobieraj próbami z podglądem |

## Kiedy autotrace, a kiedy sąsiad

| Zadanie | Program |
|---|---|
| podpis, szkic, rysunek kreskowy jako pojedyncze kreski | **autotrace -centerline** |
| ścieżka dla plotera, lasera, wycinarki (DXF, PLT) z rysunku liniowego | **autotrace -centerline** |
| logo, sygnet, ilustracja w kolorze | `vtracer` |
| znak jednokolorowy, najmniej węzłów, ostre narożniki | `potrace` |
| nowy znak od zera | ścieżka logo w paczce `inkscape` (koncepcja z modelu → wektor → logotyp z kroju) |
| uproszczenie istniejącego SVG | `svgo` |

Reguła: kreska → centerline; plama koloru → nie autotrace. Centerline na wypełnionym kształcie daje
zdegenerowany plik bez komunikatu błędu.

## Opcje, które mają znaczenie

| Opcja | Działanie |
|---|---|
| `-centerline` | jedna ścieżka środkiem kreski (`stroke`, `fill:none`) |
| `-preserve-width` | z centerline: zapisuje grubość kreski źródła |
| `-color-count N` | kwantyzacja palety przed śledzeniem; dla czarnego rysunku z wygładzonymi krawędziami `2` |
| `-background-color FFFFFF` | kolor tła pomijany (bez `#`) |
| `-despeckle-level N` (0–20) | usuwa plamki przed śledzeniem; przy rysunku liniowym zjada też kreski — lepsza mediana w `magick` (przepis 4) |
| `-corner-threshold KĄT` | próg wykrywania narożników (domyślnie 100); zmienia kształt, nie rozmiar pliku |
| `-filter-iterations N` | wygładzanie przed dopasowaniem (domyślnie 4); mniej = wierniej drżącej ręce |

## Przepisy

Rysunki testowe tworzy `scripts/generuj-rysunki.py` (`szkic.png` — trzy linie, `logo.png` — koło
i prostokąt, bez wygładzania krawędzi).

### 1. Szkic kreskowy do pojedynczych ścieżek

```bash przepis
python3 -I "$SKILL_DIR/scripts/generuj-rysunki.py"
autotrace -centerline -output-format svg -output-file linie.svg szkic.png
autotrace -output-format svg -output-file obrys.svg szkic.png
grep -o 'fill:none' linie.svg | head -1
echo "centerline $(stat -c %s linie.svg) B, obrys $(stat -c %s obrys.svg) B"
# oczekiwane: fill:none
# oczekiwane: centerline
```

Obrys tej samej kreski jest kilkadziesiąt razy większy i ma dwie krawędzie zamiast jednej linii —
ploter pojechałby dwa razy.

### 2. Podpis z wygładzonymi krawędziami

```bash przepis
magick -size 300x120 xc:white -stroke black -strokewidth 5 -fill none \
  -draw "bezier 20,100 80,10 160,110 280,30" podpis.png
autotrace -centerline -color-count 2 -background-color FFFFFF -output-format svg -output-file podpis.svg podpis.png
grep -c '<path' podpis.svg
grep -o 'stroke:#[0-9a-f]*' podpis.svg
# oczekiwane: 1
# oczekiwane: stroke:#090909
```

Bez `-color-count 2 -background-color FFFFFF` szare piksele krawędzi stają się osobnymi ścieżkami.
Kolor kreski ustaw potem w `inkscape` albo `sed` (`stroke:#090909` → kolor docelowy).

### 3. DXF dla plotera i JPEG na wejściu

```bash przepis
python3 -I "$SKILL_DIR/scripts/generuj-rysunki.py"
magick szkic.png szkic.jpg
autotrace -centerline -output-format dxf -output-file szkic.dxf szkic.jpg 2>&1 || echo "kod=$?"
magick szkic.jpg -threshold 50% szkic-bin.png
autotrace -centerline -output-format dxf -output-file szkic.dxf szkic-bin.png
head -4 szkic.dxf | tr -d ' ' | tr '\n' ' '
# oczekiwane: Unsupported input format
# oczekiwane: kod=1
# oczekiwane: SECTION 2 HEADER
```

JPEG zamieniaj na PNG z progowaniem (`-threshold`) — artefakty kompresji inaczej stają się kreskami.

### 4. Skan z szumem: mediana przed śledzeniem

```bash przepis
python3 -I "$SKILL_DIR/scripts/generuj-rysunki.py"
magick szkic.png -seed 3 -attenuate 0.4 +noise Impulse skan.png
autotrace -centerline -color-count 2 -background-color FFFFFF -output-format svg -output-file surowy.svg skan.png
magick skan.png -statistic median 3x3 czysty.png
autotrace -centerline -color-count 2 -background-color FFFFFF -output-format svg -output-file czysty.svg czysty.png
echo "surowy $(grep -o M surowy.svg | wc -l) odcinków, po medianie $(grep -o M czysty.svg | wc -l)"
# oczekiwane: surowy 89 odcinków, po medianie 3
```

Każda plamka szumu staje się osobną kreską (89 zamiast 3). Filtr mediany w `magick` usuwa plamki,
a linie zostają. Wbudowane `-despeckle-level` jest tu gorsze: przy 2 zostawia 43 odcinki, przy 10
usuwa także linie (0 ścieżek).

## Kontrola wyniku

- Zawsze obejrzyj render: `rsvg-convert -b white -w 1200 wynik.svg -o podglad.png`. Kod 0 nie znaczy,
  że kształt jest dobry (centerline na plamie też kończy się kodem 0).
- Liczba ścieżek: `grep -c '<path'`, podścieżek: `grep -o ' M' | wc -l`.
- Do plotera sprawdź, że wszystkie ścieżki mają `fill:none` i jeden kolor kreski.

## Pułapki

- PPM zapisany przez `magick` bywa odrzucany (`pnm filter: invalid maxval`) — wejście zawsze w PNG.
- Krótka kreska poniżej kilku pikseli znika przy dużym `-despeckle-level`; skanuj podpis w 300–600 dpi.
- Centerline nie zna grubości pędzla: gruba, nierówna kreska markera daje rozwidlenia na końcach —
  zmniejsz grubość źródła (`magick -morphology Thinning`) albo popraw węzły w `inkscape`.
- Wynik bez `-output-file` trafia na stdout; w skryptach zawsze podawaj plik.

## Pliki paczki

- `scripts/generuj-rysunki.py` — tworzy `szkic.png` i `logo.png` w katalogu bieżącym; użyj, gdy przepis
  albo próba parametrów potrzebuje wejścia bez plików zewnętrznych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `SKILL.md`
