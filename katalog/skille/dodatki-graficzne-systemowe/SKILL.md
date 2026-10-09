---
name: dodatki-graficzne-systemowe
description: "Cztery programy graficzne instalowane systemowo (poza `/danaco-nexus/danaco-programs`), każdy do odrębnej, wąskiej funkcji — metadane Exif/IPTC/XMP zdjęć (`exiv2`), sklejanie panoram z serii zdjęć (`hugin_executor` z `pto_gen`/`cpfind`/`autooptimiser`), render animacji wektorowej 2D ze scen Synfig (`synfig`) i eksport projektów rysowanych poklatkowo Pencil2D (`pencil2d`). Sięgaj po ten skill przy: „ustaw prawa autorskie na serii zdjęć\", „usuń GPS przed publikacją\", „sklej panoramę z kilku zdjęć wnętrza\", „wyrenderuj animowaną scenę Synfig do GIF/wideo\", „eksportuj projekt Pencil2D do MP4\"."
license: exiv2 — GNU GPLv2. hugin_executor (Hugin) — GNU GPLv2, z enblend/enfuse GNU GPLv2. synfig — GNU GPLv3. pencil2d — GNU GPLv2. Wszystkie wolne, ale kopyleft (patrz sekcja 9 co do konsekwencji przy dystrybucji zmodyfikowanego kodu — nie dotyczy zwykłego używania na serwerze).
---

# Dodatki graficzne systemowe: exiv2, Hugin, Synfig, Pencil2D

## 1. Do czego służy ta paczka i kiedy sięgać

Cztery samodzielne programy graficzne (pakiety systemowe, `exiv2` przez nakładkę), każdy do jednej
funkcji. Połączone w paczkę, bo żaden osobno nie wymaga własnego skilla.

| Narzędzie | Funkcja | Kiedy sięgnąć |
|---|---|---|
| `exiv2` | Odczyt/zapis/usuwanie metadanych Exif/IPTC/XMP | Prawa autorskie w serii zdjęć, usunięcie GPS przed publikacją, szybki wsad na setkach plików |
| `pto_gen` → `cpfind` → `cpclean` → `autooptimiser` → `pano_modify` → `hugin_executor` | Sklejanie panoram z serii nakładających się zdjęć | Panorama wnętrza/krajobrazu, sklejenie skanów dużego formatu |
| `synfig` | Render sceny animacji wektorowej 2D (`.sif`/`.sifz`) do PNG/GIF/wideo | Scena z Synfig Studio od grafika, prosta animacja objaśniająca 2D |
| `pencil2d` | Eksport projektu poklatkowego (`.pclx`) do PNG/GIF/MP4 | Projekt `.pclx` od ilustratora → wideo do publikacji |

**Kiedy NIE używać i czym zastąpić:**
- Metadane PDF, wideo, dźwięku, a także **zapis do HEIC/AVIF** → `exiftool` (sprawdzone 02.10.2026:
  `exiv2 -M… plik.heic` kończy się `Writing to BMFF images is not supported`). `exiv2` jest szybszy,
  ale węższy (JPEG/TIFF/PNG/WebP/RAW; HEIF tylko do odczytu).
- Animacja w HTML do osadzenia na stronie lub wideo z kodu → `hyperframes`/`remotion`, nie `synfig`.
- Lottie (JSON) → `glaxnimate`; synfig nie eksportuje Lottie w tej instalacji.
- Łączenie ekspozycji jednej sceny (HDR, stos ostrości) z już zarejestrowanych zdjęć → `enfuse` wprost;
  z niezarejestrowanych → `align_image_stack -a al_ *.jpg` (pakiet Hugin), potem `enfuse`.
- Tworzenie projektu `.pclx`/`.sif` od zera → to programy **eksportujące gotowe projekty**; rysunek
  przygotowuje grafik w GUI. Agent renderuje gotowy plik (`.sif` to XML – drobne zmiany parametrów,
  np. tekstu czy koloru, da się zrobić edycją XML).

## 2. Uruchamianie na serwerze Nexusa

```
exiv2 --version           # exiv2 0.28.8   (/danaco-nexus/danaco-programs/bin/exiv2)
synfig --version          # synfig 1.5.3   (/usr/bin/synfig)
QT_QPA_PLATFORM=offscreen pencil2d --version   # Pencil2D 0.0.0.0 (puste metadane wersji, program 0.7.0)
cpfind --version 2>&1 | head -1   # Hugin's cpfind 2025.0.1
```

Wszystko działa bez okna, bez sieci, na CPU. `pencil2d` **wymaga** `QT_QPA_PLATFORM=offscreen`
(inaczej szuka serwera X11 i kończy się błędem).

**Wątki – obowiązkowo ograniczaj.** Hugin, enblend i synfig domyślnie biorą wszystkie 32 rdzenie
(synfig loguje `rendering threads 32`). Pomiar 02.10.2026, 3 kadry 900×700: łańcuch z
`cpfind --multirow` bez limitów – **13,6 s ściennie, 5 min 53 s CPU**; z `--ncores=8`, `-t 8`,
`OMP_NUM_THREADS=8` i `--linearmatch` – **1,2 s ściennie, 3,5 s CPU**. Zasada na serwerze
współdzielonym:

```bash
export OMP_NUM_THREADS=8                # enblend/enfuse (OpenMP)
cpfind --ncores=8 …                     # cpfind
hugin_executor -t 8 --stitching …       # nona + enblend
synfig -T 8 …                           # synfig
# realne serie (dziesiątki zdjęć 24+ MP): nice -n 19 ionice -c3 timeout 1800 … i jeden taki proces naraz
```

## 3. exiv2 — metadane Exif/IPTC/XMP

### 3.1 Wiedza potrzebna do dobrej roboty

- **Trzy rodziny metadanych żyją obok siebie**: Exif (aparat, data, GPS), IPTC IIM (stary standard
  agencji prasowych: autor, słowa kluczowe), XMP (XML, nowszy, czytany przez Lightroom, CMS-y,
  Google). Ta sama informacja bywa zapisana w kilku miejscach – **usunięcie GPS z Exif nie usuwa GPS
  z XMP** (sprawdzone 02.10.2026: po `-M"del Exif.GPSInfo.GPSLatitude"` `exiftool` nadal pokazał
  `[XMP-exif] GPS Latitude: 52 deg 13' 30.00" N`).
- **Prawa autorskie wpisuj w trzech miejscach**, żeby przetrwały różne programy:
  `Exif.Image.Copyright`, `Iptc.Application2.Copyright`, `Xmp.dc.rights`; autor: `Exif.Image.Artist`,
  `Iptc.Application2.Byline`, `Xmp.dc.creator`.
- **Miniatura Exif** (`IFD1`) to osobny mały JPEG – po kadrowaniu/retuszu potrafi pokazywać
  pierwotny, nieprzycięty obraz. Przed publikacją zdjęć wrażliwych usuń ją: `exiv2 -dt plik.jpg`.
- **Orientacja** (`Exif.Image.Orientation`): po fizycznym obrocie pikseli innym narzędziem ustaw ją
  na 1, inaczej przeglądarka obróci obraz drugi raz.
- Platformy społecznościowe i tak obcinają metadane – ale nie każdy CMS i nie e-mail. Zakładaj, że
  wysyłany plik zachowa wszystko, co w nim jest.

### 3.2 Opcje istotne w praktyce

| Opcja/akcja | Działanie |
|---|---|
| `-p MODE` | Wydruk: `s`/`S` (podsumowanie/struktura pliku), `a` (wszystkie tagi), `t` (znane tagi), `v` (surowe), `i`/`x` (tylko IPTC/XMP). |
| `-Pk -g WZORZEC` | Same nazwy kluczy pasujących do wzorca – podstawa do usuwania „wszystkiego, co zawiera GPS”. |
| `-M 'set KLUCZ WARTOŚĆ'` | Ustawia jeden tag (powtarzalne w jednym wywołaniu). |
| `-M 'del KLUCZ'` | Usuwa jeden tag – jedyny sposób na usunięcie punktowe. |
| `-d TARGET` | Usuwa całą kategorię: `e` (Exif), `i` (IPTC), `x` (XMP), `c` (komentarz), `C` (profil ICC), `t` (miniatura), `a` (wszystkie metadane – bez ICC). |
| `rename` (akcja) | Zmienia nazwę pliku wg `Exif.Photo.DateTimeOriginal` (domyślnie `%Y%m%d_%H%M%S`). |

### 3.3 Przepisy sprawdzone

**1. Kontrola wstępna struktury pliku.** `exiv2 -pS zdjecie.jpg` – tabela segmentów JPEG (`SOI`,
`APP1`, `DQT`, `SOF0`…). Uszkodzony plik wychodzi tu, zanim zaczniesz go modyfikować.

**2. Prawa autorskie na serii zdjęć – jednym wywołaniem, we wszystkich trzech rodzinach.**
```bash
exiv2 -M"set Exif.Image.Copyright © 2026 Danaco" -M"set Exif.Image.Artist Studio Danaco" \
      -M"set Iptc.Application2.Copyright © 2026 Danaco" -M"set Xmp.dc.rights © 2026 Danaco" *.jpg
exiv2 -pa zdjecie1.jpg | /usr/bin/grep -iE "copyright|artist|rights"
```

**3. Usunięcie lokalizacji z zachowaniem reszty metadanych (wszystkie klucze GPS, Exif i XMP).**
```bash
for f in *.jpg; do
  args=(); for k in $(exiv2 -Pk -g GPS "$f"); do args+=(-M "del $k"); done
  [ ${#args[@]} -gt 0 ] && exiv2 "${args[@]}" "$f"
done
exiftool -a -G1 *.jpg | /usr/bin/grep -ci gps      # kontrola niezależnym programem: musi być 0
```
Sprawdzone 02.10.2026: plik z `Exif.GPSInfo.GPSLatitude`, `…GPSLongitude`, `Exif.Image.GPSTag` i
`Xmp.exif.GPSLatitude` → po pętli 0 trafień w `exiftool`; data i aparat nietknięte.
Pułapki: `-d exif --grep GPS` nie działa (`Unrecognized erase target`) – `-d` nie przyjmuje filtra;
argumenty `-M` budowane w napisie łamią się na spacjach (`Error parsing -M option`) – używaj tablicy
bashowej jak wyżej. Odpowiednik w exiftool: `exiftool -overwrite_original "-gps:all=" "-xmp-exif:gps*=" *.jpg`
(też sprawdzone: 0 trafień).

**4. Zmiana nazwy pliku wg daty wykonania.**
```bash
exiv2 rename -v zdjecie.jpg       # → 20260315_103000.jpg
```
Pułapka: przy `-v` pojawia się `Failed to open the file`, choć zmiana nazwy się udała (verbose
odwołuje się do starej ścieżki). Sprawdzaj wynik przez `ls`, nie przez komunikat. Zdjęcia bez
`DateTimeOriginal` (zrzuty ekranu, pliki z komunikatorów) nie zostaną przemianowane – najpierw
`exiv2 -g DateTimeOriginal -Pv *.jpg`, żeby zobaczyć, którym brakuje daty.

**5. Wydajność wsadu.** 20 plików, ustawienie jednego tagu: `exiv2` 0,003 s, `exiftool` 0,113 s
(ok. 37× szybciej). Przy setkach/tysiącach plików wybieraj `exiv2`; `exiftool` – gdy format/tag jest
poza zasięgiem exiv2 (HEIC, PDF, wideo).

**6. Pełne czyszczenie przed publikacją.** `exiv2 -da zdjecie.jpg` – po nim `exiv2 -pa` nic nie
zwraca. Profil ICC **zostaje** (sprawdzone 02.10.2026 na JPEG z profilem DCI-P3: `exiv2 -pS` pokazuje
segment ICC przed i po `-da`; usuwa go dopiero `-dC`). Tak ma być: zdjęcie w szerokiej gamie (Display
P3, Adobe RGB) bez profilu wyświetla się z wyblakłymi kolorami.

## 4. Hugin — sklejanie panoram

### 4.1 Co decyduje o jakości panoramy (zanim cokolwiek uruchomisz)

- **Zakładka 25–40 %** między sąsiednimi kadrami. Poniżej ~20 % `cpfind` znajduje za mało punktów;
  powyżej 50 % rośnie liczba szwów i czas bez zysku.
- **Paralaksa** – jeśli fotograf obracał aparat w ręku (nie wokół punktu nodalnego obiektywu), bliskie
  obiekty (framugi, meble) przesuwają się względem tła i żaden optymalizator tego nie zgra: szwy
  „pękają” na pierwszym planie. Objaw: duży błąd punktów (> 5 px) skupiony na bliskich obiektach.
  Ratunek: usunąć punkty z pierwszego planu albo przyjąć szew w miejscu jednolitym.
- **Stała ekspozycja i balans bieli** w serii. Jeśli się różniły, `autooptimiser -m` (fotometria)
  wyrównuje winietowanie i jasność; resztę różnic maskuje mieszanie `enblend`.
- **Ruchome obiekty** (ludzie, chmury, woda) dają duchy na szwach; chmury dodatkowo fałszywe punkty –
  dla nieba `cpfind --celeste`.
- **Rzutowanie** dobierz do kąta widzenia całości:

| Kąt poziomy całości | Projekcja (`pano_modify --projection=N`) | Dlaczego |
|---|---|---|
| < ~100° | 0 – prostoliniowa | proste linie zostają proste (architektura, wnętrze z bliska) |
| 100–360° w poziomie, mały kąt pionowy | 1 – cylindryczna | brak rozciągania krawędzi, pion zachowany |
| pełna sfera 360×180° | 2 – równoodległościowa (equirectangular) | format dla przeglądarek 360° i VR |
| szeroko, z dużym kątem pionowym | 5 – Mercator albo 12 – Panini | kompromis dla szerokich wnętrz (Panini trzyma piony) |

Numery wg `man pano_modify` (m.in. 4 – stereograficzna, 11 – Miller, 16 – equi-Panini).

### 4.2 Pełny łańcuch (sprawdzony 02.10.2026)

Materiał: obraz fraktalny 2000×700 pocięty na 3 kadry 900×700 z zakładką 350 px (39 %).

```bash
export OMP_NUM_THREADS=8
pto_gen -o p.pto k0.jpg k1.jpg k2.jpg                 # z EXIF bierze FOV; bez EXIF podaj -f KĄT
cpfind --ncores=8 --linearmatch -o p.pto p.pto        # jeden rząd; --multirow dla siatki; --celeste przy niebie
cpclean -o p.pto p.pto                                # odrzuca punkty o dużym błędzie
autooptimiser -a -m -l -s -o p.pto p.pto              # geometria, fotometria, poziom, rozmiar
pano_modify --projection=1 --canvas=AUTO --crop=AUTO -o p.pto p.pto   # rzut + przycięcie do treści
checkpto p.pto                                        # kontrola jakości (niżej)
hugin_executor -t 8 --stitching --prefix=wynik p.pto  # nona + enblend → wynik.tif
```

Czasy (8 wątków): pto_gen 0,00 s, cpfind 0,32 s, cpclean 0,02 s (`Removed 2 control points`),
autooptimiser 0,15 s, pano_modify 0,02 s, stitching 0,67 s. Wynik `1990×693` przy oryginale 2000×700
– rozmiar odtworzony z dokładnością do przycięcia krawędzi.

**Decyzje po drodze:**
- `pto_gen` ostrzega `Assuming a HFOV of 50 degrees` → zdjęcia nie mają EXIF obiektywu. Podaj realny
  kąt `-f` (telefon, główny obiektyw: ~65–75°; 50 mm na pełnej klatce: ~40°). Zły kąt = wygięte
  linie i duży błąd optymalizacji.
- `cpfind` raportuje `Found 0 matches` dla pary sąsiednich kadrów → za mała zakładka albo jednolita
  powierzchnia (biała ściana, niebo). Sprawdź `checkpto`: jeśli „not connected”, panorama się rozpadnie.
- `--multirow` na jednym rzędzie to strata czasu (porównuje wszystkie pary) – `--linearmatch` wystarczy.

### 4.3 Kontrola jakości – `checkpto` i progi

```
checkpto p.pto
  44 control points
  Mean error        : 2.79      Standard deviation: 1.25
  Minimum           : 0.61      Maximum           : 5.31
  All images are connected.
```

| Wskaźnik | Dobrze | Do poprawki |
|---|---|---|
| połączenie | `All images are connected.` | jakikolwiek obraz niepołączony → dodaj punkty / zmień kolejność |
| średni błąd | < 1–2 px (prawdziwe zdjęcia, dobra seria) | > 3 px: paralaksa, zły FOV albo fałszywe punkty |
| maksimum | < ~3× średnia | pojedyncze duże wartości → `cpclean` jeszcze raz albo `cpclean -n 1.5` (ostrzejszy próg) |
| punkty na parę | 20–50 | < 5 → niepewna geometria |

Materiał testowy dał średnio 2,79 px: obrazy pocięte z płaskiej grafiki nie mają zniekształceń
obiektywu, a `-a` i tak je dopasowuje (dla czystych wycinków wystarczyłaby optymalizacja samych
położeń: `autooptimiser -p`). Po sklejeniu obejrzyj podgląd w 20–25 % szerokości
(`magick wynik.tif -resize 25% podglad.jpg`) i pełne wycinki szwów w 100 %: szukaj podwojonych krawędzi,
uciętych obiektów, „schodków” horyzontu. Przezroczystość: `magick wynik.tif -alpha extract -format
"%[fx:mean]" info:` – 1,0 = brak pustych pól (próba: 0,9999 po `--crop=AUTO`).

**Format wyjścia:** TIFF z kanałem alfa i kompresją LZW (pole `n"TIFF_m c:LZW r:CROP"` w linii `p`
pliku `.pto`). Do publikacji: `magick wynik.tif -background white -flatten -quality 88 wynik.jpg`
(spłaszczenie alfy, inaczej przezroczyste rogi staną się czarne).

## 5. synfig — render animacji wektorowej 2D

### 5.1 Opcje istotne w praktyce

**Kolejność argumentów ma znaczenie:** `synfig [opcje] PLIK.sif [opcje celu]`. Opcje kodeka
(`--video-codec`, `--video-bitrate`) muszą być **przed** nazwą pliku – podane po niej kończą się
`Usage: … ([sif file] [specific options])` i kodem 10 (sprawdzone 02.10.2026).

| Opcja | Działanie |
|---|---|
| `-t FORMAT` | `png` (domyślny), `gif`, `ffmpeg`, `jpeg`, `openexr`, `svg`… – pełna lista `synfig --targets` |
| `--time=S` | jedna klatka w chwili S (sekundy) |
| `--begin-time` / `--end-time` | zakres renderu |
| `-w` / `-h`, `--fps` | nadpisanie rozdzielczości i klatkażu z pliku sceny |
| `-T N` | liczba wątków (domyślnie wszystkie rdzenie) |
| `--sequence-separator=_` | `k_0000.png` zamiast `k.0000.png` |
| `--canvas-info=w,h,fps,begin-time,end-time` | parametry sceny bez renderu – sprawdź przed renderem |
| `-q` | bez paska postępu (do logów) |

### 5.2 Przepisy sprawdzone

**1. Parametry sceny i pojedyncza klatka kontrolna.**
```bash
synfig scena.sif --canvas-info=w,h,fps 2>/dev/null | /usr/bin/grep =
synfig -q -T 8 scena.sif -t png --time=0.5 -o klatka.png
```
Scena testowa 200×200, 24 fps, 1 s; render klatki ~0,1 s. Ostrzeżenia `Czas(): Nie umieszczono w
kodzie jednostki czasu` pojawiają się na ręcznie pisanym `.sif`; plik z Synfig Studio ich nie daje –
jeśli występują w pliku od grafika, zgłoś to.

**2. Sekwencja PNG z alfą → wideo do publikacji (droga zalecana).**
```bash
mkdir klatki && synfig -q -T 8 scena.sif -t png --sequence-separator=_ -o klatki/k.png
ffmpeg -framerate 24 -i klatki/k_%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart wynik.mp4
```
Wynik: 25 plików `k_0000…0024.png`, potem MP4 h264/yuv420p, 25 klatek.

**3. Bezpośrednio do wideo – tylko ze świadomym wyborem kodeka.**
```bash
synfig -q -T 8 -t ffmpeg --video-codec=libx264 -o wynik.mp4 scena.sif   # opcje PRZED plikiem
```
Pułapki sprawdzone 02.10.2026: bez `--video-codec` synfig zapisuje **MPEG-1** (`mpeg1video`, przestarzały);
z `libx264` – **yuv444p**, którego nie odtwarza Safari/QuickTime i część przeglądarek. Dlatego do
publikacji używaj przepisu 2 (kontrola `-pix_fmt yuv420p`, CRF, faststart).

**4. GIF.** `synfig -q -T 8 scena.sif -t gif -o animacja.gif` – 25 klatek, 33 KB; paleta liczona per
klatka. Przy gradientach GIF daje pasy – lepszy GIF: sekwencja PNG → `ffmpeg … palettegen/paletteuse`
(skill `ffmpeg9`) albo `gifski`, jeśli jest w katalogu.

**Wygładzanie krawędzi.** `-a 1..30` w rendererze domyślnym (Cobra) nie zmienia wyniku (próba:
`-a 1` i `-a 4` dały identyczny plik, RMSE 0). Krawędzie wygładza sam renderer; jeśli są poszarpane,
renderuj w 2× rozdzielczości (`-w`/`-h`) i zmniejsz `magick … -resize 50%`.

### 5.3 Typowe błędy w wyniku animacji

- **Szarpany ruch** – klatkaż wyjścia inny niż sceny (np. `--fps 30` przy kluczach co 1/24 s);
  zostaw fps sceny albo przelicz.
- **Czarne tło zamiast przezroczystości** w MP4 – h264 nie ma alfy. Potrzebna alfa → sekwencja PNG,
  ProRes 4444 lub WebM VP9 z `yuva420p`.
- **Brak czcionek** w warstwach tekstu – synfig podstawia domyślną bez błędu. Porównaj klatkę
  kontrolną z referencją od grafika.
- **Ucięte końce animacji** – `end-time` w pliku mniejszy niż ostatni klucz; sprawdź `--canvas-info`.

## 6. pencil2d — eksport projektów animacji poklatkowej

```
QT_QPA_PLATFORM=offscreen pencil2d WEJŚCIE.pclx -o WYJŚCIE.(mp4|gif|png) [opcje]
```

| Opcja | Działanie |
|---|---|
| `-o, --export ŚCIEŻKA` | format **z rozszerzenia** (nie ma flag typu `--export-mp4` – daje `Nieznana opcja`) |
| `--camera NAZWA` | warstwa kamery, gdy jest kilka |
| `--width` / `--height` | wymiary klatek |
| `--start` / `--end` | zakres; `--end` przyjmuje też „last”/„last-sound” (koniec animacji/ścieżki dźwięku) |
| `--transparency` | zachowanie alfy (PNG) |

Stan sprawdzenia: opcje i obsługa błędnej flagi sprawdzone na `--help`; **eksport end-to-end nie
sprawdzony** – na serwerze nie ma żadnego `.pclx`, a ten format powstaje tylko w GUI. Po pierwszym
realnym eksporcie zweryfikuj: `ffprobe9 -v error -show_entries stream=width,height,nb_frames,r_frame_rate wynik.mp4`
(liczba klatek = długość osi czasu w projekcie, klatkaż jak w ustawieniach projektu – Pencil2D domyślnie
12 fps, co na wideo wygląda „poklatkowo” celowo).

## 7. Zbiorczo: pułapki i kryteria odbioru

- **Kod wyjścia 0 to nie odbiór.** Panorama może mieć pęknięty szew, animacja – złe tempo, metadane –
  GPS w XMP. Każde zadanie kończ kontrolą z sekcji 8.
- **Oryginały zostawiaj nietknięte** – exiv2 i autooptimiser nadpisują pliki w miejscu. Pracuj na kopii
  w katalogu zadania.
- **Wątki** – patrz sekcja 2; bez limitu Hugin i synfig zajmują cały serwer.
- **Ostrzeżenia `enblend: input images too small for coarse mask`** – nieszkodliwe przy małych
  obrazach testowych; na prawdziwych zdjęciach zwykle nie występują.
- **`--version` „0.0.0.0” w pencil2d** – puste metadane builda, nie awaria.

## 8. Łączenie z innymi programami i weryfikacja wyniku

**Zdjęcia do publikacji:** kopia oryginałów → `exiv2` (prawa autorskie, przepis 3.3.2) → usunięcie GPS
(3.3.3) → `exiv2 -dt` (miniatura) → kompresja (`jpegoptim`/`mozjpeg-cjpeg`, osobne skille; sprawdź,
czy nie zdejmują metadanych, które chcesz zostawić) → kontrola `exiftool -a -G1 plik.jpg`.

**Panorama:** łańcuch 4.2 → `checkpto` (progi 4.3) → podgląd i wycinki szwów → `magick … -flatten
-quality 88 wynik.jpg` → `exiv2` (prawa autorskie na wyniku).

**Animacja Synfig z dźwiękiem:** sekwencja PNG → `ffmpeg9 -framerate 24 -i klatki/k_%04d.png -i
dzwiek.wav -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -shortest wynik.mp4`.

**Weryfikacja bez GUI:**
- metadane: `exiv2 -pa plik` oraz niezależnie `exiftool -a -G1 plik` (wykrywa tagi w miejscach, których
  exiv2 nie pokazuje);
- panorama: `checkpto`, `magick identify`, test alfy, wycinki szwów 100 %;
- animacja: `ffprobe9` (kodek, `pix_fmt`, liczba klatek = fps × czas), arkusz kontaktowy
  `magick montage klatki/*.png -tile 5x5 -geometry 100x100+2+2 arkusz.png` do oceny płynności.

## 9. Licencja

`exiv2`, Hugin (`pto_gen`, `cpfind`, `autooptimiser`, `enblend`, `enfuse`), `pencil2d` – GNU GPLv2;
`synfig` – GNU GPLv3. Kopyleft dotyczy dystrybucji zmodyfikowanego kodu programów, nie plików wynikowych
(zdjęć, panoram, animacji). Brak modeli AI i kluczy API.
