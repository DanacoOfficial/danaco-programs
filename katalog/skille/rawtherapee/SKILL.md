---
name: rawtherapee
description: "RawTherapee 5.13 (rawtherapee-cli) — wywoływanie zdjęć RAW (NEF, CR2/CR3, ARW, RAF X-Trans, DNG…) i wsadowa korekta JPEG/TIFF bez okna, sterowana tekstowymi profilami .pp3: ekspozycja, balans bieli, krzywa dopasowana do JPEG z aparatu, odszumianie wg ISO, korekcja obiektywu, wyostrzanie, zmiana rozmiaru, profil ICC, TIFF 16-bit. Użyj, gdy pada „wywołaj RAW-y”, „zdjęcia z aparatu wyglądają płasko/ciemno”, „seria RAW na stronę albo do druku”, „profil pp3”, „wsad zdjęć z jednym wyglądem”. Uczy wyboru profilu (Auto-Matched Curve wg ISO), składania profili częściowych, kontroli jasności i świateł liczbami, pułapek (konfiguracja w HOME, pomijanie istniejących plików, .tif zamiast .tiff). Silnik z modułami i stylami: darktable; nie-RAW bez korekty koloru: vips/magick."
---

# RawTherapee (rawtherapee-cli) — wywoływanie RAW z profilem tekstowym

## 1. Do czego służy, kiedy sięgać, a kiedy nie

RawTherapee „wywołuje” surowy zapis matrycy: demozaikowanie, balans bieli, ekspozycja, krzywa tonalna,
odszumianie, korekcja obiektywu, wyostrzanie, profil barwny wyjścia. Na serwerze działa wyłącznie
`rawtherapee-cli` (wsadowo, bez okna). Wszystkie ustawienia są w **tekstowym profilu `.pp3`** — można go
napisać ręcznie, wygenerować skryptem i złożyć z kilku części. To główna przewaga nad darktable, którego
parametry modułów są binarne.

Kiedy sięgać:
- seria RAW z sesji do JPEG/WebP na stronę albo TIFF 16-bit do druku i retuszu;
- wygląd zbliżony do JPEG z aparatu bez ręcznej pracy (profil *Auto-Matched Curve*, przepis 2);
- ujednolicenie serii JPEG/TIFF z różnych aparatów (te same profile działają na plikach nie-RAW);
- powtarzalna, opisana tekstem obróbka (profil `.pp3` = dokumentacja, `-O` zapisuje go obok wyniku).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| skalowanie/konwersja gotowych JPEG/PNG bez korekty koloru | `vips`, `magick` | szybciej, bez 0,4–1,3 GB RAM na plik |
| style z biblioteki (534 gotowe), potok sigmoid/filmic | `darktable` | inny silnik i charakter kolorów — druga opinia przy trudnym pliku |
| fuzja ekspozycji, stos ostrości | `enfuse` (po wywołaniu klatek tu, TIFF 16-bit) | RT wywołuje pojedyncze pliki |
| retusz punktowy, maski, warstwy | `gimp`, `krita` | `.pp3` nie ma pędzla |
| usuwanie tła, twarze, powiększanie AI | `transparent-background`, `python-twarze`, `realesrgan` | inna klasa narzędzi |
| kompresja na stronę z kontrolą jakości | `avifenc`, `cwebp`, `jpegoptim` | RT nie mierzy jakości ani rozmiaru |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `rawtherapee-cli` → `/danaco-nexus/danaco-programs/grafika/rawtherapee/program/app/usr/bin/rawtherapee-cli` |
| Wersja | `rawtherapee-cli -v` → `RawTherapee, version 5.13, command line.` |
| Profile z wydania | `/danaco-nexus/danaco-programs/grafika/rawtherapee/program/app/usr/bin/profiles/` |
| Profile ICC wyjścia | `…/app/usr/bin/iccprofiles/output/` (`RTv4_sRGB`, `RTv4_Medium` ≈ AdobeRGB, `RTv4_Wide`, `RTv4_Rec2020`, `DCI-P3 D65`…) |
| Baza obiektywów | `…/app/usr/share/lensfun/version_1/*.xml` |
| Konfiguracja | `$XDG_CONFIG_HOME/RawTherapee-AppImage/` (`options`, `profiles/`), pamięć podręczna `$XDG_CACHE_HOME/RawTherapee-AppImage/` |

**Katalog konfiguracji musi być zapisywalny.** Program przy każdym starcie tworzy
`RawTherapee-AppImage/profiles`; gdy nie może — `FATAL ERROR: Creation of the user's processing
profile directory … failed!`, kod **254**, brak wyniku. Bez zmiennych pisze do `~/.config` i `~/.cache`
(na tym serwerze `~` jest tylko do konfiguracji kont). W zadaniach ustaw:

```bash
export XDG_CONFIG_HOME=$TMPDIR/rt/konf XDG_CACHE_HOME=$TMPDIR/rt/cache
P=/danaco-nexus/danaco-programs/grafika/rawtherapee/program/app/usr/bin/profiles
```

Zasoby (`/usr/bin/time`, 32 rdzenie): NEF 6 Mpx — 0,7–1,5 s, 0,4 GB RAM; RAF 24 Mpx X-Trans — 2,7–4,7 s,
1,2–1,3 GB RAM, 13–28 s CPU (profile z korekcją obiektywu i odszumianiem są droższe). Program używa
wszystkich rdzeni; `OMP_NUM_THREADS=8` dał 4,9 s i 16 s CPU zamiast 4,7 s i 28 s — **na współdzielonym
serwerze zawsze `OMP_NUM_THREADS=8`** (czas prawie ten sam, CPU o 40% mniej) i `nice -n 19` przy wsadach.

## 3. Wiedza dziedzinowa: co decyduje o dobrym wywołaniu

**Profil bazowy decyduje o wyglądzie.** Bez `-p` RawTherapee daje wywołanie neutralne (liniowa krzywa,
bez wyostrzania i odszumiania) — poprawne technicznie, ale ciemniejsze i płaskie. Zmierzone 02.10.2026,
średnia jasność `vips avg` (0–255) po zmniejszeniu do 600 px, „jasne %” = odsetek pikseli prawie białych:

| Profil (`$P/…`) | Nikon D40 (aparat: 127) | jasne % | Fuji X-T20 (aparat: 122) | jasne % |
|---|---|---|---|---|
| brak `-p` (neutralny) | 114 | 0 | 94 | 0,01 |
| `Unclipped.pp3` | 114 | 0 | 94 | 0,01 |
| `Auto-Matched Curve - ISO Low.pp3` | **123** | 0,06 | **123** | 0,89 |
| `Standard Film Curve - ISO Low.pp3` | 137 | 0,46 | 126 | 0,28 |

*Auto-Matched Curve* włącza `HistogramMatching=true` — RT buduje krzywą tak, by histogram zgadzał się
z podglądem JPEG osadzonym w RAW. Wizualnie wynik był niemal nie do odróżnienia od JPEG z aparatu, przy
zachowaniu zalet RAW (odzysk świateł `HLRecovery`, korekcja obiektywu, aberracja). **To najlepszy punkt
startu dla zdjęć „jak z aparatu, tylko lepiej”.**

**Wariant wg ISO** (różnice odczytane z plików profili):

| Profil | Co dodaje | Kiedy (ISO z `exiftool -ISO`) |
|---|---|---|
| `… - ISO Low.pp3` | wyostrzanie po demozaikowaniu (`PostDemosaicSharpening`), bez odszumiania | do ok. ISO 400 |
| `… - ISO Medium.pp3` | odszumianie chromy (auto), bez wyostrzania | ok. 400–1600 |
| `… - ISO High.pp3` | odszumianie luminancji 50 + mediana, demozaikowanie LMMSE (Bayer), 1-pass (X-Trans) | powyżej ok. 1600 |

Wspólne dla wszystkich: `HLRecovery` (Coloropp), korekcja obiektywu z lensfun (`LcMode=lfauto`,
dystorsja i winieta), korekcja aberracji chromatycznej (`[RAW] CA=true`).

**Kryteria dobrego wyniku:**
- jasność bliska podglądowi z aparatu (różnica średniej ≤ ~10) albo świadomie inna (styl);
- prześwietlenia: ≤ ~1% pikseli prawie białych, chyba że to białe tło packshotu;
- brak przebarwienia (średnie kanałów R/G/B na neutralnej szarości bliskie sobie);
- szum: przy ISO ≥ 1600 profil *ISO High* albo własne odszumianie — oceń wycinek 100% (przepis 10);
- profil ICC zgodny z kanałem (web: `RTv4_sRGB`; druk: `RTv4_Medium` ≈ AdobeRGB, TIFF 16-bit).

## 4. Opcje wiersza poleceń

`rawtherapee-cli [-o PLIK|KATALOG | -O KATALOG] [-p profil.pp3 …] [-s|-S] [-j[1-100] -js1..3 | -t[z] |
-n] [-b8|16|16f|32] [-Y] [-f] -c WEJŚCIE…` — **`-c` zawsze na końcu**, za nim tylko pliki/katalogi.

| Opcja | Działanie |
|---|---|
| `-o plik\|katalog` | wyjście (katalog musi istnieć) |
| `-O katalog` | jak `-o` + zapis pełnego, rozwiniętego `.pp3` obok wyniku (ślad: jakimi ustawieniami powstał plik) |
| `-p plik.pp3` | profil; **wiele `-p` nakłada się po kolei** — późniejszy nadpisuje tylko podane klucze |
| `-s` / `-S` | użyj profilu obok wejścia (`zdjecie.nef.pp3`); `-S` pomija pliki bez niego |
| `-j[q]`, `-js1\|2\|3` | JPEG, jakość (domyślnie 92), próbkowanie chromy 4:2:0 / 4:2:2 / 4:4:4 |
| `-t`, `-tz` | TIFF bez kompresji / z deflate |
| `-n` | PNG |
| `-b8\|16\|16f\|32` | głębia (16f/32 tylko TIFF) |
| `-Y` | nadpisz istniejący plik — bez tego plik jest **pomijany** |
| `-f` | szybki eksport (gorsza jakość, tylko podglądy) |
| `-a` | przetwarzaj także rozszerzenia spoza listy obsługiwanych |

## 5. Profil `.pp3` — sekcje, które warto znać

Profil może być **częściowy**: brakujące sekcje i klucze biorą wartości z wcześniejszego `-p` albo
neutralne. Pełny profil z wszystkimi kluczami (56 sekcji) wypisze `-O` — tam sprawdzisz nazwy kluczy.

| Sekcja | Klucze praktyczne |
|---|---|
| `[Exposure]` | `Compensation` (EV), `Auto=true` + `Clip=0.02` (auto-poziomy), `HistogramMatching=true` (krzywa jak aparat), `Contrast`, `Saturation`, `HighlightCompr` |
| `[HLRecovery]` | `Enabled=true`, `Method=Coloropp` — odzysk przepalonych świateł |
| `[White Balance]` | `Setting=Camera` (domyślnie), `autold` (auto), `Custom` + `Temperature`, `Green` |
| `[Sharpening]` | `Enabled`, `Method=usm\|rld` (dekonwolucja: `DeconvRadius`, `DeconvAmount`) |
| `[PostDemosaicSharpening]` | `Enabled=true` — wyostrzanie „przechwytujące”, bezpieczne dla każdego zdjęcia przy niskim ISO |
| `[Directional Pyramid Denoising]` | `Enabled`, `Luma`, `Ldetail`, `Chroma`, `CMethod=AUT` |
| `[LensProfile]` | `LcMode=lfauto`, `UseDistortion`, `UseVignette`, `UseCA` |
| `[Resize]` | `Enabled=true`, `Method=Lanczos`, `DataSpecified` (3 = szer.×wys., 4 = dłuższy bok `LongEdge`), `AllowUpscaling=false`, `AppliesTo=Full image` |
| `[PostResizeSharpening]` | `Enabled=true` — doostrzenie po zmniejszeniu |
| `[Color Management]` | `OutputProfile=RTv4_sRGB\|RTv4_Medium\|…`, `OutputProfileIntent=Relative\|Perceptual` |

## 6. Przepisy krok po kroku (sprawdzone 02.10.2026)

Próbki: Nikon D40 `DSC_1842.NEF` (ISO 200, korekta −3 EV) i Fujifilm X-T20 RAF (ISO 200) z
raw.pixls.us (CC0, `https://raw.pixls.us/data/<Marka>/<Model>/`, `curl -L`). Zmienne jak w sekcji 2.

### Przepis 1. Rozpoznanie materiału przed wywołaniem

```bash
exiftool -s -Model -ISO -ExposureCompensation -LensID -ImageSize sesja/*.nef
exiftool -b -JpgFromRaw d40.nef > aparat.jpg     # Nikon; Fuji/Sony/Canon: -PreviewImage
```

Z ISO wybierasz wariant profilu (sekcja 3), podgląd z aparatu to wzorzec do porównania jasności.

### Przepis 2. Wywołanie „jak aparat”, ale z RAW

```bash
rawtherapee-cli -o wynik.jpg -p "$P/Auto-Matched Curve - ISO Low.pp3" -j92 -Y -c fuji.raf
```

Zmierzone: średnia 123 (aparat 122), 4,7 s. Log `Merging procparams #0` potwierdza użycie profilu.

### Przepis 3. Kontrola liczbami (jasność, światła, przebarwienie)

```bash
spr() { vips thumbnail "$1" "$TMPDIR/spr.jpg" 600 && m="$TMPDIR/spr.jpg"
  echo "$1 jasnosc=$(vips avg "$m") jasne%=$(magick "$m" -colorspace Gray -threshold 99% -format '%[fx:mean*100]' info:)" \
       "RGB=$(magick "$m" -format '%[fx:mean.r*255] %[fx:mean.g*255] %[fx:mean.b*255]' info:)"; }
spr aparat.jpg; spr wynik.jpg
```

Wynik D40 przy profilu
neutralnym: 114, przy *Standard Film Curve*: 137 i 0,46% świateł — oba w granicach; Fuji neutralny 94 —
za ciemno względem aparatu (122), więc profil neutralny nie nadaje się do dostawy bez korekty.

### Przepis 4. Korekta ekspozycji i balansu — profil częściowy na wierzchu

```bash
printf '[Exposure]\nCompensation=-0.5\n' > ekspo.pp3
printf '[White Balance]\nEnabled=true\nSetting=autold\n' > wb.pp3
rawtherapee-cli -o ciemniej.jpg -p "$P/Auto-Matched Curve - ISO Low.pp3" -p ekspo.pp3 -Y -c fuji.raf
rawtherapee-cli -o auto-wb.jpg  -p "$P/Auto-Matched Curve - ISO Low.pp3" -p wb.pp3    -Y -c fuji.raf
```

Zmierzone: −0,5 EV → średnia 123 → 102; `[Exposure] Auto=true` → 135; `autold` przesunął średnie
R/G/B z 115/124/131 na 118/124/128 (zdjęcie w cieniu, mniej niebieskiego). Drugi `-p` zmienia tylko
podane klucze — reszta zostaje z pierwszego profilu.

### Przepis 5. Na stronę: dłuższy bok 1600 px i doostrzenie

```ini
# web.pp3
[Resize]
Enabled=true
AppliesTo=Full image
Method=Lanczos
DataSpecified=4
LongEdge=1600
AllowUpscaling=false

[PostResizeSharpening]
Enabled=true
```

```bash
rawtherapee-cli -o web.jpg -p "$P/Auto-Matched Curve - ISO Low.pp3" -p web.pp3 -j82 -js2 -Y -c fuji.raf
vipsheader web.jpg      # 1600x1067, 250 KB
```

`DataSpecified=4` (dłuższy bok) obsługuje jednocześnie kadry pionowe i poziome. Rozmiaru **nie ma
wśród flag CLI** — tylko w `[Resize]`. Do AVIF/WebP: TIFF/PNG z RT, potem `avifenc`/`cwebp` z pomiarem
jakości.

### Przepis 6. Druk: AdobeRGB, TIFF 16-bit

```bash
printf '[Color Management]\nOutputProfile=RTv4_Medium\nOutputProfileIntent=Relative\n' > adobe.pp3
rawtherapee-cli -o druk.tif -p "$P/Auto-Matched Curve - ISO Low.pp3" -p adobe.pp3 -t -b16 -Y -c d40.nef
exiftool -s -ProfileDescription -BitsPerSample druk.tif   # RTv4_Medium / 16 16 16 (36 MB, 6 Mpx)
```

`RTv4_Medium` to zgodnik AdobeRGB (1998) w nazewnictwie RT. `-t` bez `z` zapisuje bez kompresji
(36 MB dla 6 Mpx) — `-tz` zmniejsza plik bezstratnie. CMYK robi się w kolejnym kroku (`gs`, `transicc`).

### Przepis 7. Wsad katalogu

```bash
mkdir -p wynik
OMP_NUM_THREADS=8 nice -n 19 rawtherapee-cli -o wynik -p "$P/Auto-Matched Curve - ISO Low.pp3" -j85 -Y -c sesja
ls wynik     # d40.jpg fuji.jpg
```

Nazwy wyjść = nazwy wejść z nowym rozszerzeniem. Zdjęcia o różnym ISO rozdziel wcześniej na katalogi
(np. `exiftool -q -if '$ISO>=1600' -p '$FileName' sesja` — wypisuje nazwy plików z ISO ≥ 1600) i wywołaj z właściwym wariantem profilu.

### Przepis 8. Profil per zdjęcie (sidecar) i ślad audytowy

```bash
cp korekta.pp3 sesja/DSC_0001.NEF.pp3
rawtherapee-cli -o wynik -S -Y -c sesja         # przetworzy tylko pliki z własnym .pp3
rawtherapee-cli -O dostawa -p web.pp3 -j90 -Y -c fuji.raf   # dostawa/fuji.jpg + dostawa/fuji.jpg.pp3
```

`.pp3` z `-O` to pełny, rozwinięty profil (16 KB) — dołącz go do dostawy, gdy klient chce wiedzieć,
jak powstał plik, albo by powtórzyć wywołanie za rok.

### Przepis 9. Czy korekcja obiektywu zadziałała

```bash
printf '[LensProfile]\nLcMode=lfauto\nUseDistortion=true\nUseVignette=true\n' > obiektyw.pp3
rawtherapee-cli -o z.jpg -p obiektyw.pp3 -Y -c fuji.raf; rawtherapee-cli -o bez.jpg -Y -c fuji.raf
magick compare -metric RMSE z.jpg bez.jpg null:    # 8483 (0,129) — zadziałała
```

Na Fuji X-T20 różnica 0,13 (korekcja zastosowana), na Nikonie D40 z 18-55 mm II — **0** (obiektyw nie
dopasowany w lensfun albo poza bazą). Gdy RMSE = 0, korekcji nie było — przy architekturze i
packshotach popraw dystorsję inaczej (GIMP) albo zaakceptuj.

### Przepis 10. Ocena szumu i ostrości na wycinku 100%

```bash
vips crop wynik.tif wycinek.png 2000 1500 800 600     # x y szer wys — fragment z detalem i cieniem
```

Obejrzyj wycinek (szum w cieniach, aureole przy krawędziach po wyostrzaniu). Porównanie dwóch
wariantów odszumiania liczbowo: `ssimulacra2` (skill `jakosc-obrazu-metryki`) względem wywołania
*ISO Low*.

## 7. Pułapki (sprawdzone 02.10.2026)

- **Bez `-Y` istniejący plik jest pomijany, a kod wyjścia to 0** (`already exists: use -Y option to
  overwrite. This image has been skipped.`). Skrypt „przechodzi”, a wynik jest stary — w automatyzacji
  zawsze `-Y` albo pusty katalog wyjściowy.
- **Niezapisywalny katalog konfiguracji** → `FATAL ERROR`, kod 254 (sekcja 2).
- **Nieistniejący `.pp3`** → `Error: "…" not found.`, kod 253, brak wyniku.
- **`-t` zapisuje `.tif`**, nawet gdy podasz `-o wynik.tiff`; podobnie rozszerzenie dopasowuje się do
  `-j`/`-n`. Sprawdzaj realną nazwę (`ls`).
- **`-c` musi być ostatnie** — wszystko po nim to pliki wejściowe.
- **Pliki spoza listy rozszerzeń są w katalogu pomijane bez komunikatu** — `-a` wymusza wszystkie.
- **Profil neutralny (brak `-p`) to nie „ustawienia aparatu”** — wynik ciemniejszy i płaski (Fuji: 94
  wobec 122); do dostawy bierz *Auto-Matched Curve* albo własny profil.
- **Metadane:** EXIF (model, data, ISO) przechodzi do wyniku (sprawdzone na JPEG). Przed publikacją zdjęć
  z telefonu/aparatu z GPS usuń położenie: `exiftool -gps:all= -overwrite_original wynik.jpg`.

## 8. Łączenie z innymi programami i weryfikacja

- Przed: `exiftool` (ISO, korekta EV, obiektyw) → wybór wariantu profilu.
- Po: `vipsheader`/`exiftool` (wymiary, głębia, profil ICC), przepis 3 (jasność, światła, kolor),
  porównanie z podglądem z aparatu na 1–2 plikach przed całym wsadem.
- Dalej: `avifenc`/`cwebp`/`jpegoptim` (kompresja z pomiarem), `enfuse` (bracketing z TIFF 16-bit),
  `gimp`/`krita` (retusz), `gs`/`transicc` (CMYK), `darktable` (druga opinia, inne demozaikowanie).

## 9. Licencja

RawTherapee — GPL-3.0; profile `.pp3` z wydania na tej samej licencji. Przetworzone zdjęcia pozostają
własnością klienta. Próbki raw.pixls.us — CC0.
