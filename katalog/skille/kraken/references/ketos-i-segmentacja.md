# Materiały uzupełniające — kraken, ketos

## Eksperyment: nadmierna segmentacja na materiale syntetycznym — pełny zapis

Trzy warianty tej samej strony testowej (3 angielskie zdania, czcionka Liberation Serif) przepuszczone
przez `kraken segment -bl -i blla.mlmodel`, żeby sprawdzić, czy zjawisko nadmiernej segmentacji
(sekcja 6 `SKILL.md`) zależy od układu strony:

| Wariant | Rozmiar płótna | Odstęp między wierszami | Margines | Wykrytych `<TextLine>` |
|---|---|---|---|---|
| A (podstawowy) | 1000×400 | 90 px | duży (40 px boczny) | **14** |
| B (ciaśniejszy) | 900×300 | 100 px | mniejszy (20 px boczny) | **44** (gorzej!) |
| pojedyncza linia | 700×110 | — | duży względem tekstu | **0** `<TextLine>`, za to >100 mikroskopijnych `<TextRegion>` |

Wariant B dodatkowo zgłosił podczas segmentacji:
```
WARNING  Polygonizer failed on line 0: TopologyException: side location conflict at
         4016.3503503503503 805. This can occur if the input geometry is invalid.
```
— błąd geometrii wielokąta linii bazowej, nie tylko „więcej fragmentów”, co pokazuje, że problem nie
jest kosmetyczny, tylko realną niestabilnością algorytmu polygonizacji na tym materiale.
**Wniosek: ciaśniejszy układ i większy odstęp między wierszami NIE naprawiły problemu, pogorszyły go**
— to przeczy intuicyjnemu przypuszczeniu, że „więcej miejsca między wierszami pomoże modelowi”.
Sugeruje to, że przyczyna leży głębiej: prawdopodobnie w charakterystyce samego obrazu (ostre,
antyaliasowane, ale bezszumowe krawędzie liter renderowane wektorowo), a nie w geometrii układu strony.

## Próba złagodzenia problemu szumem/rozmyciem imitującym skan

Test dodatkowy: nałożenie lekkiego rozmycia i szumu Gaussa na wariant A, żeby zbliżyć obraz do
charakterystyki prawdziwego skanu (na którym `blla` był trenowany):
```
magick strona-en.png -blur 0x0.6 +noise Gaussian -attenuate 0.15 strona-en-szum.png
kraken -x --threads 4 -i strona-en-szum.png seg-szum.xml segment -bl -i blla.mlmodel
grep -c "<TextLine" seg-szum.xml
```

### Wynik testu szumu

**199 wykrytych `<TextLine>`** — czternastokrotnie więcej niż na czystej wersji (14) i ponad
czterokrotnie więcej niż na już-pogorszonym wariancie B (44). Segmentacja zgłosiła też identyczne
ostrzeżenie geometrii co wariant B:
```
WARNING  Polygonizer failed on line 0: TopologyException: side location conflict at
         1938.7239031770046 537.63540090771562. This can occur if the input geometry is invalid.
```
**Hipoteza „brak tekstury skanu myli segmenter” została tym samym obalona** — dodanie tekstury
pogorszyło sytuację zamiast ją poprawić. Trzy wypróbowane interwencje (ciaśniejszy układ, luźniejszy
układ, szum/rozmycie) dały odpowiednio 44, 14 (bez zmian, to był punkt odniesienia) i 199 linii —
żadna kierunku „więcej realizmu / mniej realizmu” nie koreluje w prosty sposób z jakością segmentacji
tego materiału. Najbardziej prawdopodobne wyjaśnienie pozostające niepotwierdzone: interakcja
konkretnego kroju pisma (Liberation Serif, renderowany przez `magick` z antyaliasingiem) i rozmiaru
punktu z wewnętrzną reprezentacją cech modelu `blla`, a nie ogólna cecha „obrazy syntetyczne kontra
zeskanowane”. Do rozstrzygnięcia potrzebny byłby prawdziwy zeskanowany dokument historyczny — poza
zakresem materiału dostępnego w tej sesji testowej.

## Pełny PAGE-XML wygenerowany przez `kraken segment -x` (fragment, wariant A)

Nagłówek i pierwsze regiony, dla ilustracji dokładnego schematu, jaki produkuje `kraken` (i jaki
akceptuje `ketos compile -f page`):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15"
       xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
       xsi:schemaLocation="http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15 ...">
    <Metadata>
        <Creator>kraken 7.1.1</Creator>
        <Created>2026-09-28T13:14:02+00:00</Created>
        <LastChange>2026-09-28T13:14:02+00:00</LastChange>
    </Metadata>
    <Page imageFilename="strona-en.png" imageWidth="1000" imageHeight="400">
        <TextRegion id="..." custom="type {type:text;}">
            <Coords points="..."/>
            <TextLine id="...">
                <Coords points="..."/>
                <Baseline points="..."/>
            </TextLine>
        </TextRegion>
        ...
    </Page>
</PcGts>
```
(Na materiale tej sesji `TextLine` brakowało `TextEquiv` — dopisywana ręcznie/skryptem dopiero na
etapie przygotowania danych treningowych, `ketos compile` wymaga jej obecności, żeby wyekstrahować
parę obraz-tekst.)

## Ręcznie napisany PAGE-XML użyty do udanego `ketos compile` (SKILL.md 5.14)

Pełna treść (dokładnie ten sam schemat co powyżej, z dopisaną `TextEquiv`):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15">
    <Metadata>
        <Creator>skill-kraken</Creator>
        <Created>2026-09-28T13:00:00+00:00</Created>
        <LastChange>2026-09-28T13:00:00+00:00</LastChange>
    </Metadata>
    <Page imageFilename="jeden-wiersz-8bit.png" imageWidth="700" imageHeight="110">
        <TextRegion id="r1" custom="type {type:text;}">
            <Coords points="20,20 680,20 680,90 20,90"/>
            <TextLine id="l1">
                <Coords points="20,30 680,30 680,80 20,80"/>
                <Baseline points="20,70 680,70"/>
                <TextEquiv>
                    <Unicode>Please confirm the delivery date.</Unicode>
                </TextEquiv>
            </TextLine>
        </TextRegion>
    </Page>
</PcGts>
```
Uwaga metodyczna: w realnej pracy z klientem ta transkrypcja pochodziłaby z ręcznej adnotacji
(np. w edytorze `eScriptorium`, który używa tego samego formatu PAGE-XML co `kraken`) albo z wyniku
`kraken ocr` poprawionego przez człowieka — nie z zgadywania. Tutaj treść jest znana z góry (sami ją
wygenerowaliśmy `magick`-iem), co czyni to czystą demonstracją **mechaniki** formatu i polecenia
`ketos compile`, nie miarą jakości transkrypcji.

## Dlaczego obraz 16-bitowy psuje `ketos compile`

`kraken.lib.util.is_bitonal()` sprawdza, czy obraz ma co najwyżej 2 kolory, wywołując
`PIL.Image.getcolors(2)`. Dla obrazów w trybach standardowych (`L`, `RGB`, `1`) to działa bez
problemu. Część wywołań `magick` z płótnem `xc:white` i tekstem `-fill black` (bez jawnego
`-depth 8`) tworzy jednak PNG **16-bitowy w skali szarości** — PIL wczytuje taki plik w trybie,
którego `getcolors()` w użytej wersji Pillow nie obsługuje dla tej ścieżki kodu, stąd
`ValueError: image has wrong mode`. Naprawa jest tania i bezpieczna do stosowania zapobiegawczo dla
**każdego** obrazu przed `ketos compile`/`ketos train`:
```
magick wejscie.png -depth 8 wyjscie.png
identify -format "%z-bit\n" wyjscie.png   # potwierdź "8-bit" przed dalszą pracą
```
