---
name: gmic
description: "G'MIC 2.9.4 (gmic) — programowalny silnik filtrów obrazu w wierszu poleceń: odszumianie nielokalne (denoise), wyostrzanie, rozmycia, winieta, halftone, stylizacje malarskie (fx_painting), tekst/znak wodny, własne potoki i skrypty .gmic na liście obrazów w pamięci. Użyj, gdy pada „odszum zdjęcie bez rozmycia detali”, „efekt obrazu olejnego/halftone”, „ten sam potok filtrów na całym katalogu”, „własny filtr, którego nie ma w magick/vips”. Uczy doboru parametrów pomiarem (PSNR i ssimulacra2 dają przeciwne wnioski przy wygładzaniu), pułapek tej wersji: brak pomocy do poleceń offline, zawieszanie się na oknie przy ustawionym DISPLAY, wartości poza 0–255 zapisywane jako 16-bit, ignorowana orientacja EXIF, utrata profilu ICC. Proste skalowanie i konwersje: vips/magick; RAW: darktable/rawtherapee; AI: realesrgan, iopaint."
---

# gmic (G'MIC 2.9.4) — programowalny silnik filtrów obrazu

## 1. Do czego służy, kiedy sięgać, a kiedy nie

G'MIC to interpreter języka przetwarzania obrazu: wczytuje obrazy na **listę w pamięci** (`[0]`, `[1]`…,
wartości `float`, zwykle 0–255), kolejne polecenia zmieniają wybrane obrazy, `o` zapisuje. Ma kilkaset
gotowych filtrów — od rozmyć i odszumiania nielokalnego po efekty malarskie (`fx_*`) — i własny język
wyrażeń, w którym napiszesz filtr niedostępny gdzie indziej.

Kiedy sięgać:
- odszumianie zachowujące detale (`denoise` — non-local means), lepsze niż `blur`/`magick -despeckle`;
- efekty kreatywne: obraz olejny, halftone, sepia, winieta, kontury;
- jeden potok wielu filtrów na serii plików, bez plików pośrednich;
- własny filtr pikselowy w języku wyrażeń (`fill`, `-f`), gdy magick/vips go nie mają.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| skalowanie, kadrowanie, konwersja, miniatury | `vips`, `magick` | szybciej, zachowują ICC i orientację EXIF |
| RAW z aparatu | `darktable`, `rawtherapee` | gmic nie dekoduje RAW |
| powiększanie z odtworzeniem detali | `realesrgan` | sieć neuronowa, nie interpolacja |
| usuwanie obiektów, domalowywanie | `iopaint` | model inpaintingu |
| wycinanie tła | `transparent-background` | segmentacja |
| edycja z maskami i warstwami | `gimp`, `krita` | gmic to silnik wsadowy |
| ocena jakości | `jakosc-obrazu-metryki`, `ocena` | gmic nie ma metryk percepcyjnych |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `gmic` → `/usr/bin/gmic` (pakiet Ubuntu `gmic` 2.9.4-4.2, biblioteka `libgmic1`) |
| Wersja | `gmic -h \| head -3` → `Version 2.9.4`; `gmic --version` **nie działa** (traktuje to jako plik) |
| Pomoc do poleceń | **niedostępna offline**: `gmic -h denoise` nic nie wypisuje, `gmic up` → `Unreachable update file` — opisy w tym skillu i na gmic.eu/reference (uwaga: dokumentacja online dotyczy nowszych wersji) |
| Wątki | OpenMP na wszystkich rdzeniach — ustawiaj `OMP_NUM_THREADS=8` |
| Okno | przy ustawionym `DISPLAY` potok bez `o` otwiera okno i **wisi** — patrz pułapki |

Bezpieczny szablon każdego wywołania:

```bash
DISPLAY= OMP_NUM_THREADS=8 gmic -v -1 wejscie.jpg <polecenia> cut 0,255 o wynik.png
```

`-v -1` wycisza log (do diagnozy pomiń), `cut 0,255` przycina wartości przed zapisem 8-bit, `o` (=
`output`) zapisuje; JPEG z jakością: `o wynik.jpg,90`.

Czasy (zdjęcie 960×1280, `OMP_NUM_THREADS=8`): `blur`, `sharpen`, `vignette`, `sepia`, `text`, `edges`
0,2–0,3 s; `denoise 10,3` 0,5 s; `halftone 8` 2,1 s; `fx_painting 3,60,0,0,3` 4,0 s (11 s CPU).

## 3. Wiedza dziedzinowa: składnia i parametry, które się sprawdzają

**Lista obrazów i wybór.** `gmic a.jpg b.jpg blur[1] 3 o[1] b2.png` — polecenie z `[i]` działa tylko na
obrazie `i`; `+polecenie` dodaje wynik jako nowy obraz zamiast zastępować (`+blur 3` zostawia oryginał
na `[0]`, rozmyty na `[1]`). Polecenia można pisać bez myślnika (`blur 3` = `-blur 3`).

**Zakres wartości.** Obrazy są w `float`. Wyostrzanie, interpolacja sześcienna/Lanczos i własne formuły
dają wartości poza 0–255 (`resize …,6`: min −16, max 267). Zapis PNG takiego obrazu **zmienia go na
16-bit z innym zakresem** (obraz praktycznie nieczytelny). Zawsze `cut 0,255` przed `o`.

**Parametry kluczowych poleceń** (składnia 2.9.4; sprawdzone uruchomieniem):

| Polecenie | Parametry | Uwagi z prób |
|---|---|---|
| `blur σ` | odchylenie w pikselach | `blur 1` lekko, `blur 5` mocno |
| `sharpen A` | siła (dyfuzja odwrotna) | po zmniejszeniu: 10–20; 80+ daje aureole |
| `denoise σs,σp` | σs — przestrzenne, σp — tonalne (w jednostkach 0–255) | najlepiej 10,3 przy szumie σ≈15 (przepis 2) |
| `resize W,H,1,3,interp[,brzeg]` | interp: 0 brak, 1 najbliższy sąsiad, 2 średnia ruchoma, 3 liniowa, 4 siatka, 5 sześcienna, 6 Lanczos | nazwy potwierdzone logiem; `50%,50%` też działa |
| `vignette siła,r_min,r_max` | w % | 15–25 subtelnie |
| `halftone poziomy` | liczba poziomów tonalnych | kosztowny (2 s) |
| `text "napis",x,y,wysokość,krycie,R,G,B` | pozycja w px, krycie 0–1 | sprawdzone `magick compare -metric AE` |
| `edges próg` | próg czułości | wynik 1-kanałowy (szarość) |
| `fx_painting 3,60,0,0,3` | filtr z biblioteki `fx_*` | parametry bez lokalnej pomocy — dobieraj próbami |
| `cut min,max`, `normalize min,max` | przycięcie / rozciągnięcie zakresu | `cut` przed zapisem, `normalize` do map/masek |

**Interpolacja przy zmniejszaniu.** Przy zmniejszaniu tryby 2, 3, 5 i 6 dały **identyczny wynik**
(RMSE między nimi 0; różnica do `vips … --kernel lanczos3` 0,010) — G'MIC uśrednia piksele. Wybór
interpolacji ma znaczenie tylko przy powiększaniu (tam 5/6 + `cut`, różnica do vips Lanczos3 0,019).

**Kryteria dobrego wyniku:**
- odszumianie: detal (faktury, włosy, krawędzie) zachowany, brak „plastiku” — sprawdź `ssimulacra2`,
  nie tylko PSNR (przepis 2);
- wyostrzanie: brak jasnych obwódek przy krawędziach; ostrość zbliżona do Lanczos3 (przepis 3);
- efekty: dobierane do rozdzielczości (ten sam parametr inaczej wygląda na 800 px i 6000 px) — testuj
  na docelowym rozmiarze;
- plik wynikowy 8-bit, właściwa orientacja i profil ICC (pułapki niżej).

## 4. Przepisy krok po kroku (sprawdzone 02.10.2026)

Próby na zdjęciu z `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (1920×2560, zmniejszone do
960×1280 jako `m.png`), w `$TMPDIR`. Wszystkie polecenia z `DISPLAY= OMP_NUM_THREADS=8`.

### Przepis 1. Pierwszy potok i zapis

```bash
gmic -v -1 m.png denoise 10,3 sharpen 15 vignette 15,70,95 cut 0,255 o wynik.jpg,90
vipsheader wynik.jpg     # 960x1280 uchar, 3 bands
```

Jakość JPEG po przecinku: `o x.jpg,95` → 281 KB, `o x.jpg,70` → 102 KB (sprawdzone).

### Przepis 2. Odszumianie dobrane pomiarem

Gdy masz czysty wzorzec (albo symulujesz szum na czystym wycinku), porównaj ustawienia liczbami:

```bash
vips crop m.png k.png 200 300 512 512
gmic -v -1 k.png noise 15 cut 0,255 o szum.png            # szum gaussowski σ=15
for a in "blur 1" "denoise 10,3" "denoise 30,10" "denoise 30,20"; do
  gmic -v -1 szum.png $a cut 0,255 o d.png
  echo "$a PSNR=$(magick compare -metric PSNR d.png k.png null: 2>&1 | cut -d' ' -f1) ssim2=$(ssimulacra2 k.png d.png)"
done
```

| Ustawienie | PSNR [dB] | ssimulacra2 |
|---|---|---|
| zaszumiony | 25,4 | 20,2 |
| `blur 1` | 27,9 | 8,6 |
| **`denoise 10,3`** | **31,5** | **40,3** |
| `denoise 30,10` | 31,4 | 27,9 |
| `denoise 30,20` | 29,4 | 9,2 |
| `smooth 60,0,1,1,2` | 28,7 | 3,9 |

Wniosek: **PSNR rośnie także przy przesadnym wygładzaniu, a ssimulacra2 spada poniżej obrazu
zaszumionego** — rozmycie „poprawia” PSNR, ale niszczy detal, który oko widzi. Wybieraj ustawienie z
najwyższym ssimulacra2; mocniejsze σp (drugi parametr) szybko rozmywa faktury. Na prawdziwym zdjęciu
bez wzorca: zrób 2–3 warianty i obejrzyj wycinek 100% z fakturą i z gładką powierzchnią.

### Przepis 3. Zmniejszenie z umiarkowanym doostrzeniem

```bash
gmic -v -1 k.png resize 256,256,1,3,2 sharpen 20 cut 0,255 o mala.png
```

Pomiar ostrości (odchylenie laplasjanu, `magick … -morphology Convolve Laplacian:0`): sama średnia
ruchoma 194, vips Lanczos3 198, `sharpen 20` 202, `sharpen 50` 214, `sharpen 100` 229. ssimulacra2
względem vips Lanczos3: 83 → 79 → 68 → 44. **`sharpen 10–20` wyrównuje ostrość do Lanczosa; od 50
pojawiają się aureole.** Do samego zmniejszania lepszy jest `vips thumbnail` (zachowuje ICC i EXIF).

### Przepis 4. Znak wodny tekstem

```bash
gmic -v -1 m.png text "Danaco",20,20,30,1,255,255,255 o znak.png
```

Cudzysłów obejmuje tylko napis; reszta parametrów po przecinkach bez spacji. Czcionka jest wbudowana
(bitmapowa) — do znaku w kroju marki użyj `magick -font plik.ttf -annotate` albo nałóż przygotowany
PNG z przezroczystością przez `vips composite2 tlo.png logo.png wynik.png over --x 20 --y 20`.

### Przepis 5. Efekty kreatywne — dobór do rozdzielczości

```bash
gmic -v -1 m.png fx_painting 3,60,0,0,3 cut 0,255 o olej.png      # 4,0 s
gmic -v -1 m.png halftone 8 o raster.png                          # 2,1 s
gmic -v -1 m.png sepia vignette 20,70,95 o retro.png
gmic -v -1 m.png edges 2 o kontury.png                            # 1 kanał
```

Ustal parametry na pomniejszonej kopii (szybko), a efekt końcowy renderuj w docelowej rozdzielczości
— rozmiar „pędzla” i rastra jest w pikselach, więc na 4× większym obrazie efekt będzie 4× drobniejszy.

### Przepis 6. Wsad katalogu

```bash
mkdir -p wynik
for f in wejscie/*.jpg; do
  DISPLAY= OMP_NUM_THREADS=8 nice -n 19 gmic -v -1 "$f" denoise 10,3 cut 0,255 o "wynik/$(basename "$f"),90" \
    || echo "BŁĄD: $f"
done
```

Pętla powłoki jest czytelniejsza niż wbudowane pętle G'MIC i pozwala złapać błąd pojedynczego pliku.
Zdjęcia z telefonu najpierw obróć (`vips autorot`, pułapka niżej).

### Przepis 7. Własny potok jako polecenie w pliku `.gmic`

```bash
cat > styl.gmic <<'EOF'
styl_danaco :
  denoise 10,3 sharpen 15 vignette 15,70,95 cut 0,255
EOF
gmic -v -1 m.png m styl.gmic styl_danaco o styl.jpg,90
```

`m plik.gmic` (= `command`) wczytuje definicje; jedna nazwa = cały, powtarzalny potok marki.

### Przepis 8. Diagnostyka: co się dzieje z obrazem

```bash
DISPLAY= gmic m.png resize 750,750,1,3,6 print 2>&1 | grep -E 'size|min'
#   size = (750,750,1,3) [6591 Kio of floats].
#   min = -16.3749, max = 266.584, mean = 159.279 …
```

`print` pokazuje wymiary, liczbę kanałów i zakres — od razu widać, że potrzebny jest `cut 0,255`.

## 5. Pułapki (potwierdzone 02.10.2026)

- **Zawieszenie na oknie.** Gdy potok nie kończy się `o` (albo `print`), G'MIC na końcu wyświetla obraz.
  Na serwerze `DISPLAY` jest ustawione (wspólny ekran wirtualny), więc proces otwiera okno i czeka bez
  końca. Z `DISPLAY=` kończy się kodem 0 bez zapisu. Zawsze: `DISPLAY=` + jawne `o`; w skryptach
  dodatkowo `timeout`.
- **Wartości poza 0–255 → PNG 16-bit.** Po `resize …,5|6`, mocnym `sharpen`, formułach — `cut 0,255`.
- **Orientacja EXIF jest ignorowana.** Plik z `Orientation=6` (pion z telefonu) wyszedł 1920×2560 zamiast
  2560×1920. Najpierw `vips autorot we.jpg obr.jpg`.
- **Profil ICC i EXIF nie są przenoszone** (wynik bez profilu). Dla zdjęć w sRGB to zwykle bez szkody;
  przy AdobeRGB/P3 kolory się rozjadą — konwertuj do sRGB przed gmic (`vips icc_transform … srgb`)
  albo przenieś profil `exiftool -tagsFromFile we.jpg -icc_profile wynik.jpg`.
- **Brak pomocy offline** — nie zgaduj parametrów `fx_*`; zrób 2–3 próby na małej kopii i obejrzyj.
- **`--version` nie działa** — `gmic -h | head -3`.
- **Ostrzeżenie `libpng warning: iCCP: known incorrect sRGB profile`** przy odczycie PNG z vips —
  nieszkodliwe.
- **CPU:** bez `OMP_NUM_THREADS` jeden filtr zajmuje wszystkie 32 rdzenie (`fx_painting`: 17,7 s CPU w
  1,2 s) — na współdzielonym serwerze ogranicz do 8.

## 6. Łączenie z innymi programami i weryfikacja

- Przed: `vips autorot` (orientacja), `vips icc_transform` (sRGB), `vips thumbnail` (rozmiar roboczy).
- Po: `ssimulacra2`/`butteraugli` (skill `jakosc-obrazu-metryki`) przy odszumianiu i wyostrzaniu,
  `magick compare -metric AE|RMSE|PSNR` do porównań, `vipsheader` (8-bit, wymiary), kompresja
  `jpegoptim`/`cwebp`/`avifenc`.
- Kontrola końcowa: kod 0, plik istnieje, `uchar` w `vipsheader`, wycinek 100% obejrzany.

## 7. Licencja

G'MIC — CeCILL (zgodna z GPL); biblioteka `libgmic` — CeCILL-C. Użycie komercyjne i przetwarzanie
materiałów klienta dozwolone; wyniki należą do klienta.
