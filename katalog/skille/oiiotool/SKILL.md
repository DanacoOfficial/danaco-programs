---
name: oiiotool
description: "OpenImageIO 2.5.19 i OpenColorIO 2.5.1 na serwerze Danaco — oiiotool (obróbka obrazów HDR/EXR i zwykłych z wiersza poleceń: informacje i statystyki pikseli, konwersje formatów i głębi bitowej, przestrzenie barw i widoki wyświetlania ACES 2.0 z mapowaniem tonów, skalowanie z filtrami, kadrowanie, kanały, napisy, porównanie obrazów z progami), maketx (tekstury kafelkowe z mipmapami dla rendererów) i ociocheck (kontrola konfiguracji OCIO, także studyjnej ACES z /danaco-nexus/danaco-programs/zasoby/grafika/ocio). Użyj, gdy pada „przekonwertuj render EXR do PNG”, „HDR do sRGB bez przepaleń”, „ACES”, „tekstura .tx do Blendera/Arnolda”, „statystyki/NaN w renderze”, „porównaj dwa rendery”, „zmiana przestrzeni barw”. Zwykłe zdjęcia na stronę — sharp/vips; korekta zdjęć RAW — darktable; render — blender/pbrt."
license: "OpenImageIO — Apache-2.0; OpenColorIO — BSD-3-Clause; konfiguracja ACES — Academy (licencja otwarta); użycie komercyjne dozwolone."
---

# oiiotool, maketx, ociocheck — obrazy HDR, przestrzenie barw, tekstury

## 1. Do czego służy, kiedy sięgać, a kiedy nie

OpenImageIO (OIIO) to biblioteka i zestaw narzędzi branży VFX do czytania, zapisu i przetwarzania obrazów,
szczególnie wysokiej rozpiętości tonalnej (HDR) w formatach OpenEXR, HDR (Radiance), DPX, TIFF float.
`oiiotool` to jej „szwajcarski scyzoryk” — łańcuch operacji w jednym poleceniu; OpenColorIO (OCIO) zapewnia
poprawne przeliczenia przestrzeni barw (sRGB, Rec.709, Display P3, ACEScg, ACES2065-1) i widoki
wyświetlania z mapowaniem tonów (ACES 2.0).

Na serwerze: **OIIO 2.5.19.1**, **OCIO 2.5.1** z wbudowaną konfiguracją `ocio://default` (ACES 2.0, m.in.
widok „ACES 2.0 - SDR 100 nits (Rec.709)” dla wyświetlacza sRGB), a w zasobach pełna konfiguracja studyjna
`/danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio`.

Zmierzone (01.10.2026): wygenerowanie EXR 1920×1080 half — 0,12 s; skalowanie lanczos3 do 960×540 — 0,14 s;
`maketx` z mipmapami — 0,43 s (wiele rdzeni).

Kiedy sięgać:
- rendery (Blender Cycles, pbrt, Mitsuba) w EXR → PNG/JPEG do pokazania klientowi, z właściwym mapowaniem tonów;
- kontrola renderu: NaN, Inf, zakres wartości, średnia jasność (`--stats`);
- tekstury dla rendererów (`.tx` z mipmapami), konwersje przestrzeni barw tekstur (sRGB ↔ liniowa ACEScg);
- porównanie dwóch renderów lub obrazów z progiem (testy regresji wizualnej);
- konwersje formatów profesjonalnych (DPX, Cineon, EXR wielowarstwowe, PSD warstwy).

Kiedy NIE — i czym:

| Zadanie | Narzędzie | Dlaczego |
|---|---|---|
| Zdjęcia na stronę, WebP/AVIF, miniatury | `sharp`, `vips` | szybciej, prościej, metadane |
| Wywołanie RAW z aparatu, korekta zdjęć | `darktable-cli`, `rawtherapee-cli` | wyspecjalizowane |
| Profile ICC (druk CMYK) | `transicc`, `tificc`, `collink` (skill `transicc`) | ICC to inny świat niż OCIO |
| Odszumianie renderu | brak w OIIO — więcej próbek albo odszumiacz renderera (Blender OIDN) | — |
| Kompozycja, warstwy, tekst marketingowy | `magick`, `inkscape` | więcej narzędzi graficznych |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Polecenia | `/danaco-nexus/danaco-programs/bin/oiiotool`, `maketx`, `iinfo`, `ociocheck` (też `iconvert`, `idiff`, jeśli w pakiecie) |
| Konfiguracja OCIO wbudowana | `ocio://default` (używana, gdy brak `$OCIO`) |
| Konfiguracja studyjna ACES 2.0 | `/danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio` |
| Kroje do `--text` | `/usr/share/fonts/truetype/dejavu/DejaVuSans*.ttf` (ścieżka do pliku!) |

Formaty (z `oiiotool --help`): odczyt bmp, cineon, dds, dicom, dpx, ffmpeg (klatki wideo), fits, gif, hdr,
heif, ico, iff, jpeg, jpeg2000, openexr, openvdb, png, pnm, psd, raw (LibRaw), rla, sgi, softimage, targa,
tiff, webp, zfile; zapis bmp, dpx, fits, gif, hdr, heif, ico, iff, jpeg, jpeg2000, openexr, png, pnm, rla,
sgi, targa, tiff, webp, zfile. Filtry skalowania: box, triangle, gaussian, catmull-rom, blackman-harris,
lanczos3, mitchell, bspline, cubic i inne.

## 3. Pliki tymczasowe i cache

OIIO trzyma pamięć podręczną obrazów (ImageCache) w pamięci procesu; nic nie zapisuje poza plikami
wyjściowymi. Duże EXR (8K, wiele warstw) potrafią zająć kilka GB RAM w łańcuchu operacji — sprawdzaj
`free -g` przy wsadach. Wyniki w katalogu projektu lub `$TMPDIR`.

## 4. Jak działa `oiiotool` — stos obrazów

`oiiotool` czyta argumenty od lewej do prawej: nazwa pliku kładzie obraz na stos, operacje działają na
szczycie stosu (albo dwóch szczytowych obrazach, np. `--diff`, `--over`, `--add`), `-o plik` zapisuje szczyt.
Modyfikatory operacji po dwukropku: `--resize:filter=lanczos3 960x540`, `--text:x=40:y=80:size=48`.
Opcje zapisu: `-d TYP` (uint8, uint16, half, float), `--compression` (zip, piz, dwaa dla EXR; jpeg:90),
`--tile 64 64`, `--planarconfig`.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Informacje i statystyki pliku (kontrola renderu)

```bash
oiiotool -info -v render.exr | head          # rozdzielczość, kanały, typ (half/float), kompresja, metadane
oiiotool render.exr --printstats             # Min/Max/Avg/StdDev na kanał, NanCount, InfCount
```

Sprawdzone na EXR 1920×1080 half: `Stats Min 0 0 0`, `Stats Max 8 8 8`, `Stats Avg 3.125 2.75 2.75`,
`NanCount 0 0 0`, `InfCount 0 0 0`. W renderach szukaj: NaN/Inf (czarne lub kolorowe „piksele-świetliki”
po kompozycji — błąd shadera albo dzielenie przez zero), Max dużo powyżej 1 (światła HDR — wymagają
mapowania tonów, przepis 3), Avg (ogólna ekspozycja; porównuj między wersjami renderu).

### Przepis 2. Prosta konwersja przestrzeni barw (tekstury, dane do dalszej obróbki)

```bash
oiiotool render.exr --colorconvert lin_rec709 srgb_rec709_scene -d uint8 -o prosto.png
oiiotool foto.png --colorconvert srgb_texture ACEScg -d half -o tekstura-acescg.exr    # tekstura do renderu ACES
```

`--colorconvert` przelicza wartości 1:1 między przestrzeniami — **bez mapowania tonów**: wszystko powyżej
1,0 zostaje obcięte. Sprawdzone: obraz HDR z wartościami do 8,0 po prostej konwersji ma rozległe,
całkowicie białe obszary (przepalenia). Do tekstur i danych technicznych — dobrze; do pokazania renderu
człowiekowi — przepis 3. Nazwy i aliasy przestrzeni: `oiiotool --colorconfiginfo` (np. `lin_rec709`,
`srgb_texture`, `ACEScg` = `lin_ap1`, `ACES2065-1` = `lin_ap0`, `srgb_display`).

### Przepis 3. Render HDR do obrazu dla klienta — widok ACES 2.0 (mapowanie tonów)

```bash
oiiotool render.exr --iscolorspace ACEScg \
  --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o podglad.png
```

Sprawdzone: ten sam plik HDR, który prosta konwersja przepalała, po widoku ACES 2.0 ma zachowane
przejścia w światłach (porównanie obok siebie pokazało gładki gradient zamiast białej plamy).
`--iscolorspace` mówi, w jakiej przestrzeni są dane wejściowe (Blender domyślnie zapisuje EXR w
liniowym Rec.709 — wtedy `lin_rec709`; konfiguracje ACES w Blenderze — `ACEScg`). Wyświetlacze i widoki
(`--colorconfiginfo`): „sRGB - Display” (domyślne; widoki ACES 2.0 SDR 100 nits, Un-tone-mapped,
Video (colorimetric), Raw), „Display P3 - Display”, „Display P3 HDR - Display” (HDR 1000 nits) i inne.

Konfiguracja studyjna (więcej przestrzeni, kamer i widoków):

```bash
C=/danaco-nexus/danaco-programs/zasoby/grafika/ocio/studio-config-all-views-v4.0.0_aces-v2.0_ocio-v2.5.ocio
oiiotool --colorconfig $C render.exr --iscolorspace ACEScg \
  --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o podglad.png   # sprawdzone
OCIO=$C ociocheck | head        # Default Display: sRGB - Display, Default View: ACES 2.0 - SDR 100 nits (Rec.709)
```

### Przepis 4. Ekspozycja i korekta przed mapowaniem tonów

```bash
oiiotool render.exr --mulc 0.5 --iscolorspace lin_rec709 --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o ciemniej.png
```

Mnożenie przez stałą (`--mulc 0.5` = −1 EV, `2.0` = +1 EV) w danych liniowych to dokładnie zmiana
ekspozycji aparatu. Korekty rób **przed** widokiem wyświetlania, na danych liniowych — nigdy na
8-bitowym PNG po mapowaniu tonów.

### Przepis 5. Skalowanie z wybranym filtrem

```bash
oiiotool render.exr --resize:filter=lanczos3 960x540 -o maly.exr          # sprawdzone: 0,14 s
oiiotool render.exr --fit:filter=lanczos3 1200x1200 -o w-ramce.exr        # zmieść z zachowaniem proporcji
oiiotool render.exr --resample 50% -o polowa.exr                          # szybko, bez filtra (próbkowanie)
```

Dla danych HDR filtr lanczos3 może dać ujemne „dzwonienie” przy bardzo jasnych krawędziach (np. słońce w
kadrze) — wtedy `filter=gaussian` lub `mitchell`, albo `--clamp:min=0` po skalowaniu.

### Przepis 6. Tekstury dla rendererów (`maketx`)

```bash
maketx --filter lanczos3 baza-kolor.png -o baza-kolor.tx                  # sprawdzone (z EXR): 0,43 s, TIFF kafelkowy +mipmap
maketx --filter lanczos3 --colorconvert srgb_texture ACEScg baza.png -o baza-acescg.tx
```

`.tx` to TIFF z kafelkami i piramidą mipmap — renderery (Arnold, RenderMan, Cycles przez OSL) czytają
tylko potrzebny poziom szczegółów, co oszczędza pamięć przy wielu teksturach. Mapy niekolorowe
(normalne, chropowatość, metaliczność) **bez** konwersji kolorów — to dane, nie barwy.

### Przepis 7. Kompresja EXR — rozmiar a jakość

```bash
oiiotool render.exr --compression zip -o r-zip.exr       # bezstratna (domyślna w próbie: 408 KB)
oiiotool render.exr --compression piz -o r-piz.exr       # bezstratna, zwykle dobra na zaszumionych renderach (tu: 2,3 MB)
oiiotool render.exr --compression dwaa:45 -o r-dwa.exr   # stratna, bardzo mała (tu: 287 KB), do podglądów i archiwum
oiiotool render.exr -d half -o r-half.exr                # half (16 bit float) zamiast float — połowa rozmiaru, zwykle wystarcza
```

Wyniki zależą od treści: na gładkim gradiencie testowym `zip` było 5× mniejsze od `piz`; na
prawdziwych, zaszumionych renderach `piz` często wygrywa. Mierz na własnych plikach. Do dalszej
kompozycji — bezstratnie; do przekazania podglądu — `dwaa` albo PNG po przepisie 3.

Sprawdzone: `--mulc 0.5` z widokiem ACES, `--fit` (1920×1080 → 1200×675 w ramce 1200×1200), `--resample 50%`
(960×540), `--clamp:min=0` — wszystkie kod 0.

### Przepis 8. Kanały i przezroczystość

```bash
oiiotool render.exr --ch R,G,B,A=1.0 -d half -o rgba.exr      # dodaj kanał alfa (wartość 1) — sprawdzone: 4 kanały
oiiotool render.exr --ch R,G,B -o bez-alfy.exr                 # wybierz kanały
oiiotool wielowarstwowy.exr --subimage diffuse -o diffuse.exr  # jedna warstwa (pass) z wielowarstwowego EXR
oiiotool render.exr --ch A -o maska.png                        # sama alfa jako maska
```

Pułapka sprawdzona: `--over` (kompozycja A nad B) wymaga kanału alfa w **obu** obrazach — inaczej
`oiiotool ERROR: -over : images must have alpha channels`. Tło bez alfy uzupełnij `--ch R,G,B,A=1.0`:

```bash
oiiotool nakladka-rgba.png tlo.png --ch R,G,B,A=1.0 --over -d uint8 -o wynik.png    # sprawdzone
```

### Przepis 9. Kadrowanie, napis, arkusz podglądów

```bash
oiiotool podglad.png --crop 800x400+100+100 -o kadr.png
oiiotool podglad.png --text:x=40:y=80:size=48:color=1,1,1:font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf "Wersja 3 — oświetlenie B" -o z-napisem.png
oiiotool v1.png v2.png v3.png v4.png --mosaic:pad=8 2x2 -o arkusz.png      # sprawdzone: 4×320×180 → 648×368
```

Pułapka sprawdzona: `font="DejaVu Sans"` (nazwa rodziny) nie działa — podaj **ścieżkę do pliku kroju**;
z nią polskie znaki są poprawne. Arkusz wersji (np. 4 warianty oświetlenia) z podpisami to szybki sposób
na wybór przez klienta.

### Przepis 10. Sekwencje klatek (animacja, render klatka po klatce)

```bash
oiiotool --frames 1-4 klatka.#.png --resize 160x90 -o mala.#.png        # sprawdzone: mala.0001…0004.png
oiiotool --frames 1-240 render.#.exr --iscolorspace lin_rec709 \
  --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" -d uint8 -o png/klatka.#.png
ffmpeg9 -framerate 24 -i png/klatka.%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p animacja.mp4
```

`#` oznacza numer z dopełnieniem do 4 cyfr (`0001`); `@` — bez dopełnienia; `%04d` — składnia printf.
Pułapka sprawdzona: pliki `klatka.1.png` nie pasują do `klatka.#.png` (szuka `klatka.0001.png`) —
oiiotool kończy bez wyniku z ostrzeżeniem „produced no output”. Nazwy klatek z Blendera (`####`) pasują.

### Przepis 11. Porównanie obrazów (regresja wizualna renderów)

```bash
oiiotool wzorzec.png nowy.png --diff --warn 0.1 --fail 0.5     # kod 0 = w normie, 1 = przekroczony próg
oiiotool wzorzec.png nowy.png --sub --abs --mulc 4 -o roznica.png   # wizualizacja różnic (wzmocniona ×4)
```

Sprawdzone: identyczne obrazy → kod 0; różne (prosta konwersja vs ACES) → `Mean error = 0.146`,
`Max error = 0.325 @ (129, 1067, R)`, `FAILURE`, kod 1. Progi: `--fail` maks. błąd bezwzględny na kanał,
`--failpercent`/`--hardfail` dla bardziej elastycznych reguł. Render z szumem Monte Carlo nigdy nie jest
identyczny — porównuj ze stałym ziarnem (seed) renderera albo z luźnymi progami.

### Przepis 12. Klatki z wideo i formaty specjalne

```bash
oiiotool film.mp4 --subimage 0 -o pierwsza.png         # sprawdzone: 640×360; -info -v pokazuje "25 subimages", FramesPerSecond 25
oiiotool film.mp4 --subimage 12 -o srodek.png          # dowolna klatka jako podobraz
oiiotool projekt.psd --subimage 2 -o warstwa.png       # warstwy PSD jako podobrazy (nie sprawdzone na serwerze — brak pliku PSD)
```

Wybór podobrazu: `-info -v plik` wypisze liczbę podobrazów/warstw (wideo: każda klatka to podobraz).
Pliki filmowe DPX/Cineon czyta i zapisuje (lista formatów); przestrzenie logarytmiczne kamer są
w konfiguracji studyjnej (przepis 3) — nazwy sprawdź `--colorconfiginfo` z `--colorconfig`. Do wyciągania wielu klatek z wideo
wygodniej `ffmpeg9 -i film.mp4 klatka_%04d.png`.

### Przepis 13. Wsad: katalog EXR → podglądy PNG z kontrolą NaN

```bash
mkdir -p png
for f in exr/*.exr; do
  nan=$(oiiotool "$f" --printstats 2>/dev/null | awk '/NanCount/{print $3+$4+$5}')
  oiiotool "$f" --iscolorspace lin_rec709 --ociodisplay "sRGB - Display" "ACES 2.0 - SDR 100 nits (Rec.709)" \
    -d uint8 -o "png/$(basename "${f%.exr}").png"
  echo "$(basename "$f") NaN=$nan"
done | tee raport.txt
```

Sprawdzone na 3 plikach (NaN=0 w każdym, 3 podglądy PNG). Każdy plik z `NaN>0` zgłoś osobno — to błąd
sceny lub shadera do naprawy przed oddaniem; podgląd takiego pliku może wyglądać poprawnie, a kompozycja
w programie montażowym pokaże czarne piksele.

### Przepis 14. Dobór widoku do celu — wiedza praktyczna

| Cel | Wyświetlacz / widok | Uwagi |
|---|---|---|
| Podgląd dla klienta na zwykłym ekranie, strona WWW | „sRGB - Display” / „ACES 2.0 - SDR 100 nits (Rec.709)” | domyślne, bezpieczne |
| Ekrany Apple, nowoczesne telefony | „Display P3 - Display” / „ACES 2.0 - SDR 100 nits (P3 D65)” | szersza gama barw; plik PNG z profilem P3 |
| Materiał HDR (YouTube HDR, telewizory) | „Rec.2100-PQ - Display” / widok HDR 1000 nits | dalej kodowanie 10-bit PQ (ffmpeg9) |
| Porównanie techniczne bez „upiększania” | widok „Un-tone-mapped” albo „Raw” | widać prawdziwe wartości (z przepaleniami) |
| Tekstury i mapy do innego programu | bez widoku, `--colorconvert` lub dane liniowe w EXR | widok to tylko obraz do oglądania |

Zasada: widok wyświetlania stosuje się **na końcu** i tylko do obrazów oglądanych przez człowieka;
wszystko, co idzie dalej do renderu, kompozycji czy montażu, zostaje liniowe w EXR.

### Przepis 15. Mapy otoczenia HDRI (.hdr ↔ .exr), lżejsze wersje do podglądu

```bash
oiiotool studio.exr -o studio.hdr                                   # sprawdzone: float hdr (RGBE), 2,3 MB dla 1920×1080
oiiotool studio.hdr --resize 512x256 -d half -o studio-512.exr      # sprawdzone: 512×256 half — szybkie próby renderu
```

HDRI z Poly Haven (zasoby `zasoby-3d`) przychodzą jako `.hdr` lub `.exr` w 2–16K. Do szybkich renderów
podglądowych (Blender, f3d, model-viewer) użyj 1–2K; pełną rozdzielczość tylko do finalnych ujęć z
widocznym tłem. Proporcje mapy otoczenia equirectangular to zawsze 2:1 — skalowanie inne niż 2:1
zniekształci odbicia. Ekspozycja HDRI: `--mulc` (przepis 4) zamiast podbijania mocy światła w scenie.

## 6. Integracja z innymi programami serwera

- `blender`, `pbrt` (`pbrt-imgtool`), `python-mitsuba` — źródła renderów EXR; ich mapowanie tonów vs ACES w OIIO.
- `ffmpeg9` — sekwencje PNG → wideo; klatki wideo → obrazy.
- `sharp`, `vips` — dalsza publikacja podglądów na stronę (WebP/AVIF) — dopiero po widoku wyświetlania.
- `magick` — kompozycje graficzne i opisy plansz (gdy potrzebny tekst z zawijaniem wierszy, ramki, cienie).
- `regresja-wizualna-obrazow` (skill) — testy porównawcze obrazów w CI (`--diff` z progami jako bramka).
- `transicc`, `collink` — profile ICC (druk), gdy podgląd ma iść do drukarni.
- `f3d`, `model-viewer-kadr` — podglądy modeli 3D z tymi samymi HDRI (przepis 15).

## 7. Wydajność

- OIIO jest wielowątkowe: EXR 1920×1080 generacja 0,12 s, skalowanie 0,14 s, maketx 0,43 s (czas
  użytkownika kilkukrotnie wyższy niż rzeczywisty — wiele rdzeni).
- Długie łańcuchy na wielkich obrazach — pamięć; `--threads N` ogranicza wątki na współdzielonym serwerze.
- Sekwencje: `--frames` w jednym procesie jest szybsze niż pętla powłoki (jedna pamięć podręczna).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Podgląd renderu ma białe plamy w światłach | `--colorconvert` bez mapowania tonów | `--ociodisplay … "ACES 2.0 - SDR 100 nits (Rec.709)"` (przepis 3) |
| Kolory „wyprane” lub zbyt nasycone | zła przestrzeń wejścia | `--iscolorspace` zgodne z rendererem (lin_rec709 / ACEScg) |
| `ociocheck`: „Color management disabled” | brak `$OCIO` | `OCIO=…studio-config….ocio ociocheck`; oiiotool i tak ma `ocio://default` |
| `-over : images must have alpha channels` | brak alfy w tle | `--ch R,G,B,A=1.0` (przepis 8) |
| Napis się nie pojawia | nazwa rodziny kroju zamiast pliku | `font=/usr/share/fonts/…/DejaVuSans-Bold.ttf` |
| „produced no output” przy sekwencji | nazwy klatek bez dopełnienia | `#`/`@`/`%04d` zgodne z nazwami (przepis 10) |
| Mapy normalnych „przekolorowane” | konwersja kolorów na danych | bez `--colorconvert` dla map niekolorowych |
| `--diff` zawsze FAILURE na renderach | szum Monte Carlo | stałe ziarno lub luźniejsze progi |
| Odbicia HDRI zniekształcone | skalowanie mapy do proporcji innych niż 2:1 | zawsze 2:1 (przepis 15) |
| Ujemne wartości po skalowaniu | dzwonienie filtra lanczos na HDR | `filter=gaussian` lub `--clamp:min=0` |

## 9. Checklista

- [ ] Znana przestrzeń danych wejściowych (lin_rec709, ACEScg) i `--iscolorspace` zgodne z rendererem.
- [ ] Podgląd dla człowieka przez widok wyświetlania (ACES 2.0), nie prostą konwersję.
- [ ] Render sprawdzony `--printstats` (NaN, Inf, zakres).
- [ ] Tekstury kolorowe skonwertowane do przestrzeni renderu, dane (normalne, roughness) bez konwersji.
- [ ] EXR do archiwum bezstratnie (zip/piz, half), podglądy stratnie (dwaa/PNG).
- [ ] Porównania wersji z progami (`--diff --fail`) i arkuszem podglądów dla klienta.
- [ ] Napisy na planszach z krojem podanym ścieżką do pliku; nazwy klatek sekwencji z dopełnieniem do 4 cyfr.
- [ ] Widok wyświetlania dobrany do ekranu odbiorcy (sRGB, P3, HDR PQ — przepis 14).

## 10. Ścieżka nauki

Zasada: dane liniowe (EXR) są „negatywem”, a widok wyświetlania — „odbitką”. Wszystkie korekty,
skalowanie i kompozycję wykonuj na negatywie; odbitkę (PNG/JPEG przez ACES 2.0) robisz na końcu,
jednym poleceniem, dla konkretnego ekranu odbiorcy.

1. Przepisy 1–3 — kontrola renderu i poprawny podgląd (najważniejsza różnica: konwersja kontra widok wyświetlania).
2. Przepisy 5–7 — skalowanie, tekstury dla rendererów, kompresja EXR.
3. Przepisy 8–12 — kanały, kompozycja, sekwencje, porównania, formaty specjalne.
4. Przepisy 13–15 — wsad z kontrolą NaN, dobór widoku do ekranu, mapy otoczenia HDRI.

## 11. Licencja

OpenImageIO — Apache-2.0; OpenColorIO — BSD-3-Clause; ACES — Academy of Motion Picture Arts and Sciences
(otwarta licencja na transformacje). Obrazy i rendery — prawa według projektu klienta.
