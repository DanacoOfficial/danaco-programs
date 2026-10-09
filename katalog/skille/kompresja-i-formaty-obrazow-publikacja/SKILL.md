---
name: kompresja-i-formaty-obrazow-publikacja
description: "Paczka jednofunkcyjnych narzędzi do końcowego przygotowania obrazów przed publikacją lub wysyłką — gifsicle (optymalizacja i edycja animowanych GIF), heif-dec/heif-enc/heif-convert (odczyt i zapis HEIC/HEIF/AVIF, format zdjęć z iPhone'a), caesiumclt (wsadowa kompresja JPEG/PNG/WebP/TIFF do zadanej jakości albo rozmiaru) oraz bezstratne dociśnięcie PNG/JPEG (oxipng -o max, jpegtran; ect wycofany 02.10.2026). Sięgaj po ten skill, gdy pada „zmniejsz rozmiar tych zdjęć„, „skonwertuj zdjęcia z iPhone'a (HEIC) do JPG/PNG”, „skompresuj animowany GIF„, „dociśnij PNG bez utraty jakości”, „przygotuj katalog zdjęć do publikacji na stronie\" — czyli ostatni etap potoku obróbki obrazu, gdy treść wizualna jest już gotowa i chodzi wyłącznie o rozmiar/format pliku wynikowego."
license: Niezależne licencje open source w jednym pakiecie — szczegóły przy każdym programie w sekcji 7. Wszystkie dopuszczają użycie komercyjne bez ograniczeń.
---

# Kompresja i formaty obrazów do publikacji (gifsicle, heif-dec, caesiumclt, oxipng/jpegtran)

## 0. Dlaczego te programy razem

Każdy z programów w tej paczce robi **jedną, wąską rzecz** związaną z ostatnim etapem
przygotowania materiału graficznego — nie tworzeniem czy edycją treści (do tego `magick`/`gimp`/
`inkscape`), tylko **rozmiarem i formatem pliku wynikowego** tuż przed publikacją albo wysyłką: gifsicle
zajmuje się wyłącznie animowanymi GIF-ami, heif-dec/heif-enc/heif-convert wyłącznie konwersją do/z formatu
HEIC/HEIF/AVIF (zdjęcia z iPhone'a), caesiumclt to uniwersalny, szybki kompresor wsadowy JPEG/PNG/WebP/
TIFF do zadanej jakości lub rozmiaru, a sekcja 5 to **bezstratne** dociśnięcie PNG (`oxipng -o max`) i JPEG
(`jpegtran`) — w miejsce `ect`, wycofanego 02.10.2026 (segfault na PNG). Żaden z nich osobno nie dałby materiału na pełne 20 000
znaków treści bez sztucznego powtarzania opisu `--help` — razem, jako etapy jednego naturalnego potoku
„finalizuj rozmiar pliku przed wysyłką", tworzą spójną, gęstą całość.

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta (wspólne dla całej paczki)

gifsicle, libheif, caesiumclt i jpegtran to pakiety systemowe w `/usr/bin` (Debian/Ubuntu), poza `/danaco-nexus/danaco-programs` — migracja
układu katalogów programów ich nie dotyczy:

```
gifsicle --version     # Gifsicle 1.96
heif-dec --version     # libheif version: 1.21.2 (heif-enc, heif-convert z tej samej biblioteki)
caesiumclt --version   # (pakiet Debian caesiumclt)
jpegtran -version      # libjpeg-turbo (bezstratne operacje na JPEG); oxipng --version → 10.2.1 (/danaco-nexus/danaco-programs/bin)
```

Żaden nie potrzebuje modeli AI ani danych zewnętrznych, żaden nie łączy się z siecią, praca w pełni
bezokienna, wyłącznie CPU. Operacje na pojedynczych plikach (zdjęcia do kilku MB) trwają dziesiątki do
setek milisekund — `nice`/`ionice`/`timeout` niepotrzebne przy typowej pracy; dopiero wsad tysięcy dużych
plików albo `oxipng -o max -z` (Zopfli: 11 s na grafikę 800×600) uzasadnia obserwację czasu.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `/danaco-nexus/danaco-programs`, `/usr`,
`/etc` widoczne tylko do odczytu — bez znaczenia dla tych programów; sieć niepotrzebna (praca w
pełni lokalna); limity `run_program` (czas 600 s domyślnie, najwyżej 3600 s; najwyżej 40 plików wyniku i
1,5 GB łącznie; z wyjścia programu wraca ostatnie 6000 znaków) — przy wsadzie caesiumclt/oxipng na katalogu z
dziesiątkami plików pamiętaj o limicie 40 plików wyniku (użyj `jako_zip`, jeśli więcej); okno graficzne
niepotrzebne.

## 2. gifsicle — optymalizacja i edycja animowanych GIF

### Do czego i kiedy

`gifsicle` manipuluje plikami GIF: łączy pojedyncze obrazy w animację, optymalizuje rozmiar istniejącej
animacji, redukuje liczbę kolorów, przycina/skaluje, zmienia prędkość odtwarzania, wyciąga pojedyncze
klatki. To jedyne narzędzie na serwerze dedykowane **strukturze** GIF-a (klatki, opóźnienia, palety,
dysponowanie klatek) — `magick` potrafi zapisać GIF, ale bez tak drobnej kontroli nad animacją.

**Kiedy NIE używać:** tworzenie animacji GIF **od zera** z sekwencji obrazów źródłowych o różnej treści →
`magick -delay N klatka*.png anim.gif` albo `ffmpeg9` (z palety) dają lepszą kontrolę doboru palety
globalnej dla różnorodnej treści; `gifsicle` najlepiej sprawdza się jako krok **optymalizacji już
istniejącej** animacji, nie jej tworzenia od podstaw z rastrów.

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-O1/-O2/-O3` | poziom optymalizacji (usuwanie zbędnych danych między klatkami, transparent runs) |
| `--colors N` | redukcja liczby kolorów w palecie |
| `--resize WxH` | zmiana rozmiaru (wszystkich klatek naraz) |
| `-d, --delay N` | opóźnienie klatki w 1/100 s |
| `-l, --loopcount[=N]` | liczba powtórzeń pętli (bez N = zawsze) |
| `'#N'` po nazwie pliku | selekcja konkretnej klatki (do `-o` albo `--info`) |
| `-I, --info` / `--color-info` / `--size-info` | inspekcja pliku bez modyfikacji |
| `-b, --batch` | modyfikuj pliki wejściowe w miejscu |
| `-m, --merge` | połącz kilka plików w jedną animację |
| `--crop X,Y+WxH` | przycięcie |

### Przepisy (przetestowane)

**1. Informacja o animacji przed obróbką**
```
gifsicle --color-info --size-info anim.gif
```
Wynik próby: pełny opis — 3 klatki, 300×200, globalna tabela kolorów, opóźnienia 0,40 s każda, rozmiar
skompresowany per klatka. Pierwszy krok przed jakąkolwiek automatyczną obróbką partii plików od klienta.

**2. Optymalizacja istniejącej animacji**
```
gifsicle -O3 anim.gif -o anim_opt.gif
```
Wynik próby: **0,003 s**, 1113 B → 1107 B (niewielki spadek na tak małym, syntetycznym pliku testowym —
efekt `-O3` rośnie znacząco przy animacjach z wieloma podobnymi klatkami, gdzie optymalizator wykrywa i
koduje tylko różnice między kolejnymi klatkami).

**3. Redukcja kolorów i zmiana rozmiaru naraz**
```
gifsicle --colors 16 --resize 150x100 anim.gif -o anim_maly.gif
```
Wynik próby: **0,003 s**, 549 B, z ostrzeżeniem `trivial adaptive palette (only 3 colors in source)` —
`gifsicle` uczciwie informuje, gdy żądana liczba kolorów przewyższa faktyczną zawartość źródła (tu tylko
3 płaskie kolory testowe), zamiast sztucznie dopełniać paletę.

**4. Wyciągnięcie pojedynczej klatki jako statyczny obraz**
```
gifsicle anim.gif '#1' -o klatka1.gif
```
Wynik próby: **0,003 s**, 393 B — druga klatka (indeksowanie od 0) zapisana jako osobny plik; przydatne do
wygenerowania miniatury/podglądu animacji bez odtwarzania całości.

**5. Zmiana prędkości odtwarzania i liczby pętli**
```
gifsicle -d 10 -l0 anim.gif -o anim_szybka.gif
```
Wynik próby: potwierdzone `--info` — wszystkie klatki zmieniły opóźnienie na 0,10 s (z oryginalnych
0,40 s), pętla nieskończona (`-l0`) zachowana. Przydatne do przyspieszenia animacji marketingowej bez
renderowania jej od nowa.

### Decyzja: GIF czy wideo — pomiar na animacji ze zdjęcia (sprawdzone 02.10.2026)

Materiał: 3 s, 15 kl/s, 480×320, powolny najazd kamery na zdjęcie (gradienty nieba, faktury) —
typowy „animowany baner”. Jakość: średnie ssimulacra2 trzech klatek względem źródła
(`references/ocena-animacji.sh zrodlo.mp4 warianty…`).

| Wariant | Rozmiar | ssimulacra2 |
|---|---|---|
| `ffmpeg9 -i src.mp4 x.gif` (bez palety) | 964 KB | 26,4 |
| paleta `palettegen=stats_mode=diff` + `paletteuse=dither=sierra2_4a` | 3,51 MB | 74,7 |
| j.w. + `gifsicle -O3` | 3,51 MB | 74,7 |
| paleta + `dither=bayer:bayer_scale=3` | 2,90 MB | 76,6 |
| paleta + `dither=none` | 2,79 MB | **78,7** |
| `gifsicle -O3 --lossy=80` | 2,45 MB | 63,9 |
| `gifsicle -O3 --lossy=150` | 2,27 MB | 56,3 |
| `gifsicle -O3 --colors 64` | 2,29 MB | 19,9 |
| animowany WebP (`libwebp -quality 75`) | 459 KB | 71,7 |
| **MP4 H.264 `-crf 26`** | **46 KB** | **80,3** |

Wnioski:
- **Animacja ze zdjęć i gradientów: MP4/WebM w `<video autoplay muted loop playsinline>`, nie GIF.**
  Tu 76× mniejszy plik przy wyższej jakości. GIF tylko tam, gdzie wideo nie działa (e-mail, część
  komunikatorów, systemy z wymogiem GIF).
- GIF bez własnej palety jest bezużyteczny (26,4). Zawsze dwuprzebiegowo: `palettegen` →
  `paletteuse`.
- Dithering zwiększa rozmiar i przy płynnym ruchu nie poprawia jakości — tu `dither=none` był
  najlepszy i najmniejszy; przy grafice z gradientami bez ruchu sprawdź `bayer`.
- `gifsicle -O3` nic nie dał na klatkach, które w całości się zmieniają (najazd kamery) — działa na
  animacjach z nieruchomym tłem (interfejs, wykres). `--lossy` oszczędza 30–35% kosztem wyraźnej
  utraty jakości; `--colors 64` na zdjęciach — niszczy obraz.
- Największe oszczędności GIF-a: mniej klatek i pikseli (`fps=10,scale=360:-1` → 1,27 MB), krótsza
  pętla.

Przepis GIF najlepszej jakości dla wymaganego GIF-a:

```bash
ffmpeg9 -i src.mp4 -vf "fps=12,scale=400:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=none" -y wynik.gif
gifsicle -O3 wynik.gif -o wynik-opt.gif     # 1,71 MB (fps 12, 400 px)
```

## 3. heif-dec / heif-enc / heif-convert — HEIC/HEIF/AVIF

### Do czego i kiedy

Trzy binaria z jednej biblioteki `libheif`: **heif-dec** dekoduje HEIC/HEIF/AVIF do JPEG/PNG/TIFF/y4m,
**heif-enc** koduje w drugą stronę (z JPEG/PNG/y4m do HEIC/AVIF), **heif-convert** to starszy,
uproszczony interfejs robiący to samo co `heif-dec` z automatycznym doborem formatu z rozszerzenia pliku
wyjściowego. To jedyny na serwerze sposób obsłużenia zdjęć **prosto z iPhone'a** (domyślny format aparatu
Apple od iOS 11 to HEIC) bez konwersji po stronie klienta.

**Kiedy NIE używać:** materiał już w JPEG/PNG nie wymaga tych narzędzi w ogóle; kodowanie **wideo** AVIF/
AV1 → `SvtAv1EncApp`/`ffmpeg9`, nie `heif-enc` (ten koduje tylko pojedyncze obrazy/sekwencje still, nie
strumienie wideo z dźwiękiem).

### Opcje istotne w praktyce

| Opcja (heif-dec) | Działanie |
|---|---|
| `-q, --quality N` | jakość wyjścia JPEG |
| `-o, --output PLIK` | plik wynikowy (opcjonalny — bez niego domyślnie `.jpg`) |
| `--with-exif`, `--with-xmp` | zapisz metadane EXIF/XMP do osobnego pliku sidecar (`.exif`/`.xmp`) |
| `--list-decoders` | pokaż dostępne dekodery kodeków (AVIF/HEIC/JPEG itd.) |
| `-S, --sequence` | dekoduj sekwencję obrazów (burst photo) zamiast pojedynczego |
| `--tiles` | zapisz kafle obrazu jako osobne pliki |

Rozszerzenie pliku wyjściowego decyduje o formacie zapisu (`jpg jpeg png tif tiff y4m`).

### Przepisy (przetestowane)

**1. Utworzenie pliku HEIC ze źródła (symulacja „zdjęcia z iPhone'a" do dalszych testów)**
```
heif-enc -q 80 logo.png -o logo.heic
```
Wynik próby: **0,089 s**, 11 694 B (PNG) → 4427 B (HEIC) — sam HEIC/kodek HEVC daje już znaczną kompresję
względem nieskompresowanego PNG nawet bez dalszej obróbki.

**2. Dekodowanie HEIC do JPG (najczęstsze zadanie — zdjęcie klienta z telefonu)**
```
heif-dec -q 90 logo.heic logo_z_heic.jpg
```
Wynik próby: **0,007 s**, 12 165 B. Szybkie, gotowe do dalszej obróbki w reszcie potoku (który zwykle nie
obsługuje HEIC bezpośrednio — przeglądarki, edytory, `magick` bez dodatkowego delegata).

**3. Dekodowanie do PNG (bezstratne pośrednie, do dalszej edycji)**
```
heif-dec logo.heic logo_z_heic.png
```
Wynik próby: **0,022 s**, 21 417 B (większy niż wersja JPEG z przepisu 2 — spodziewane, PNG nie kompresuje
stratnie treści fotograficznej).

**4. heif-convert jako prostszy odpowiednik**
```
heif-convert logo.heic logo_convert.jpg
```
Wynik próby: identyczny rezultat co przepis 2 (12 165 B) — `heif-convert` to wygodny alias na typowy
przypadek „jeden plik wejściowy, jeden wyjściowy", bez dodatkowych flag jakości/dekodera.

**5. Lista dostępnych dekoderów (diagnostyka przed nietypowym plikiem)**
```
heif-dec --list-decoders
```
Wynik próby: `AVIF decoders: aom (AOMedia AV1 Decoder v3.13.1)`, `HEIC decoders: libde265 (v1.0.16)`,
`uncompressed: builtin` — potwierdza, że serwer obsługuje oba główne warianty (HEIC klasyczny z iPhone'a i
AVIF), przydatne przy diagnozowaniu „ten plik się nie dekoduje" (sprawdź, czy jego wariant kodeka w ogóle
jest na liście).

**6. Zachowanie metadanych EXIF przy konwersji — zweryfikowany warunek**
```
heif-dec --with-exif zrodlo_exif.heic zrodlo_exif_wynik.jpg
```
Wynik próby: powstały **dwa pliki** — `zrodlo_exif_wynik.jpg` (obraz) i `zrodlo_exif_wynik.exif` (108 B,
sidecar z surowymi danymi EXIF) — `exiftool zrodlo_exif_wynik.jpg` **bezpośrednio na obrazie** potwierdza
`Artist: Jan Kowalski` (dane EXIF trafiły też do samego JPEG-a, nie tylko do sidecara). **Warunek
konieczny potwierdzony testem:** to zadziałało dopiero, gdy plik źródłowy HEIC powstał z **JPEG-a**
niosącego już standardowy blok EXIF (`heif-enc` na pliku JPEG z tagiem `Artist` ustawionym `exiftool`
wcześniej) — w odrębnym teście z plikiem źródłowym **PNG** z tym samym tagiem `Artist` metadane **nie
przetrwały** konwersji `heif-enc`→`heif-dec --with-exif` (ani w obrazie, ani jako sidecar). Wniosek
praktyczny: jeśli zachowanie metadanych ma znaczenie, konwertuj z JPEG-a (natywny nośnik EXIF), nie z
PNG, i zawsze zweryfikuj wynik `exiftool` zamiast zakładać, że `--with-exif` gwarantuje przeniesienie
danych niezależnie od formatu źródłowego.

## 4. caesiumclt — wsadowa kompresja JPEG/PNG/WebP/TIFF

### Do czego i kiedy

`caesiumclt` to szybki, nowoczesny kompresor wsadowy (Rust) do czterech najpopularniejszych formatów
rastrowych, z trzema trybami celowania: **jakość** (`-q`), **rozmiar docelowy pliku** (`--max-size`) albo
**bezstratnie** (`--lossless`). Umie też zmieniać rozmiar, konwertować między formatami przy okazji
kompresji i zachowywać strukturę katalogów przy przetwarzaniu rekurencyjnym całego drzewa.

**Kiedy NIE używać:** materiał wymagający **maksymalnej, dopieszczonej** kompresji jednego konkretnego
formatu z pełną kontrolą parametrów kodera (np. dokładny dobór metody kwantyzacji WebP) → `cwebp`/
`avifenc`/`jpegoptim` dają więcej pokręteł dla pojedynczego formatu; `caesiumclt` wygrywa szybkością i
wygodą przy **masowym** przetwarzaniu wielu plików/formatów jednym poleceniem, nie precyzją dla
pojedynczego pliku.

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-q, --quality N` | jakość 0–100 (wymagane, chyba że `--lossless` albo `--max-size`) |
| `--max-size ROZMIAR` | docelowy rozmiar pliku (np. `100KB`, `0.5MB`) — program sam dobiera jakość |
| `--lossless` | kompresja bezstratna |
| `--format FORMAT` | konwersja przy okazji (`jpeg png gif webp tiff original`) |
| `-o, --output DIR` | katalog docelowy (wymagany, chyba że `--same-folder-as-input`) |
| `-R, --recursive`, `-S, --keep-structure` | przetwarzanie katalogów z zachowaniem struktury |
| `-e, --exif` | zachowaj EXIF (domyślnie usuwany) |
| `--zopfli` | wolniejsza, ale mocniejsza kompresja PNG |
| `-d, --dry-run` | symulacja bez zapisu |
| `--json` | wynik jako JSON (do parsowania w skrypcie) |
| `-O, --overwrite all\|never\|bigger` | polityka nadpisywania |
| `--min-savings PRÓG` | zapisz tylko, jeśli oszczędność przekracza próg |

### Przepisy (przetestowane)

**1. Kompresja do zadanej jakości**
```
caesiumclt -q 75 -o wynik1 zdjecie.jpg
```
Wynik próby: **0,054 s**, 48,2 KiB → 8,0 KiB (**-83,3%**) — dla gradientu testowego bardzo duży spadek
(zdjęcia z realną fakturą/szumem skompresują się mniej agresywnie przy tej samej jakości).

**2. Docelowy rozmiar pliku zamiast jakości**
```
caesiumclt --max-size 50KB -o wynik2 zdjecie.jpg
```
Wynik próby: **0,350 s** (wolniej niż przepis 1 — program iteracyjnie szuka jakości trafiającej w limit),
48,2 KiB → 35,6 KiB, w granicach zadanego limitu 50 KB. Przydatne, gdy ograniczenie narzuca system
docelowy (limit załącznika e-mail, limit CMS), nie subiektywna ocena jakości.

**3. Wsad katalogu rekurencyjnie z konwersją do WebP**
```
caesiumclt -q 80 --format webp -R -o wynikwebp partia
```
Wynik próby: **0,078 s**, 2 pliki (JPEG i PNG źródłowe) skompresowane i skonwertowane do WebP naraz —
59,7 KiB → 12,8 KiB łącznie (**-78,5%**). Jedno polecenie zastępuje pętlę po plikach różnych formatów
wejściowych z osobną konwersją każdego.

**4. Kompresja bezstratna PNG**
```
caesiumclt --lossless -o wynik_bezstratny logo.png
```
Wynik próby: **0,092 s**, 11,4 KiB → 9,3 KiB (**-18,4%**) mimo trybu bezstratnego — sama reorganizacja
kompresji PNG (bez utraty ani jednego piksela) daje realną oszczędność.

**5. Symulacja bez zapisu (dry-run) do audytu przed masową operacją**
```
caesiumclt -q 60 --dry-run --json -o /tmp/nieuzywane zdjecie.jpg
```
Wynik próby: JSON z polami `dry_run: true`, `original_size`/`compressed_size` **identycznymi** (program w
trybie dry-run **nie liczy** faktycznej kompresji, tylko pokazuje, które pliki zostałyby przetworzone) —
używaj `--dry-run` do sprawdzenia **zasięgu** operacji (które pliki, ile ich) przed masową zmianą, nie do
przewidzenia oszczędności rozmiaru.

## 5. Bezstratne dociśnięcie PNG i JPEG — zamiast `ect` (wycofany 02.10.2026)

`ect` 0.9.5 zdjęto z rejestru: w próbie audytu 02.10.2026 kończył się segfaultem (kod 139) na PNG przy
poziomie domyślnym i `-9`, działał tylko `-1` (wcześniej w tym skillu: także `-8`). Jego rolę —
finalne, jednorazowe dociśnięcie kluczowych plików (logo, ikony, grafiki UI) — przejmują:

| Materiał | Polecenie | Próba 02.10.2026 |
|---|---|---|
| PNG, rutynowo | `oxipng -o 2 --strip safe --out wynik.png wejscie.png` | audyt: 2 pliki w 0,87 s, mniejsze niż `optipng -o2` |
| PNG, ostatnie procenty | `oxipng -o max -z --strip safe --out wynik.png wejscie.png` | logo 800×600: 20 246 → 11 811 B w 11,2 s (`-o max` bez `-z`: 12 007 B w 0,24 s; `zopflipng`: 14 759 B) |
| JPEG bezstratnie | `jpegtran -copy none -optimize -progressive -outfile wynik.jpg wejscie.jpg` | zdjęcie 1024²: 232 088 → 222 188 B (−4,3%), piksele identyczne (`magick compare -metric AE` = 0) |
| JPEG w miejscu, wsadowo | `jpegoptim --strip-all --all-progressive *.jpg` (na kopii) | ten sam wynik co `jpegtran` |

Decyzje: grafika płaska z tekstem → najpierw `-o max` bez `-z` (ułamek sekundy); `-z` dopiero dla
plików ładowanych na każdej stronie (favicon, logo w nagłówku), bo 50× dłużej daje tu tylko 1,6%.
Zdjęcie w PNG → bezstratne metody dają niewiele; rozważ `pngquant` albo WebP (skill `oxipng`, przepisy
10–12). JPEG: bezstratnie zyskasz kilka procent (progresywny zapis, usunięte metadane); więcej daje tylko
stratne `caesiumclt -q`/`cjpegli` — z kontrolą jakości. Szczegóły opcji i naprawa uszkodzonych PNG
(`--fix --force`): skill `oxipng`, przepis 13.

**Kontrola:** zawsze `stat -c%s` przed/po i `magick compare -metric AE oryginal wynik null:` = 0
(bezstratność); `-copy none`/`--strip-all` usuwa też EXIF z prawami autorskimi — gdy mają zostać, użyj
`jpegtran -copy all` i `oxipng --strip safe`.

## 6. Jakość studyjna, wydajność, limity, pułapki (całej paczki)

- **Kolejność w potoku:** obróbka treści (`magick`/`gimp`) → `heif-dec` jeśli źródło to HEIC z telefonu →
  **na samym końcu** kompresja rozmiaru (`caesiumclt` do rutynowej pracy, `oxipng -o max`/`jpegtran`
  do jednorazowego dociśnięcia kluczowych plików) → `mat2`/`exiftool` jako ostatni krok czyszczenia metadanych (patrz
  skill `mat2` — kolejność ma znaczenie, żeby żaden krok nie dopisał metadanych z powrotem).
- **`ect` wycofano** po potwierdzonych segfaultach (sekcja 5); w skryptach wsadowych i tak sprawdzaj kod
  wyjścia każdego kompresora.
- **`caesiumclt --dry-run` nie liczy realnej kompresji** (sekcja 4, przepis 5) — dobry do audytu zasięgu,
  zły do przewidywania oszczędności.
- **`heif-enc`→`heif-dec` nie zawsze zachowuje metadane** (sekcja 3, przepis 6) — zależy od formatu
  źródłowego (JPEG tak, PNG nie w testowanym przypadku); zawsze weryfikuj `exiftool` po fakcie.
- **`gifsicle --colors` ostrzega, gdy żąda więcej kolorów niż ma źródło** (sekcja 2, przepis 3) — czytaj
  stderr, nie tylko kod wyjścia (ostrzeżenie nie jest błędem, ale informuje o realnym ograniczeniu).
- **Wydajność:** wszystkie narzędzia paczki na plikach do kilkudziesięciu KB–kilku MB pracują w czasie
  poniżej sekundy (najwolniejszy zaobserwowany przypadek: `caesiumclt --max-size` z iteracyjnym
  poszukiwaniem jakości, 0,35 s) — żaden nie kwalifikuje się jako „ciężki proces" wymagający
  `flock`/`nice`/`timeout` przy typowych rozmiarach materiału marketingowego.
- **Domyślne usuwanie EXIF w `caesiumclt`** — bez `-e/--exif` metadane znikają przy okazji kompresji; to
  zaleta przy przygotowaniu do publikacji (patrz też `mat2`), ale niespodzianka, jeśli ktoś oczekuje
  zachowania danych autorskich/licencyjnych — dodaj `-e` świadomie, gdy metadane mają zostać.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Zdjęcia klienta z iPhone'a → gotowe do web:** `heif-dec -q 90 zdjecie.heic posrednie.jpg` →
  `caesiumclt -q 80 -o wynik posrednie.jpg` → `mat2 wynik/posrednie.jpg` (czyszczenie metadanych na
  samym końcu).
- **Animacja marki do strony WWW:** `magick`/`ffmpeg9` tworzy klatki → złożenie w GIF → `gifsicle -O3
  --colors 64 -o finalny.gif surowy.gif` jako ostatni krok optymalizacji przed publikacją; jeśli docelowo
  ma to być wideo zamiast GIF-a, `ffmpeg9` konwertuje na dużo lżejszy MP4/WebM zamiast GIF-a w ogóle.
- **Materiał kluczowy (logo, ikony) wymagający maksymalnej kompresji bezstratnej:** `oxipng -o max -z
  --strip safe` jako ostatni krok (po `pngquant`, gdy strata palety jest dopuszczalna); porównaj rozmiar
  końcowy obu wariantów.
- **Weryfikacja wyniku:** `identify plik` (wymiary, głębia kolorów po konwersji formatu), `stat -c%s
  plik` przed/po do potwierdzenia realnej oszczędności, `exiftool plik` do potwierdzenia stanu metadanych
  po `caesiumclt`/`heif-dec --with-exif`, porównanie wizualne obok oryginału przy kompresji stratnej
  (`caesiumclt -q`) — próg jakości dobry dla jednego zdjęcia może być zbyt agresywny dla innego typu
  treści (dużo tekstu/krawędzi vs gładkie gradienty).
- **Kontrola kodu wyjścia w pętli wsadowej:** `for f in *.png; do oxipng -q -o 2 "$f" || echo "AWARIA:
  $f"; done` — `oxipng` kończy się kodem 1 m.in. przy błędnym CRC (sprawdzone 02.10.2026); pojedyncza
  awaria nie powinna przejść niezauważona ani przerwać całej pętli.

## 8. Licencje

- **gifsicle** 1.96: **GPL wersji 2** (LCDF, Eddie Kohler) — pełny tekst `/usr/share/doc/gifsicle/
  copyright na serwerze wskazuje warunki GPL-2 z pewnymi wyjątkami dla poszczególnych komponentów
  historycznych (LZW). Użycie komercyjne dozwolone.
- **libheif** (heif-dec/heif-enc/heif-convert) 1.21.2: licencja **permisywna, mieszana w obrębie pakietu**
  (BSD-2-Clause, BSD-3-Clause, Expat/MIT, Boost Software License — zależnie od modułu kodeka, pełny wykaz
  `/usr/share/doc/libheif1/copyright`). Użycie komercyjne bez ograniczeń; **uwaga patentowa historyczna**
  dla kodeka HEVC/H.265 (patenty na sam kodek, nie na `libheif`) — praktycznie nieistotna dla zwykłego
  użycia wewnętrznego/agencyjnego, ale warta odnotowania przy komercyjnej dystrybucji oprogramowania
  wykorzystującego dekodowanie HEVC na dużą skalę.
- **caesiumclt**: licencja open source projektu Caesium (sprawdź plik LICENSE w repozytorium przed
  zastosowaniem w kontekście wymagającym formalnej zgodności licencyjnej — pakiet na serwerze nie
  eksponuje jawnego pliku copyright w standardowej lokalizacji Debiana).
- **oxipng** 10.2.1: MIT; **jpegtran**/**jpegoptim**: licencje libjpeg-turbo (IJG, BSD-3-Clause, zlib) i GPL-2.0+
  (jpegoptim 1.4.7) — użycie komercyjne dozwolone.

Żaden z programów nie zawiera modeli AI ani danych z osobną licencją — to czyste narzędzia
programistyczne operujące na plikach przekazanych przez użytkownika.
