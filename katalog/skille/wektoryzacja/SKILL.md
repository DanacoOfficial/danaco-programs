---
name: wektoryzacja
description: "Zamiana rastra (PNG/JPG) na grafikę wektorową — autotrace (lokalny, natywny, darmowy, tryb konturowy i linia środkowa) do szkiców, podpisów i prostych rysunków kreskowych; vectorizer-ai (klient API Vectorizer.AI, płatny, wymaga kluczy) do precyzyjnej wektoryzacji trudnych logo klienta. Sięgaj po autotrace jako pierwszy wybór lokalny; po vectorizer-ai tylko gdy autotrace/potrace/vtracer nie dają wystarczającej jakości na złożonym logo, a klient zaakceptował koszt zewnętrznego API."
---

# wektoryzacja — autotrace, vectorizer-ai

## 1. Do czego służy ta paczka i kiedy sięgać

Dwa narzędzia pokrywają różne miejsca na osi „ile automatycznej inteligencji, ile kosztu”:

- **`autotrace`** — klasyczny, deterministyczny algorytm wektoryzacji (dopasowanie krzywych Béziera
  do konturów bitmapy), **w pełni lokalny i darmowy**, z dwoma trybami: **kontur** (obrys
  wypełnionych kształtów — logo, ikony) i **centerline/linia środkowa** (środek kreski — szkice
  odręczne, podpisy, rysunki kreskowe jednej grubości linii). To jedyne narzędzie w tej paczce
  działające bez klucza API i bez ograniczeń liczby wywołań.
- **`vectorizer-ai`** — klient wyspecjalizowanego API Vectorizer.AI: **wyłącznie** wektoryzacja
  (raster→wektor), za to bardzo dokładna, z darmowym trybem testowym ze znakiem wodnym do podglądu
  wyniku przed zapłaceniem za wersję produkcyjną.

**Mocne strony `autotrace`**: zero kosztu, zero sieci, wynik w dziesiątkach milisekund, drobna
kontrola parametrów (liczba kolorów, próg narożników, odszumianie) wystarczająca do większości
prostych rysunków kreskowych i podpisów.

**Kiedy NIE używać `autotrace` i czym zastąpić:**
- **Logo z ostrymi narożami, wieloma kolorami i precyzyjnymi proporcjami** — rejestr programu wprost
  to zaznacza: `vtracer` (moduł Pythona w `python-druk`: `python-druk -c "import vtracer; vtracer.convert_image_to_svg_py('we.png','wy.svg')"`), `potrace` (osobny skill) albo `vectorizer-ai` dają dokładniejszy,
  czystszy wynik na złożonych kształtach niż `autotrace`.
- **Tryb centerline na wypełnionych kształtach (nie liniach)** — potwierdzone testem w sekcji 5:
  daje zdegenerowany, prawie pusty wynik; centerline jest wyłącznie do rysunków **z natury
  kreskowych** (jedna linia, nie wypełniona plama koloru).
- **Generowanie NOWEJ grafiki z opisu tekstowego** — to nie jest wektoryzacja istniejącego obrazu;
  wygeneruj raster lokalnie (`comfyui`, `sd-cpp`) albo narysuj wektor w `inkscape`, a dopiero potem
  wektoryzuj; `autotrace` i `vectorizer-ai` wyłącznie przetwarzają dostarczony raster. (Klient API
  `recraft` został usunięty z serwera 02.10.2026.)

**Kiedy sięgać po `vectorizer-ai` mimo kosztu**: logo klienta dostarczone tylko jako
zdjęcie/skan niskiej jakości, gdzie lokalne narzędzia (`autotrace`, `potrace`, `vtracer`) dają
widocznie gorszy wynik (postrzępione krawędzie, złe proporcje) — wtedy koszt zewnętrznego API jest
uzasadniony jakością końcową materiału identyfikacji wizualnej klienta.

## 2. Uruchamianie na serwerze Nexusa

| Program | Polecenie | Wersja | Uwagi |
|---|---|---|---|
| `autotrace` | `/danaco-nexus/danaco-programs/bin/autotrace` | **0.31.10** | natywny binarz C, bez sieci |
| `vectorizer-ai` | `/danaco-nexus/danaco-programs/bin/vectorizer-ai` | — (klient API) | Python, wymaga `VECTORIZER_AI_ID`+`VECTORIZER_AI_SECRET` |

**Obsługa kluczy potwierdzona bezpośrednim testem bez kluczy** (sekcja 5, przepis 14): klient
API zgłasza czytelny, jednoznaczny komunikat zamiast niejasnego wyjątku sieciowego —
`vectorizer-ai`: *„brak danych Vectorizer.AI: ustaw
`VECTORIZER_AI_ID` i `VECTORIZER_AI_SECRET` albo plik `/etc/danaco/klucze/vectorizer-ai`
(ID:SECRET)"*. Program sprawdza **najpierw zmienną środowiskową, potem plik w
`/etc/danaco/klucze/<nazwa>`** — agent nigdy nie odczytuje ani nie wypisuje zawartości tego pliku,
tylko pozwala programowi samemu go użyć. **Na tym serwerze klucze nie są
skonfigurowane** — wszystkie przepisy z tym programem w tym skillu są oznaczone „nie wykonano —
brak klucza” tam, gdzie wymagałyby faktycznego wywołania płatnego API.

## 3. Warunki pracy agenta (piaskownica)

Katalog roboczy zadania do zapisu, `/danaco-nexus/danaco-programs` do odczytu, `/usr`/`/etc` tylko do odczytu
(w tym `/etc/danaco/klucze/*` — czytelne przez programy klienckie, ale agent sam nigdy nie zagląda
do tego katalogu ani nie cytuje jego zawartości). Sieć wyłącznie przez pośrednika na portach 80/443
— **ma to bezpośrednie znaczenie dla `vectorizer-ai`**: to jedyny program tej paczki
łączący się z internetem (API dostawców), więc w piaskownicy agenta Nexusa wymagają zmiennych
`HTTPS_PROXY`/`HTTP_PROXY` ustawionych na pośrednika, inaczej połączenie się nie nawiąże (adresy
publiczne na 80/443 przechodzą przez pośrednika, bezpośrednie połączenia wychodzące są blokowane).
`autotrace` nie potrzebuje sieci w ogóle. Tylko CPU. Limity `run_program`: 600 s domyślnie, 40
plików/1,5 GB wyników — bez znaczenia dla `autotrace` (milisekundy na wywołanie), istotne dla
`vectorizer-ai`, gdzie czas zależy od odpowiedzi zewnętrznego API, nie od serwera
Nexusa.

## 4. Przegląd opcji istotnych w praktyce

**`autotrace [opcje] plik_wejściowy`** — `-centerline` (tryb linii środkowej zamiast konturu),
`-output-format {svg,eps,pdf,ai,dxf,...}` + `-output-file PLIK` (format i cel zapisu — bez
`-output-file` wynik idzie na stdout), `-color-count N` (redukcja palety przed wektoryzacją, 1–256;
0 = bez redukcji), `-despeckle-level N` (0–20, usuwanie drobnego szumu/plamek), `-corner-threshold
KĄT` (próg w stopniach: mniejszy kąt = ostrzejszy wymagany zakręt, żeby uznać punkt za narożnik —
**wyższa** wartość progu oznacza więcej wykrytych narożników, nie mniej — łatwa pomyłka
interpretacyjna), `-background-color HEX` (kolor tła do pominięcia), `-input-format`/
`-list-output-formats`/`-list-input-formats` (diagnostyka formatów).

**`vectorizer-ai [opcje] OBRAZ`** — `-o PLIK`/`--wyjscie PLIK` (domyślnie `<obraz>.<format>`),
`-f {svg,pdf,eps,dxf,png}` (format wyjścia), `-t {test,test_preview,preview,production}` (**tryb
rozliczenia**: `test` — darmowy, ze znakiem wodnym, do podglądu jakości wyniku bez kosztu; `preview`/
`test_preview` — pośrednie tryby podglądu; `production` — pełny wynik, kredyty płatne), `--kolory N`
(limit palety wynikowej), `--opcja KLUCZ=WARTOSC` (dowolny surowy parametr API Vectorizer.AI, np.
`output.svg.version=svg_1_1`, do funkcji nieopakowanych we własną flagę). `obraz` przyjmuje też
**adres http(s)** bezpośrednio, nie tylko plik lokalny.

## 5. Przepisy krok po kroku (przetestowane na ns341156)

Materiał: `szkic.png` (300×200, trzy proste linie czarne na białym tle jako zastępnik szkicu
odręcznego), `logo.png` (300×200, niebieskie koło + pomarańczowy prostokąt jako zastępnik prostego
logo z wypełnieniami). Serwer ns341156.

**1. Centerline — szkic kreskowy do pojedynczych ścieżek wektorowych**
```
autotrace -centerline -output-format svg -output-file linie.svg szkic.png
```
Wynik próby: **0,041 s**, plik SVG 453 B z trzema ścieżkami `<path>` typu `stroke` (nie `fill`) —
dokładnie odwzorowuje środek każdej narysowanej linii jako pojedynczą krzywą, nie obrys grubości
kreski. To właściwy tryb do podpisów i szkiców, gdzie liczy się kształt linii, nie jej grubość.

**2. Tryb konturowy — logo z wypełnionymi kształtami**
```
autotrace -output-format svg -output-file logo_kontur.svg logo.png
```
Wynik próby: **0,017 s**, plik 18 815 B z 231 elementami `<path>` — znacznie więcej ścieżek niż w
przepisie 1, bo tryb konturowy śledzi **obrys** każdego spójnego obszaru koloru (w tym drobne
artefakty antyaliasingu na krawędziach koła/prostokąta wygenerowanych przez `magick`), nie samą
oś kształtu. Do czystych, ostro renderowanych źródeł (bez antyaliasingu) liczba ścieżek wynikowych
byłaby dużo mniejsza — jakość źródłowego rastra ma bezpośrednie przełożenie na złożoność wektora.

**3. Eksport bezpośrednio do EPS (druk/DTP)**
```
autotrace -output-format eps -output-file logo.eps logo.png
```
Wynik próby: **0,011 s**, poprawny plik `PostScript document text conforming DSC level 3.0, type
EPS` (potwierdzone `file`), 18 137 B — ten sam silnik wektoryzacji, inny format zapisu, bez potrzeby
pośredniej konwersji SVG→EPS osobnym programem.

**4. Redukcja liczby kolorów przed wektoryzacją**
```
autotrace -color-count 4 -output-format svg -output-file logo_4kolory.svg logo.png
```
Wynik próby: **0,020 s**, plik **3275 B** — ponad 5× mniejszy niż bez redukcji (przepis 2, 18 815 B),
bo mniej odrębnych obszarów koloru do obrysowania po kwantyzacji palety. Dla logo o znanej,
ograniczonej liczbie kolorów marki zawsze warto ustawić `-color-count` na tę dokładną liczbę —
zapobiega to wykrywaniu fałszywych, dodatkowych „kolorów” z antyaliasingu krawędzi.

**5. Odszumianie drobnych plamek (skan/zdjęcie zamiast czystej grafiki)**
```
autotrace -despeckle-level 5 -output-format svg -output-file logo_despeckle.svg logo.png
```
Wynik próby: **0,010 s**, plik **1775 B** — jeszcze mniejszy niż redukcja kolorów (przepis 4), bo
odszumianie dodatkowo usuwa najmniejsze, izolowane obszary (typowo szum skanera/kompresji JPEG),
zanim dojdzie do dopasowania krzywych. Do materiału wejściowego pochodzącego ze skanu/zdjęcia (nie
czystej grafiki wektorowej rastrowanej), zawsze zacznij od `-despeckle-level` w zakresie 3–8.

**6. Próg wykrywania narożników — więcej vs mniej szczegółów w konturze**
```
autotrace -corner-threshold 100 -output-format svg -output-file logo_ostre.svg logo.png
autotrace -corner-threshold 60 -output-format svg -output-file logo_gladkie.svg logo.png
```
Wynik próby: `-corner-threshold 100` → 18 815 B, `-corner-threshold 60` → 19 067 B — różnica w tym
konkretnym przypadku niewielka i **nie zawsze idzie w oczywistym kierunku rozmiaru pliku** (niższy
próg, teoretycznie dający gładsze, mniej „narożnikowe” krzywe, dał tu odrobinę **większy**, nie
mniejszy plik — dopasowanie mniejszej liczby ostrzejszych narożników bywa kompensowane dłuższymi
segmentami krzywych Béziera). **Wniosek praktyczny**: ta opcja wpływa na **jakość wizualną** konturu
(ile ostrych załamań kontur zachowuje), nie jest niezawodnym sposobem na zmniejszenie pliku — do
kontroli rozmiaru używaj `-color-count`/`-despeckle-level` (przepisy 4–5), do kontroli wierności
kształtu narożników używaj `-corner-threshold`, i oceniaj wynik wizualnie, nie tylko po rozmiarze.

**7. Pułapka potwierdzona testem — centerline na wypełnionym kształcie daje zdegenerowany wynik**
```
autotrace -centerline -output-format svg -output-file logo_centerline_zle.svg logo.png
```
Wynik próby: plik **377 B** — drastycznie mniej niż tryb konturowy na tym samym źródle (18 815 B,
przepis 2) i mniej nawet niż centerline na prawdziwym szkicu kreskowym (453 B, przepis 1). Centerline
na wypełnionej plamie koloru (koło, prostokąt) nie ma jednoznacznej „osi” do wykrycia, więc wynik
jest praktycznie bezużyteczny — dokładnie potwierdza ostrzeżenie z rejestru programu: centerline
wyłącznie do materiału z natury kreskowego (linia o mniej więcej stałej grubości), nigdy do logo z
pełnymi wypełnieniami.

**8. Lista dostępnych formatów wyjścia/wejścia (diagnostyka przed pierwszym użyciem)**
```
autotrace -list-output-formats
autotrace -list-input-formats
```
Formaty wyjścia: `ai, cgm, dr2d, dxf, emf, epd, eps, er, fig, ild, mif, p2e, pdf, plt, pov, sk, svg,
ugs` — znacznie szersza paleta niż tylko SVG/EPS, w tym formaty CAD/plotter (`dxf`, `plt`) przydatne
przy przygotowaniu wzoru do wycinarki/plotera, nie tylko do materiałów cyfrowych. Formaty wejścia są
węższe: `bmp, gf, pbm, pgm, png, pnm, ppm, tga` — **JPEG nie jest bezpośrednio wspierany jako
wejście**, konwertuj przez `magick logo.jpg logo.png` przed `autotrace`, jeśli źródło klienta to JPEG.

**9. Tryb konturowy na tym samym szkicu kreskowym co przepis 1 — dlaczego centerline jest właściwym wyborem**
```
autotrace -output-format svg -output-file szkic_kontur.svg szkic.png
```
Wynik próby: **12 591 B** — nieporównanie więcej niż **453 B** w trybie centerline na tym samym
źródle (przepis 1), bo tryb konturowy obrysowuje **obie krawędzie** każdej kreski (grubość linii
staje się wypełnionym kształtem do obrysowania), zamiast opisać jedną, środkową krzywą. Na
materiale z natury kreskowym (szkic, podpis) tryb konturowy generuje niepotrzebnie złożony plik —
konkretny, zmierzony argument za regułą z sekcji 1: „linia → centerline, wypełnienie → kontur”.

**10. Zachowanie grubości linii w trybie centerline**
```
autotrace -centerline -preserve-width -output-format svg -output-file linie_grubosc.svg szkic.png
```
Wynik próby: **629 B** — nieco więcej niż centerline bez tej flagi (453 B, przepis 1), bo do opisu
każdej ścieżki dochodzi informacja o zmiennej szerokości oryginalnej kreski zamiast jednolitej,
cienkiej linii wynikowej. Przydatne, gdy oryginalny szkic ma świadomie zróżnicowaną grubość kreski
(np. szkic architektoniczny z liniami konstrukcyjnymi cieńszymi niż kontury główne) i ta informacja
ma znaczenie w dalszej obróbce wektora.

**11. Liczba iteracji wygładzania przed dopasowaniem krzywej**
```
autotrace -filter-iterations 8 -output-format svg -output-file logo_iter8.svg logo.png
autotrace -filter-iterations 1 -output-format svg -output-file logo_iter1.svg logo.png
```
Wynik próby: 8 iteracji (domyślnie 4) → 18 815 B, 1 iteracja → **18 804 B** — różnica minimalna na
tym materiale testowym z ostrymi, geometrycznymi kształtami (koło, prostokąt), gdzie dodatkowe
wygładzanie niewiele zmienia. Na materiale z rzeczywistym szumem konturu (skan odręcznego rysunku)
różnica między niską a wysoką liczbą iteracji bywa znacznie wyraźniejsza — mniej iteracji zachowuje
drobne nierówności oryginału, więcej wygładza je do czystszych krzywych kosztem wierności źródłu.

**12. Pułapka potwierdzona testem — PPM z `magick` bywa nieczytelny dla `autotrace`**
```
magick logo.png logo.ppm
autotrace -output-format svg -output-file logo_z_ppm.svg logo.ppm
```
Wynik próby: błąd **`pnm filter: invalid maxval while loading`**, plik wynikowy nie powstał —
mimo że PPM jest formalnie na liście formatów wejściowych `autotrace` (przepis 8), konkretny wariant
zapisu PPM produkowany domyślnie przez `magick` (najprawdopodobniej maxval spoza wąskiego zakresu,
który akceptuje wewnętrzny parser PNM `autotrace`, np. inny niż standardowe 255) nie jest przez niego
poprawnie odczytywany. **Nie polegaj na deklarowanej liście formatów wejścia bez szybkiego testu na
konkretnym pliku** — dla materiału z serwera zawsze wektoryzuj z **PNG**, nie z pośredniego PPM,
niezależnie od tego, że oba formaty są nominalnie wspierane.

**14. `vectorizer-ai` bez kluczy — nie wykonano, sprawdzone oba tryby rozliczenia**
```
vectorizer-ai logo.png -t production -o logo_vec.svg
vectorizer-ai logo.png -t test -o logo_vec_test.svg
```
Wynik próby: **oba wywołania nie wykonano — brak kluczy**, identyczny komunikat błędu (sekcja 2) i
kod wyjścia **1** dla **obu** trybów `-t`, w tym `test` (darmowy, ze znakiem wodnym) — **program
sprawdza obecność kluczy `VECTORIZER_AI_ID`/`VECTORIZER_AI_SECRET` przed rozróżnieniem trybu
rozliczenia**, czyli nawet darmowy tryb testowy z API Vectorizer.AI wymaga zarejestrowanego konta z
kluczami (jest darmowy co do kosztu punktów/kredytów API, nie co do wymogu posiadania konta).
Ważna informacja przy planowaniu pracy z klientem bez wcześniej skonfigurowanego konta: nie da się
nawet „wypróbować” tego narzędzia bez założenia konta i wpisania kluczy.

**15. Weryfikacja parsowania opcji `vectorizer-ai` bez wywołania sieciowego**
```
vectorizer-ai --help
```
Pełne, poprawne wypisanie wszystkich opcji (sekcja 4) **bez próby połączenia z API** — `--help`
kończy działanie przed sprawdzeniem kluczy, więc jest bezpiecznym sposobem sprawdzenia dostępnych
opcji/wersji interfejsu narzędzia nawet bez konta.

**16. Łańcuch decyzyjny — kiedy lokalne narzędzie wystarczy, bez wydawania budżetu klienta**
```bash
autotrace -despeckle-level 4 -color-count 6 -output-format svg -output-file kandydat.svg logo.png
resvg kandydat.svg podglad.png -w 1200
# obejrzyj podglad.png — jeśli kontur czysty i proporcje poprawne, koniec (0 kosztu)
# jeśli nie: potrace/vtracer, a dopiero potem vectorizer-ai -t test (znak wodny, ocena jakości przed produkcją)
```
Praktyczna kolejność pracy z tą paczką: zawsze zacznij od `autotrace` (przepisy 2–6) i podglądu
wyniku (`resvg`, skill osobny) — dopiero gdy lokalny wynik faktycznie nie wystarcza na złożonym
logo, uzasadnione jest sięgnięcie po płatne API, i to najpierw w trybie darmowym/testowym
(`vectorizer-ai -t test`, ze znakiem wodnym) do oceny jakości przed zleceniem wersji `production`
kosztującej realne kredyty klienta.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny**: `autotrace` w trybie konturowym na czystej grafice wektorowej rastrowanej w
  wysokiej rozdzielczości (bez antyaliasingu, `magick -density` przy renderze z SVG) daje wyraźnie
  czystszy wynik niż na zdjęciu/skanie — zawsze wektoryzuj z najczystszego dostępnego źródła, nie z
  najmniejszego/najbardziej skompresowanego pliku, jaki akurat jest pod ręką.
- **Wydajność zmierzona**: wszystkie przetestowane wywołania `autotrace` to 10–52 ms na obraz
  300×200 — nawet przy dużym, złożonym logo w wysokiej rozdzielczości spodziewaj się pojedynczych
  sekund, nie minut; to jedno z najszybszych narzędzi obróbki grafiki na serwerze.
- **Pułapka: `-corner-threshold` działa nieintuicyjnie na rozmiar pliku** (przepis 6) — to
  parametr jakości kształtu, nie kompresji; nie zakładaj automatycznie, który kierunek da mniejszy
  plik bez pomiaru.
- **Pułapka: centerline na wypełnieniach daje śmieciowy wynik bez ostrzeżenia** (przepis 7) — zero
  komunikatu błędu, tylko podejrzanie mały plik wynikowy; zawsze sprawdzaj rozmiar/zawartość, nie
  tylko kod wyjścia, podobnie jak przy `tvg-svg2png` w skillu `ikony-qr-web`.
- **Pułapka: `autotrace` nie czyta JPEG bezpośrednio** (przepis 8) — lista formatów wejścia jest
  węższa niż wyjścia; zawsze `magick wejscie.jpg wejscie.png` jako krok przygotowawczy dla materiału
  klienta dostarczonego w JPEG.
- **Pułapka: nawet darmowy tryb `vectorizer-ai -t test` wymaga kluczy konta** (przepis 14) — „za
  darmo” dotyczy tu kosztu w kredytach API, nie wymogu rejestracji; nie obiecuj klientowi
  „szybkiego podglądu bez zakładania konta” bez wcześniejszego sprawdzenia, czy klucze są
  skonfigurowane na serwerze.
- **Limit**: żadne z tych narzędzi nie robi retopologii/uproszczenia już istniejącego pliku
  wektorowego (SVG→prostszy SVG) — to zadanie `svgo`/`picosvg` (osobne skille), nie wektoryzatorów
  rastra.
- **Limit `vectorizer-ai`**: jakość i koszt wyniku zależą od zewnętrznego dostawcy, nie od
  serwera Nexusa — czas odpowiedzi, dostępność i cennik mogą się zmieniać niezależnie od
  konfiguracji lokalnej; zawsze informuj o tym przy planowaniu zadania z twardym terminem.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch bezkosztowy (domyślny)**: obraz źródłowy → `magick` (jeśli JPEG, konwersja do PNG;
ewentualnie `-despeckle`/normalizacja kontrastu) → `autotrace` (przepisy 2–6, dobór
`-color-count`/`-despeckle-level`/`-corner-threshold`) → `resvg`/`tvg-svg2png` (podgląd PNG do
kontroli wizualnej, skill `ikony-qr-web`) → `svgo` (finalna optymalizacja pliku SVG).

**Łańcuch płatny (tylko gdy uzasadniony)**: `autotrace` jako pierwsza próba i punkt odniesienia
jakości → jeśli niewystarczające, `vectorizer-ai -t test` (znak wodny, ocena bez kosztu) → po
akceptacji jakości `vectorizer-ai -t production` (finalne kredyty).

**Łańcuch nowej grafiki wektorowej marki (lokalnie)**: brief klienta → raster z `comfyui`/`sd-cpp`
(płaski styl, mało kolorów) → `autotrace`/`vtracer` → poprawki w `inkscape` → `svgo` → `pastel`/
`python-kolor` (skill `narzedzia-koloru-i-tekstur`, kontrola zgodności kolorów z paletą marki).

**Weryfikacja wyniku bez GUI**:
- `grep -o "<path" plik.svg | wc -l` — liczba ścieżek wynikowych jako szybki wskaźnik złożoności
  (zbyt wysoka liczba na prostym logo sugeruje potrzebę redukcji kolorów/odszumienia, patrz przepisy
  4–5).
- `resvg`/`tvg-svg2png` do PNG w dużej rozdzielczości + podgląd — jedyny pewny sposób oceny, czy
  kontur faktycznie odwzorował kształt logo, nie tylko że plik SVG jest strukturalnie poprawny.
- `ls -la`/rozmiar pliku wynikowego względem oryginału — orientacyjny sygnał złożoności (patrz
  jednak pułapka o `-corner-threshold`, rozmiar nie zawsze koreluje z jakością w oczywisty sposób).
- Dla `vectorizer-ai`: kod wyjścia procesu (0 = sukces, 1 = błąd/brak klucza, potwierdzone
  w przepisie 14) jako pierwsza, automatyczna bramka przed jakąkolwiek dalszą obróbką wyniku.

## 8. Licencja

- **AutoTrace**: licencja **GNU GPL v2.0-or-later** — wolne oprogramowanie, użycie komercyjne
  dozwolone; wyniki wektoryzacji (pliki SVG/EPS klienta) nie podlegają licencji programu, który je
  wygenerował.
- **vectorizer-ai** (skrypt kliencki serwera łączący się z zewnętrznym API):
  sam skrypt nie mają odrębnej licencji ograniczającej użycie; **usługi**, z którymi się łączą
  (Vectorizer.AI), działa na własnych, komercyjnych warunkach dostawcy — cennik,
  prawa do wygenerowanej/przetworzonej grafiki i limity użycia reguluje umowa/regulamin danego
  dostawcy API, nie licencja open source; przed komercyjnym wykorzystaniem wyniku dla klienta
  sprawdź aktualny regulamin usługi (może się zmieniać niezależnie od tego skilla).
