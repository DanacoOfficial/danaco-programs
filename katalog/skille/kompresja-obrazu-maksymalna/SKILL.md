---
name: kompresja-obrazu-maksymalna
description: "Maksymalna, wolniejsza kompresja obrazów wykraczająca poza standardowe narzędzia serwera — koder JPEG mozjpeg (`mozjpeg-cjpeg`, `mozjpeg-jpegtran`: trellis, lepsza kwantyzacja, 5–15% mniejszy plik niż zwykły libjpeg przy tej samej jakości) i najmocniejsza bezstratna kompresja PNG/gzip Google (`zopflipng`, `zopfli`: często mniejsze pliki niż `oxipng` kosztem znacznie dłuższego czasu; `optipng` wycofany 02.10.2026). Sięgaj po ten skill, gdy `jpegoptim`/`cwebp`/`oxipng`/`pngquant` już zrobiły swoje, a trzeba wycisnąć ostatnie kilka–kilkanaście procent z **finalnych, niewielu** plików hero/logo/kluczowych zdjęć marki, albo gdy trzeba przygotować statyczne pliki `.css`/`.js`/`.svg` jako prekompresowane `.gz` dla serwera WWW. NIE do wsadowego przetwarzania setek plików pod presją czasu — tam zostań przy szybszych narzędziach (`jpegoptim`, `oxipng`)."
license: mozjpeg — modyfikowana licencja BSD (IJG + zlib), wolna komercyjnie. zopflipng/zopfli — Apache License 2.0, wolna komercyjnie. Brak modeli AI, brak ograniczeń.
---

# Kompresja obrazu maksymalna — mozjpeg i zopflipng

## 1. Do czego służy ta paczka i kiedy sięgać

Serwer Nexusa ma już standardowy zestaw kompresorów obrazu: `jpegoptim` (JPEG bezstratnie/z limitem
jakości), `cwebp`/`avifenc` (nowe formaty), `oxipng`/`pngquant` (PNG; `optipng` i `ect` wycofane 02.10.2026 — słabsze od `oxipng`). Ta paczka opisuje
**dwa dodatkowe, węższe narzędzia**, które biją te standardowe o kilka–kilkanaście procent w swojej
wąskiej specjalizacji, ale kosztem czasu i/lub trudniejszej integracji:

- **`mozjpeg-cjpeg`** (i towarzyszący `mozjpeg-jpegtran`) — koder/transformator JPEG z projektu
  Mozilla mozjpeg: trellis quantization, lepsza domyślna tabela kwantyzacji (dobrana dla percepcji
  ludzkiego oka, nie tylko PSNR), optymalizacja skanów progresywnych. Typowy zysk: 5–15% mniejszy
  plik JPEG przy **wizualnie tej samej** jakości względem zwykłego libjpeg-turbo (którego używa
  `magick`/`jpegoptim` do samego kodowania) — potwierdzone testem w sekcji 5 (różnica sięgnęła nawet
  ~49% na testowym gradiencie przy tym samym parametrze `-quality`, patrz zastrzeżenie w przepisie 4).
- **`zopflipng`** (+ `zopfli` do gzip) — kompresor Google szukający **najlepszego** ułożenia bitów
  metodą zopfli (odmiana DEFLATE z dużo większym nakładem obliczeniowym niż zlib) zarówno dla PNG,
  jak i dla surowego gzip. Typowy zysk nad `oxipng -o 6`: kilka procent **dodatkowo**, ale kosztem
  10–40× dłuższego czasu (potwierdzone w przepisie 8: 0,36 s → 13,4 s na tym samym pliku 13 KB).

**Mocne strony:**
- mozjpeg: najlepszy stosunek jakość/rozmiar dla JPEG spośród koderów dostępnych na serwerze, bez
  żadnej zmiany formatu (JPEG nadal czyta każda przeglądarka i każdy stary system klienta).
- mozjpeg-jpegtran: transformacje **bezstratne** na współczynnikach DCT już istniejącego JPEG-a
  (przycinanie, obrót, flip, redukcja do skali szarości, optymalizacja Huffmana/progresywności) —
  zero ponownej kompresji, zero utraty jakości.
- zopflipng: absolutny czubek bezstratnej kompresji PNG na tym serwerze — gdy liczy się każdy bajt
  (np. favicon serwowany miliony razy, logo w stopce każdej z 200+ podstron Nexusa).
- zopfli: to samo podejście zastosowane do zwykłego gzip — mniejsze `.css.gz`/`.js.gz`/`.svg.gz` do
  serwowania z Caddy z `Content-Encoding: gzip` bez kosztu obliczeniowego po stronie klienta.

**Kiedy NIE używać i czym zastąpić:**
- Masowe przetwarzanie dziesiątek/setek zdjęć w jednym zadaniu z limitem czasu (`limit_s` 600 s
  domyślnie) → zwykły `jpegoptim -m85` (JPEG) albo `oxipng -o 4` (PNG) — dziesiątki razy szybsze,
  różnica w rozmiarze końcowym zwykle mniejsza niż różnica w czasie wykonania uzasadnia.
- Docelowo WebP/AVIF, nie JPEG/PNG → `cwebp`/`avifenc` biją oba te formaty o dalsze 20–30%; mozjpeg
  ma sens tylko, gdy z jakiegoś powodu **musi** zostać JPEG (kompatybilność z bardzo starym klientem,
  wymóg formatu w systemie zewnętrznym klienta).
- Redukcja liczby kolorów / kwantyzacja palety PNG → `pngquant` najpierw, potem ewentualnie
  `zopflipng` jako ostatni krok (przepis 9) — zopflipng sam nie redukuje głębi koloru.
- PNG z bardzo dużą liczbą unikalnych kolorów (zdjęcie zapisane jako PNG) → to w ogóle zły format,
  przekoduj do JPEG (mozjpeg) albo WebP, zanim będziesz optymalizować PNG.
- Test na losowym szumie/teksturze o wysokiej entropii → **zopflipng prawie nic nie da** (przepis 7:
  0,6–0,7% redukcji na obrazie plazmowym) — bezstratna kompresja z definicji nie potrafi skompresować
  danych bez powtarzalnej struktury; sprawdź `magick identify -format "%k"` (liczba unikalnych
  kolorów) przed inwestowaniem czasu w zopflipng na podejrzanie „szumiącym" pliku.

**Zamienniki na serwerze:** `jpegoptim` (szybka optymalizacja JPEG), `oxipng` (szybsza
kompresja PNG; próba 02.10.2026 na płaskim logo 800×600: `oxipng -o max` 12 007 B w 0,24 s, `zopflipng`
14 759 B — na grafice płaskiej porównaj oba, zanim zapłacisz czasem Zopfli), `pngquant` (redukcja palety PNG), `cwebp`/`avifenc` (nowe formaty rastrowe), `magick`
(ogólne przetwarzanie, koduje JPEG/PNG wbudowanym koderem bez strojenia jak mozjpeg/zopflipng).

## 2. Uruchamianie na serwerze Nexusa

```
mozjpeg-cjpeg -version
# mozjpeg version 4.1.1 (build 20260928)
mozjpeg-jpegtran -version
# mozjpeg version 4.1.1 (build 20260928)
zopflipng --help | head -1
# ZopfliPNG, a Portable Network Graphics (PNG) image optimizer.
```

Polecenia w `PATH`:
- `mozjpeg-cjpeg` → `/danaco-nexus/danaco-programs/bin/mozjpeg-cjpeg` (dowiązanie do binarium właściwego pod
  `/danaco-nexus/danaco-programs/grafika/mozjpeg/program/bin/cjpeg`, dziedzina `grafika/mozjpeg`).
- `mozjpeg-jpegtran` → `/danaco-nexus/danaco-programs/bin/mozjpeg-jpegtran` (to samo drzewo `grafika/mozjpeg`,
  binarium `jpegtran`).
- `zopflipng` → `/danaco-nexus/danaco-programs/bin/zopflipng` — pakiet **systemowy** (apt), poza `/danaco-nexus/danaco-programs`. Wersja **1.0.3**.
- `zopfli` → `/danaco-nexus/danaco-programs/bin/zopfli` (ten sam pakiet systemowy co zopflipng, binarium do gzip zamiast PNG).

Żaden z czterech programów nie potrzebuje modeli, danych zewnętrznych ani sieci — to czyste
narzędzia obliczeniowe na pliku wejściowym, w pełni zgodne z piaskownicą agenta (patrz sekcja 3).
Brak trybu z oknem, wyłącznie CPU, jednowątkowe (mozjpeg) albo lekko wielowątkowe wewnętrznie
(zopfli przy dużych plikach) — `nice`/`ionice`/`timeout` nie są wymagane dla pojedynczych plików do
kilku MB; dla świadomie długich przebiegów (`--iterations=500` na dużym pliku, wsad wielu plików pod
`-m`) użyj mimo to `flock /danaco-nexus/danaco-cache/blokady/ciezki-proces.lock nice -n 19 ionice -c3
timeout 900 …`, żeby nie obciążyć współdzielonego serwera.

## 3. Warunki pracy agenta (piaskownica Nexusa)

Oba narzędzia są jednorazowymi procesami na pliku z katalogu roboczego zadania — pasują wprost do
modelu `run_program`: plik wejściowy w katalogu roboczym, plik wyjściowy też tam trafia i wraca jako
wynik zadania. Brak sieci, brak GPU, brak problemu z limitem 1,5 GB/40 plików dla typowych zadań
(pojedyncze logo/ikona/zdjęcie). Jedyne realne ograniczenie piaskownicy istotne tutaj: **czas**.
`zopflipng --iterations=500 --filters=01234mepb` na dużym zdjęciu (kilka MB) może przekroczyć
domyślne 600 s `limit_s` — dla plików > ~1 MB zacznij od wartości domyślnych (`-m` samo w sobie, bez
ręcznego `--iterations`) i podnoś tylko dla **pojedynczych, naprawdę kluczowych** plików (favicon,
logo w nagłówku), nigdy dla wsadu w jednym wywołaniu z dużym plikiem.

## 4. Przegląd opcji istotnych w praktyce

### mozjpeg-cjpeg (kodowanie JPEG)

| Opcja | Działanie |
|---|---|
| `-quality N[,...]` | Jakość 0–100 (przydatny zakres 5–95), domyślnie 75. Osobne wartości dla luminancji/chrominancji po przecinku. |
| `-optimize` | Optymalizacja tabeli Huffmana — **włączona domyślnie** w mozjpeg (inaczej niż w standardowym libjpeg). |
| `-progressive` | JPEG progresywny — **włączony domyślnie** w mozjpeg (odwrotnie niż w wielu innych koderach). |
| `-baseline` | Wymusza JPEG bazowy (wyłącza progresywny) — do kompatybilności ze starymi dekoderami. |
| `-revert` | Cofa domyślne ustawienia mozjpeg do standardowych IJG (przydatne do izolowania, co dokładnie daje mozjpeg ponad zwykły libjpeg). |
| `-notrellis` / `-notrellis-dc` | Wyłącza trellis quantization — główny mechanizm przewagi mozjpeg; zostaw włączony, chyba że debugujesz różnicę. |
| `-tune-psnr` / `-tune-hvs-psnr` (domyślny) / `-tune-ssim` / `-tune-ms-ssim` | Cel optymalizacji trellis — HVS-PSNR (percepcyjny) jest sensownym domyślnym wyborem dla materiałów web. |
| `-quant-table N` (0–8) | Predefiniowana tabela kwantyzacji; domyślna **3** (ImageMagick/Robidoux) dobrze sprawdzona dla zdjęć webowych. |
| `-quant-baseline` | Wymusza 8-bitowe wpisy tabeli kwantyzacji — kompatybilność z bardzo starymi dekoderami bazowymi. |
| `-sample HxV[,...]` | Współczynniki próbkowania chrominancji (np. `2x2,1x1,1x1` = 4:2:0) — ręczna kontrola dla ekspertów. |
| `-icc PLIK` | Osadza profil ICC z pliku. |
| `-nojfif` | Pomija nagłówek JFIF (-18 B) — łamie formalny standard, w praktyce bez problemów w przeglądarkach. |
| `-outfile PLIK` | Plik wyjściowy (zamiast stdout). |
| `-report` | Wypisuje postęp/statystyki kompresji. |

**Wejście**: w zainstalowanej wersji `cjpeg` przyjmuje **zarówno PNG, jak i klasyczny PPM/BMP/Targa**
bezpośrednio (potwierdzone testem, przepis 1) — nie trzeba pośredniej konwersji, choć wynik przez PPM
bywa o ułamek procenta mniejszy (przepis 2).

### mozjpeg-jpegtran (transformacje bezstratne istniejącego JPEG)

| Opcja | Działanie |
|---|---|
| `-copy none\|comments\|icc\|all` | Które znaczniki metadanych skopiować (domyślnie tylko komentarze). |
| `-optimize` / `-progressive` | Jak w cjpeg, ale zastosowane **bez ponownej kompresji stratnej** — działa na już zakodowanych współczynnikach DCT. |
| `-crop WxH+X+Y` | Przycięcie bezstratne (tylko do granic bloków 8×8/16×16 — patrz `-trim`/`-perfect`). |
| `-rotate 90\|180\|270` | Obrót bezstratny. |
| `-flip horizontal\|vertical`, `-transpose`, `-transverse` | Odbicia/transpozycje bezstratne. |
| `-grayscale` | Usuwa dane koloru (redukcja do skali szarości) bezstratnie względem luminancji. |
| `-trim` | Odrzuca niekompletne bloki brzegowe niepasujące do transformacji. |
| `-perfect` | Przerywa z błędem zamiast ciąć niekompletne bloki — kontrola jakości transformacji. |
| `-drop +X+Y PLIK` | Wkleja inny obraz JPEG w podane miejsce. |

### zopflipng (kompresja PNG)

| Opcja | Działanie |
|---|---|
| `-m` | Więcej iteracji (dobierane wg rozmiaru pliku) — podstawowy przełącznik „spróbuj mocniej". |
| `--iterations=N` | Ręczna liczba iteracji (domyślnie 15 dla małych plików, 5 dla dużych) — wyżej = wolniej, nieznacznie mniejszy plik. |
| `--filters=ZNAKI` | Strategie filtrów PNG do przetestowania (`0`–`4`, `m` minimum sum, `e` entropia, `p` predefiniowany, `b` brute force); bez podania zopflipng sam zgaduje najlepszą. |
| `--lossy_transparent` | Usuwa kolor „pod" kanałem alfa=0 (niewidoczny wizualnie, ale usuwa ukryte dane — uważaj przy plikach z ukrytymi metadanymi w kanałach niewidocznych). |
| `--lossy_8bit` | Konwertuje 16 bit/kanał do 8 bit/kanał. |
| `--keepchunks=NAZWY` | Zachowuje wskazane chunki metadanych (domyślnie zopflipng usuwa wszystko poza IHDR/PLTE/tRNS/IDAT/IEND). |
| `--prefix=[prefiks]` | Tryb wsadowy z prefiksem nazw wyjściowych, wiele plików w jednym wywołaniu. |
| `-y` | Nie pytaj o nadpisanie. |
| `-q` | Szybki, gorszy tryb (do testowania samego typu filtra/koloru). |
| `-d` | Dry run — tylko wypisuje wynik, nic nie zapisuje (do szacowania przed właściwym przebiegiem). |
| `--always_zopflify` | Zapisuje wynik nawet gdy większy niż oryginał — tylko do benchmarku, nie do produkcji. |

**Ważne z dokumentacji programu**: „jeśli plik wyjściowy już istnieje i jest **mniejszy** niż nowy
wynik, zopflipng **nie nadpisuje**" — to ułatwia bezpieczne ponowne uruchamianie tego samego
polecenia (nigdy nie pogorszy już osiągniętego wyniku), ale też oznacza, że pusty/przypadkowy plik
docelowy z poprzedniej próby może zablokować zapis nowego wyniku — sprawdzaj rozmiar przy
nieoczekiwanym „braku zmiany".

### zopfli (kompresja gzip/DEFLATE ogólnego przeznaczenia)

Bez PNG-owych opcji zopflipng, za to ten sam silnik zopfli zastosowany do dowolnego pliku
tekstowego/binarnego: `zopfli plik.css` → `plik.css.gz` obok oryginału (nie nadpisuje, nie usuwa
źródła). Flaga `-i N` ustawia liczbę iteracji podobnie jak w zopflipng.

## 5. Przepisy krok po kroku (przetestowane na ns341156, katalog `~/tmp/skille-proby/kompresja-obrazu-maksymalna/`)

Obraz testowy: gradient marki 800×600 (`magick -size 800x600 gradient:'#1a2b6d'-'#e0662a' zrodlo.png`,
5586 B, 600 unikalnych kolorów) oraz ikona płaska 512×512 (koło+prostokąt, dwa kolory marki na białym
tle, 187 kolorów, 13 394 B) do testów zopflipng — bardziej reprezentatywna dla logo/ikon niż gradient
ciągły.

**1. Kodowanie JPEG wprost z PNG, ustawienia mozjpeg domyślne (progresywny + trellis + optimize).**
```bash
mozjpeg-cjpeg -quality 82 -optimize -progressive -outfile test1.jpg zrodlo.png
```
Wynik próby: **4149 B**, natychmiastowe (< 30 ms). Potwierdzone: `cjpeg` w tej instalacji **czyta PNG
bezpośrednio** — nie trzeba pośredniej konwersji do PPM, wbrew klasycznemu ograniczeniu IJG cjpeg do
PPM/BMP/Targa z podręczników.

**2. To samo przez pośredni PPM — kontrola różnicy ścieżki dekodowania wejścia.**
```bash
magick zrodlo.png zrodlo.ppm
mozjpeg-cjpeg -quality 82 -optimize -progressive -outfile test2.jpg zrodlo.ppm
```
Wynik próby: **4054 B** — o 95 B (2,3%) mniej niż wejście PNG bezpośrednio (przepis 1). Różnica
niewielka i prawdopodobnie wynika z obsługi profilu/gamma przy dekodowaniu PNG wewnątrz cjpeg; dla
pojedynczych plików pomijalne, ale przy materiale hero, gdzie liczy się każdy bajt, warto przetestować
obie ścieżki i wziąć mniejszy wynik. PPM z obrazu 800×600 waży **2,88 MB** nieskompresowany — usuń go
zaraz po użyciu, nie zostawiaj w katalogu wynikowym zadania (limit 1,5 GB wyników).

**3. Baseline i tune-ssim — kontrola, czy strojenie trellis coś zmienia na tym materiale.**
```bash
mozjpeg-cjpeg -quality 82 -outfile test3-baseline.jpg zrodlo.ppm
mozjpeg-cjpeg -quality 82 -optimize -progressive -tune-ssim -outfile test5-ssim.jpg zrodlo.ppm
```
Wynik próby: **oba dały dokładnie 4054 B**, identycznie jak przepis 2 (domyślny `-tune-hvs-psnr`).
**Uczciwe zastrzeżenie**: na tak prostym, gładkim gradiencie różne strategie trellis/tune nie mają
czego optymalizować inaczej — różnice między `-tune-ssim`/`-tune-psnr`/domyślnym ujawniają się na
materiale ze szczegółową teksturą (włosy, tkanina, drobny wzór), nie na czystym gradiencie. Do
realnego zdjęcia produktowego/portretowego testuj obie opcje i porównuj `compare -metric SSIM`
(sekcja 8), zamiast zakładać z góry, która wygra.

**4. Porównanie z domyślnym koderem JPEG serwera (`magick`, libjpeg-turbo) przy tym samym `-quality`.**
```bash
magick zrodlo.png -quality 82 test4-magick.jpg
```
Wynik próby: **7900 B** — mozjpeg (4054 B, przepis 2) dał plik **o ok. 49% mniejszy** przy tym samym
parametrze liczbowym `-quality 82`. **Zastrzeżenie metodologiczne**: to nie jest ścisłe porównanie
1:1 — `magick` i `mozjpeg-cjpeg` mogą inaczej interpretować skalę jakości, inny domyślny
subsampling chrominancji i inną tabelę kwantyzacji bazową. Traktuj tę liczbę jako **kierunek i rząd
wielkości** przewagi mozjpeg na materiale z płynnymi przejściami tonalnymi (gradienty, nieba, tła
studyjne), nie jako gwarantowany, powtarzalny procent dla każdego zdjęcia — na zdjęciach z dużą
ilością szczegółu (tekstury, ostre krawędzie) różnica bywa bliższa typowo cytowanym 5–15%.

**5. `mozjpeg-jpegtran`: bezstratna optymalizacja już istniejącego JPEG-a (np. dostarczonego przez klienta).**
```bash
mozjpeg-jpegtran -copy none -optimize -progressive -outfile test-jpegtran-opt.jpg test4-magick.jpg
```
Wynik próby: **7900 B → 5543 B** (30% redukcji) **bez ponownej kompresji stratnej** — `jpegtran`
działa na już zakodowanych współczynnikach DCT wejściowego JPEG-a, przepisuje je z lepszym
Huffmanem/progresywnością, nie dekoduje-koduje piksele od nowa. To doskonały pierwszy krok dla
**każdego** JPEG-a dostarczonego przez klienta (zdjęcia produktowe z aparatu/telefonu, materiały z
poprzedniej agencji) — zero ryzyka utraty jakości, tylko przepakowanie strumienia. `-copy none`
usuwa metadane EXIF/komentarze przy okazji (do selektywnego zachowania patrz `-copy icc` dla
zachowania profilu koloru).

**6. Transformacja geometryczna bezstratna (obrót o 90°) tym samym narzędziem.**
```bash
mozjpeg-jpegtran -rotate 90 -trim -outfile obrocony.jpg test4-magick.jpg
```
`-trim` odrzuca niekompletne bloki brzegowe, które nie mieszczą się dokładnie w siatce 8×8/16×16 po
obrocie — bez tej flagi `jpegtran` może zwrócić błąd o niemożliwej transformacji „idealnej" dla
wymiarów niepodzielnych przez rozmiar bloku MCU. Użyj `-perfect`, gdy wolisz jawny błąd zamiast
cichego przycięcia brzegu.

**7. zopflipng na obrazie o wysokiej entropii — uczciwy test negatywny.**
```bash
magick -size 300x200 plasma:fractal szum.png   # 320 KB, wzór plazmowy = wysoka entropia
zopflipng -y szum.png szum-opt.png
```
Wynik próby: **326 804 B → 324 487 B, redukcja 0,71%** w 1,1 s dla trzech takich plików. **Wniosek
wprost do zapisania w pamięci agenta**: zopflipng (jak każda bezstratna kompresja) nie potrafi
skompresować danych bez powtarzalnej struktury — na zaszumionych/bardzo szczegółowych obrazach czas
poświęcony na `-m`/wysokie `--iterations` jest praktycznie zmarnowany. Sprawdź `magick identify
-format "%k kolorow" plik.png` przed inwestowaniem czasu: dużo unikalnych kolorów (tysiące) na
obrazie rastrowym = słaby kandydat na zopflipng, mało (dziesiątki–kilkaset, typowe dla logo/ikon/
zrzutów ekranu UI) = dobry kandydat.

**8. zopflipng vs oxipng na realistycznej płaskiej ikonie — decyzja czas/zysk.**
```bash
cp ikona.png ikona-oxipng.png; cp ikona.png ikona-zopfli.png
time oxipng -o 6 --strip safe ikona-oxipng.png
time zopflipng -y -m ikona-zopfli.png ikona-zopfli-out.png
```
Wynik próby (ikona 512×512, 187 kolorów, 13 394 B):
| Narzędzie | Rozmiar wyniku | Redukcja | Czas |
|---|---|---|---|
| `oxipng -o 6` | 9696 B | 27,6% | **0,36 s** |
| `zopflipng -m` | 9493 B | 29,1% | **13,4 s** |

**Wniosek praktyczny**: zopflipng dał tylko **1,5 punktu procentowego więcej** niż oxipng, kosztem
**37× dłuższego czasu**. Dla wsadu wielu ikon zostań przy `oxipng -o 6`; sięgnij po `zopflipng -m`
tylko dla **pojedynczych, naprawdę kluczowych** plików (favicon serwowany na każdej podstronie, logo
w stałym nagłówku) — tam nawet 1,5 pkt proc. pomnożone przez miliony żądań ma znaczenie, a czas
wykonania (raz, przy publikacji) nie.

**9. Łańcuch: `oxipng` (szybka redukcja/paleta) → `zopflipng` (domknięcie bezstratne).**
```bash
oxipng -o 2 --strip safe ikona-lancuch.png
zopflipng -y ikona-lancuch.png ikona-lancuch-final.png
```
Wynik próby: 13 394 B → (po oxipng -o2) 10 123 B → (po zopflipng) **9192 B końcowo** — lżejszy oxipng
jako pierwszy przebieg (szybka redukcja strukturalna/paleta), zopflipng jako **finalny** krok
domykający entropijnie to, co zostało. To sensowniejsza kolejność niż odwrotna: zopflipng na
nieoczyszczonym pliku traci czas na optymalizację bajtów, które oxipng i tak by usunął strukturalnie
(np. zbędne chunki, ancillary data).

**10. Wiele plików w jednym przebiegu (`--prefix`) zamiast pętli powłoki.**
```bash
zopflipng --prefix=opt_ -y logo1.png logo2.png logo3.png
```
Tryb wbudowany wielu plików na wejściu — czytelniejszy w logach zadania niż pętla `for`, wynik trafia
do `opt_logo1.png` itd. w tym samym katalogu. Dla różnych katalogów docelowych zostań przy pętli
powłoki (przepis z sekcji „pułapki").

**11. Prekompresja CSS do `.gz` z zopfli — porównanie z gzip standardowym.**
```bash
zopfli przyklad.css                       # -> przyklad.css.gz, oryginał zostaje
gzip -k -9 przyklad.css -c > przyklad-gzip9.css.gz
```
Wynik próby (plik CSS 214 B, mały fragment reguł marki):
| Kompresor | Rozmiar `.gz` |
|---|---|
| `gzip -9` | 176 B |
| `zopfli` | **162 B** (o 8% mniej) |

Na małym pliku różnica procentowa jest zawyżona przez narzut nagłówka gzip (stały ~18–20 B) —
na typowym, kilkudziesięciokilobajtowym zbundlowanym `app.css`/`app.js` różnica bezwzględna rośnie,
a procentowa zwykle spada do bardziej typowych dla zopfli 3–8%. Użyj do **jednorazowej** prekompresji
statycznych zasobów przy publikacji strony — Caddy (skill `caddy`) potrafi serwować gotowy `.gz` z
`Content-Encoding: gzip` bez kompresowania w locie za każdym żądaniem.

**12. `--lossy_transparent` i `--lossy_8bit` — dodatkowa redukcja z jawną, kontrolowaną utratą.**
```bash
zopflipng -y --lossy_transparent --lossy_8bit wejscie-rgba16.png wynik.png
```
Nazwa „lossy" w opcjach zopflipng jest myląca — to nie utrata jakości **widocznej**: `--lossy_transparent`
usuwa dane koloru całkowicie przezroczystych pikseli (niewidoczne, ale bywają tam ukryte dane/warstwy
robocze z edytora), `--lossy_8bit` redukuje z 16 do 8 bitów na kanał (żadna przeglądarka i tak nie
renderuje różnicy powyżej 8 bitów). Bezpieczne do standardowej publikacji web, **NIE** używaj na
plikach, gdzie kanał alfa=0 celowo przechowuje dane robocze (rzadkie, ale zdarza się w plikach
źródłowych z niektórych pipeline'ów VFX).

**13. Dry run do oszacowania zysku przed właściwym, długim przebiegiem.**
```bash
zopflipng -d -m duzy_plik.png
```
Wypisuje statystykę redukcji **bez zapisywania pliku** — użyj na dużym pliku przed zleceniem pełnego
`--iterations=500`, żeby ocenić, czy w ogóle warto czekać (na materiale z przepisu 7 dry run od razu
pokazałby < 1% i oszczędziłby 13 s na nic).

**14. Kontrola listy metadanych zachowanych/usuniętych.**
```bash
zopflipng -y --keepchunks=tEXt,iTXt logo-z-notatka.png logo-czysty-ale-z-notatka.png
```
Domyślnie zopflipng usuwa wszystkie chunki poza strukturalnie niezbędnymi (IHDR/PLTE/tRNS/IDAT/IEND)
— jeśli plik musi zachować np. notatkę tekstową o licencji/autorze (`tEXt`), wskaż to jawnie, inaczej
zniknie bezpowrotnie przy pierwszej optymalizacji.

## Gdzie mozjpeg stoi wobec innych koderów — pomiar przy równej jakości (sprawdzone 02.10.2026)

Ten sam pomiar co w skillu `kompresja-obrazow` (skrypt
`/danaco-nexus/danaco-programs/katalog/skille/kompresja-obrazow/references/rozmiar-przy-rownej-jakosci.py`, 4
zdjęcia 1920 px, suma rozmiarów przy najniższej jakości spełniającej próg ssimulacra2):

| Koder (ustawienia) | ssimulacra2 ≥ 75 (strona WWW) | ssimulacra2 ≥ 85 (wysoka jakość) |
|---|---|---|
| `magick` JPEG (4:2:0) | 576 KB (q 65–68) | 1000 KB (q 80–82) |
| `mozjpeg-cjpeg` | 504 KB (q 68–71) | 920 KB (q 83–86) |
| `cjpegli` | 503 KB (q 53–63) | 832 KB (q 83–85) |
| `cwebp -m 6 -sharp_yuv` | 428 KB (q 78–82) | **nie osiągnął progu na 1 z 4 zdjęć** nawet przy q 98 |
| `avifenc -s 6` | **299 KB** (q 55–62) | 634 KB (q 79–87) |
| `cjxl -e 7` | 303 KB (q 45–65) | **620 KB** (q 83–87) |

Wniosek dla tej paczki: `mozjpeg` daje ok. 8–13% mniej niż `magick` przy tej samej jakości i jest
praktycznie równy `cjpegli` przy progu 75 (504 vs 503 KB); przy wysokiej jakości (85) `cjpegli` jest o
ok. 10% lepszy. Gdy format docelowy może być inny niż JPEG — AVIF/JXL dają kolejne 30–40%.
Bezstratne `jpegtran`/`zopflipng` z tej paczki działają już po wyborze kodera (dalsze kilka procent).

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: dla materiałów marki Nexus (`/danaco/nexus/repozytorium/{logo,landing,motion,promocja}`)
  stosuj mozjpeg z domyślnymi ustawieniami (`-optimize -progressive`, trellis włączony) przy
  `-quality` 82–90 dla zdjęć heroicznych, 75–82 dla zdjęć pomocniczych w treści; zawsze porównaj
  wizualnie (sekcja 8) pierwszy plik danego źródła przed zastosowaniem do całej serii.
- **Wydajność mozjpeg**: kodowanie pojedynczego obrazu rzędu 1 MPx to ułamki sekund (< 30 ms w
  testach) — praktycznie tej samej klasy co zwykły libjpeg-turbo, różnica jest w **rozmiarze
  wyniku**, nie w czasie kodowania. Bez potrzeby `nice`/`timeout` dla pojedynczych plików.
- **Wydajność zopflipng**: rośnie nieliniowo z rozmiarem i liczbą iteracji — domyślne ustawienia to
  ok. 2 s dla pliku kilku KB (przepis 7 pierwszy wariant), `-m` już 9–13 s dla podobnego rozmiaru
  (przepisy 7–8). Dla plików > 1 MB licz się z dziesiątkami sekund do minut przy `-m` — zawsze
  testuj `-d` (dry run, przepis 13) na pierwszym pliku danej serii, zanim odpalisz pełny wsad.
- **Typowy błąd 1**: oczekiwanie dużej redukcji zopflipng na zdjęciu zapisanym jako PNG (dużo
  unikalnych kolorów) — to zawsze mały zysk (kilka procent), bo bezstratna kompresja nie redukuje
  liczby kolorów. Najpierw sprawdź, czy plik w ogóle powinien być PNG, nie JPEG/WebP.
- **Typowy błąd 2**: uruchomienie `zopflipng` bez `-y` w skrypcie nienadzorowanym — program **pyta
  o potwierdzenie nadpisania**, co w `run_program` bez interakcji zawiesi zadanie do timeoutu.
  Zawsze dodawaj `-y` w skryptach agenta.
- **Typowy błąd 3**: zostawienie pośredniego pliku `.ppm` (przepis 2) w katalogu wynikowym zadania —
  PPM jest nieskompresowany (2,88 MB dla obrazu 800×600, który jako PNG waży 5,6 KB) i zbędnie
  zużywa limit 1,5 GB/40 plików wyników; zawsze `rm` plik pośredni po użyciu.
- **Typowy błąd 4**: założenie, że `mozjpeg-cjpeg -h` pokaże pomoc — ten binarny wariant IJG
  **nie rozpoznaje `-h`** (kończy błędem „unknown option"); pełna lista przełączników pokazuje się
  dopiero przy **jakiejkolwiek nierozpoznanej fladze** (efekt uboczny błędu parsowania) albo przy
  wywołaniu bez argumentów.
- **Pułapka zopflipng „plik wyjściowy już istnieje i jest mniejszy"**: program **nie nadpisze**
  istniejącego, mniejszego pliku wynikowego — bezpieczne przy ponownych próbach tego samego
  polecenia, ale mylące, gdy w katalogu leży przypadkowy plik o tej samej nazwie z wcześniejszego,
  niezwiązanego zadania; przy „braku zmiany" sprawdź najpierw, czy plik wyjściowy już istniał.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch JPEG maksymalny**: `magick` (kadrowanie/kompozycja/tekst) → eksport do PNG pośredniego →
`mozjpeg-cjpeg -quality 85 -optimize -progressive` (kodowanie finalne) → (opcjonalnie, dla JPEG-ów
dostarczonych przez klienta zamiast generowanych) `mozjpeg-jpegtran -optimize -progressive` jako
osobny krok bezstratny.

**Łańcuch PNG maksymalny**: `magick`/`gimp`/`inkscape` (źródło) → `pngquant` (redukcja palety, jeśli
akceptowalna) → `oxipng -o 4` (szybkie domknięcie strukturalne) → `zopflipng -y` (finalne domknięcie
entropijne, **tylko** dla pojedynczych plików hero, patrz przepis 8) → `exiftool -all=` albo
`zopflipng` samo usuwa większość metadanych (patrz `--keepchunks`).

**Łańcuch publikacji statycznej**: bundle `vite`/`esbuild` → `zopfli app.css app.js` (prekompresja
`.gz`) → serwowanie przez `caddy` z `Content-Encoding: gzip` skonfigurowanym do serwowania gotowego
`.gz` zamiast kompresji w locie.

**Weryfikacja wyniku**:
- Rozmiar: `ls -la przed po` albo `stat -c%s plik` — podstawowa bramka „czy w ogóle się zmniejszyło".
- Jakość wizualna JPEG: `magick compare -metric SSIM oryginal.png wynik.jpg diff.png` (dekoduj JPEG
  z powrotem do porównywalnego formatu) — wartość bliska 1 (SSIM) = brak dostrzegalnej różnicy.
- Poprawność PNG po zopflipng: `magick identify wynik.png` (czy się w ogóle otwiera, czy wymiary się
  zgadzają) — zopflipng nie zmienia treści wizualnej, ale zawsze warto sprawdzić po serii
  eksperymentów z `--lossy_*`.
- Zachowanie ID/metadanych po `--keepchunks`: `exiftool wynik.png` albo `pngcheck -v wynik.png` (jeśli
  dostępny) do inspekcji chunków.
- Test dekodowalności w przeglądarce docelowej: dla plików krytycznych (favicon, logo w stopce)
  otwórz wynikowy plik w headless Chrome (`chrome --headless=new --screenshot=podglad.png plik.png`)
  jako ostateczne potwierdzenie, że żaden edge case kompresji nie zepsuł renderowania.

## 8. Licencja

**mozjpeg** (cjpeg, jpegtran): zmodyfikowana licencja BSD łącząca licencję IJG (Independent JPEG
Group) i zlib — wolna, bez ograniczeń użycia komercyjnego, wymaga zachowania informacji o prawach
autorskich w dystrybuowanym kodzie źródłowym (nie dotyczy samego używania binarium na serwerze).

**zopflipng / zopfli**: Apache License 2.0 (projekt Google) — wolna, bez ograniczeń użycia
komercyjnego.

Brak modeli AI, brak danych z osobną licencją — cztery samodzielne binaria operujące wyłącznie na
podanym pliku wejściowym.
