---
skill: autotrace
danaco-id: danaco-id-0538
program: autotrace
plik: references/pulapki-i-formaty.md
temat: "Pułapki autotrace: format wejścia, antyaliasing, tryb centerline na wypełnieniach, próg narożników"
---

# Pułapki i formaty autotrace

## Kiedy czytać ten plik

Czytaj go, gdy `autotrace` odrzuca plik wejściowy, wynik ma zbyt wiele ścieżek, plik wynikowy jest podejrzanie
mały albo opcja zachowuje się nieintuicyjnie. Każda pułapka ma objaw, przyczynę i sprawdzoną naprawę.

## Spis treści

1. JPEG nie jest formatem wejścia
2. PPM zapisany przez magick
3. Antyaliasing daje wiele szarych ścieżek
4. Centerline na wypełnieniach
5. Tryb konturowy na rysunku kreskowym
6. Próg narożników a rozmiar pliku
7. Jakość źródła a złożoność wyniku
8. Ograniczenia zakresu programu

## 1. JPEG nie jest formatem wejścia

Objaw: komunikat „Unsupported input format”, brak pliku wyniku. Przyczyna: lista formatów wejścia (`bmp`, `gf`,
`pbm`, `pgm`, `png`, `pnm`, `ppm`, `tga`) jest węższa niż lista formatów wyjścia i nie zawiera JPEG. Naprawa:
przed wektoryzacją skonwertuj plik klienta poleceniem `magick wejscie.jpg wejscie.png`, a dopiero potem uruchom
`autotrace`. Zawsze stosuj ten krok dla materiału klienta dostarczonego w JPEG.

## 2. PPM zapisany przez magick

Objaw: błąd `pnm filter: invalid maxval while loading`, plik wynikowy nie powstał, chociaż PPM jest na liście
formatów wejścia. Przyczyna: konkretny wariant zapisu PPM, który `magick` produkuje domyślnie (najprawdopodobniej
maxval spoza wąskiego zakresu, który przyjmuje wewnętrzny parser PNM, na przykład inny niż standardowe 255),
nie jest poprawnie odczytywany. Naprawa: wektoryzuj z PNG, a nie z pośredniego PPM. Nie polegaj na deklarowanej
liście formatów bez szybkiego sprawdzenia na konkretnym pliku.

## 3. Antyaliasing daje wiele szarych ścieżek

Objaw: rysunek kreskowy (linia, okrąg) wychodzi jako kilka szarych ścieżek zamiast jednej czarnej. Przyczyna:
wygładzone krawędzie dają piksele o pośrednich odcieniach szarości, które program traktuje jak odrębne kolory.
Naprawa: dodaj `-color-count 2 -background-color FFFFFF` albo wcześniej zbinaryzuj obraz. Sprawdzone w trybie
centerline na PNG 200×200 z linią i okręgiem: z tymi opcjami powstaje SVG z jedną czarną ścieżką.

Ten sam mechanizm tłumaczy duże liczby ścieżek w trybie konturowym. Logo testowe z antyaliasingiem dało 231
elementów `<path>` (18 815 B), bo program śledził także drobne artefakty antyaliasingu na krawędziach koła i
prostokąta. Do czystych, ostro renderowanych źródeł (bez antyaliasingu) liczba ścieżek byłaby dużo mniejsza.
Jakość źródłowego rastra ma bezpośrednie przełożenie na złożoność wektora, więc wektoryzuj z najczystszego
dostępnego źródła, a nie z najmniejszego, najbardziej skompresowanego pliku.

## 4. Centerline na wypełnieniach

Objaw: plik wynikowy drastycznie mniejszy, niż się spodziewasz (377 B przy 18 815 B w trybie konturowym na tym
samym źródle), bez komunikatu błędu. Przyczyna: plama koloru (koło, prostokąt) nie ma jednoznacznej osi, więc
tryb `-centerline` daje wynik praktycznie bezużyteczny. Naprawa: do logo z pełnymi wypełnieniami używaj trybu
konturowego, a centerline tylko do materiału z natury kreskowego (linia o mniej więcej stałej grubości).
Reguła w skrócie: linia oznacza centerline, wypełnienie oznacza kontur.

Ponieważ program nie ostrzega, sprawdzaj rozmiar i zawartość pliku, nie tylko kod wyjścia. Tak samo trzeba
kontrolować wynik konwersji SVG do PNG w innych narzędziach grafiki.

## 5. Tryb konturowy na rysunku kreskowym

Objaw: szkic zapisany jako 12 591 B zamiast 453 B. Przyczyna: tryb konturowy obrysowuje obie krawędzie każdej
kreski, więc grubość linii staje się wypełnionym kształtem do obrysowania, zamiast jednej środkowej krzywej.
Naprawa: dla szkiców i podpisów użyj `-centerline`. To mierzalny argument za regułą z poprzedniej sekcji.

## 6. Próg narożników a rozmiar pliku

Objaw: zmiana `-corner-threshold` nie daje oczekiwanego kierunku zmiany rozmiaru. Przyczyna: opcja steruje
jakością kształtu, a nie kompresją. Wyższa wartość oznacza więcej wykrytych narożników, nie mniej. Na rastrze
testowym próg 100 dał 18 815 B, a próg 60 dał 19 067 B, czyli niższy próg, który teoretycznie daje gładsze
krzywe, dał minimalnie większy plik. Naprawa: do kontroli rozmiaru używaj `-color-count` i `-despeckle-level`,
do kontroli wierności narożników `-corner-threshold`, a wynik oceniaj wizualnie.

## 7. Jakość źródła a złożoność wyniku

| Źródło | Zalecenie |
|---|---|
| czysta grafika wektorowa rastrowana w wysokiej rozdzielczości, bez antyaliasingu | wektoryzuj bezpośrednio; wynik najczystszy |
| skan lub zdjęcie | zacznij od `-despeckle-level` 3–8, potem `-color-count` |
| JPEG z kompresją stratną | skonwertuj do PNG; artefakty kompresji zwiększą liczbę ścieżek, więc dodaj odszumianie |
| renderowanie SVG do rastra przed wektoryzacją | użyj wysokiej gęstości w `magick -density`, żeby uniknąć stopniowania krawędzi |

## 8. Ograniczenia zakresu programu

- `autotrace` przetwarza wyłącznie dostarczony raster. Nie generuje nowej grafiki z opisu tekstowego.
- Nie upraszcza istniejących plików wektorowych (SVG do prostszego SVG); to zadanie `svgo` albo `picosvg`.
- Logo z ostrymi narożami i precyzyjnymi proporcjami zwektoryzuje czyściej `potrace`; ilustrację wielobarwną
  `vtracer` (moduł Pythona w `python-druk`: `python-druk -c "import vtracer; vtracer.convert_image_to_svg_py('we.png','wy.svg')"`).
- Klient API `recraft` został usunięty z serwera 02.10.2026, więc nie jest alternatywą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `references/pulapki-i-formaty.md`
