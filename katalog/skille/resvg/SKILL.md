---
name: resvg
description: "Wierne, szybkie renderowanie plików SVG do PNG (i przez potok do innych formatów) na serwerze Danaco Nexus — podgląd logo i grafiki wektorowej, eksport ikon w wielu rozmiarach, wycinanie pojedynczego elementu SVG po ID, renderowanie tekstu i gradientów zgodnie ze specyfikacją SVG 1.1/2. Sięgaj po ten skill zawsze, gdy trzeba zamienić SVG (logo marki Nexus, ikonę z zestawu Iconify, eksport z Inkscape/Figmy) na rastrowy PNG do podglądu, publikacji web albo dalszej obróbki w ImageMagick/sharp, zwłaszcza gdy w grę wchodzi wierność renderowania tekstu, gradientów i masek — resvg jest dokładniejszy niż rsvg-convert."
---

# resvg — renderowanie SVG do PNG

## 1. Do czego służy i kiedy sięgać

`resvg` to samodzielny renderer SVG w Rust (biblioteka `usvg` + `resvg`, rdzeń też w `librsvg`-konkurencyjnym silniku używanym m.in. przez Figma/Typst do eksportu). Bierze plik `.svg` i zamienia go na rastrowy `.png` z wysoką wiernością wobec specyfikacji: poprawnie liczy gradienty, maski, clip-paths, filtry, `use`/`symbol`, ścieżki tekstowe zamienione na kontury.

**Mocne strony**: bardzo szybki (renderowanie prostego logo to 2–40 ms na tym serwerze), bezstanowy plik binarny bez zależności od przeglądarki czy silnika DOM, dokładniejsza interpretacja specyfikacji SVG niż starszy `rsvg-convert` (lepsze wsparcie dla `filter`, `mask`, `paint-order`, nowszych właściwości CSS), umie wyciąć pojedynczy element po `id` (`--export-id`) bez ręcznego dzielenia pliku, umie czytać/pisać przez `stdin`/`stdout` do potoków bez plików tymczasowych.

**Kiedy NIE używać i czym zastąpić**:
- **Edycja SVG** (przesuwanie węzłów, zmiana ścieżek) → `inkscape` (ma tryb wiersza poleceń do prostych operacji) albo ręczna edycja XML — resvg tylko renderuje, nie edytuje.
- **Optymalizacja/czyszczenie kodu SVG** (usunięcie zbędnych metadanych, spłaszczenie grup) przed publikacją na stronie → `svgo` — resvg nie modyfikuje pliku źródłowego.
- **Rasteryzacja PDF-a** (strona dokumentu, nie SVG) → `mutool draw` albo `pdftoppm`.
- **Renderowanie z pełnym wsparciem animacji SMIL/CSS albo interakcji JS w SVG** → `chrome`/`resvg` nie wykonuje animacji ani skryptów — do zrzutu klatki animowanego SVG użyj przeglądarki headless (`chrome --headless --screenshot`) albo Playwright.
- **Szybki podgląd „na oko” bez potrzeby wierności** (np. tylko sprawdzić, czy plik się w ogóle otwiera) → `rsvg-convert` jest zainstalowany systemowo i bywa nieco szybszy przy prostych plikach, ale przy tekście, gradientach i filtrach resvg jest wierniejszy — do materiałów marki zawsze resvg.
- **Eksport z warstwami/artboardami Figmy/Illustratora 1:1** → lepiej wyeksportować bezpośrednio z narzędzia źródłowego do PNG, jeśli dostępne; resvg dobrze radzi sobie z typowym SVG, ale nietypowe rozszerzenia formatu (np. efekty specyficzne dla Illustratora) mogą się różnić.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `resvg` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/resvg`, katalog programu: `/danaco-nexus/danaco-programs/grafika/resvg/program`. Wersja zainstalowana: **0.48.1** (`resvg --version` albo `resvg -V`). Program to pojedynczy plik binarny bez modeli — nie ma czego przenosić poza samym binarium.

**Licencja**: resvg (projekt `linebender/resvg`) jest rozwijany na podwójnej licencji **MIT / Apache-2.0** — w tej instalacji nie ma dołączonego pliku LICENSE (goły plik binarny), ale to standardowe licencjonowanie tego projektu źródłowego; obie opcje są wolne komercyjnie.

Praca w pełni bezokienna, tylko CPU, brak sieci przy normalnym użyciu. Jedyna zależność zewnętrzna, o której trzeba pamiętać w piaskownicy: **fontconfig i katalog fontów systemowych** — resvg do renderowania tekstu szuka fontów przez fontconfig (ten sam mechanizm co `fc-list`), a katalog `/danaco-nexus/danaco-programs/zasoby/kroje` jest w tej konfiguracji widoczny (`fc-list | grep -i kroje` to potwierdza). Zobacz krytyczną pułapkę z tekstem w sekcji 5 — **to jest najważniejsza rzecz do zapamiętania w tym skillu**.

## 3. Przegląd opcji istotnych w praktyce

Wywołanie podstawowe: `resvg [OPCJE] wejście.svg wyjście.png` (albo `-` zamiast nazwy pliku dla stdin/stdout, `-c` żeby wypisać PNG na stdout zamiast do pliku).

**Rozmiar wyjścia** — jeśli SVG ma `viewBox`, ustaw jeden z:
- `-w SZEROKOŚĆ` — skaluje proporcjonalnie do zadanej szerokości w pikselach.
- `-h WYSOKOŚĆ` — analogicznie do wysokości.
- `-z CZYNNIK` — mnożnik względem naturalnego rozmiaru SVG (np. `-z 4` = 4×).
- `--dpi DPI` — rozdzielczość używana przy jednostkach fizycznych (mm, cm, in) w SVG; domyślnie 96. Do materiałów drukowanych z SVG w jednostkach fizycznych ustaw realne DPI docelowe (150–300), inaczej wymiary w mm przeliczą się na piksele wg 96 DPI i wyjdą za małe.

**Tło**: domyślnie przezroczyste (kanał alfa zachowany — sprawdzone: `PaletteAlpha`/`TrueColorAlpha` w wyjściu ImageMagick). `--background KOLOR` wymusza jednolite tło (nazwa, `#fff`, `#fff000`) — przydatne, gdy docelowy format nie wspiera przezroczystości (JPEG) albo gdy PNG trafia na ciemne tło strony i potrzeba jawnej płyty.

**Wycinanie elementu**: `--export-id ID` renderuje tylko wskazany element (i jego dzieci) zamiast całej sceny — świetne do generowania osobnych plików ikon z jednego pliku „arkusza” SVG z wieloma symbolami. `--query-all` wypisuje listę wszystkich ID w pliku z ich bounding boxami (`id,x,y,width,height`) — używaj tego **przed** `--export-id`, żeby wiedzieć, co w ogóle da się wyciąć, i żeby wykryć pułapkę z zaginionym tekstem (patrz sekcja 5). `--export-area-page` przy `--export-id` zachowuje rozmiar całej strony zamiast przycinać do bboxa elementu (dobre, gdy potrzebujesz zachować pozycję elementu względem reszty kompozycji). `--export-area-drawing` (poza `--export-id`) przycina cały render do faktycznej zawartości zamiast rozmiaru `viewBox`.

**Fonty**: `--font-family`, `--serif-family`, `--sans-serif-family`, `--cursive-family`, `--fantasy-family`, `--monospace-family` ustawiają, na jaki realny font mapować rodzajowe nazwy CSS — **na tym serwerze generyczne nazwy (`sans-serif`, `serif` bez dodatkowej konfiguracji) się nie mapują (patrz sekcja 5), więc te opcje są w praktyce obowiązkowe przy tekście**. `--use-font-file PLIK` ładuje jeden konkretny font (wielokrotnie powtarzalne), `--use-fonts-dir KATALOG` ładuje cały katalog (np. `/danaco-nexus/danaco-programs/zasoby/kroje`), `--skip-system-fonts` wyłącza szukanie fontów systemowych (szybsze i deterministyczne, gdy chcesz mieć pewność, jakiego fontu użyto), `--list-fonts` wypisuje, co faktycznie się załadowało — dobre narzędzie diagnostyczne przy podejrzeniu, że tekst zniknął.

**Diagnostyka**: `--perf` wypisuje czasy poszczególnych faz (Reading/XML Parsing/FontDB/SVG Parsing/Rendering/Saving) — `FontDB` bywa najdroższą fazą przy pierwszym uruchomieniu (ładowanie bazy fontów systemowych, ok. 12 ms w próbie), warto to uwzględnić przy równoległym renderowaniu wielu plików (baza fontów cache'uje się per-proces, nie między procesami). `--quiet` wycisza ostrzeżenia (**nie używaj tej flagi podczas testowania nowego SVG** — ostrzeżenia o nierozpoznanych fontach czy błędnych wartościach koloru są jedynym sygnałem cichych błędów renderowania).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Testy w `resvg/proby/` na własnoręcznie napisanych plikach SVG (logo z gradientem, tekstem i kropką w barwach marki Nexus, prosta ikona kołowa).

**1. Podstawowy render logo do naturalnego rozmiaru**
```
resvg logo.svg out.png
```
Wynik: 21 ms, `400×200` PNG (dokładnie `viewBox` źródła), 13 456 B.

**2. Eksport logo w 2× rozdzielczości (retina/hi-dpi na stronę web)**
```
resvg -w 800 logo.svg out-2x.png
```
Wynik: 23 ms, `800×400`, 50 574 B — proporcje zachowane automatycznie z `-w`.

**3. Lista elementów do dalszego wycinania**
```
resvg --query-all logo.svg
```
Wynik: `plansza,0,0,400,200` / `kropka,36,76,48,48` (przy braku poprawnego fontu **element tekstowy nie pojawił się na liście w ogóle** — patrz przepis 4 i sekcja 5, to najważniejsza pułapka tego narzędzia).

**4. Naprawa zaginionego tekstu przez jawny font**
```
resvg --query-all logo-z-fontem-inter.svg
resvg -w 800 logo-z-fontem-inter.svg out-tekst.png
```
Po zamianie `font-family="sans-serif"` na `font-family="Inter"` (realny font zainstalowany w `/danaco-nexus/danaco-programs/zasoby/kroje` i widoczny w `fc-list`) element `tekst` pojawił się w `--query-all` z realnym bboxem (`tekst,110,79.06,203.55,41.14`) i wyrenderował się bez ostrzeżeń. Czas: 23 ms.

**5. Wycięcie pojedynczej ikony z arkusza SVG po ID**
```
resvg --export-id kropka logo.svg out-kropka.png
```
Wynik: 13 ms, plik przycięty do bboxa elementu — `48×48`, 774 B. Do zachowania pozycji względem całej kompozycji dodaj `--export-area-page`.

**6. Ikona z przezroczystym tłem do systemu ikon (favicon/PWA)**
```
resvg -w 256 ikona.svg out-256.png
```
Wynik: 2 ms (plik bardzo prosty), format wyjścia potwierdzony jako `TrueColorAlpha` — kanał alfa zachowany bez dodatkowych flag, gotowe do użycia jako ikona PWA marki Nexus.

**7. Płyta pod tło niewspierające przezroczystości**
```
resvg --background "#0B0B12" -w 800 logo.svg out-na-ciemnym.png
```
Wymuszenie tła w kolorze marki (Aurora dark) zamiast przezroczystości — do eksportu JPEG albo miniatury social media.

**8. Render pod druk z jednostkami fizycznymi (300 DPI)**
```
resvg --dpi 300 -w 1200 logo-z-fontem-inter.svg out-300dpi.png
```
37 ms. Pamiętaj: `--dpi` ma znaczenie tylko dla elementów SVG opisanych w mm/cm/in — jeśli plik jest cały w `viewBox`/pikselach (typowe dla eksportu z Figmy/Inkscape), `-w`/`-z` liczy się niezależnie od DPI.

**9. Potok bez plików pośrednich: SVG → PNG na stdout → konwersja do WebP**
```
cat logo.svg | resvg - -c | magick png:- out.webp
```
22 ms łącznie. Ostrzeżenie do zapamiętania: przy czytaniu z `stdin` resvg nie zna katalogu pliku źródłowego, więc **względne odwołania do zasobów (obrazy, fonty przez `@font-face url()`) w SVG się nie rozwiążą** — resvg samo o tym ostrzega („Make sure to set --resources-dir when reading SVG from stdin”); przy potokach z zewnętrznymi zasobami dodaj `--resources-dir KATALOG_ŹRÓDŁOWY`.

**10. Wsadowe renderowanie zestawu ikon (np. eksport z danaco-ikona)**
```
for f in ikona-*.svg; do resvg -w 128 "$f" "${f%.svg}.png"; done
```
Trzy ikony w 4 ms łącznie (dominuje narzut startu procesu per plik, nie renderowanie) — do dużych zestawów (setki ikon Iconify) rozważ współbieżność (`xargs -P`), bo `resvg` nie ma trybu wsadowego w jednym procesie.

**11. Wycięcie elementu z zachowaniem tight bounding boxa treści**
```
resvg --export-area-drawing logo.svg out-tight.png
```
Uwaga z testu: `--export-area-drawing` **nie działa razem z `--export-id`** — resvg wypisuje ostrzeżenie „has no effect when --export-id is set” i ignoruje flagę. Używaj `--export-area-drawing` tylko przy renderze całej sceny, gdy chcesz przyciąć wynik do faktycznie narysowanej treści zamiast całego `viewBox`.

**12. Diagnostyka wydajności i fontów przed wdrożeniem do automatyzacji**
```
resvg --perf --list-fonts logo-z-fontem-inter.svg out.png 2>&1 | head -20
```
`--perf` pokazuje rozbicie czasu (w próbie: FontDB 11,87 ms dominowało nad resztą — SVG Parsing 0,11 ms, Rendering 0,36 ms, Saving 2,61 ms), `--list-fonts` potwierdza, które fonty realnie się załadowały — uruchom to raz przy wdrażaniu nowego szablonu SVG, zanim puścisz go do masowej produkcji ikon/logo.

## 4b. Kryteria jakości rastra z SVG (pomiary 01.10.2026)

**1. Ostrość ikon zależy od siatki pikseli, nie od renderera.** Linia 1 px w ikonie 16×16 na `x=4`
leży na granicy pikseli i rozmywa się na dwie szare kolumny; na `x=4.5` trafia w środek piksela:

| Źródło (viewBox 16) | Render | Piksele pełne | Piksele półprzezroczyste |
|---|---|---|---|
| linia na `x=4` | `-w 16` | 0 | 24 (rozmyta) |
| linia na `x=4.5` | `-w 16` | 12 | 0 (ostra) |
| linia na `x=4.5` | `-w 24` (skala 1,5) | — | 18 (znów rozmyta) |
| linia na `x=4.5` | `-w 32` / `-w 48` | — | 0 |

Reguły: ikony rysuj na siatce docelowego rozmiaru (kontury 1 px na współrzędnych `.5`, krawędzie
wypełnień na całych liczbach) i eksportuj **tylko w całkowitych wielokrotnościach siatki** (16 → 16/32/48,
24 → 24/48/72). Rozmiar 24 z ikony rysowanej na 16 zawsze będzie miękki — dla małych rozmiarów lepiej mieć
osobny wariant ikony. Kontrola liczbowa ostrości (udział pikseli częściowo przezroczystych):
```bash
magick ikona-16.png -alpha extract -fx 'u>0.01&&u<0.99' -format '%[fx:mean*w*h]\n' info:   # 0 = ostro
```

**2. Wybór renderera — różnice są małe, koszt nie.** Ten sam `logo-inter.svg` → 800 px:

| Renderer | Czas | PNG | PSNR względem resvg |
|---|---|---|---|
| `resvg -w 800` | 0,05 s | 58 986 B | — |
| `rsvg-convert -w 800` | 0,04 s | 53 775 B | 50,1 dB |
| `inkscape --export-width=800` | 0,21 s | 217 325 B | 49,5 dB |

PSNR ≈ 50 dB = różnice niewidoczne (tylko wygładzanie krawędzi). Decyduj więc funkcjami, nie „jakością”:
resvg — wierne filtry/maski i `--query-all`; `rsvg-convert` — PDF/PS i jednostki fizyczne; Inkscape — gdy
plik i tak trzeba edytować. Różnicę > 1% pikseli (`magick compare -fuzz 5% -metric AE`) między dwoma
rendererami traktuj jako sygnał błędu w SVG (nieobsługiwany filtr, brak fontu), nie jako „lepszy renderer”.

**3. PNG z resvg jest słabo skompresowany** — zawsze dokompresuj przed publikacją:

| Wariant | Rozmiar | PSNR |
|---|---|---|
| `resvg` (surowy) | 58 986 B | — |
| `oxipng -o 3 --strip safe` (bezstratnie) | 16 130 B | ∞ |
| `pngquant --quality 80-95` (paleta) | 10 697 B | 45,6 dB |
| `cwebp -q 90` | 9 984 B | 46,0 dB |

Logo i ikony z ostrymi krawędziami: `oxipng` zawsze, `pngquant` gdy plik idzie na stronę; zdjęcia
i gradienty — WebP/AVIF. Przezroczystość zachowują wszystkie trzy.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNA PUŁAPKA — znikający tekst przy generycznych nazwach fontów**: na tym serwerze `font-family="sans-serif"` **nie mapuje się na żaden zainstalowany font**. Przyczyna (sprawdzone 01.10.2026, `resvg --list-fonts`): resvg **nie pyta fontconfig o rodziny ogólne**, tylko ma własne domyślne `sans-serif: Arial`, `serif: Times New Roman`, `cursive: Comic Sans MS` — a tych krojów na serwerze nie ma (`fc-match sans-serif` zwraca Noto Sans, ale resvg tego nie używa). Najprostsza naprawa bez edycji pliku: `--sans-serif-family "Noto Sans"` (tekst wraca do `--query-all`: `tekst,110,75.654,212.942,46.308`). Skutek nie jest tylko brzydkim tekstem zastępczym — resvg **całkowicie usuwa element tekstowy z drzewa renderowania**: nie pojawia się na liście `--query-all`, nie da się go wyciąć przez `--export-id`, a wynikowy PNG jest po prostu bez tekstu, bez błędu kończącego proces (tylko ostrzeżenie na stderr, łatwe do przeoczenia w logu). **Zasada dla każdego SVG z tekstem trafiającym do resvg**: (1) ustaw `font-family` na realną nazwę fontu potwierdzoną w `fc-list` (np. `Inter`, `Manrope`, `IBM Plex Sans` — pełna lista krojów marki w `/danaco-nexus/danaco-programs/zasoby/kroje/manifest.json`) albo (2) użyj `--use-font-file` ze ścieżką wprost, i (3) zawsze zweryfikuj `--query-all` po renderze — jeśli oczekiwany ID tekstu nie występuje na liście, tekst zniknął po cichu.
- **Wydajność**: proste sceny (logo, ikony) renderują się w 2–40 ms; największym kosztem przy pierwszym wywołaniu jest budowa bazy fontów systemowych (~12 ms w próbie) — przy masowym renderowaniu wielu plików w jednym procesie ten koszt ponosisz raz, ale `resvg` nie ma trybu wsadowego w jednym wywołaniu, więc przy setkach plików w osobnych procesach ten narzut się mnoży; rozważ `--skip-system-fonts --use-font-file` (pomija skanowanie całego systemu) albo współbieżność przez `xargs -P`.
- **Limity**: brak animacji (SMIL, CSS animations), brak wykonywania JavaScriptu osadzonego w SVG, ograniczone wsparcie dla rozszerzeń specyficznych dla konkretnych edytorów (np. niestandardowe atrybuty Illustratora) — do takich plików najpierw przepuść przez `inkscape --export-plain-svg` albo `svgo` w celu normalizacji.
- **Pułapka `stdin` i zasobów względnych**: przy `resvg - ...` (czytanie z potoku) resvg nie zna katalogu źródłowego — obrazy `<image href="względna/ścieżka.png">` i `@font-face` z lokalnymi plikami się nie rozwiążą, chyba że dodasz `--resources-dir`.
- **Pułapka niepoprawnych wartości koloru**: błędny zapis koloru (np. literówka w hex) nie przerywa działania — resvg cicho podstawia czarny i wypisuje ostrzeżenie „Failed to parse fill value… Fallback to black” (sprawdzone w próbie z błędnym `#82711`). Zawsze przeglądaj stderr przy nowych/generowanych programowo plikach SVG.
- **Jakość studyjna**: do materiałów na poziomie marki Nexus (dark-first, akcent Iris) renderuj docelowe assety w co najmniej 2× rozmiaru docelowego (`-w` = 2× szerokość docelowa w px) i dopiero potem skaluj w dół w ImageMagick/sharp przy potrzebie — resvg nie robi antyaliasingu gorzej niż inne renderery, ale nadpróbkowanie zawsze daje czystszy wynik na krawędziach gradientów i tekstu.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch logo → ikona PWA**: `resvg -w 1024 logo.svg logo-1024.png` → `magick logo-1024.png -resize 512x512 icon-512.png` (kolejne rozmiary) → `oxipng -o4 icon-512.png` (bezstratna kompresja) → weryfikacja `magick identify -verbose icon-512.png | grep -i alpha`.

**Łańcuch eksportu zestawu ikon z Iconify/danaco-ikona**: `danaco-ikona` daje pliki `.svg` → pętla `resvg -w 128 "$f" ...` (przepis 10) → `svgo` na źródłach przed renderem, jeśli trzeba mniejsze pliki źródłowe → `sharp-cli` albo `cwebp` do finalnej kompresji web.

**Łańcuch grafiki drukowanej z SVG** (np. wektorowe logo na materiał DTP): `resvg --dpi 300 -w SZEROKOŚĆ_W_PX in.svg out.png` (piksele = mm × 300/25.4) → import do `scribus`/`gs` jako obraz rastrowy wysokiej rozdzielczości, **albo** lepiej: osadź SVG wprost jako wektor w Scribusie/PDF-ie, jeśli docelowy plik ma zostać wektorowy (drukarnia offsetowa woli wektor niż rastrowy PNG w wysokim DPI).

**Weryfikacja wyniku bez GUI**:
- `magick identify -verbose plik.png | grep -iE "geometry|alpha|type:"` — potwierdź wymiary i obecność kanału alfa.
- `resvg --query-all wejście.svg` **przed i po** zmianie SVG — porównaj listę ID i bboxów, żeby wychwycić zniknięty element (patrz pułapka z tekstem).
- Kontrola pikseli w konkretnym punkcie (czy dany fragment faktycznie ma kolor marki, nie czarny placeholder po błędzie parsowania): `magick plik.png -format "%[pixel:p{X,Y}]" info:`.
- Porównanie „przed/po” przy zmianie silnika renderującego (np. test rsvg-convert vs resvg na tym samym pliku): `magick compare -metric AE a.png b.png diff.png` (liczba różniących się pikseli).

## 7. Licencja

resvg: **MIT / Apache-2.0** (podwójna licencja, standard projektu `linebender/resvg`) — wolne użycie komercyjne. W tej instalacji brak dołączonego pliku LICENSE (sam plik binarny); przy formalnej weryfikacji licencyjnej odwołaj się do repozytorium źródłowego projektu. Brak modeli AI — samodzielny binarny renderer.
