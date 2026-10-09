---
name: rsvg-convert
description: "rsvg-convert (librsvg 2.61.3) na serwerze Danaco: szybki i wierny render SVG do PNG, PDF (1.4–1.7), PS i EPS z kontrolą rozmiaru w px, mm i cm, DPI, tła, arkusza CSS i pojedynczego elementu po id. Składa kilka SVG w jeden wielostronicowy PDF, umieszcza rysunek na stronie A4, robi komplety ikon i favicon, działa w potokach stdin/stdout. Zawiera pułapki: pomijane obrazy spoza katalogu SVG, zastępcze czcionki, !important przy style, magick renderujący SVG przez Inkscape. Sięgaj, gdy pada: SVG do PNG, SVG do PDF, eksport logo, ikony z SVG, rsvg-convert."
---

# rsvg-convert (librsvg 2.61.3) — SVG do PNG, PDF, PS, EPS

`rsvg-convert` to program z biblioteki librsvg, tego samego silnika SVG, którego używają GNOME, GIMP
i `vips`. Rysuje przez cairo, a tekst przez pango, harfbuzz i fontconfig. Zamienia SVG na PNG albo na
wektorowy PDF, PS lub EPS. Pozwala ustawić rozmiar, DPI, tło, arkusz CSS i pojedynczy element po `id`.
Kilka plików SVG składa w jeden wielostronicowy PDF, a rysunek potrafi umieścić na stronie A4
z marginesami.

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`)
w `$TMPDIR/rozb/rsvg`. Plik `wejscie.svg` to 200x200 z kołem. `zlozony.svg` to 400x200 z gradientem,
filtrem rozmycia i tekstem „Zażółć gęślą jaźń”.

## Do czego służy i kiedy sięgać

- logo, ikony i ilustracje z SVG do PNG w docelowym rozmiarze, np. komplet favicon i ikon PWA;
- SVG do PDF dla drukarni albo dokumentu, z zachowanym wektorem i tekstem do zaznaczenia;
- katalog albo seria plansz: kilka SVG w jeden PDF;
- jeden element z arkusza ikon po `id`;
- warianty kolorystyczne z jednego źródła przez zewnętrzny CSS;
- podgląd SVG wygenerowanego skryptem, np. wykresu, diagramu albo wyniku `potrace`.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Kiedy lepsze | Pomiar na `zlozony.svg` |
|---|---|---|
| `rsvg-convert` | szybki, wierny render; PDF z tekstem i czcionkami; CSS; `--export-id` | 29,3 ms (`hyperfine`) |
| `resvg` 0.48.1 (`/danaco-nexus/danaco-programs/bin/resvg`) | niezależny silnik (Rust), ścisła zgodność ze specyfikacją; wynik do porównań | 37,6 ms; PSNR wobec rsvg 46,2 dB (różnice na krawędziach) |
| `inkscape` | edycja, tekst zamieniany na krzywe, eksport z rozszerzeniami | 0,20 s i 92 MB, ostrzeżenia GTK na stderr |
| `magick` | obróbka rastra po renderze | **SVG przekazuje do Inkscape'a** (strace: `execve("/danaco-nexus/danaco-programs/bin/inkscape")`), 0,25 s |
| `vips copy x.svg x.png` | potoki `vips` | loader librsvg, obraz identyczny z rsvg (PSNR 120 dB, czyli bez różnic), 0,05 s |
| `chrome`, `playwright` | SVG z CSS przeglądarkowym, fontami webowymi, animacją albo JS | pełna przeglądarka, sekundy |
| `svgo` | zmniejszenie i porządki w pliku SVG | nie renderuje |
| `potrace` | bitmapa → SVG | odwrotny kierunek |

Kiedy nie używać:

- do edycji geometrii (służą do tego `inkscape` albo edycja XML);
- do animacji SMIL i skryptów, bo rsvg rysuje jedną statyczną klatkę;
- do zmniejszania SVG (`svgo`), bo `-f svg` plik powiększa (przepis 12);
- dla wejścia rastrowego (`magick`, `vips`).

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/usr/bin/rsvg-convert` (pakiet `librsvg2-bin` 2.61.3+dfsg-3), **nie w `/danaco-nexus/danaco-programs/bin`**, ale w standardowym PATH |
| Wersja | `rsvg-convert --version` → 2.61.3; biblioteki cairo 1.18.4, pango 1.57.0, harfbuzz 12.3.2, fontconfig 2.17.1 |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/grafika.json`, status „dziala”, wywołanie `rsvg-convert -f pdf -o katalog.pdf strona1.svg strona2.svg` |
| Czcionki | fontconfig: 3927 wpisów w `fc-list`; czcionka zastępcza dla `sans-serif` to `NotoSans-Regular.ttf` |

## Pliki tymczasowe i pamięć podręczna

- rsvg-convert **nie tworzy plików tymczasowych**. Czyta SVG z pliku albo stdin (`-`) i pisze do `-o`
  albo na stdout.
- Pamięć czcionek fontconfig jest w `$XDG_CACHE_HOME/fontconfig`, czyli
  `/danaco-nexus/danaco-cache/konta/$USER/xdg/fontconfig`. Działa bez dodatkowych ustawień.
- Wyniki zapisuj w katalogu projektu (np. `grafika/eksport/`), a próby w
  `$TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, nigdy w `~`.

## Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-o PLIK` | plik wyniku; bez niego wynik idzie na stdout |
| `-f png/pdf/pdf1.4…1.7/ps/eps/svg` | format (domyślnie `png`) |
| `-w`, `-h` DŁUGOŚĆ | szerokość i wysokość; przyjmują jednostki, np. `-w 5cm`, `-w 80mm` |
| `-a, --keep-aspect-ratio` | przy `-w` i `-h` zachowuje proporcje w ramach prostokąta |
| `-z, --zoom`, `-x`, `-y` | powiększenie całości albo osobno w poziomie i pionie |
| `-d, --dpi-x`, `-p, --dpi-y` | DPI dla jednostek fizycznych (domyślnie 96) |
| `--page-width`, `--page-height`, `--left`, `--top` | rozmiar strony wyniku i położenie rysunku (PDF, PS) |
| `-b, --background-color KOLOR` | tło pod przezroczystymi obszarami (CSS: `white`, `#fff`, `rgba(…)`) |
| `-s, --stylesheet PLIK.css` | dodatkowy arkusz CSS |
| `-i, --export-id ID` | tylko jeden element (z `#` albo bez) |
| `-l, --accept-language` | wariant językowy dla `<switch systemLanguage>` |
| `-u, --unlimited` | zdejmuje limity bezpieczeństwa dla bardzo dużych plików |
| `--keep-image-data`, `--no-keep-image-data` | osadzanie oryginalnych danych obrazów w PDF |
| `--completion bash/zsh/fish/…` | skrypt uzupełniania powłoki |
| `PLIK…` / `-` | jeden albo więcej plików SVG; z `-f pdf` każdy staje się stroną |

### Kody wyjścia (sprawdzone)

| Sytuacja | Komunikat | Kod |
|---|---|---|
| sukces | — | 0 |
| brak pliku | `Error reading file "nie-ma.svg": … No such file or directory` | 1 |
| uszkodzony XML | `Error reading SVG zly.svg: XML parse error: … Couldn't find end of Start Tag rect line 1` | 1 |
| brak elementu `-i` | `File bezviewbox.svg does not have an object with id "#nie-ma"` | 1 |
| obraz spoza katalogu SVG, brakująca czcionka | brak komunikatu | **0**, element pominięty albo zastąpiony |

## Przepisy krok po kroku

### 1. PNG w rozmiarze z pliku

```bash
rsvg-convert wejscie.svg -o wynik.png
```

Wynik: PNG 200x200, czyli rozmiar z `width`/`height` pliku, z przezroczystym tłem poza kształtami.
Czas około 10 ms.

### 2. Komplet ikon i favicon z jednego źródła

```bash
for r in 16 32 180 192 512; do rsvg-convert -w $r -h $r wejscie.svg -o ikona-$r.png; done
magick ikona-16.png ikona-32.png favicon.ico
```

Wynik: `ikona-16.png` 342 B, `ikona-32.png` 598 B, `ikona-180.png` 3234 B, `ikona-192.png` 3441 B,
`ikona-512.png` 9754 B. Jeden render 512x512 trwa 9,6 ms. `favicon.ico` zawiera warstwy 16x16 i 32x32.
Każdy rozmiar powstaje wprost z wektora, więc jest ostrzejszy niż skalowany PNG. Na koniec zmniejsz pliki
przez `oxipng` albo `pngquant`.

### 3. Druk: rozmiar w centymetrach i DPI

```bash
rsvg-convert -w 5cm -d 300 -p 300 wejscie.svg -o 5cm-300dpi.png
rsvg-convert -d 300 -p 300 fizyczny.svg -o fizyczny-300.png   # plik z width="50mm"
```

Wynik: `-w 5cm` przy 300 DPI dał 591x591 px (5 cm to 1,9685 cala, razy 300). Dla pliku zadeklarowanego
w milimetrach 50 mm dało 189x189 px przy 96 DPI i 591x591 przy 300 DPI. **DPI działa tylko wtedy, gdy
rozmiar ma jednostkę fizyczną** (w pliku albo w `-w`/`-h`). Przy samym `viewBox` i pikselach decydują
`-w`, `-h` i `-z`.

### 4. Proporcje przy niezgodnym prostokącie

```bash
rsvg-convert -w 400 -h 100 -a wejscie.svg -o dopasowany.png   # 100x100
rsvg-convert -w 400 -h 100 wejscie.svg -o rozciagniety.png    # 400x100
```

`-a` mieści obraz w prostokącie z zachowaniem proporcji, więc ogranicza krótszy bok. Bez `-a` obraz jest
rozciągany. Do stałego kadru (np. 1200x630 dla Open Graph) złóż wynik z tłem przez `magick`
(przepis 13).

### 5. Tło pod przezroczystością

```bash
rsvg-convert -b white przezroczyste.svg -o na_bialym.png
```

Bez `-b` piksel tła ma wartość `srgba(0,0,0,0)`, z `-b white` wartość `srgb(255,255,255)`. Jeśli SVG sam
maluje całe płótno (jak `wejscie.svg` z ciemnym prostokątem), `-b` niczego nie zmienia.

### 6. PDF z tekstem i czcionkami

```bash
rsvg-convert -f pdf zlozony.svg -o zlozony.pdf
pdffonts zlozony.pdf
pdftotext zlozony.pdf -
```

PDF jest wektorowy, zawiera osadzone podzbiory czcionki DejaVuSans (TrueType), a `pdftotext` odczytał
„Zażółć gęślą jaźń”. Tekst zostaje tekstem, więc da się go zaznaczyć i przeszukać. Producent w `pdfinfo`
to `cairo 1.18.4`.

### 7. Wielostronicowy PDF z kilku plików

```bash
rsvg-convert -f pdf -o katalog.pdf wejscie.svg zlozony.svg przezroczyste.svg
pdfinfo -f 1 -l 3 katalog.pdf | grep size
```

Wynik: `Pages: 3`, a każda strona ma rozmiar swojego SVG: 150x150 pt, 300x150 pt i 75x75 pt (piksele razy
72/96). Do wspólnego formatu strony użyj przepisu 8. Kolejne dokumenty dołączysz przez
`qpdf --empty --pages …`.

### 8. Rysunek na stronie A4 z marginesami

```bash
rsvg-convert -f pdf --page-width 210mm --page-height 297mm --left 20mm --top 20mm -w 80mm -a zlozony.svg -o na-a4.pdf
```

Wynik: `Page size: 595.276 x 841.89 pts (A4)`, a grafika o szerokości 80 mm leży 20 mm od lewego
i górnego brzegu. Tekst nadal jest tekstem. Nadaje się do plansz i ulotek składanych skryptem.

### 9. Jeden element po id

```bash
rsvg-convert -i kolko id_test.svg -o tylko.png      # albo -i '#kolko'
```

Wynik: 60x60 px, czyli obrys samego koła o promieniu 30 na płótnie 200x100. Obie formy, z `#` i bez, dają
ten sam wynik. Nieistniejący id kończy się kodem 1. Opcja nazywa się `-i`/`--export-id`, a `--id` nie
istnieje.

### 10. Warianty kolorów przez CSS

```bash
echo '#kolko { fill: #00b894; }' > styl.css
rsvg-convert -s styl.css id_test.svg -o zielone.png
```

Wyniki:

- Gdy kolor jest **atrybutem** (`fill="#6c5ce7"`), zwykła reguła CSS go nadpisuje (piksel
  `srgb(0,184,148)`).
- Gdy kolor jest w **atrybucie `style`** (`style="fill:#6c5ce7"`), reguła bez `!important` nie działa
  (kolor zostaje `srgba(108,92,231,1)`). Z `fill: #00b894 !important` działa.

Dodawaj `!important` wtedy, gdy nie wiesz, jak zapisano kolory w pliku.

### 11. Potoki: stdin i stdout

```bash
sed 's/#6c5ce7/#e17055/' wejscie.svg | rsvg-convert -f pdf - > pomaranczowy.pdf
cat wejscie.svg | rsvg-convert -w 64 - | magick identify png:-
```

Wynik: jednostronicowy PDF z podmienionym kolorem i PNG 64x64 (1131 B) przekazany do `magick`. Wygodne
przy SVG generowanych w locie, bez plików pośrednich. **Uwaga:** obrazy wskazane w SVG podanym przez
stdin nie mają katalogu bazowego, więc używaj `data:` URI.

### 12. Re-eksport SVG → SVG nie zmniejsza pliku

```bash
rsvg-convert -f svg wejscie.svg -o re.svg
```

Plik urósł ze 193 B do 559 B, a kolory zapisane są w procentach: `rgb(10.196078%, 10.196078%, 18.039216%)`.
Ten tryb daje uproszczony, „spłaszczony” SVG z rendera cairo, np. bez zewnętrznych odwołań. Do
zmniejszania pliku używaj `svgo`.

### 13. Kadr stały z tłem (np. Open Graph 1200x630)

```bash
rsvg-convert -w 1000 -h 500 -a zlozony.svg -o logo.png
magick -size 1200x630 xc:'#1a1a2e' logo.png -gravity center -composite og.png
```

rsvg dopasowuje grafikę do prostokąta z `-a`, a `magick` składa ją na tle w dokładnym kadrze. To
bezpieczniejsze niż `-w 1200 -h 630` bez `-a`, które zniekształciłoby logo.

### 14. Obrazy zewnętrzne: co jest wczytywane

```bash
rsvg-convert ref/obrazy.svg -o ref.png
magick ref.png -format '%[pixel:p{20,20}] %[pixel:p{70,20}] %[pixel:p{120,20}]\n' info:
```

`obrazy.svg` wskazuje trzy PNG: `pod/czerwony.png` (podkatalog), `../poza/niebieski.png` i bezwzględną
ścieżkę do tego samego pliku. Wynik: czerwony w pierwszym miejscu, a w dwóch pozostałych
**przezroczysto (`srgba(0,0,0,0)`), kod 0 i brak ostrzeżenia**. librsvg z zasady czyta tylko pliki
z katalogu SVG i jego podkatalogów. Grafiki trzymaj obok pliku SVG albo osadzaj jako `data:image/png;base64,…`.

### 15. Brakująca czcionka

```bash
sed 's/DejaVu Sans/Nieistniejacy Font/' zlozony.svg > font-brak.svg
rsvg-convert -f pdf font-brak.svg -o font-brak.pdf && pdffonts font-brak.pdf
```

Wynik: kod 0 bez żadnego komunikatu, a w PDF osadzono `NotoSans-Regular` (`fc-match "Nieistniejacy Font"`
→ Noto Sans). Kiedy liczy się czcionka marki:

- sprawdź ją przez `fc-list | grep -i nazwa`;
- przed publikacją sprawdź `pdffonts`;
- tekst zamień na krzywe w Inkscape (`inkscape plik.svg --export-text-to-path --export-type=pdf
  --export-filename=krzywe.pdf`), jeśli czcionki nie ma na serwerze. Sprawdzone: `pdffonts` nie
  pokazał żadnej czcionki, a `pdftotext` zwrócił pusty tekst, bo napis stał się krzywymi.

### 16. Wersje językowe w jednym pliku

```bash
rsvg-convert -f pdf -l de jezyki.svg -o jezyki-de.pdf
```

`jezyki.svg` ma `<switch>` z trzema tekstami: `systemLanguage="pl"`, `systemLanguage="de"` i wariantem
domyślnym. Wynik według `pdftotext`:

- `-l pl`: „Dzień dobry”;
- `-l de`: „Guten Tag”;
- `-l en`: „Good morning” (wariant domyślny, bo nie ma `systemLanguage="en"`);
- bez `-l`: język ze środowiska (`LANG=pl_PL.UTF-8`), czyli „Dzień dobry”.

Jeden plik źródłowy wystarcza więc na kilka wersji językowych materiału.

### 17. Seria z szablonu: identyfikatory, certyfikaty, etykiety

```bash
# szablon.svg: 90x55 mm, pola {{IMIE}} i {{FIRMA}}; osoby.txt: "Imię Nazwisko;Firma" w każdej linii
i=0
while IFS=';' read -r imie firma; do
  i=$((i+1))
  sed -e "s/{{IMIE}}/$imie/" -e "s/{{FIRMA}}/$firma/" szablon.svg > "$(printf 'k%03d.svg' "$i")"
done < osoby.txt
rsvg-convert -f pdf -o identyfikatory.pdf k*.svg
```

Wynik: 50 plików SVG i jeden PDF w 0,08 s. Dokument ma `Pages: 50`, każda strona 255,118 x 155,906 pt,
czyli 90x55 mm. `pdftotext` odczytał „Anna Łęcka”, „Paweł Źródło” i „Żaneta Ćwik”. Znaki `/`, `&` i `\`
w danych psują `sed`, więc je escapuj albo podstawiaj w Pythonie. Znaki `<` i `&` trzeba zamienić na
encje XML.

### 18. Zdjęcia w PDF: rozmiar pliku

```bash
rsvg-convert -f pdf foto.svg -o foto.pdf        # SVG z <image href="zdjecie.jpg">
pdfimages -list foto.pdf
gs -q -sDEVICE=pdfwrite -dPDFSETTINGS=/printer -o foto-mniejszy.pdf foto.pdf
```

Zdjęcie JPEG 1200x800 (153 558 B) trafiło do PDF jako nieskompresowany stratnie obraz: `enc image`,
2409K, plik 2 467 953 B. `--keep-image-data` niczego nie zmieniło, także przy obrazie w `data:` URI.
Ghostscript z `/printer` w 0,05 s zmniejszył plik do 191 431 B, a obraz zapisał jako `jpeg` (182K).
Przy SVG ze zdjęciami przepuszczaj PDF przez `gs`. Skill `gs` opisuje profile `/screen`, `/ebook`,
`/printer` i `/prepress`.

### 19. PDF dla drukarni w CMYK

```bash
gs -q -sDEVICE=pdfwrite -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK -o druk-cmyk.pdf zlozony.pdf
```

rsvg zapisuje kolory w RGB: gradient w `zlozony.pdf` ma `/ColorSpace /DeviceRGB`. Po konwersji
Ghostscriptem jest `/ColorSpace /DeviceCMYK`, a tekst i czcionki zostały. To prosta konwersja bez
profilu ICC drukarni. Do dokładnego odwzorowania kolorów użyj profilu drukarni (skill `transicc`)
i poproś o proof.

### 20. Wykres z CSV bez bibliotek: awk → SVG → PNG/PDF

```bash
printf 'miesiac,sprzedaz\nsty,120\nlut,95\nmar,160\nkwi,140\n' > sprzedaz.csv
awk -F, 'NR==1{print "<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"400\" height=\"220\" font-family=\"DejaVu Sans\"><rect width=\"400\" height=\"220\" fill=\"#fff\"/>"; next}
  {x=40+(NR-2)*90; h=$2; printf "<rect x=\"%d\" y=\"%d\" width=\"60\" height=\"%d\" fill=\"#6c5ce7\"/><text x=\"%d\" y=\"210\" font-size=\"14\" text-anchor=\"middle\">%s</text><text x=\"%d\" y=\"%d\" font-size=\"12\" text-anchor=\"middle\">%s</text>\n", x, 190-h, h, x+30, $1, x+30, 185-h, $2}
  END{print "</svg>"}' sprzedaz.csv > wykres.svg
rsvg-convert -z 2 wykres.svg -o wykres.png
rsvg-convert -f pdf wykres.svg -o wykres.pdf
```

Wynik: PNG 800x440 (`-z 2`, czyli podwójna gęstość na ekrany HiDPI) z czterema słupkami podpisanymi
„sty”, „lut”, „mar” i „kwi”, z wartościami nad słupkami. Piksel w słupku ma kolor `srgb(108,92,231)`.
PDF zawiera tekst, więc `pdftotext` odczytał „160 140 120 95 sty lut mar kwi”. Przy prostych,
powtarzalnych grafikach do raportów to szybsza droga niż biblioteki wykresów. Przy złożonych wykresach
użyj narzędzi ze skilla `raporty-danych-statyczne`.

## Integracja z innymi programami serwera

- **svgo:** porządki w SVG przed renderem (mniejszy plik, ten sam obraz).
- **oxipng, pngquant:** kompresja PNG po eksporcie na stronę WWW.
- **magick:** kadry, tła, favicony, kontrola pikseli (`%[pixel:p{x,y}]`), `magick compare` do regresji
  wizualnej. Pamiętaj, że `magick` sam renderuje SVG przez Inkscape.
- **qpdf, pdftoppm, pdfinfo, pdffonts, pdftotext:** łączenie PDF, podgląd strony, kontrola czcionek
  i tekstu.
- **resvg:** druga opinia przy podejrzanym renderze. Porównaj `magick compare -metric PSNR`; wartość
  około 46 dB oznacza zgodność.
- **inkscape:** zamiana tekstu na krzywe, edycja, eksport z warstwami. **potrace:** bitmapa → SVG → rsvg
  do podglądu.
- **Skrypty:** Python (`subprocess.run(["rsvg-convert", "-w", "512", src, "-o", dst], check=True)`) i
  `parallel` dla setek plików (każdy render to kilka ms, więc zysk jest dopiero przy dużych seriach).

## Wydajność

- Mały plik: około 10 ms (512x512: 9,6 ms), złożony z filtrem i tekstem: 29 ms.
- Wolniej działają duże filtry (`feGaussianBlur` na dużym płótnie) i bardzo duże rozdzielczości. Czas
  rośnie z liczbą pikseli wyniku.
- Limity: wynik nie może mieć więcej niż 32767 px w żadnym wymiarze. `-w 33000` kończy się komunikatem
  „The resulting image would be larger than 32767 pixels…” i kodem 1, a `-w 32000` działa. Plik
  z rozdmuchanymi encjami XML („billion laughs”) jest odrzucany w 0,00 s: „Maximum entity amplification
  factor exceeded” (kod 1), **także z `-u`**. `-u` zdejmuje tylko limity rozmiaru dużych, zaufanych
  plików.
- Nie ma potrzeby `nice` przy pojedynczych plikach. Przy tysiącach renderów użyj `parallel -j 8`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brakuje obrazka w wyniku, kod 0 | obraz spoza katalogu SVG albo SVG podane przez stdin | pliki obok SVG albo `data:` URI (przepis 14) |
| inna czcionka niż w projekcie | czcionki nie ma w systemie, fontconfig podstawił Noto Sans | `fc-list`, `pdffonts`, tekst na krzywe |
| CSS nie zmienia koloru | kolor w atrybucie `style` | `!important` (przepis 10) |
| DPI nic nie zmienia | rozmiar w pikselach albo z `viewBox` | `-w`/`-h` z jednostką albo `-z` |
| obraz rozciągnięty | `-w` i `-h` bez `-a` | `-a` albo kadr w `magick` (przepis 13) |
| `-b` nic nie zmienia | SVG maluje całe tło | zmień tło w SVG albo przez CSS |
| strony PDF różnej wielkości | każdy SVG ma swój rozmiar | `--page-width`/`--page-height` (przepis 8) |
| `unexpected argument '--id'` | zła nazwa opcji | `-i`/`--export-id` |
| `does not have an object with id` | literówka albo element w `<defs>`, którego nie ma w drzewie | `grep 'id="' plik.svg` |
| plik SVG po `-f svg` większy | to re-eksport z cairo, nie optymalizacja | `svgo` |
| animacja nie działa | SMIL i JS nie są odtwarzane | `chrome`/`playwright` ze zrzutem klatki |
| ostrzeżenia GTK przy `magick plik.svg` | magick uruchamia Inkscape | render przez `rsvg-convert` i `magick` dopiero na PNG |
| `larger than 32767 pixels`, kod 1 | limit cairo | mniejszy rozmiar albo PDF i render stronami |
| `Maximum entity amplification factor exceeded` | encje XML rozdmuchujące plik | plik jest podejrzany; `-u` nie pomaga |
| PDF ze zdjęciem wielokrotnie większy od JPEG | cairo zapisuje obraz bez JPEG | `gs -dPDFSETTINGS=/printer` (przepis 18) |
| drukarnia chce CMYK | rsvg tworzy RGB | `gs … -sColorConversionStrategy=CMYK` albo profil ICC (przepis 19) |

## Checklista

- [ ] Rozmiar docelowy podany wprost (`-w`/`-h` z jednostką i DPI dla druku), a przy niezgodnych
  proporcjach `-a`.
- [ ] Obrazy użyte w SVG leżą obok pliku albo są osadzone, a wynik sprawdzony wizualnie.
- [ ] Czcionki marki są dostępne (`fc-list`), a PDF sprawdzony przez `pdffonts` i `pdftotext`.
- [ ] Warianty kolorów przez `-s` z `!important`, jeśli plik używa `style`.
- [ ] PNG na WWW skompresowany przez `oxipng`/`pngquant`, a PDF do druku ma właściwy format strony.
- [ ] Wyniki zapisane w projekcie, próby w `$TMPDIR`.

## Ścieżka nauki

1. **Podstawy:** PNG, `-w`/`-h`/`-a`, `-z`, `-b` (przepisy 1, 4, 5).
2. **Druk i PDF:** jednostki, DPI, PDF z czcionkami, strony A4, wiele stron (przepisy 3, 6–8).
3. **Warsztat grafika:** `--export-id`, CSS, komplet ikon, kadry z `magick` (przepisy 2, 9, 10, 13).
4. **Automatyzacja:** stdin i stdout, generowanie SVG skryptem, `parallel`, kontrola pikseli
   (przepis 11).
5. **Diagnostyka:** zewnętrzne obrazy, czcionki, porównanie z `resvg` i Inkscape (przepisy 14–15,
   tabela alternatyw).
6. **Produkcja:** wersje językowe, serie z szablonu, rozmiar PDF ze zdjęciami, CMYK dla drukarni,
   grafiki z danych (przepisy 16–20).

## Licencja

librsvg jest wydany na licencji LGPL. Według `/usr/share/doc/librsvg2-bin/copyright` główne pliki mają
`License: LGPL-2+`, a część kodu BSD-3-clause. Uruchamianie go jako programu nie nakłada
warunków na pliki wynikowe. Prawa do grafik i czcionek w SVG (np. licencje fontów osadzanych w PDF)
sprawdzaj osobno.
