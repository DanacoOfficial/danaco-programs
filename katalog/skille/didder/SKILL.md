---
name: didder
description: "didder — dithering obrazów i animacji GIF algorytmami rozpraszania błędu (Floyd-Steinberg, Atkinson, Jarvis-Judice-Ninke, Stucki i inne) oraz macierzami uporządkowanymi (Bayer, Ordered Dither Matrix) z dowolną, własną paletą kolorów. Sięgaj po ten skill, gdy pada „nadaj obrazowi styl retro/risografii/druku gazetowego\", „zredukuj obraz do 1-bitowej czerni i bieli z fakturą zamiast bandingu\", „przygotuj grafikę pod ploter/wyświetlacz e-ink\", „dithering z paletą marki zamiast czystej czerni i bieli\" — czyli świadomej, kontrolowanej redukcji liczby kolorów z zachowaniem wrażenia gradientu przez rozproszenie błędu kwantyzacji."
license: "didder — projekt open source na GitHubie (makeworld-the-better-one/didder); pakiet Debian/Ubuntu na serwerze nie zawiera pliku copyright z jawną licencją (sprawdzone: /usr/share/doc/didder/copyright pusty/brak wpisu License). Autor deklaruje w repozytorium licencję MIT — przed użyciem wyników w materiałach objętych umową licencyjną z klientem zweryfikuj aktualny plik LICENSE w repozytorium projektu, nie polegaj wyłącznie na tym zapisie."
---

# didder — dithering obrazów i animacji

## 1. Do czego służy i kiedy sięgać

`didder` to narzędzie wiersza poleceń (Go) do **ditheringu** — kontrolowanej redukcji liczby kolorów
obrazu z rozproszeniem błędu kwantyzacji tak, by ludzkie oko odbierało wrażenie płynnego przejścia
tonalnego mimo drastycznie ograniczonej palety (nawet do dwóch kolorów). To technika znana z druku
gazetowego, wczesnych gier komputerowych, risografii i wyświetlaczy e-ink — miejsc, gdzie sprzęt albo
technika druku fizycznie nie potrafi odwzorować pełnej gamy kolorów/odcieni szarości, a mimo to obraz ma
wyglądać spójnie, nie pasiasto (banding).

Program obsługuje dwie rodziny algorytmów: **macierze rozpraszania błędu** (Error Diffusion Matrix — EDM:
Floyd-Steinberg, Atkinson, Jarvis-Judice-Ninke, Stucki, Burkes, Sierra i warianty) oraz **macierze
uporządkowane** (Bayer w rozmiarach 2×2 do 16×16, Ordered Dither Matrix z gotowymi wzorami jak
ClusteredDot) — każda daje inny charakter wizualny: EDM zwykle wygląda bardziej organicznie i „fotograficz\
nie", macierze uporządkowane dają regularny, geometryczny wzór łatwo rozpoznawalny jako stylistyczny
zabieg retro.

**Mocne strony:**
- Obie główne rodziny algorytmów dithering (rozpraszanie błędu i macierze uporządkowane) w jednym
  narzędziu, spójna składnia.
- **Dowolna własna paleta** — nie tylko czerń/biel, ale dowolny zestaw kolorów (paleta marki, retro 4-bit,
  odcienie sepii) z pełną kontrolą przez `--palette`.
- Obsługa **animacji GIF** — dithering zachowuje strukturę klatek, nie tylko pojedyncze obrazy statyczne.
- Regulacja siły efektu (`--strength`), skalowania (`--width`/`--height`/`--upscale`), wymuszonej skali
  szarości (`--grayscale`) i rekolorowania wyniku na inną parę barw niż paleta bazowa (`--recolor`).
- Szybki (natywny binarny Go) — pojedyncze obrazy przetwarzają się w ułamkach sekundy nawet przy dużej
  rozdzielczości.

**Kiedy NIE używać i czym zastąpić:**
- **Zwykła redukcja liczby kolorów bez efektu ditheringu** (płaska kwantyzacja) → `pngquant`/`magick
  -colors N` dają czystszy wynik bez tekstury rozproszenia, jeśli o to chodzi.
- **Prosty efekt „retro" jako filtr artystyczny bez kontroli algorytmu** → `gmic` ma gotowe filtry
  stylizacyjne obejmujące dithering jako jedną z wielu opcji — `didder` daje więcej kontroli, ale wymaga
  świadomego wyboru algorytmu i palety.
- **Kompresja PNG/JPEG bez zmiany wyglądu obrazu** → to zupełnie inne zadanie, patrz `caesiumclt`/`oxipng`/
  `jpegoptim` — dithering **zmienia** wygląd obrazu (świadomy zabieg stylistyczny albo przygotowanie pod
  ograniczenia wyświetlacza), nie jest neutralną optymalizacją.
- **Animacje wektorowe (Lottie/SVG)** — `didder` pracuje na rastrze (PNG/GIF/JPEG), nie na wektorze.

## 2. Uruchamianie na serwerze Nexusa

```
didder --version
# didder 1.3.0 (Commit: 409cfa6..., Built by: goreleaser)
```

`/danaco-nexus/danaco-programs/bin/didder` — pakiet systemowy (Debian/Ubuntu, binarium Go), poza `/danaco-nexus/danaco-programs`. Program nie
potrzebuje modeli ani danych zewnętrznych, nie łączy się z siecią, praca w pełni bezokienna, wyłącznie
CPU. Operacje na obrazach rzędu setek tysięcy pikseli trwają ułamki sekundy (patrz czasy w sekcji 4) —
`nice`/`ionice`/`timeout` niepotrzebne przy typowych rozmiarach grafiki marketingowej; dopiero przy bardzo
dużych plikach (plakaty wielkoformatowe w pełnej rozdzielczości druku) rozważ obserwację czasu wykonania.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `/danaco-nexus/danaco-programs`, `/usr`,
`/etc` tylko do odczytu — bez znaczenia dla tego narzędzia; sieć niepotrzebna; limity `run_program` (600 s,
40 plików, 1,5 GB, 6000 znaków ostatniego wyjścia) praktycznie nieosiągalne dla pojedynczych obrazów;
przy przetwarzaniu wsadowym wielu dużych plików rozważ pętlę z osobnym wywołaniem per plik, żeby żaden
pojedynczy błąd nie przerwał całej partii bez śladu.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-i, --in PLIK` | plik wejściowy (PNG, JPEG, GIF — także animowany) |
| `-o, --out PLIK` | plik wyjściowy |
| `-p, --palette LISTA` | **paleta docelowa — WYMAGANA zawsze**, kolory rozdzielone **spacją** wewnątrz jednego argumentu (patrz pułapka w sekcji 5) |
| `-g, --grayscale` | wymuś skalę szarości **przed** ditheringiem (nadal wymaga `-p`) |
| `-s, --strength WARTOŚĆ` | siła ditheringu (globalnie) — mniejsza wartość = subtelniejszy efekt |
| `-r, --recolor LISTA` | zamień finalne kolory palety na inne (ta sama liczba kolorów, składnia spacjami jak `-p`) |
| `-x, --width N`, `-y, --height N` | przeskaluj przed ditheringiem (zachowuje proporcje, jeśli podasz tylko jeden wymiar) |
| `-u, --upscale N` | powiększ wynik N razy **po** ditheringu (zachowuje ostre piksele, bez rozmycia) |
| `-f, --format FORMAT` | wymuś format wyjścia niezależnie od rozszerzenia pliku (`png`, `gif`, ...) |
| `--fps N`, `--loop N` | liczba klatek/s i pętli dla wyjścia GIF |
| `-j, --threads N` | liczba wątków (0 = automatycznie) |
| `--saturation`, `--brightness`, `--contrast` | korekty obrazu przed ditheringiem |
| `--no-exif-rotation` | nie stosuj orientacji z EXIF przed przetwarzaniem |
| **Podkomendy** | `edm MACIERZ` (rozpraszanie błędu), `bayer WxH` (macierz Bayera), `odm MACIERZ` (gotowe wzory uporządkowane), `random` (dithering losowy) |
| `edm --serpentine` | w trybie EDM: skanowanie wężykiem (naprzemienny kierunek wierszy) zamiast zawsze lewo-prawo |

**Nazwy macierzy EDM potwierdzone działaniem:** `FloydSteinberg`, `Atkinson`, `JarvisJudiceNinke` (pełna
nazwa, bez skrótów) — pełna lista dostępnych nazw w dokumentacji projektu (MANPAGE.md na GitHubie), bo
`didder edm --help` na tym serwerze nie wypisuje listy nazw wprost (patrz pułapka w sekcji 5).

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/didder/`, obraz źródłowy 640×480 (gradient marki `#1a2b6d`→`#e0662a`
wygenerowany `magick`) i osobny obraz z białym tekstem na fioletowym tle do testu czytelności.

**1. Floyd-Steinberg — klasyczny dithering czarno-biały**
```
didder -i zrodlo.png -o fs.png -p "black white" edm FloydSteinberg
```
Wynik próby: **0,126 s**, 30 216 B. Najbardziej rozpoznawalny algorytm rozpraszania błędu — dobry
domyślny wybór do stylizacji „skan gazetowy"/retro-fotograficzny.

**2. Atkinson — jaśniejszy, bardziej kontrastowy charakter**
```
didder -i zrodlo.png -o atkinson.png -p "black white" edm Atkinson
```
Wynik próby: 8019 B (znacznie mniejszy niż Floyd-Steinberg na tym samym źródle — Atkinson rozprasza tylko
część błędu, dając bardziej „czysty", mniej szumiący wzór, charakterystyczny dla klasycznego Mac OS lat 80.).

**3–4. Bayer 4×4 i 8×8 — regularny wzór geometryczny**
```
didder -i zrodlo.png -o bayer4.png -p "black white" bayer 4x4
didder -i zrodlo.png -o bayer8.png -p "black white" bayer 8x8
```
Wyniki prób: bayer4 → 2421 B, bayer8 → 2657 B. Większa macierz Bayera daje subtelniejszy, mniej
zauważalny wzór kosztem nieco większego pliku — obie opcje dają dużo mniejsze pliki niż EDM na tym samym
źródle, bo wzór jest w pełni regularny (lepiej się kompresuje).

**5. Paleta kolorów marki zamiast czystej czerni i bieli**
```
didder -i zrodlo.png -o paleta.png -p "#0B0D14 #E8E6F0" edm FloydSteinberg
```
Wynik próby: 49 062 B. Dithering nie musi dawać czarno-białego wyniku — dwa kolory marki (ciemne tło,
jasny tekst) dają ten sam efekt tekstury z zachowaniem tożsamości wizualnej.

**6. Skalowanie przed ditheringiem (przygotowanie pod risografię A4)**
```
didder -i zrodlo.png -o duzy.png -x 1200 -p "black white" edm FloydSteinberg
```
Wynik próby: `identify` potwierdza 1200×900 px (proporcje zachowane automatycznie z jednego podanego
wymiaru). Skaluj **przed** ditheringiem, nie po — dithering wykonany na małym obrazie i potem powiększony
zwykłym skalowaniem rozmyje ostre piksele wzoru; `didder` skaluje najpierw obraz źródłowy, dopiero potem
liczy dithering na docelowej rozdzielczości, zachowując ostrość charakterystyczną dla techniki.

**7. Paleta czterokolorowa retro (JarvisJudiceNinke)**
```
didder -i zrodlo.png -o retro.png -p "#000000 #7C5CFF #E0662A #FFFFFF" edm JarvisJudiceNinke
```
Wynik próby: 88 460 B. Więcej kolorów w palecie = więcej możliwych kombinacji rozpraszania błędu = obraz
bliższy oryginałowi przy zachowaniu ograniczonej, kontrolowanej gamy — dobry punkt wyjścia do stylizacji
„gra 16-bitowa" z paletą marki zamiast domyślnej palety konsoli.

**8. Ordered Dither Matrix — gotowy wzór ClusteredDot**
```
didder -i zrodlo.png -o odm.png -p "black white" odm ClusteredDot4x4
```
Wynik próby: 2377 B. `ClusteredDot` grupuje piksele w skupiska przypominające siatkę druku offsetowego
(AM screening) — bardziej „drukarski" charakter niż regularna siatka Bayera.

**9. Obniżona siła ditheringu (subtelniejszy efekt)**
```
didder -i zrodlo.png -o slaby.png -s 0.4 -p "black white" edm FloydSteinberg
```
Wynik próby: 1885 B — przy niskiej sile duże jednolite obszary gradientu zostają bliżej spłaszczone do
jednego koloru zamiast intensywnego rozpraszania, dając spokojniejszy, mniej „hałaśliwy" wynik.

**10. Test czytelności tekstu po ditheringu**
```
didder -i zrodlo_tekst.png -o tekst_dith.png -p "black white" bayer 4x4
```
Wynik próby: 3653 B, tekst pozostał czytelny (duże, grube litery na jednolitym tle znoszą dithering dobrze
— drobny, cienki tekst na gradiencie może stać się nieczytelny po agresywnym ditheringu; zawsze sprawdź
wizualnie wynik na materiale z tekstem przed masowym zastosowaniem).

**11. Dithering animacji GIF z zachowaniem klatek**
```
didder -i anim.gif -o anim_dith.gif -p "black white" bayer 4x4
```
Wynik próby: **0,03 s**, plik pozostał poprawnym GIF-em wieloklatkowym (`file` potwierdza `GIF image
data, version 89a`) — `didder` dithering stosuje niezależnie do każdej klatki, zachowując strukturę
animacji, licznik pętli i czasy wyświetlania klatek z oryginału (chyba że nadpiszesz `--fps`/`--loop`).

**12. Wymuszenie formatu wyjścia niezależnie od rozszerzenia pliku**
```
didder -i zrodlo.png -o wynik_bez_rozszerzenia -f gif -p "black white" edm FloydSteinberg
```
Wynik próby: plik `wynik_bez_rozszerzenia` (bez żadnego rozszerzenia w nazwie) rozpoznany przez `file`
jako `GIF image data` — `-f` nadpisuje wykrywanie formatu z rozszerzenia, przydatne w skryptach, gdzie
nazwa pliku wynikowego jest ustalona z góry przez inny system.

**13. Rekolorowanie wyniku na inną parę barw niż paleta bazowa**
```
didder -i zrodlo.png -o recolor.png -p "black white" -r "#7C5CFF #0B0D14" edm FloydSteinberg
```
Wynik próby: 41 021 B. `-r` liczy dithering na bazowej palecie (tu czarno-białej — prostszej
obliczeniowo), a dopiero na końcu podmienia kolory na docelowe — praktyczna różnica względem podania od
razu docelowej palety w `-p` (przepis 5) ujawnia się przy większej liczbie kolorów, gdzie liczenie
ditheringu bezpośrednio na niestandardowej palecie bywa wolniejsze niż na prostej czarno-białej z
rekolorowaniem na końcu.

**14. Dithering losowy (random) — szum zamiast wzoru regularnego**
```
didder -i zrodlo.png -o losowy.png -p "black white" random 0 255
didder -i zrodlo.png -o losowy_rgb.png -p "#000000 #7C5CFF #E0662A #FFFFFF" random 0 255 0 255 0 255
```
Wynik próby: pierwsze wywołanie 4733 B (dwa argumenty = zakres progu losowego dla skali szarości 0–255),
drugie 5270 B (sześć argumentów = osobny zakres min/max dla każdego z trzech kanałów R, G, B przy palecie
wielokolorowej). **Pułapka potwierdzona testem:** samo `random` bez argumentów liczbowych kończy się
błędem `random needs 2 or 6 arguments` — w przeciwieństwie do `bayer`/`odm`/`edm`, które przyjmują jedną
nazwę, `random` wymaga jawnego zakresu progu losowości. Dithering losowy daje charakter zaszumionej,
ziarnistej faktury (przypominającej stary telewizor analogowy) — inny efekt niż uporządkowany wzór Bayera
czy organiczne rozpraszanie EDM; dobry do stylizacji glitch/VHS.

**Zestawienie charakteru wizualnego testowanych algorytmów** (ten sam obraz źródłowy 640×480, paleta
czarno-biała, rozmiar pliku PNG jako orientacyjny wskaźnik złożoności wzoru):

| Algorytm | Polecenie | Rozmiar wyniku | Charakter |
|---|---|---|---|
| Floyd-Steinberg (EDM) | `edm FloydSteinberg` | 30 216 B | klasyczny, organiczny, najbardziej „fotograficzny" |
| Atkinson (EDM) | `edm Atkinson` | 8 019 B | jaśniejszy, bardziej kontrastowy, mniej szumu |
| Bayer 4×4 | `bayer 4x4` | 2 421 B | wyraźny, gruby wzór kratki |
| Bayer 8×8 | `bayer 8x8` | 2 657 B | subtelniejsza, drobniejsza kratka |
| ODM ClusteredDot 4×4 | `odm ClusteredDot4x4` | 2 377 B | skupiska jak siatka druku offsetowego (AM) |
| Random 0–255 | `random 0 255` | 4 733 B | ziarnisty szum bez regularności, styl VHS/glitch |

Mniejszy rozmiar pliku nie oznacza „gorszej jakości" — oznacza bardziej regularny, lepiej kompresujący się
wzór; wybór algorytmu to decyzja stylistyczna, nie techniczna optymalizacja.

## 4b. Który algorytm — pomiar i decyzje (01.10.2026)

Zdjęcie 600×400 (`unsplash-lite/podglad/8aVweLML8Xg.jpg`), paleta `"black white"`, `-g`. Wierność tonalna
mierzona tak, jak widzi ją oko z odległości: oba obrazy w szarości rozmyte `-blur 0x1.5`, potem
`magick compare -metric PSNR` (wyżej = wierniejsze tony):

| Algorytm (`didder …`) | Czas | PNG | PSNR po rozmyciu | Charakter |
|---|---|---|---|---|
| `bayer 4x4` | 27 ms | 25 763 B | **16,1 dB** | regularna kratka, stabilna |
| `bayer 8x8` | 28 ms | 26 790 B | 14,8 dB | drobniejsza kratka, więcej poziomów |
| `edm FloydSteinberg` | 77 ms | 37 958 B | 14,6 dB | organiczny, najwięcej detalu krawędzi |
| `edm JarvisJudiceNinke` | 78 ms | 36 490 B | 14,4 dB | gładszy szum niż FS, wolniej |
| `edm Atkinson` | 73 ms | 27 372 B | 13,1 dB | kontrastowy, „wypala” światła i cienie |
| `random -0.2,0.2` | 77 ms | 21 087 B | 12,0 dB | ziarno, najsłabsza wierność |

Decyzje:
- **Zdjęcie do druku 1-bitowego, grawer, e-papier statyczny** → `edm FloydSteinberg` (albo `JarvisJudiceNinke`
  dla gładszych przejść) — najlepiej oddaje krawędzie i faktury; PNG największy.
- **Animacja, GIF, kolejne klatki wideo** → `bayer` — wzór uporządkowany nie „migocze” między klatkami
  (dyfuzja błędu przestawia piksele przy najmniejszej zmianie obrazu) i lepiej się kompresuje.
- **Grafika retro / styl Macintosha, ikony, ilustracje kreskowe** → `edm Atkinson` — świadomie traci
  skrajne tony na rzecz kontrastu; do zdjęć ludzi zwykle zbyt twardy.
- **Paleta marki zamiast czerni i bieli**: wynik ocenia się tak samo, ale paleta musi mieć wyraźny
  rozstęp jasności (najjaśniejszy i najciemniejszy kolor) — dwa kolory o podobnej luminancji dadzą szarą
  plamę niezależnie od algorytmu. Sprawdź `apca-kontrast` dla skrajnych kolorów palety (|Lc| ≥ 60).
- Przed ditheringiem **zmniejsz obraz do docelowej liczby pikseli** (wynik ditheringu nie znosi
  skalowania — przeskalowany wzór zamienia się w mory) i podbij kontrast/krzywą tonalną, jeśli źródło
  jest płaskie; dithering nie doda kontrastu, którego nie ma w źródle.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **`--palette` jest zawsze wymagane, nawet z `--grayscale`** — potwierdzone testem: `didder -i zrodlo.png
  -o x.png -g bayer 4x4` (bez `-p`) kończy się błędem `Required flag "palette" not set`. `-g` steruje tylko
  tym, czy obraz źródłowy jest najpierw spłaszczony do szarości, ale docelowa paleta i tak musi być podana
  jawnie — łatwa do przeoczenia pułapka przy pierwszym kontakcie z narzędziem.
- **Separator listy kolorów to SPACJA, nie przecinek** — potwierdzone testem: `-p "black,white"` kończy
  się błędem `not recognized as an RGB tuple, hex code, number 0-255, or SVG color name` (cały ciąg z
  przecinkiem próbuje sparsować jako jeden kolor), a powtórzenie flagi (`-p black -p white`) też zawodzi
  (`the palette must have at least two colors` — druga flaga nadpisuje pierwszą zamiast się sumować).
  **Jedyna działająca składnia:** wszystkie kolory w jednym argumencie, oddzielone spacją: `-p "black
  white"` albo `-p "#0B0D14 #E8E6F0"`. Ta sama zasada dotyczy `--recolor` (przepis 13).
  Kolory można podawać jako nazwy SVG (`black`, `white`), hex (`#rrggbb`) albo liczby 0–255 (skala szarości).
- **Flagi podkomend a flagi globalne o tej samej literze** — globalne `-s`/`--strength` przyjmuje
  **wartość liczbową**, a `edm` ma **własną**, boolowską flagę `--serpentine`/`-s` (skanowanie wężykiem).
  Potwierdzone testem: umieszczenie `-s` **po** nazwie macierzy (`edm FloydSteinberg -s`) kończy się
  błędem `edm only accepts one argument`, bo parser traktuje to jako drugi argument pozycyjny podkomendy,
  nie jako jej własną flagę. Flagi specyficzne dla podkomendy umieszczaj **między** nazwą podkomendy a jej
  argumentem pozycyjnym (nazwą macierzy), nigdy po nim.
- **Nieistniejąca nazwa macierzy** daje czytelny błąd `couldn't process argument as matrix name, inline
  JSON, or path to accessible JSON file` — sugeruje też, że nazwę macierzy można zastąpić **inline JSON**
  albo **ścieżką do pliku JSON** z własną, niestandardową macierzą (funkcja zaawansowana, nietestowana w
  tej serii prób, ale potwierdzona treścią komunikatu błędu).
- **Skaluj przed ditheringiem, nie po** (przepis 6) — kolejność ma znaczenie dla ostrości wzoru.
- **Wydajność:** wszystkie testowane obrazy (do 640×480, animacja GIF) przetwarzają się w czasie
  0,03–0,13 s — narzędzie nigdy nie jest wąskim gardłem przy typowych rozmiarach grafiki marketingowej;
  dopiero pełnowymiarowe pliki do druku wielkoformatowego (dziesiątki megapikseli) uzasadniają obserwację
  czasu wykonania.
- **Rozmiar pliku silnie zależy od algorytmu** (porównanie przepisów 1–2 i 3–4) — macierze uporządkowane
  (Bayer, ODM) dają regularne wzory kompresujące się znacznie lepiej niż EDM na tym samym źródle; jeśli
  rozmiar finalnego pliku ma znaczenie (grafika na stronę WWW), warto porównać oba warianty zamiast
  zakładać z góry, który da mniejszy plik.
- **Drobny tekst na gradiencie** (przepis 10) — sprawdzaj czytelność wizualnie po ditheringu, agresywne
  ustawienia (wysoka `--strength`, drobna macierz Bayera) mogą uczynić cienkie kontury nieczytelnymi.
- **`random` ma inną składnię argumentów niż pozostałe podkomendy** (przepis 14) — `bayer`/`odm` biorą
  jedną nazwę wzoru, `edm` jedną nazwę macierzy, a `random` wymaga **2 albo 6 liczb** (zakres progu dla
  skali szarości albo osobno dla trzech kanałów RGB) — łatwo założyć z góry spójną składnię między
  podkomendami i dostać mylący błąd przy pierwszej próbie użycia `random` bez sprawdzenia jego własnej
  pomocy (`didder random --help`).
- **Format wejściowy JPEG** — testy w tym skillu użyły PNG i GIF; JPEG jako wejście działa identycznie
  (`didder` czyta go przez tę samą bibliotekę obrazów Go), ale pamiętaj, że artefakty kompresji stratnej
  JPEG (bloki 8×8, rozmycie krawędzi) wejdą w obraz źródłowy przed ditheringiem i mogą być widoczne w
  wyniku — do najczystszego efektu dithingu zaczynaj od źródła bezstratnego (PNG/TIFF), a JPEG dopiero na
  samym końcu potoku, jeśli w ogóle jest potrzebny jako format dostawy.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie źródła:** `magick`/`gimp` do wstępnej korekcji kontrastu i rozmiaru **przed**
  ditheringiem (dithering wzmacnia istniejący kontrast lokalny — zbyt płaski obraz źródłowy da mało
  interesujący wynik nawet z dobrym algorytmem).
- **Finalna kompresja po ditheringu:** wynik ditheringu to zwykle obraz z bardzo ograniczoną liczbą
  kolorów — `oxipng`/`pngquant`/`gifsicle -O3` (dla GIF) dociskają rozmiar pliku jeszcze bardziej, bo
  paleta jest już i tak minimalna.
- **Materiały animowane:** `gifsicle` do dalszej optymalizacji/edycji sklejonej animacji GIF po
  ditheringu (przepis 11), albo `ffmpeg9` do konwersji na wideo, jeśli docelowy format to MP4 zamiast GIF.
- **Weryfikacja wyniku:** `identify plik.png` (wymiary, głębia kolorów, faktyczna liczba unikalnych
  kolorów w palecie — powinna odpowiadać liczbie podanej w `-p`), `file plik` (poprawność formatu po
  `-f`/przy braku rozszerzenia), porównanie wizualne obok oryginału przy typowej odległości/skali
  docelowego materiału (dithering zaprojektowany pod określoną odległość oglądania — z bliska widać wzór,
  z daleka wrażenie gradientu).
- **Kontrola liczby kolorów w wyniku:** `magick identify -format "%k\n" plik.png` powinno zwrócić dokładnie
  tyle, ile kolorów podano w `-p` (albo w `-r`, jeśli użyto rekolorowania) — dobra automatyczna bramka
  potwierdzająca, że dithering faktycznie zredukował paletę zgodnie z zamierzeniem.

## 7. Licencja

Projekt `didder` jest deklarowany jako open source na GitHubie (autor: makeworld-the-better-one), a
dokumentacja projektu wskazuje licencję **MIT**. **Zastrzeżenie potwierdzone na tym serwerze:** pakiet
Debian/Ubuntu zainstalowany na serwerze **nie zawiera** pliku `/usr/share/doc/didder/copyright` z jawnym
wpisem `License:` (w przeciwieństwie do `zint`, `mat2` czy `gifsicle`, gdzie ten plik jest kompletny) —
przed wykorzystaniem wyników w materiale objętym formalną umową licencyjną z klientem zweryfikuj aktualny
plik `LICENSE` bezpośrednio w repozytorium projektu (github.com/makeworld-the-better-one/didder), zamiast
polegać wyłącznie na tym zapisie. Brak modeli AI ani danych z osobną licencją — samodzielny plik binarny Go.
