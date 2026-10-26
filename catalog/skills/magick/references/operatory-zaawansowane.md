---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/operatory-zaawansowane.md
temat: "magick – operatory zaawansowane (geometria, kompozycja, tryby mieszania, -fx, generatory)"
---
# magick – operatory zaawansowane (geometria, kompozycja, tryby mieszania, -fx, generatory)

Kiedy czytać ten plik: potrzebujesz wariantów geometrii `-resize`, kompozycji wielowarstwowej
w jednym poleceniu, trybów mieszania, mini-języka `-fx`, odczytu pól `-format` albo generatorów teł.

## Formaty sprawdzone na serwerze (10.10.2026)

Zapis i odczyt: PNG, JPEG, WebP, GIF, TIFF, AVIF i HEIC (libheif), JPEG 2000, OpenEXR, PDF (Ghostscript),
SVG (odczyt przez delegat). JPEG XL tylko przez delegat z `assets/delegates.xml`. Format spoza tej listy
sprawdź zapisem i odczytem małego pliku — sama obecność w `magick -list format` nie gwarantuje, że
zewnętrzny delegat działa.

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
| `DstIn` | maskowanie — zachowuje piksele tła tylko tam, gdzie nakładka jest nieprzezroczysta (np. zaokrąglone rogi: maska z `roundrectangle` i `-compose DstIn`) |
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

Typowe błędy i naprawy: `references/bledy.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/operatory-zaawansowane.md`
