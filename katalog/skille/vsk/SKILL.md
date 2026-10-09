---
name: vsk
description: "vsketch (polecenie `vsk`) — biblioteka Pythona do generatywnych szkiców wektorowych (koła, linie, siatki, pętle, szum Perlina, losowość z ziarnem) plus `vpype-vsketch` (`vpype`) do końcowej obróbki i składu SVG pod ploter/druk: łączenie linii, optymalizacja trasy pisaka, kadrowanie do formatu strony, eksport HPGL. Sięgaj po ten skill przy „wygeneruj wzór/plakat/wzór ozdobny wektorowo\", „szkic generatywny do plotera/laseru\", „zoptymalizuj SVG pod druk liniowy albo cutter\", „SVG z liniami do wycinarki/plotera\", „wygeneruj wiele wariantów wzoru z jednym parametrem\", „przygotuj plik do plotera HPGL\". NIE dla grafiki rastrowej, ikon, logo czy typografii — to wyłącznie generatywna grafika liniowa (wektor) i jej przygotowanie do fizycznego rysowania/wycinania."
license: vsketch i vpype — licencja MIT, bez ograniczeń użycia komercyjnego. Kod szkiców, które napiszesz, jest Twój.
---

# vsk (vsketch) i vpype-vsketch — generatywne szkice wektorowe i przygotowanie do plotera

## 1. Do czego służy i kiedy sięgać

`vsk` to interfejs wiersza poleceń biblioteki **vsketch** — frameworka Pythona do pisania
**szkiców generatywnych**: kompozycji zbudowanych z linii, kół, łuków, tekstu i siatek, sterowanych
kodem i parametrami (a nie klikaniem w edytorze). Wynikiem jest zawsze **SVG czysto wektorowe**
(brak rastrów) — idealne dla plotera pisakowego, lasera do grawerki/wycinania, ploterów tnących
(winyl, papier) albo po prostu jako wzór ozdobny do dalszej pracy w Inkscape/Illustratorze.

`vpype` (na serwerze pod aliasem `vpype-vsketch`, żeby działać w tym samym środowisku Pythona co
`vsk`) to **potok narzędzi do postprodukcji rysunków wektorowych**: scala rozdzielone segmenty w
ciągłe linie, usuwa duplikaty, sortuje trasę pisaka (żeby ploter jeździł krócej), kadruje do formatu
strony z marginesami, konwertuje do HPGL dla starszych ploterów. `vsketch` sam wywołuje `vpype` na
końcu każdego szkicu (metoda `finalize`), więc oba programy pracują w parze.

**Mocne strony:**
- Pełna moc Pythona (pętle, funkcje, biblioteki numeryczne) do budowania wzoru — nie jesteś
  ograniczony/a do prymitywów jak w typowym generatorze SVG.
- Wbudowana obsługa losowości z reprodukowalnym ziarnem (`--seed`), przydatna gdy trzeba odtworzyć
  albo systematycznie przeszukać rodzinę wariantów.
- Parametry szkicu (`vsketch.Param`) automatycznie stają się opcjami `--param` w CLI — jeden plik
  Pythona, dziesiątki wariantów bez edycji kodu.
- `vpype` rozumie geometrię linii (nie tylko SVG jako rysunek) — potrafi realnie **zoptymalizować
  drogę pisaka** (mniej podniesień, krótsza trasa), co ma znaczenie przy fizycznym rysowaniu.
- Eksport do HPGL (`vpype write -d <plotter>`) dla ploterów starszej generacji (HP7475A i podobne).

**Kiedy NIE używać:**
- Grafika rastrowa, zdjęcia, tekstury → `magick`, `gimp`, `krita`.
- Ikony/logo z konkretnym kształtem narysowanym ręcznie → `inkscape`, nie generatywnie.
- Animacja 2D wektorowa (klatki, ruch) → `glaxnimate`, `synfig`, `python-lottie`.
- Prosta wektoryzacja bitmapy do SVG → `potrace`, `autotrace`, `vectorizer-ai` — `vsketch` tworzy
  wzór od zera z kodu, nie przerabia istniejącego obrazu.
- Diagramy, schematy, wykresy → `d2`, `mmdc` (Mermaid), `dot` (Graphviz).

**Zamienniki/uzupełnienia na serwerze:** `vpype-vsketch` (obróbka SVG, patrz wyżej — de facto część
tego samego skilla), `inkscape`/`inkscape-mcp` (edycja ręczna wyniku, operacje logiczne na
ścieżkach), `resvg`/`rsvg-convert`/`tvg-svg2png` (podgląd SVG jako PNG), `potrace`/`autotrace`
(gdy punktem wyjścia jest bitmapa, nie kod), `pastel` (dobór kolorów, choć tu liczy się głównie
linia, nie wypełnienie).

## 2. Uruchamianie na serwerze Nexusa

```
vsk --version          # vsk, version 1.2.0
vpype-vsketch --version
```

Oba polecenia są w `/danaco-nexus/danaco-programs/bin` (w PATH). `vpype-vsketch` to owijka wywołująca `vpype` z
tego samego środowiska co `vsk` (`/danaco-nexus/danaco-programs/grafika/vsketch/srodowisko/bin/vpype`) — używaj
zawsze `vpype-vsketch`, nie szukaj gołego `vpype` (nie jest w PATH). Praca całkowicie bez okna, tylko
CPU, brak modeli AI do pobrania — to czysta geometria, renderowanie jest natychmiastowe.

Katalog roboczy zadania to zwykły katalog na dysku — `vsk init` tworzy w nim podkatalog projektu z
plikiem szkicu i podkatalogiem `output/` na wygenerowane SVG.

**Pułapka potwierdzona testem — `vsk init` wymaga sieci (GitHub).** Pod maską woła `cookiecutter`,
które klonuje szablon `git clone https://github.com/abey79/cookiecutter-vsketch-sketch.git` — bez
sieci: `subprocess.CalledProcessError: … returned non-zero exit status 128`, kod wyjścia `1`. Z siecią
(przez pośrednika, adres publiczny) działa poprawnie. **Jeśli sieci nie ma, pomiń `vsk init` całkowicie
i złóż te same 3 pliki ręcznie** — to jedyne, co szablon naprawdę tworzy (sprawdzone przez rozbiórkę
wyniku `vsk init` z siecią): `sketch_NAZWA.py` (klasa `NazwaSketch` — camel case z pierwszą wielką
literą, dziedziczy `vsketch.SketchClass`, metody `draw`/`finalize`, blok `if __name__ ==
"__main__": NazwaSketch.display()`), `config/.gitignore` (treść: `/*.json`) i `output/.gitignore`
(pusty plik). Sprawdzone: `vsk save -s 0 .` na tak ręcznie złożonym katalogu (bez `vsk init`, bez
sieci) działa identycznie — `Exporting SVG: output/….svg`, kod 0. Szkielet pliku `.py` do skopiowania
jest w sekcji 3 niżej.

`vsk init` (gdy sieć jest dostępna) używa pod maską `cookiecutter`, które domyślnie zapisuje
szablon i „replay" w `$HOME/.cookiecutters/` i `$HOME/.cookiecutter_replay/` — poza katalogiem
roboczym zadania. Ustaw `HOME` na katalog roboczy przy wywołaniu, żeby nic nie trafiło do
prawdziwego katalogu domowego:
```
mkdir -p KATALOG_ROBOCZY/home
HOME=KATALOG_ROBOCZY/home TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp \
  bash -c 'echo "n" | vsk init --page-size a5 nazwa'
```
Potwierdzone: przy takim wywołaniu `.cookiecutters`/`.cookiecutter_replay` (i `.config/matplotlib`)
lądują w `KATALOG_ROBOCZY/home/`, nie w prawdziwym `$HOME`. `vsk save`/`vpype-vsketch` tego problemu
nie mają (nie dotykają `$HOME`), ale dla spójności warto nadpisywać `HOME` przy każdym wywołaniu
`vsk`.

## 3. Model pracy: projekt szkicu

`vsk init` tworzy szablon projektu (pyta o rozmiar strony i orientację — w piaskownicy bez terminala
interaktywnego odpowiedz przez potok, np. `echo "n" | vsk init --page-size a5 nazwa`, gdzie `n`/`y`
odpowiada na pytanie „Landscape?"):

```
echo "n" | vsk init --page-size a5 moj_szkic
```

Tworzy `moj_szkic/sketch_moj_szkic.py`, `moj_szkic/config/.gitignore` (treść: `/*.json`),
`moj_szkic/output/.gitignore` (pusty) — **te trzy pliki można złożyć ręcznie bez sieci**, patrz
pułapka w sekcji 2. Szkielet pliku `.py`:

```python
import vsketch

class MojSzkicSketch(vsketch.SketchClass):
    # parametry - staną się opcjami --param
    n = vsketch.Param(24, 1, 200)      # wartość domyślna, min, max
    radius = vsketch.Param(3.0)

    def draw(self, vsk: vsketch.Vsketch) -> None:
        vsk.size("a5", landscape=False)
        vsk.scale("cm")
        for i in range(self.n):
            vsk.circle(0, 0, self.radius, mode="radius")
            vsk.rotate(6.28318 / self.n)

    def finalize(self, vsk: vsketch.Vsketch) -> None:
        # potok vpype uruchamiany automatycznie po draw()
        vsk.vpype("linemerge linesimplify reloop linesort")

if __name__ == "__main__":
    MojSzkicSketch.display()
```

Kluczowe API `vsk` w `draw()`: `vsk.circle/rect/line/polygon`, `vsk.translate/rotate/scale`
(transformacje układu, kumulują się — pamiętaj o `vsk.pushMatrix()/popMatrix()` przy zagnieżdżonych
wzorach), `vsk.stroke(n)`/`vsk.noStroke()`/`vsk.fill(n)` (numer warstwy/koloru, nie RGB — kolory
nadaje się później w SVG albo przez `vpype color`), `vsk.random()`/`vsk.noise()` (szum Perlina),
`vsk.text(...)`.

## 4. Polecenia `vsk` — przegląd praktyczny

- `vsk init [--page-size ROZMIAR] [--landscape/--portrait] KATALOG` — nowy projekt. Rozmiary:
  `tight, a6, a5, a4, a3, a2, a1, a0, letter, legal, executive, tabloid` albo własny `SZERxWYS`
  (z jednostką, np. `20x30cm`, albo bez — wtedy px).
- `vsk run [PLIK|KATALOG]` — podgląd interaktywny z automatycznym przeładowaniem po zapisie pliku
  (przydatny lokalnie z GUI; w piaskownicy bez okna praktycznej wartości nie ma — użyj `save`).
- `vsk save [PLIK|KATALOG]` — **główne polecenie w piaskownicy**: renderuje i zapisuje SVG do
  `output/`. Kluczowe opcje:
  - `-s, --seed N` — ziarno generatora losowości (reprodukowalność; bez tego każde uruchomienie
    daje inny wynik losowy).
  - `-n, --name WZORZEC` — nazwa pliku wynikowego (domyślnie z nazwy szkicu i parametrów).
  - `-c, --config NAZWA` — użyj zapisanej wcześniej konfiguracji parametrów.
  - `-p, --param NAZWA WARTOŚĆ` — nadpisuje parametr; można powtarzać. Trzy składnie wartości:
    - `--param n 40` — jedna wartość,
    - `--param n 10,40,80` — lista → jeden plik SVG na każdą wartość,
    - `--param n 0..100..10` — zakres start..koniec..krok → plik na każdy krok.
    Wiele `--param` naraz = kombinacje wszystkich wartości (iloczyn kartezjański) — łatwo
    wygenerować dziesiątki wariantów jednym poleceniem.

## 5. Polecenia `vpype-vsketch` — przegląd praktyczny

`vpype` łączy podpolecenia w jeden potok (jak `ffmpeg`, tylko dla geometrii linii):

```
vpype-vsketch read WEJŚCIE.svg  KOMENDA1  KOMENDA2 ...  write WYJŚCIE.svg
```

Najważniejsze komendy (pełna lista: `vpype-vsketch --help`, pomoc pojedynczej: `vpype-vsketch KOMENDA --help`):

- `linemerge [-t TOLERANCJA]` — scala segmenty, których końce leżą blisko siebie, w jedną
  nieprzerywaną linię (mniej podniesień pisaka).
- `linesimplify [-t TOLERANCJA]` — redukuje liczbę punktów na linii (algorytm Douglasa-Peuckera),
  zmniejsza plik i przyspiesza rysowanie bez zmiany widocznego kształtu.
- `reloop` — dla zamkniętych ścieżek zmienia punkt startowy tak, by minimalizować przeskoki.
- `linesort` — sortuje kolejność rysowania linii, żeby zminimalizować sumaryczną długość przejazdów
  pisaka „na sucho" (pen-up) między liniami — realna różnica w czasie plotowania.
- `linemerge linesimplify -t 0.02mm linesort` — typowy łańcuch „posprzątaj i zoptymalizuj trasę",
  z jednostką tolerancji w mm (ważne przy pracy w jednostkach fizycznych, nie px).
- `layout --fit-to-margins MARGINES ROZMIAR_STRONY` — kadruje i centruje rysunek na stronie o danym
  formacie z zadanym marginesem (np. `layout --fit-to-margins 1cm a5`) — gotowe do wysłania na
  ploter danego formatu.
- `pagesize ROZMIAR` — ustawia/koryguje formalny rozmiar strony pliku (potrzebne np. przed
  eksportem do HPGL, który wymaga znanego rozmiaru strony).
- `color`/`alpha`/`name` — metadane warstwy (kolor pisaka, przezroczystość, nazwa) — przydatne przy
  wielokolorowych rysunkach z wieloma pisakami.
- `stat` — wypisuje statystyki rysunku: długość linii, długość przejazdów pen-up, liczbę ścieżek i
  segmentów, granice (bounds) — **sprawdzaj tym wynik przed wysłaniem na ploter**, żeby ocenić czas
  rysowania i czy rysunek nie wychodzi poza stronę.
- `write [-d PLOTTER] WYJŚCIE` — zapis. Bez `-d` zapisuje SVG. Z `-d NAZWA_PLOTERA` (np. `hp7475a`)
  zapisuje HPGL dla konkretnego modelu plotera — **wymaga, by rozmiar strony był znany** (ustaw go
  wcześniej `pagesize` albo przez `read`, inaczej błąd „plotter page size could not be inferred").

## 6. Przepisy krok po kroku (przetestowane na tym serwerze)

Wszystkie przepisy wykonane w katalogu roboczym (kopia wyniku w `proby/test1/` tego skilla), format A5, seed 0.

**1) Nowy projekt szkicu A5 portret**
```
echo "n" | vsk init --page-size a5 test1
```
Wynik: katalog `test1/` z `sketch_test1.py`, `config/`, `output/`. Czas: ~1,3 s.

**2) Szkic z parametrami i eksport do SVG z ustalonym ziarnem**
Plik `sketch_test1.py` z parametrem `n = vsketch.Param(24, 1, 200)` rysującym `n` okręgów i linii
promieniowych rozmieszczonych po kole (patrz kod w sekcji 3, przepis wykorzystuje wariant z okręgami
i promieniami).
```
vsk save -s 0 .
```
Wynik: `output/test1_s0.svg`, 42 571 B, czas ~1,4 s. Sprawdzenie: `head -c 200 plik.svg` — poprawny
nagłówek `<svg ...>`; otwarcie w `resvg`/przeglądarce pokazuje symetryczny wzór kołowy.

**3) Wsadowe wygenerowanie serii wariantów jednym poleceniem (`--param` z listą)**
```
vsk save -s 0 --param n 10,40,80 .
```
Wynik: trzy pliki `test1_n_10_s0.svg` (18 487 B), `test1_n_40_s0.svg` (70 547 B),
`test1_n_80_s0.svg` (140 600 B) — jeden przebieg, jedno polecenie, czas ~1,4 s łącznie (renderowanie
samej geometrii jest praktycznie darmowe, czas dominuje start interpretera). Sprawdzenie: rozmiar
plików rośnie proporcjonalnie do liczby elementów — potwierdza, że wariant `n` faktycznie
zadziałał.

**4) Statystyki rysunku przed plotowaniem (`vpype stat`)**
```
vpype-vsketch read output/test1_n_80_s0.svg stat
```
Wynik (n=80, A4-podobny obszar): długość linii 70 439 (jednostki px wewn.), pen-up 5 477, 121 ścieżek,
7 221 segmentów. To realny wskaźnik czasu plotowania — im większy udział pen-up względem długości
linii, tym więcej „powietrza" ploter przejeżdża bez rysowania.

**5) Optymalizacja trasy pisaka (scalanie + sortowanie linii) — pomiar 02.10.2026**
```
vpype-vsketch read szkic.svg linemerge linesimplify -t 0.02mm linesort --two-opt \
  write zoptymalizowany.svg
```
Szkic testowy: 600 krótkich kresek pola przepływu (A4, kolejność losowa jak w typowym kodzie
generatywnym), długość rysowania 13 606 px (≈ 3,6 m):

| Wariant | Przejazdy z podniesionym pisakiem | Czas `vpype` |
|---|---|---|
| bez optymalizacji | 277 522 px (≈ **73 m**) | — |
| `linemerge` | 277 522 (kreski się nie stykają — nic do scalenia) | — |
| `linesort` | 15 154 px (≈ 4,0 m, **−94,5%**) | 0,38 s |
| `linesort --two-opt` | 12 532 px (≈ 3,3 m, kolejne −17%) | 0,44 s |

Wniosek: `linesort` jest obowiązkowy przed każdym plotowaniem — przejazdy „w powietrzu” mogą trwać
20× dłużej niż samo rysowanie; `--two-opt` kosztuje ułamek sekundy, zawsze go dodawaj. `linemerge`
pomaga dopiero przy liniach stykających się końcami (siatki, kontury z odcinków). Czas plotowania
szacuj: `długość/prędkość_rysowania + pen-up/prędkość_przejazdu + liczba_ścieżek × czas_podnoszenia`
(1 px = 0,2646 mm; prędkości z dokumentacji plotera).

**6) Kadrowanie do formatu strony z marginesem (przygotowanie do wydruku/plotowania)**
```
vpype-vsketch read output/test1_n_10_s0.svg layout --fit-to-margins 5mm a4 \
  write output/test1_a4.svg
```
Wynik: `test1_a4.svg`, 17 692 B, czas <1 s. Rysunek wyśrodkowany na stronie A4 z marginesem 5 mm —
gotowy do druku albo dalszego przekazania na ploter A4.

**7) Eksport do HPGL dla plotera pisakowego (np. HP7475A)**
Uwaga na pułapkę: `write -d hp7475a` wymaga znanego rozmiaru strony pliku — samo `read` pliku bez
zdefiniowanego `pagesize` (np. gdy SVG nie ma formalnego page size, tylko bounding box) da błąd
„the plotter page size could not be inferred". Napraw ustawiając rozmiar explicite:
```
vpype-vsketch read output/test1_n_10_s0.svg pagesize a4 write -d hp7475a output/test1.hpgl
```
Wynik: `test1.hpgl`, 6 428 B, czas <1 s. Program ostrzega w treści pliku HPGL „The plotter must be
configured in Metric mode" — to komunikat *do operatora plotera*, nie błąd; plik jest poprawny
(zaczyna się `IN;DF;PS4;SP1;PU...;PD...`).

**8) Kilka egzemplarzy tego samego wzoru na jednej stronie — blok `grid`**
```
vpype-vsketch grid -o 7cm 7cm 2 2 read wzor.svg scaleto 6cm 6cm end layout a5 linesort write arkusz.svg
```
Sprawdzone 02.10.2026: 4 kopie w siatce 2×2 (odstęp 7 cm, każda przeskalowana do 6×6 cm),
wyśrodkowane na A5 (`layout`), 64 ścieżki. `grid -o DX DY KOLUMNY WIERSZE … end` powtarza
polecenia z bloku dla każdej komórki (wewnątrz można też generować różne warianty, np. `read` różnych
plików z `--param`). Wcześniejsza teza „vpype nie ma n-up” była błędna.

**9) Reprodukowalność: to samo `--seed` = identyczny wynik (co do geometrii)**
```
vsk save -s 0 --name dup1 . && vsk save -s 0 --name dup1b .
diff <(cat output/dup1_s0.svg) <(cat output/dup1b_s0.svg)
```
Wynik potwierdzony testem: `diff` wskazuje różnicę **tylko** w znaczniku `<dc:date>` (metadane
Inkscape wpisywane przy każdym zapisie) — cała geometria (ścieżki, transformacje) jest bitowo
identyczna między dwoma uruchomieniami z tym samym `-s 0`. Bez `-s` (seed losowy z czasu) różnice
byłyby też w geometrii, nie tylko w dacie.

**10) Sprawdzenie wyniku wizualnie bez otwierania edytora**
```
resvg output/test1_n_10_s0.svg podglad.png --width 800
magick identify podglad.png
```
Wynik potwierdzony testem: `podglad.png`, 800×1137 (proporcje strony A5 zachowane przy skalowaniu do
szerokości 800 px), 8-bit sRGB, 24 900 B, czas <1 s. Dobry, szybki sposób na podgląd rastrowy przed
przekazaniem klientowi razem z oryginalnym SVG.

**11) Statystyki warstwy przez blok `forlayer` (poprawny odpowiednik „listy warstw")**
`vpype` nie ma polecenia `layer --list` — inspekcję i operacje per warstwa robi się blokiem
`forlayer ... end`, który iteruje po każdej warstwie z osobna:
```
vpype-vsketch read output/test1_n_10_s0.svg forlayer stat end
vpype-vsketch read output/test1_n_10_s0.svg forlayer propget vp_name end
```
Wynik potwierdzony testem: pierwsze polecenie wypisuje pełne statystyki (`Length`, `Pen-up length`,
`Path count`...) dla `Layer 1` z tego konkretnego pliku (10 elementów: długość linii 8 803, pen-up
1 507, 16 ścieżek); drugie — z ostrzeżeniem `neither --global nor --layer options were provided,
assuming --layer all` — wypisuje `layer 1 property vp_name: (str) 1`. Przy rysunku z kilkoma
warstwami (np. `vsk.stroke(1)`, `vsk.stroke(2)` dla osobnych pisaków) ten sam blok `forlayer`
pozwala zastosować inną operację do każdej warstwy osobno (np. `forlayer linesort end` zamiast
sortowania globalnego), żeby zmiana pisaka między warstwami nie psuła optymalizacji trasy w środku
rysowania.

**12) Iteracyjne dopracowywanie wzoru przez podgląd statystyk, nie tylko oka**
Cykl pracy: zmień parametr w kodzie → `vsk save -s 0 --param n START..KONIEC..KROK .` → dla każdego
wariantu `vpype-vsketch read PLIK stat` (przepis 4) → wybierz wariant o najlepszym stosunku długości
linii do pen-up (gęsty, ale bez zbędnych przeskoków) zamiast oceniać tylko „na oko" w podglądzie SVG.

## 7. Jakość, wydajność, pułapki

- **Jednostki i skala.** `vsk.scale("cm")`/`vsk.scale("mm")` na początku `draw()` przelicza
  wszystkie kolejne współrzędne na tę jednostkę — bez tego domyślną jednostką są piksele SVG (96
  DPI), co przy pracy „w centymetrach papieru" łatwo pomylić. Ustal jednostkę raz, na starcie
  szkicu.
- **`pushMatrix`/`popMatrix` przy transformacjach.** `rotate`/`translate`/`scale` kumulują się w
  ramach `draw()` — pomiń `pushMatrix()` przed pętlą i po kilku iteracjach wzór „ucieknie" w
  nieoczekiwaną stronę. Zawsze otaczaj lokalne transformacje parą push/pop.
- **`vpype write -d PLOTER` bez znanego rozmiaru strony** → błąd „page size could not be inferred"
  (patrz przepis 7). Naprawa: `pagesize ROZMIAR` w tym samym potoku przed `write`.
- **`vsk init` jest interaktywny** (pyta „Landscape?") — w automatyzacji/piaskownicy podawaj
  odpowiedź przez potok (`echo "n" | vsk init ...`) albo z góry ustaw jednoznaczny rozmiar niepytający
  (w testach `--page-size` samo nie wystarczyło, pytanie o orientację pozostało).
- **Rozmiar plików rośnie szybko z liczbą elementów** (test: 10→18 KB, 40→70 KB, 80→140 KB, w
  przybliżeniu liniowo) — dla bardzo gęstych wzorów (setki tysięcy segmentów) rozważ
  `linesimplify` z większą tolerancją, żeby SVG zostało praktyczne do dalszej obróbki i wysyłki.
- **Powielanie na arkuszu** — blok `grid … end` w `vpype` (przepis 8), nie edytor wektorowy.
- **`vsk init` a zamknięty `~`** — cookiecutter zapisywał szablony w `~/.cookiecutters` →
  `OSError: Unable to create directory`. Naprawione 02.10.2026 w nakładce `/danaco-nexus/danaco-programs/bin/vsk`
  (konfiguracja cookiecutter w `$XDG_CACHE_HOME/cookiecutter`, kopia `kopie-nakladek/vsk.przed`);
  sprawdzone z kont admin i agent. `vsk init` pobiera szablon z GitHuba — wymaga sieci.
- **Pisak a gęstość** — linie bliżej niż szerokość pisaka (0,3–0,5 mm cienkopisy) zlewają się i
  rozmiękczają papier; przy kreskowaniu odstęp ≥ 1,5× szerokość pisaka. Każdy kolor/pisak = osobna
  warstwa (`vsk.stroke(n)`), sortowanie per warstwa (`forlayer linesort end`), plotowanie warstwami.
- **Laser/ploter tnący** — linie muszą być zamknięte (`reloop`, `linemerge`), a nakładające się
  odcinki usunięte (`filter`/`linemerge -t`), inaczej laser tnie dwa razy w tym samym miejscu.
- **Wydajność na CPU:** cała ścieżka (generacja + `vpype`) jest natychmiastowa dla wzorów do
  dziesiątek tysięcy segmentów (obserwowane <2 s łącznie w testach) — to zadanie czysto
  geometryczne, nie wymaga optymalizacji czasu w typowej skali plakatu/pocztówki.

## 8. Łączenie z innymi programami serwera

- **Podgląd/rasteryzacja:** `resvg plik.svg podglad.png` albo `rsvg-convert`/`tvg-svg2png` — szybki
  rasteryzowany podgląd bez przeglądarki; `magick identify` do sprawdzenia wymiarów wynikowego PNG.
- **Edycja ręczna wyniku:** `inkscape`/`inkscape-mcp` — poprawki punktowe, operacje logiczne na
  ścieżkach, eksport do PDF do druku (powielanie na arkuszu — `vpype grid`, przepis 8).
- **Walidacja SVG:** `svglint` (reguły) albo po prostu `xmllint --noout plik.svg` (poprawność XML).
- **Kolor pisaka/warstwy w dalszym potoku:** `vpype-vsketch ... color`/`pastel` do doboru palety,
  jeśli SVG idzie dalej do druku barwnego, nie tylko plotowania liniowego.
- **Pakowanie serii wariantów:** po `vsk save --param ...` z wieloma plikami użyj `montage` (z
  `magick`, po rasteryzacji przez `resvg`) do zrobienia siatki podglądowej wszystkich wariantów
  naraz — szybka ocena, który wariant wybrać do produkcji.
- **Sprawdzenie przed wysłaniem na fizyczny ploter:** zawsze `vpype-vsketch read PLIK stat` na
  finalnym pliku — długość linii i pen-up przeliczają się bezpośrednio na czas plotowania; brak
  fizycznego plotera na serwerze, więc to jedyna weryfikacja dostępna zdalnie.
