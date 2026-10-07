# magick – operatory zaawansowane (geometria, kompozycja, tryby mieszania, -fx, generatory)

## Pełna lista formatów potwierdzonych działających na tym serwerze

Testem bezpośrednim (zapis + odczyt/identify) potwierdzono działanie: PNG, JPEG, WEBP, GIF, TIFF,
SVG (przez delegat Inkscape), AVIF (koder wbudowany, bez potrzeby zewnętrznego `avifenc`), PDF
(zapis i – od naprawy Ghostscriptu – odczyt; sprawdzone ponownie 02.10.2026). Z
`-list format` (deklaracja skompilowanych delegatów, nie gwarancja działania w tym konkretnym
środowisku) dodatkowo dostępne: HEIC/HEIF (odczyt), PSD/PSB (Photoshop), BMP, ICO, PNM/PGM/PPM, EXR,
DjVu. Przed poleganiem na formacie spoza potwierdzonej listy zawsze zrób szybki test zapis+odczyt na
małym pliku próbnym — sama deklaracja wsparcia w `-list format` nie gwarantuje działania delegata
(PDF przez kilka dni nie czytał się z powodu niekompletnego Ghostscriptu).

## Operator `-resize` — warianty geometrii, których warto używać świadomie

| Zapis | Znaczenie |
|---|---|
| `WxH` | zmieść **wewnątrz** prostokąta, zachowaj proporcje (może być mniejszy w jednym wymiarze) |
| `WxH!` | wymuś **dokładnie** te wymiary, zniekształcając proporcje |
| `WxH^` | wypełnij **co najmniej** ten prostokąt zachowując proporcje (może wystawać poza jeden wymiar) — typowe przygotowanie przed `-gravity center -extent WxH`, żeby dociąć nadmiar i dostać dokładny rozmiar bez zniekształcenia |
| `Wx` / `xH` | tylko szerokość / tylko wysokość, drugi wymiar proporcjonalnie |
| `50%` | skalowanie procentowe |
| `N@` | skaluj tak, żeby powierzchnia (liczba pikseli) była w przybliżeniu N |
| `>` (np. `800x600>`) | skaluj **tylko jeśli** obraz jest większy niż podany rozmiar (nigdy nie powiększaj) |
| `<` | odwrotnie — skaluj tylko jeśli obraz jest mniejszy (tylko powiększanie) |

Przykład „dokładny kwadrat 500×500 bez zniekształcenia, z dociętym nadmiarem”:
```bash
magick zrodlo.jpg -resize 500x500^ -gravity center -extent 500x500 kwadrat.jpg
```

## Kompozycja wielowarstwowa w jednym poleceniu — podwyrażenia `\( ... \)`

Zamiast zapisywać pliki pośrednie na dysk między krokami, ImageMagick pozwala budować całą
kompozycję w jednym poleceniu przez podwyrażenia:
```bash
magick tlo.png \
  \( logo.png -resize 200x200 \) -gravity northwest -geometry +30+30 -composite \
  \( podpis.png -resize 400x -gravity southeast \) -geometry +20+20 -composite \
  wynik_finalny.png
```
Każde `\( plik opcje \)` wczytuje dodatkowy obraz i stosuje do niego operacje **lokalnie**, zanim
zostanie skomponowany z głównym potokiem operatorem `-composite`. Czytelniejsze i szybsze
(mniej operacji zapisu/odczytu z dysku) niż budowanie tego samego efektu przez kilka osobnych
wywołań `magick` z plikami pośrednimi — istotne przy pracy na współdzielonym serwerze z ograniczoną
przestrzenią dysku, gdzie warto minimalizować niepotrzebne zapisy tymczasowe.

## Tryby mieszania (`-compose`) przydatne w praktyce Nexusa

| Tryb | Efekt |
|---|---|
| `Over` (domyślny) | zwykłe nałożenie z uwzględnieniem przezroczystości |
| `DstIn` | maskowanie — zachowuje piksele tła tylko tam, gdzie nakładka jest nieprzezroczysta (użyte w przepisie 4.12 SKILL.md do zaokrąglonych rogów) |
| `Multiply` | mnożenie kolorów — cienie, teksturowanie bez utraty szczegółów tła |
| `Screen` | odwrotność Multiply — rozjaśnienie, blaski, poświaty |
| `Overlay` | kombinacja Multiply/Screen zależna od jasności tła — kontrast dekoracyjny |
| `CopyOpacity` / `Alpha` | kopiowanie kanału alfa z jednego obrazu do drugiego jako maski |

## `identify -format` — wyciąganie konkretnych wartości do skryptu

Zamiast pełnego `-verbose`, do przetwarzania programistycznego wygodniej wyciągnąć tylko potrzebne
pola własnym formatem:
```bash
magick identify -format "%w %h %[colorspace] %Q\n" plik.jpg
# 1600 1200 sRGB 85
```
Przydatne tokeny: `%w`/`%h` (szerokość/wysokość), `%[colorspace]`, `%Q` (jakość kompresji), `%m`
(format), `%b` (rozmiar pliku), `%[EXIF:*]` (dowolny tag EXIF, choć do pełnej pracy z metadanymi
lepszy jest `exiftool`), `%[fx:mean]`/`%[fx:standard_deviation]` (statystyki obliczane w locie przez
mini-język `-fx`, przydatne np. do automatycznej oceny „czy obraz nie jest jednolicie pusty/czarny”
przed dalszym przetwarzaniem partii materiałów o niepewnej jakości źródłowej).

## Mini-język `-fx` — obliczenia na pikselach

Poza gotowymi operatorami ImageMagick ma wbudowany język wyrażeń `-fx` do niestandardowych
przekształceń piksel-po-pikselu, np. własna korekcja kontrastu, generowanie masek warunkowych,
proste efekty proceduralne. Przykład — prosty gradient alfa jako maska zanikania:
```bash
magick -size 400x300 xc: -fx "j/h" maska_pionowa.png
```
(`j` — współrzędna Y bieżącego piksela, `h` — wysokość obrazu; wynik to gradient 0→1 od góry do
dołu, użyteczny jako maska w kompozycji `-compose DstIn`). Dla bardziej złożonych efektów proceduralnych
(setki operacji na obrazie) `-fx` bywa zauważalnie wolniejszy niż dedykowany operator — sprawdź
najpierw, czy potrzebny efekt nie ma już gotowego, zoptymalizowanego odpowiednika w standardowym
zestawie operatorów, zanim sięgniesz po `-fx`.

## Generatory wzorców i teł — bez potrzeby plików źródłowych

`xc:KOLOR` (jednolite tło), `gradient:KOLOR1-KOLOR2` (gradient liniowy), `radial-gradient:` (gradient
promienisty), `plasma:` (szum fraktalny — użyty w testach jako neutralne tło bez zależności od
zewnętrznego pliku), `pattern:NAZWA` (gotowe wzory, np. `pattern:checkerboard` do podglądu
przezroczystości) — wszystkie te „pseudo-formaty” pozwalają wygenerować materiał wejściowy od zera,
przydatne do przygotowania tła/tekstury/maski bez potrzeby osobnego pliku źródłowego, i były
wykorzystane w testach tego skilla właśnie w tym celu (obraz źródłowy `gradient:`, tło banera
`xc:`, szum testowy `plasma:fractal`).

## Rozwiązywanie typowych błędów — rozszerzona tabela

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Can't find initialization file gs_init.ps` | niekompletny Ghostscript (stan sprzed 02.10.2026 – obecnie odczyt PDF działa) | gdyby wrócił: `pdftoppm -png -r 150` |
| Obraz po `-crop` ma dziwny, za duży rozmiar canvas w kolejnej operacji | brak `+repage` po `-crop` | dodaj `+repage` zaraz po każdym `-crop` |
| Zdjęcie po `-auto-orient -strip` (w tej kolejności odwróconej) wychodzi obrócone | `-strip` usunięty przed `-auto-orient` zdążył zadziałać | zawsze `-auto-orient` **przed** `-strip` w łańcuchu |
| `mogrify` „zjadł” oryginalne pliki katalogu | brak `-format` przy pierwszym użyciu | zawsze `-format` albo praca na kopii katalogu |
| Tekst z polskimi znakami wygląda źle/brak niektórych znaków | domyślny font bez pełnego wsparcia diakrytyków | jawny `-font Figtree-Bold` / `DejaVu-Sans` (lista: `magick -list font`) |
| SVG po rasteryzacji ma postrzępione krawędzie po powiększeniu | brak `-density` przy renderowaniu wektora | ustaw `-density` na wartość odpowiednią do docelowej skali (150–300 typowo) |
| Bardzo duży plik przetwarza się wolno/zawiesza | zbliżenie do limitów `policy.xml` (256 MP, 1 GiB pamięci) | rozważ `vips` albo wstępne zmniejszenie rozdzielczości |

## Licencja — szczegóły

ImageMagick: **Apache License 2.0** — pełna swoboda użycia komercyjnego, modyfikacji, redystrybucji,
z wymogiem zachowania noty licencyjnej i informacji o zmianach przy redystrybucji zmodyfikowanego
kodu (standardowe warunki Apache 2.0, nieuciążliwe dla zwykłego korzystania z narzędzia).

Delegaty zewnętrzne wywoływane przez `magick` dla niektórych formatów mają **własne, niezależne
licencje**, niezwiązane z licencją samego ImageMagick:
- Ghostscript (PDF/PS) — AGPL-3.0.
- Inkscape (SVG) — GNU GPL v3.
- LibreOffice (formaty dokumentów biurowych jako źródło konwersji) — Mozilla Public License 2.0.

To rozróżnienie ma znaczenie, jeśli materiał wynikowy albo proces jego wytworzenia miałby być
przedmiotem dystrybucji samego oprogramowania (nie samych wygenerowanych obrazów) — zwykłe
korzystanie z `magick` jako narzędzia do przetworzenia plików graficznych na tym serwerze nie rodzi
żadnych dodatkowych zobowiązań licencyjnych wobec tych delegatów.
