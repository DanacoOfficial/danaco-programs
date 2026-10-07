---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/kontrola-jakosci.md
temat: "Kontrola jakości wyniku renderu: polecenia pomiarowe, progi akceptacji, typowe błędy"
---

# Kontrola jakości wyniku

## Kiedy czytać ten plik

Czytaj go po każdym renderze przeznaczonym dla klienta, zanim uznasz packshot za gotowy, oraz gdy wynik
wygląda źle, a przyczyna nie jest oczywista. Polecenia pomiarowe używają programów serwera: `magick`
(ImageMagick) i `ssimulacra2`.

## Polecenia pomiarowe

Wymiary i kanał alfa:

```bash
magick identify packshot.png
```

Przepalenia na produkcie. Wytnij fragment z produktem (w przykładzie 600×1400 px od punktu 700,300) i
policz odsetek pikseli z kanałem co najmniej 254:

```bash
magick packshot.png -crop 600x1400+700+300 -alpha off -separate -evaluate-sequence max -threshold 99.6% -format "przepalone=%[fx:mean*100]%%\n" info:
```

Kolor narożników tła. Dla sklepu oba narożniki mają być dokładnie białe, a dla tła szarego równe, bez
winiety większej niż 3%:

```bash
magick packshot.png -format "%[hex:p{10,10}] %[hex:p{1990,1990}]\n" info:
```

Wypełnienie kadru dla pliku z tłem przezroczystym (kanał alfa wyciągnięty i przycięty do produktu):

```bash
magick produkt_alfa.png -alpha extract -threshold 50% -trim -format "%[fx:h/page.height*100]%%\n" info:
```

Szum. Wytnij ten sam fragment z wyniku i z renderu odniesienia o czterokrotnie większej liczbie próbek, a
następnie porównaj:

```bash
ssimulacra2 ref_wycinek.png wynik_wycinek.png
```

Wartość co najmniej 88 oznacza czysty obraz. Współrzędne wycinków i rozmiar kadru w powyższych poleceniach
dostosuj do rzeczywistego pliku; liczby 700,300, 1990 i 2000 pochodzą z kadru 2000×2000 px.

## Progi akceptacji

| Kryterium | Próg | Jak sprawdzić |
|---|---|---|
| przepalenia na produkcie | najwyżej 2% powierzchni produktu, poza odblaskami | polecenie z przepaleniami |
| wypełnienie kadru | 80–90% wysokości | polecenie z kanałem alfa |
| ΔE koloru marki | najwyżej 2, widok `Standard` | pipeta na płaskiej, frontalnie oświetlonej ściance, porównanie z wartością z księgi marki |
| tło dla sklepu | dokładnie #FFFFFF w narożnikach | polecenie z narożnikami po spłaszczeniu na białym |
| tło szare | równe, winieta nie większa niż 3% | polecenie z narożnikami |
| linia horyzontu | niewidoczna | oględziny |
| cień kontaktowy | obecny pod produktem | oględziny; bez niego produkt „lewituje” |
| szum | SSIMULACRA2 co najmniej 88 | `ssimulacra2` na wycinku gładkiej powierzchni |
| rozmiar kadru | co najmniej 1600–2000 px, kwadrat | `magick identify` |

Kolejność kontroli ma znaczenie. Najpierw wymiary i alfa, bo błąd formatu unieważnia pozostałe pomiary.
Potem tło i wypełnienie, bo zmiana odległości kamery zmienia też przepalenia i cień. Na końcu szum,
ponieważ ocena SSIMULACRA2 ma sens dopiero dla ostatecznego układu sceny.

## Typowe błędy wyniku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki wyblakły lub przesunięty | widok AgX lub Filmic | `view_transform='Standard'` (opcja `--widok Standard`) |
| płaska, jednolita plama koloru | przepalenie w `Standard` | mniejsza moc świateł, ekspozycja od −1 do −2 (opcja `--ekspozycja`) |
| linia na tle, ciemny pas u dołu | tło bez łuku albo za mała podłoga | tło z łukiem (`--tlo luk`), podłoga poza kadrem |
| „akwarelowe” plamy | za mało próbek przy odszumianiu | co najmniej 128 próbek |
| czarny metal | brak otoczenia do odbicia | HDRI świata albo duże jasne płaszczyzny |
| produkt „lewituje” | brak cienia kontaktowego | łapacz cieni albo podłoga, światło klucza z góry |
| render nie zapisał się | ścieżka względna | `os.path.abspath` |
| odblask w kształcie plamy | źródło okrągłe lub małe | światło prostokątne wydłużone wzdłuż produktu |
| produkt wydęty, zniekształcony | ogniskowa poniżej 50 mm | ogniskowa 70–105 mm (`--ogniskowa`) |

## Jak zmierzyć kolor marki

Metoda użyta do tabeli w `references/kolor-i-probki.md` to płaszczyzny emisyjne w kolorach marki, render i
ΔE2000 między kolorem wejściowym a pikselem PNG. Dla produktu rzeczywistego pobierz kolor pipetą z płaskiej
ścianki oświetlonej frontalnie i porównaj ze wzorem. Wykonując pomiar na ściance pod kątem albo w cieniu,
mierzysz oświetlenie, a nie kolor materiału, więc wynik jest bez znaczenia.

## Co zapisać w raporcie dla klienta

Dla każdego dostarczonego pliku podaj widok kolorów, liczbę próbek, rozmiar kadru, wyniki pomiarów
przepaleń i wypełnienia oraz wynik SSIMULACRA2. Przy obrocie produktu dodaj liczbę klatek i liczbę klatek
na sekundę. Dzięki temu kolejny render można odtworzyć z tymi samymi parametrami, a ewentualne zmiany
koloru lub szumu da się wyjaśnić konkretną opcją skryptu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/kontrola-jakosci.md`
