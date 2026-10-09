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

Reguła wyboru trybu w jednym zdaniu: **linia oznacza centerline, wypełnienie oznacza kontur**.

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

Polecenie `/danaco-nexus/danaco-programs/bin/autotrace` to natywny binarz C, wersja 0.31.10. Na serwerze danaco-nexus
uruchamiasz go po nazwie `autotrace`, na pozostałych serwerach przez serwer MCP `danaco-grafika`. Zapis
wyników kierujesz do katalogu roboczego; `/danaco-nexus/danaco-programs` jest tylko do odczytu. Test działania:
`autotrace --version >/dev/null`.

Warunki pracy: katalog roboczy zadania jest do zapisu, `/danaco-nexus/danaco-programs` do odczytu, a `/usr` i `/etc` tylko
do odczytu. `autotrace` nie potrzebuje sieci ani GPU, pracuje na CPU. Limity `run_program`: 600 s domyślnie,
40 plików i 1,5 GB wyników; dla `autotrace` są bez znaczenia, bo wywołanie trwa milisekundy.

## 3. Składnia i opcje

Składnia: `autotrace [opcje] plik_wejściowy`. Plik wejściowy to ostatni argument. Wartości liczbowe w tej sekcji
pochodzą z pomiarów z 2 października 2026 na rastrze testowym 300×200 z antyaliasingiem (niebieskie koło i
pomarańczowy prostokąt zapisane programem `magick`) oraz na szkicu z trzema czarnymi liniami.

### 3.1. Wejście

Czytane formaty: `png`, `bmp`, `pnm`, `pbm`, `pgm`, `ppm`, `tga`, `gf`. Jeśli wejście jest w JPEG, program
kończy się komunikatem „Unsupported input format”, więc skonwertuj je poleceniem `magick we.jpg we.png`.
Opcja `-input-format` wskazuje format wejścia jawnie, a `-list-input-formats` wypisuje obsługiwane formaty.
Lista formatów wejścia nie gwarantuje, że każdy wariant pliku zostanie odczytany: PPM zapisany domyślnie przez
`magick` dał błąd `pnm filter: invalid maxval while loading`. Wektoryzuj z PNG.

### 3.2. Format i cel zapisu

| Opcja | Wartość | Działanie |
|---|---|---|
| `-output-format` | `svg`, `eps`, `pdf`, `ai`, `dxf`, `plt` i inne | wybór formatu wyniku |
| `-output-file` | ścieżka | plik wyniku; bez niej wynik trafia na standardowe wyjście |

Formaty wyjścia: `ai`, `cgm`, `dr2d`, `dxf`, `emf`, `epd`, `eps`, `er`, `fig`, `ild`, `mif`, `p2e`, `pdf`,
`plt`, `pov`, `sk`, `svg`, `ugs`. Zalecenia:

- materiały cyfrowe i strony: `svg`;
- druk i DTP: `eps` albo `pdf`. EPS powstaje tym samym silnikiem, bez pośredniego SVG; polecenie `file`
  rozpoznaje wynik jako `PostScript document text conforming DSC level 3.0, type EPS`, a na rastrze testowym
  plik miał 18 137 B;
- wycinarki i plotery: `dxf` albo `plt`.

Bez `-output-file` wynik idzie na standardowe wyjście. Ułatwia to łączenie w potok, ale łatwo wtedy przypadkiem
zalać terminal długim SVG. W skryptach podawaj plik jawnie.

### 3.3. Tryb linii środkowej

Opcja `-centerline` przełącza z konturu na linię środkową. Tryb jest przeznaczony wyłącznie dla materiału
z natury kreskowego: szkice odręczne, podpisy, rysunki o mniej więcej stałej grubości linii.

| Wywołanie | Czas | Rozmiar | Wynik |
|---|---|---|---|
| `-centerline` na szkicu | 0,041 s | 453 B | trzy ścieżki typu `stroke`, odwzorowujące środek każdej linii |
| `-centerline -preserve-width` na szkicu | — | 629 B | jak wyżej, z informacją o zmiennej szerokości oryginalnej kreski |
| kontur (bez `-centerline`) na szkicu | — | 12 591 B | obrys obu krawędzi każdej kreski, niepotrzebnie złożony |
| `-centerline` na logo z wypełnieniami | — | 377 B | wynik zdegenerowany, bez komunikatu błędu |

Opcja `-preserve-width` jest przydatna, gdy szkic ma świadomie zróżnicowaną grubość (na przykład szkic
architektoniczny z liniami konstrukcyjnymi cieńszymi niż kontury główne), a ta informacja ma znaczenie w dalszej
obróbce wektora. Do podpisów i prostych szkiców zwykle wystarcza jednolita, cienka linia.

Dla wypełnionych kształtów centerline daje wynik zdegenerowany: na kole i prostokącie plik miał 377 B wobec
18 815 B w trybie konturowym. Plama koloru nie ma jednoznacznej osi, a program nie zgłasza błędu, więc zawsze
sprawdzaj zawartość wyniku.

### 3.4. Redukcja kolorów i tło

| Opcja | Zakres | Działanie |
|---|---|---|
| `-color-count N` | 1–256; 0 = bez redukcji | kwantyzacja palety przed wektoryzacją |
| `-background-color HEX` | kolor szesnastkowy, na przykład `FFFFFF` | kolor tła pomijany przy wektoryzacji |

Logo bez redukcji dało 18 815 B i 231 elementów `<path>`, a `-color-count 4` dało 3275 B, czyli ponad pięć razy
mniej. Powód: po kwantyzacji palety jest mniej odrębnych obszarów koloru do obrysowania. Dla logo o znanej,
ograniczonej liczbie kolorów marki ustaw `-color-count` dokładnie na tę liczbę; zapobiega to wykrywaniu
fałszywych, dodatkowych kolorów z antyaliasingu krawędzi.

Dla rysunku kreskowego zapisanego z antyaliasingiem (szare krawędzie linii) użyj pary
`-color-count 2 -background-color FFFFFF`. Sprawdzono to na PNG 200×200 z linią i okręgiem w trybie centerline:
wynik to SVG z jedną czarną ścieżką, a bez tych opcji powstaje kilka szarych ścieżek. Alternatywa to
wcześniejsza binaryzacja obrazu.

### 3.5. Odszumianie

Opcja `-despeckle-level N` (0–20) usuwa drobny szum i plamki jeszcze przed dopasowaniem krzywych. Na rastrze
testowym `-despeckle-level 5` dało 1775 B, mniej niż sama redukcja kolorów (3275 B), bo odszumianie usuwa też
najmniejsze, izolowane obszary, typowe dla szumu skanera i kompresji JPEG. Dla wejścia ze skanu lub zdjęcia
(a nie z czystej grafiki rastrowanej) zacznij od `-despeckle-level` w zakresie 3–8.

### 3.6. Narożniki i wygładzanie

`-corner-threshold KĄT` ustala próg w stopniach: wyższa wartość oznacza więcej wykrytych narożników, nie
mniej. To łatwa pomyłka interpretacyjna, bo intuicja sugeruje odwrotnie.

| Wywołanie | Rozmiar | Uwaga |
|---|---|---|
| `-corner-threshold 100` | 18 815 B | więcej ostrych załamań konturu |
| `-corner-threshold 60` | 19 067 B | minimalnie większy plik |

Niższy próg dał tu odrobinę większy plik: dopasowanie mniejszej liczby ostrych narożników bywa kompensowane
dłuższymi segmentami krzywych Béziera. Wniosek: opcja steruje jakością wizualną konturu, a nie rozmiarem pliku.

`-filter-iterations N` ustala liczbę iteracji wygładzania przed dopasowaniem krzywej (domyślnie 4). Na
geometrycznym rastrze testowym 8 iteracji dało 18 815 B, a 1 iteracja 18 804 B: różnica minimalna, bo ostre
kształty niewiele zyskują na wygładzaniu. Na wejściu z rzeczywistym szumem konturu (skan odręcznego rysunku)
różnica bywa wyraźniejsza: mniej iteracji zachowuje drobne nierówności oryginału, więcej wygładza je do
czystszych krzywych kosztem wierności źródłu.

### 3.7. Diagnostyka

- `autotrace -list-output-formats` wypisuje formaty wyjścia;
- `autotrace -list-input-formats` wypisuje formaty wejścia: `bmp`, `gf`, `pbm`, `pgm`, `png`, `pnm`, `ppm`, `tga`;
- `autotrace --version` to test działania programu (wersja 0.31.10).

## 4. Tabela pomiarów

| Wywołanie | Wejście | Czas | Rozmiar |
|---|---|---|---|
| `-centerline`, SVG | szkic, 3 linie | 0,041 s | 453 B |
| kontur, SVG | logo | 0,017 s | 18 815 B (231 ścieżek) |
| kontur, EPS | logo | 0,011 s | 18 137 B |
| `-color-count 4`, SVG | logo | 0,020 s | 3275 B |
| `-despeckle-level 5`, SVG | logo | 0,010 s | 1775 B |
| `-corner-threshold 60`, SVG | logo | — | 19 067 B |
| `-centerline`, SVG | logo (wypełnienia) | — | 377 B (zdegenerowany) |
| kontur, SVG | szkic | — | 12 591 B |
| `-centerline -preserve-width`, SVG | szkic | — | 629 B |
| `-filter-iterations 1`, SVG | logo | — | 18 804 B |

Wszystkie przetestowane wywołania trwały 10–52 ms na obraz 300×200. Nawet przy dużym, złożonym logo w wysokiej
rozdzielczości spodziewaj się pojedynczych sekund, a nie minut, więc dobór parametrów można prowadzić metodą
prób, każdą z podglądem.

## 5. Dobór parametrów według zlecenia

| Zlecenie | Polecenie wyjściowe |
|---|---|
| podpis lub szkic odręczny | `autotrace -centerline -color-count 2 -background-color FFFFFF -output-format svg -output-file podpis.svg podpis.png` |
| proste logo, kilka kolorów marki | `autotrace -color-count N -despeckle-level 4 -output-format svg -output-file logo.svg logo.png` |
| logo do druku | `autotrace -output-format eps -output-file logo.eps logo.png` |
| wzór do plotera lub wycinarki | `autotrace -output-format dxf -output-file wzor.dxf wzor.png` |
| skan lub zdjęcie z szumem | `-despeckle-level` 3–8, potem `-color-count` |
| JPEG od klienta | najpierw `magick we.jpg we.png` |

Jakość źródła przekłada się na złożoność wektora:

| Źródło | Zalecenie |
|---|---|
| czysta grafika wektorowa rastrowana w wysokiej rozdzielczości, bez antyaliasingu | wektoryzuj bezpośrednio; wynik najczystszy |
| skan lub zdjęcie | zacznij od `-despeckle-level` 3–8, potem `-color-count` |
| JPEG z kompresją stratną | skonwertuj do PNG; artefakty kompresji zwiększą liczbę ścieżek, więc dodaj odszumianie |
| SVG rastrowany przed wektoryzacją | użyj wysokiej gęstości w `magick -density`, żeby uniknąć stopniowania krawędzi |

## 6. Przepisy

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

**Przepis 10. Rysunek z antyaliasingiem: dwa kolory i białe tło**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -centerline -color-count 2 -background-color FFFFFF -output-format svg -output-file podpis.svg szkic.png
test -s podpis.svg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

To para opcji z rejestru programu dla wygładzonych rysunków kreskowych; dla antyaliasowanego źródła
zmniejsza liczbę szarych ścieżek.

**Przepis 11. Liczba iteracji wygładzania**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -filter-iterations 8 -output-format svg -output-file iteracje-8.svg logo.png
autotrace -filter-iterations 1 -output-format svg -output-file iteracje-1.svg logo.png
test -s iteracje-8.svg && test -s iteracje-1.svg && echo oba-pliki
# oczekiwane: oba-pliki
```

**Przepis 12. Wynik na standardowe wyjście i lista formatów wejścia**

```bash przepis
python3 -I $SKILL_DIR/scripts/generuj-rysunki.py
autotrace -output-format svg logo.png | grep -q "<path" && echo stdout-ok
autotrace -list-input-formats
# oczekiwane: stdout-ok
# oczekiwane: png
```

**Przepis 13. Test działania programu**

```bash przepis
autotrace --version >/dev/null && echo dziala
# opcja-spoza-pomocy: --version — test działania z rejestru programu
# oczekiwane: dziala
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „Unsupported input format” | wejście w JPEG | `magick we.jpg we.png`, potem `autotrace` |
| wiele szarych ścieżek zamiast jednej czarnej | antyaliasowany rysunek | `-color-count 2 -background-color FFFFFF` albo wcześniejsza binaryzacja |
| bardzo mały, prawie pusty plik w trybie centerline | centerline na wypełnionym kształcie | tryb konturowy bez `-centerline` |
| niepotrzebnie złożony plik dla szkicu | tryb konturowy obrysowuje obie krawędzie kreski | `-centerline` |
| setki ścieżek dla prostego logo | szum i antyaliasing źródła | `-color-count`, `-despeckle-level` 3–8 |
| `invalid maxval while loading` | PPM z `magick` | użyj PNG |
| `-corner-threshold` nie zmniejsza pliku | opcja steruje kształtem, nie kompresją | `-color-count` i `-despeckle-level` |

Pełny opis pułapek z objawem, przyczyną i naprawą: `references/pulapki-i-formaty.md`.

## 8. Łańcuchy pracy

### 8.1. Łańcuch bezkosztowy

Domyślna ścieżka dla logo i ikon:

1. Obraz źródłowy. Jeśli to JPEG, `magick we.jpg we.png`; ewentualnie normalizacja kontrastu i odszumianie
   przed wektoryzacją.
2. `autotrace` z doborem `-color-count`, `-despeckle-level` i `-corner-threshold` (sekcja 3).
3. Podgląd PNG w dużej rozdzielczości (`resvg` albo `tvg-svg2png`, skill `ikony-qr-web`) i kontrola wzrokowa.
4. `svgo` do końcowej optymalizacji pliku SVG.

Dla szkiców i podpisów krok 2 to `autotrace -centerline`, a przy rysunku z antyaliasingiem
`-color-count 2 -background-color FFFFFF`.

### 8.2. Łańcuch z decyzją o płatnym API

Praktyczna kolejność przy złożonym logo klienta:

1. Zacznij od `autotrace` jako pierwszej próby i punktu odniesienia jakości:
   `autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png`.
2. Zrób podgląd `resvg kandydat.svg podglad.png -w 1200` i obejrzyj go. Jeśli kontur jest czysty, a proporcje
   poprawne, praca jest skończona i nic nie kosztowała.
3. Jeśli nie, spróbuj `potrace` (ostre narożniki) albo `vtracer` (wiele kolorów).
4. Dopiero gdy lokalne wyniki są widocznie gorsze (postrzępione krawędzie, złe proporcje), a źródło to zdjęcie
   albo skan niskiej jakości, uzasadnione jest płatne `vectorizer-ai`, najpierw w trybie `-t test` (znak wodny,
   ocena jakości bez zakupu), a po akceptacji `-t production`.

Koszt zewnętrznego API jest uzasadniony wtedy, gdy decyduje o jakości materiału identyfikacji wizualnej
klienta. Nawet tryb testowy wymaga zarejestrowanego konta i kluczy, więc nie obiecuj klientowi „szybkiego
podglądu bez zakładania konta” bez sprawdzenia konfiguracji serwera.

### 8.3. Łańcuch nowej grafiki marki

Gdy klient nie ma rastra, a ma tylko brief:

1. raster z `comfyui` albo `sd-cpp` w stylu płaskim, z małą liczbą kolorów;
2. `autotrace` albo `vtracer`;
3. poprawki w `inkscape`;
4. `svgo`;
5. `pastel` albo `python-kolor` (skill `narzedzia-koloru-i-tekstur`) do kontroli zgodności kolorów z paletą marki.

`autotrace` w tym łańcuchu tylko przetwarza dostarczony raster; nowej grafiki nie tworzy.

### 8.4. Procedura doboru parametrów krok po kroku

Ponieważ wywołanie trwa milisekundy, dobór parametrów prowadź iteracyjnie, zawsze z podglądem:

1. Ustal rodzaj źródła: linia (szkic, podpis) czy wypełnienie (logo, ikona). Od tego zależy tryb.
2. Sprawdź format pliku. JPEG skonwertuj do PNG, a PPM zastąp PNG.
3. Uruchom wersję bez dodatkowych opcji i zapisz liczbę ścieżek poleceniem z sekcji 9. To punkt odniesienia.
4. Jeśli ścieżek jest bardzo dużo, a źródło ma antyaliasing lub szum, dodaj `-color-count` równe liczbie kolorów
   marki albo `-despeckle-level` 3–8. Porównaj liczbę ścieżek z punktem odniesienia.
5. Jeśli narożniki są zbyt zaokrąglone lub zbyt ostre, zmieniaj `-corner-threshold` i oceniaj wynik na
   podglądzie, a nie po rozmiarze pliku.
6. Dopiero na końcu, przy zaszumionym wejściu, sprawdź `-filter-iterations`.
7. Zapisz ostateczne polecenie razem z plikiem wyniku, żeby kolejna iteracja po zmianie źródła była powtarzalna.

Gdy po tych krokach wynik wciąż jest postrzępiony, a źródło jest zdjęciem lub skanem niskiej jakości, przejdź do
łańcucha z sekcji 8.2.

### 8.5. Czego nie robić

- Nie wybieraj `-centerline` dla logo z wypełnieniami: wynik jest zdegenerowany i program tego nie zgłasza.
- Nie oceniaj jakości po rozmiarze pliku: rozmiar nie koreluje z wiernością kształtu.
- Nie wektoryzuj z JPEG ani z PPM zapisanego przez `magick`.
- Nie używaj `autotrace` do upraszczania istniejących plików SVG; służą do tego `svgo` i `picosvg`.
- Nie wysyłaj logo klienta do zewnętrznego API bez jego zgody na koszt i na przekazanie pliku dostawcy.
- Nie zostawiaj wyniku na standardowym wyjściu w skryptach: podawaj `-output-file`, żeby plik powstał jawnie.
- Nie zakładaj, że domyślne `-corner-threshold` pasuje do każdego logo: sprawdź je na podglądzie.
- Nie wektoryzuj ponownie wyniku wektoryzacji: poprawki kształtu rób w `inkscape`.

## 9. Weryfikacja wyniku

| Kontrola | Polecenie | Co mówi |
|---|---|---|
| liczba ścieżek | `grep -o "<path" plik.svg \| wc -l` | zbyt wiele na prostym logo oznacza potrzebę `-color-count` lub `-despeckle-level` |
| podgląd | `resvg` albo `tvg-svg2png` do PNG, potem oględziny | jedyny pewny sposób oceny, czy kontur odwzorował kształt |
| rozmiar | `ls -la` względem oryginału | sygnał orientacyjny; `-corner-threshold` nie koreluje z rozmiarem w oczywisty sposób |
| typ pliku EPS | `file logo.eps` | oczekiwany opis `type EPS` |
| zawartość centerline | oględziny | zdegenerowany wynik nie zgłasza błędu |

Sprawdzaj zawartość wyniku, a nie tylko kod wyjścia: zdegenerowany wynik trybu centerline nie jest błędem
programu.

## 10. Licencja programu

AutoTrace: GNU GPL v2.0-or-later. Wolne oprogramowanie; użycie komercyjne jest dozwolone. Wyniki
wektoryzacji (pliki SVG, EPS klienta) nie podlegają licencji programu, który je wygenerował.

## 11. Pliki paczki

- `scripts/generuj-rysunki.py` — generuje `szkic.png` i `logo.png` dla przepisów; użyj go, gdy potrzebujesz wejścia bez zewnętrznych plików.
- `references/pulapki-i-formaty.md` — sięgnij, gdy wynik wygląda źle, wejście jest odrzucane albo format wejścia budzi wątpliwości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `autotrace` · danaco-id-0538 · plik `SKILL.md`
