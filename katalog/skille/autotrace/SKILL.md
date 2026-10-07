---
name: autotrace
description: "Lokalna, darmowa wektoryzacja bitmapy do SVG, EPS, PDF, DXF i innych formatów programem autotrace 0.31.10: tryb konturowy (obrys wypełnionych kształtów, ikony, proste logo) oraz tryb linii środkowej centerline (szkice odręczne, podpisy, rysunki kreskowe jako pojedyncze ścieżki). Sięgaj po ten skill zawsze, gdy zlecenie brzmi: zamień PNG na SVG, zwektoryzuj szkic lub podpis, zrób linię środkową z rysunku, przygotuj wzór do plotera albo wycinarki (DXF), zredukuj liczbę kolorów w wektorze. Logo z ostrymi narożami to potrace, ilustracja wielobarwna to vtracer, trudne logo z kiepskiego skanu to płatne vectorizer-ai."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program autotrace: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie autotrace; pozostałe serwery: serwer MCP danaco-grafika, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0538
  program: autotrace
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "0.31.10"
---

# autotrace — wektoryzacja bitmapy i linii środkowej

## 1. Do czego służy i kiedy go użyć

`autotrace` to klasyczny, deterministyczny algorytm wektoryzacji: dopasowuje krzywe Béziera do konturów
bitmapy. Działa w pełni lokalnie i za darmo, bez sieci, bez klucza API i bez limitu wywołań. Ma dwa tryby:

- **kontur** (domyślny): obrys każdego spójnego obszaru koloru, czyli ikony i proste logo z wypełnieniami;
- **centerline** (opcja `-centerline`): środek kreski, czyli szkice odręczne, podpisy i rysunki kreskowe o
  jednej grubości linii, zapisane jako pojedyncze ścieżki.

Mocne strony: koszt zerowy, wynik w dziesiątkach milisekund (10–52 ms na obraz 300×200), drobna kontrola
parametrów (liczba kolorów, próg narożników, odszumianie), wiele formatów wyjścia, także CAD i plotery.

Kiedy użyć innego programu:

| Sytuacja | Program |
|---|---|
| logo z ostrymi narożami, precyzyjne proporcje | `potrace` |
| ilustracja wielobarwna | `vtracer` (moduł Pythona w `python-druk`) |
| trudne logo klienta dostarczone tylko jako zdjęcie lub skan niskiej jakości, po akceptacji kosztu | `vectorizer-ai` (płatne API) |
| centerline na wypełnionych kształtach | nie ma sensu: użyj trybu konturowego |
| nowa grafika z opisu tekstowego | to nie wektoryzacja: wygeneruj raster (`comfyui`, `sd-cpp`) albo narysuj w `inkscape`, potem zwektoryzuj |
| uproszczenie istniejącego SVG | `svgo` albo `picosvg`, nie `autotrace` |

## 2. Instalacja i ścieżki

Polecenie `/danaco/programy/bin/autotrace` to natywny binarz C, wersja 0.31.10. Na serwerze danaco-nexus
uruchamiasz go po nazwie `autotrace`, na pozostałych serwerach przez serwer MCP `danaco-grafika`. Zapis
wyników kierujesz do katalogu roboczego; `/danaco/programy` jest tylko do odczytu. Test działania:
`autotrace --version >/dev/null`.

## 3. Najważniejsze opcje

Składnia: `autotrace [opcje] plik_wejściowy`. Bez `-output-file` wynik idzie na standardowe wyjście.

| Opcja | Znaczenie |
|---|---|
| `-centerline` | tryb linii środkowej zamiast konturu |
| `-output-format FORMAT` | format wyjścia: `svg`, `eps`, `pdf`, `ai`, `dxf` i inne (lista: `-list-output-formats`) |
| `-output-file PLIK` | plik wynikowy |
| `-color-count N` | redukcja palety przed wektoryzacją, od 1 do 256; 0 oznacza brak redukcji |
| `-despeckle-level N` | usuwanie drobnego szumu i plamek, od 0 do 20 |
| `-corner-threshold KĄT` | próg narożników w stopniach; wyższa wartość oznacza więcej wykrytych narożników |
| `-background-color HEX` | kolor tła pomijany przy wektoryzacji, na przykład `FFFFFF` |
| `-preserve-width` | w trybie `-centerline` zachowuje zmienną grubość oryginalnej kreski |
| `-filter-iterations N` | liczba iteracji wygładzania przed dopasowaniem krzywych (domyślnie 4) |
| `-input-format`, `-list-input-formats`, `-list-output-formats` | diagnostyka formatów |

Pełny opis każdej opcji z wynikami pomiarów: `references/opcje-wiersza-polecen.md`.

## 4. Formaty

Wejście: `png`, `bmp`, `pnm`, `pbm`, `pgm`, `ppm`, `tga`, `gf`. JPEG nie jest obsługiwany i kończy się
komunikatem „Unsupported input format”; skonwertuj najpierw: `magick we.jpg we.png`. Wyjście: `ai`, `cgm`,
`dr2d`, `dxf`, `emf`, `epd`, `eps`, `er`, `fig`, `ild`, `mif`, `p2e`, `pdf`, `plt`, `pov`, `sk`, `svg`, `ugs`.

## 5. Przepisy

Wszystkie przepisy uruchamiane zaczynają od wygenerowania wejść skryptem
`$SKILL_DIR/scripts/generuj-rysunki.py`, który tworzy `szkic.png` (trzy czarne linie) i `logo.png`
(niebieskie koło i pomarańczowy prostokąt) bez antyaliasingu.

**Przepis 1. Centerline: szkic kreskowy do pojedynczych ścieżek**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -centerline -output-format svg -output-file linie.svg szkic.png
test -s linie.svg && grep -q "<path" linie.svg && echo sciezki-ok
# oczekiwane: sciezki-ok
```

Tryb centerline opisuje środek każdej narysowanej linii jako pojedynczą krzywą, a nie obrys grubości kreski.
To właściwy tryb do podpisów i szkiców, gdzie liczy się kształt linii.

**Przepis 2. Tryb konturowy: logo z wypełnionymi kształtami**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -output-format svg -output-file logo-kontur.svg logo.png
test -s logo-kontur.svg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

**Przepis 3. Eksport bezpośrednio do EPS (druk, DTP)**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -output-format eps -output-file logo.eps logo.png
file logo.eps
# oczekiwane: EPS
```

Ten sam silnik, inny format zapisu; nie jest potrzebna pośrednia konwersja SVG do EPS osobnym programem.

**Przepis 4. Redukcja liczby kolorów i odszumianie przed wektoryzacją**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -color-count 4 -despeckle-level 5 -output-format svg -output-file logo-4-kolory.svg logo.png
test -s logo-4-kolory.svg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Dla logo o znanej liczbie kolorów marki ustaw `-color-count` na tę liczbę: zapobiega to wykrywaniu
fałszywych kolorów z antyaliasingu krawędzi.

**Przepis 5. Zachowanie grubości linii w trybie centerline**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -centerline -preserve-width -output-format svg -output-file linie-grubosc.svg szkic.png
test -s linie-grubosc.svg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

**Przepis 6. Lista formatów przed pierwszym użyciem**

```bash przepis
autotrace -list-output-formats
# oczekiwane: dxf
```

Formaty CAD i plotera (`dxf`, `plt`) pozwalają przygotować wzór do wycinarki, a nie tylko materiał cyfrowy.

**Przepis 7. Pułapka: JPEG nie jest wejściem, konwersja przez PNG**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
magick logo.png logo.jpg
autotrace -output-format svg -output-file z-jpeg.svg logo.jpg 2>&1 | grep -o "Unsupported input format"
magick logo.jpg logo-z-jpeg.png
autotrace -output-format svg -output-file z-png.svg logo-z-jpeg.png
test -s z-png.svg && echo plik-utworzony
# oczekiwane: Unsupported input format
# oczekiwane: plik-utworzony
```

**Przepis 8. Próg narożników: wierność kształtu, nie rozmiar pliku**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -corner-threshold 100 -output-format svg -output-file ostre.svg logo.png
autotrace -corner-threshold 60 -output-format svg -output-file gladkie.svg logo.png
test -s ostre.svg && test -s gladkie.svg && echo oba-pliki
# oczekiwane: oba-pliki
```

`-corner-threshold` wpływa na jakość wizualną konturu, a nie jest niezawodnym sposobem na mniejszy plik:
na rastrze testowym próg 60 dał minimalnie większy plik niż 100. Do kontroli rozmiaru służą `-color-count` i
`-despeckle-level`.

**Przepis 9. Pułapka: PPM zapisany przez magick bywa nieczytelny**

```bash przepis-bez-uruchomienia
# powód: wynik zależy od wariantu PPM zapisywanego przez magick; błąd zaobserwowano, ale nie jest gwarantowany
magick logo.png logo.ppm
autotrace -output-format svg -output-file z-ppm.svg logo.ppm
```

Zaobserwowany komunikat: `pnm filter: invalid maxval while loading`, plik wynikowy nie powstał, mimo że PPM
jest na liście formatów wejścia. Do wektoryzacji używaj PNG.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Unsupported input format” | wejście w JPEG | `magick we.jpg we.png`, potem `autotrace` |
| wiele szarych ścieżek zamiast jednej czarnej | antyaliasowany rysunek | `-color-count 2 -background-color FFFFFF` albo wcześniejsza binaryzacja |
| bardzo mały, prawie pusty plik w trybie centerline | centerline na wypełnionym kształcie | tryb konturowy bez `-centerline` |
| niepotrzebnie złożony plik dla szkicu | tryb konturowy obrysowuje obie krawędzie kreski | `-centerline` |
| setki ścieżek dla prostego logo | szum i antyaliasing źródła | `-color-count`, `-despeckle-level` 3–8 |
| `invalid maxval while loading` | PPM z `magick` | użyj PNG |

Pełny opis pułapek z pomiarami: `references/pulapki-i-formaty.md`.

## 7. Weryfikacja wyniku

- `grep -o "<path" plik.svg | wc -l` daje liczbę ścieżek jako wskaźnik złożoności; zbyt wiele na prostym logo
  oznacza potrzebę redukcji kolorów lub odszumienia.
- Podgląd PNG w dużej rozdzielczości (`resvg`) to jedyny pewny sposób, by sprawdzić, czy kontur odwzorował kształt.
- Rozmiar pliku jest tylko orientacyjnym sygnałem złożoności; nie zawsze koreluje z jakością.
- Dla trybu centerline sprawdź zawartość, a nie tylko kod wyjścia: zdegenerowany wynik nie zgłasza błędu.

Łańcuchy pracy i kontrola jakości: `references/lancuchy-pracy.md`.

## 8. Licencja programu

AutoTrace: GNU GPL v2.0-or-later. Wolne oprogramowanie; użycie komercyjne jest dozwolone. Wyniki
wektoryzacji (pliki SVG, EPS klienta) nie podlegają licencji programu, który je wygenerował.

## 9. Pliki paczki

- `scripts/generuj-rysunki.py` — generuje `szkic.png` i `logo.png` dla przepisów; użyj go, gdy potrzebujesz wejścia bez zewnętrznych plików.
- `references/opcje-wiersza-polecen.md` — sięgnij po pełny opis opcji, ich zakresów i zmierzonych skutków.
- `references/pulapki-i-formaty.md` — sięgnij, gdy wynik wygląda źle, wejście jest odrzucane albo format wejścia budzi wątpliwości.
- `references/lancuchy-pracy.md` — sięgnij przy planowaniu pracy: kolejność narzędzi, kontrola wyniku, wydajność, warunki piaskownicy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `SKILL.md`
