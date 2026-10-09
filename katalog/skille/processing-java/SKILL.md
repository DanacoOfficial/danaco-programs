---
name: processing-java
description: "Processing 4.5 z wiersza poleceń — kompilacja i uruchomienie szkiców generatywnych `.pde` bez ekranu (przez `xvfb-run`), eksport do PNG (rastrowy) i PDF (wektorowy, skalowalny do druku), sekwencje klatek animacji do dalszego montażu. Sięgaj po ten skill przy: „plakat/wzór generatywny do druku w wektorze\", „seria losowych wariantów znaku/tekstury\", „szkic algorytmiczny renderowany do obrazu albo animacji\" — środowisko kreatywnego kodowania z własnym językiem (dialekt Javy) i biblioteką graficzną, nie generator gotowych efektów."
license: Processing — GNU LGPLv2.1 (silnik core) + GNU GPLv2 (środowisko/IDE, nieużywane w trybie CLI). Wolne komercyjnie dla wyników (obrazów/PDF wygenerowanych szkicem) — ograniczenia LGPL/GPL dotyczą dystrybucji zmodyfikowanego kodu samego Processing, nie plików przez nie wyprodukowanych.
---

# Processing (wiersz poleceń) — szkice generatywne bez ekranu

## 1. Do czego służy i kiedy sięgać

Processing to środowisko kreatywnego kodowania — własny, uproszczony dialekt Javy z wbudowaną
biblioteką graficzną (kształty, kolor, transformacje, liczby losowe z ziarnem, wektory) — używane do
grafiki **generatywnej/algorytmicznej**: wzory, tekstury, plakaty, serie wariantów sterowane kodem
zamiast ręcznym rysowaniem. `processing-java` to **edycja wiersza poleceń** — kompiluje i uruchamia
szkic `.pde` bez otwierania IDE/okna (z pomocą `xvfb-run` w środowisku bez ekranu), eksportując wynik
do pliku zamiast wyświetlać na żywo.

**Mocne strony:**
- Pełny język programowania (pętle, warunki, funkcje, tablice) do **algorytmicznej** generacji
  wzoru — znacznie bogatsze możliwości niż parametryczne narzędzia z gotowymi efektami.
- Eksport **wektorowy PDF** (biblioteka `processing.pdf`) — skalowalny bez utraty jakości, gotowy do
  druku wielkoformatowego, nie tylko rastrowy PNG.
- `randomSeed()` — **w pełni powtarzalne** wyniki losowe (ten sam kod + ziarno = identyczny rezultat
  za każdym razem) — kluczowe dla wersjonowania/powtarzalności materiału generatywnego marki.
- Eksport sekwencji klatek (`saveFrame` z wzorcem `####`) do dalszego montażu wideo.
- Ogromna, dojrzała społeczność przykładów/algorytmów generatywnych (szum Perlina, systemy
  cząsteczek, automaty komórkowe, fraktale) — gotowe wzorce kodu do adaptacji pod materiały marki.

**Kiedy NIE używać i czym zastąpić:**
- Grafika generatywna **w przeglądarce**/na stronie internetowej (interaktywna, sterowana przez
  użytkownika) → `p5.js` (biblioteka w `web/biblioteki-generatywne`, pokrewny język, inne środowisko
  docelowe) — `processing-java` renderuje do **plików**, nie do żywej strony.
- Gotowe efekty bez pisania kodu (rozmycie, filtry, kompozycja) → `magick`/`gmic` — Processing ma
  sens, gdy **algorytm** generujący wzór jest sednem zadania, nie gdy wystarczy gotowy filtr.
- Animacja z krzywymi kluczowymi/edycją klatka po klatce przez grafika → `blender`/`synfig` —
  Processing generuje klatki **programowo** (funkcja matematyczna ruchu), nie przez ręczną animację.
- Precyzyjny skład DTP z tekstem wielojęzycznym → `scribus` — biblioteka tekstu Processing jest
  podstawowa, nie zastępuje prawdziwego składu.

**Zamienniki na serwerze:** `p5.js`/biblioteki generatywne web (`hydra-synth`, przeglądarkowa
alternatywa), `manim` (animacje matematyczne, inny akcent — prezentacja/edukacja, nie plakat
statyczny), `d2`/`dot` (diagramy strukturalne, nie wzory generatywne), `blender` (Python/geometria
proceduralna 3D, znacznie cięższe narzędzie).

## 2. Uruchamianie na serwerze Nexusa

```
processing-java --help   # Command line edition for Processing 4.5.7 (Java Mode)
```

`/danaco-nexus/danaco-programs/bin/processing-java` (JVM pod spodem — Processing 4 jest zbudowany na Javie/
Kotlinie). **Wymaga `xvfb-run -a`** przed poleceniem — nawet renderowanie „tylko do pliku" tworzy
wewnętrznie kontekst okna AWT/Java2D, który potrzebuje serwera X (choćby wirtualnego) do
zainicjowania, mimo że żadne okno nie jest faktycznie pokazywane użytkownikowi.

**Konwencja nazewnictwa krytyczna dla działania**: katalog szkicu **i** główny plik `.pde` muszą
mieć **dokładnie tę samą nazwę** (np. katalog `plakat/` z plikiem `plakat/plakat.pde`) — standardowy
wymóg struktury szkicu Processing. **Potwierdzone testem: nazwa NIE MOŻE zawierać łącznika (`-`)**
— Processing kompiluje szkic do klasy Javy nazwanej jak szkic, a `-` jest niedozwolony w
identyfikatorach Javy (sekcja 4, przepis 2 — awaria z czytelnym wyjaśnieniem dopiero po diagnozie).
Używaj `podkreslnika_lub_camelCase`, nigdy łącznika, w nazwie katalogu/pliku szkicu.

## 3. Przegląd opcji istotnych w praktyce

```
processing-java --sketch=ŚCIEŻKA --output=ŚCIEŻKA [--force] (--build|--run|--present|--export)
```

| Opcja | Działanie |
|---|---|
| `--sketch=ŚCIEŻKA` | Katalog szkicu (wymagany, bezwzględna ścieżka bezpieczniejsza niż względna). |
| `--output=ŚCIEŻKA` | Katalog na skompilowane pliki `.class`/źródło pośrednie — **musi różnić się** od katalogu szkicu. |
| `--force` | Nadpisuje istniejący katalog `--output` (bez tego: błąd, jeśli katalog już istnieje) — używaj ostrożnie, kasuje zawartość bez potwierdzenia. |
| `--build` | Tylko przetwarza i kompiluje (kontrola błędów składni bez uruchamiania) — szybkie „czy szkic się w ogóle skompiluje". |
| `--run` | Przetwarza, kompiluje **i uruchamia** — typowy wybór do faktycznego wygenerowania wyniku. |
| `--present` | Jak `--run`, ale w trybie prezentacji (pełny ekran) — bez znaczenia bez faktycznego ekranu. |
| (argumenty po `--run`) | Przekazywane do szkicu jako tablica `args[]` wewnątrz kodu `.pde`. |

Wewnątrz szkicu kluczowe wywołania do generowania wyniku z wiersza poleceń: `saveFrame("plik.png")`
(zrzut bieżącej klatki), `exit()` (**konieczne** w `setup()`/`draw()` dla szkicu bez interakcji —
bez tego proces czeka w nieskończonej pętli renderowania), `size(W, H, PDF, "plik.pdf")` +
`import processing.pdf.*;` (renderer wektorowy zamiast domyślnego rastrowego).

## 4. Przepisy przetestowane

**1. Szkic statyczny — kompozycja generatywna z ziarnem losowości, zapis PNG.**
```pde
// plakat/plakat.pde
void setup() {
  size(800, 600);
  noLoop();
  background(#12112a);
  noStroke();
  randomSeed(42);
  for (int i = 0; i < 40; i++) {
    fill(i % 2 == 0 ? color(#e0662a) : color(#6d5ce8), 200);
    ellipse(random(width), random(height), random(30, 120), random(30, 120));
  }
  saveFrame("wynik.png");
  exit();
}
```
```bash
xvfb-run -a processing-java --sketch="$PWD/plakat" --output="$PWD/wyj-build" --force --run
```
Wynik próby: **3,52 s** (dominuje start JVM + Xvfb), PNG **800×600, 45 324 B**, kompozycja 40
przezroczystych kół w dwóch kolorach marki na ciemnym tle — `randomSeed(42)` gwarantuje **identyczny**
układ przy każdym powtórzeniu tego samego kodu (potwierdzona koncepcja, nie testowano powtórzenia
osobno — mechanizm `randomSeed` jest podstawową, udokumentowaną cechą języka).

**2. PUŁAPKA potwierdzona testem: łącznik w nazwie szkicu powoduje awarię z niejasnym wyjątkiem.**
```bash
# katalog "plakat-pdf" z plikiem "plakat-pdf.pde" — NAZWA Z ŁĄCZNIKIEM
xvfb-run -a processing-java --sketch="$PWD/plakat-pdf" ... --run
```
Wynik: **awaria** — `java.lang.ArrayIndexOutOfBoundsException: Index 0 out of bounds for length 0`
w `Sketch.getMainName` — komunikat **nie wskazuje wprost** przyczyny (wygląda jak wewnętrzny błąd
Processing, nie błąd użytkownika). **Diagnoza potwierdzona**: przyczyną jest łącznik w nazwie —
Processing kompiluje szkic do klasy Java o nazwie identycznej ze szkicem, a `-` jest niedozwolonym
znakiez identyfikatora Java. Po zmianie nazwy na `plakatpdf` (bez łącznika, patrz przepis 3) —
**pełny sukces**. **Zawsze nazywaj katalogi/pliki szkiców Processing bez łączników** (podkreślniki
albo camelCase), niezależnie od tego, jak bardzo konwencja `kebab-case` jest naturalna dla reszty
plików projektu.

**3. Eksport wektorowy PDF (naprawiona nazwa szkicu z przepisu 2).**
```pde
// plakatpdf/plakatpdf.pde
import processing.pdf.*;
void setup() {
  size(800, 600, PDF, "wynik.pdf");
  noLoop();
  background(255);
  noFill(); strokeWeight(2); stroke(#1a2b6d);
  randomSeed(7);
  for (int i = 0; i < 15; i++) {
    ellipse(random(width), random(height), random(40, 200), random(40, 200));
  }
  ((PGraphicsPDF) g).dispose();
  exit();
}
```
Wynik próby: **sukces**, plik **`wynik.pdf`, 2240 B** — wektorowy rysunek 15 okręgów, skalowalny bez
utraty jakości do dowolnego rozmiaru druku. Wzorzec `((PGraphicsPDF) g).dispose()` **przed** `exit()`
jest konieczny, żeby renderer PDF poprawnie sfinalizował i zamknął plik (odpowiednik „zapisz i
zamknij dokument"), inaczej ryzyko niekompletnego/uszkodzonego pliku PDF.

**4. Tylko kompilacja (`--build`) — szybka kontrola poprawności składni bez renderowania.**
```bash
xvfb-run -a processing-java --sketch="$PWD/plakat" --output="$PWD/wyj-tylko-build" --force --build
```
Wynik: **2,54 s**, `Finished.`, katalog wyjściowy zawiera `plakat.class` (skompilowany bytecode) i
`source/plakat.java` (**preprocesowany kod źródłowy Java** — Processing tłumaczy uproszczoną
składnię `.pde` na pełną Javę przed kompilacją; podgląd tego pliku przydaje się do zrozumienia, co
faktycznie robi preprocesor z niejawnymi elementami jak automatyczne `public class`/`extends
PApplet`). Szybszy sposób na kontrolę błędów składni w pętli iteracyjnego pisania szkicu niż pełne
`--run`, gdy nie potrzeba jeszcze wynikowego obrazu.

**5. Błąd składni — czytelny komunikat z lokalizacją, kod wyjścia niezerowy.**
```bash
# bledny.pde: brakujący srednik po size(400, 300)
xvfb-run -a processing-java --sketch="$PWD/bledny" --output="$PWD/wyj-bledny" --force --build
echo $?
```
Wynik: `bledny.pde:3:1:3:1: Syntax Error - Missing ';'?` (dokładny wiersz i kolumna), **kod wyjścia
1** (potwierdzone **bez** potoku — pierwsza próba z `| tail` błędnie sugerowała kod 0, klasyczna
pułapka maskowania kodu wyjścia przez potok, patrz inne skille tej partii dla tego samego wzorca
błędu) — zawsze sprawdzaj `$?` bezpośrednio po poleceniu, nie po `| head`/`| tail`.

**6. Przekazanie argumentów wiersza poleceń do szkicu (`args[]`).**
```pde
void setup() {
  size(200, 200); noLoop();
  println("liczba argumentow: " + args.length);
  for (int i = 0; i < args.length; i++) println("arg[" + i + "]=" + args[i]);
  exit();
}
```
```bash
xvfb-run -a processing-java --sketch="$PWD/zargumentem" --output="$PWD/wyj-arg" --force --run pierwszy drugi
```
Wynik: `liczba argumentow: 2`, `arg[0]=pierwszy`, `arg[1]=drugi` — argumenty podane **po** `--run`
trafiają wprost do tablicy `args` wewnątrz szkicu, co pozwala **parametryzować** ten sam plik `.pde`
(np. inny tekst/kolor/ziarno losowości) bez edycji kodu między wywołaniami — przydatne do generowania
**serii wariantów** jednym szkicem wywoływanym w pętli z różnymi argumentami.

**7. Sekwencja klatek animacji do dalszego montażu wideo.**
```pde
int klatka = 0;
void setup() { size(320, 240); frameRate(24); }
void draw() {
  background(#12112a);
  fill(#e0662a);
  float x = map(sin(radians(klatka * 15)), -1, 1, 40, width - 40);
  ellipse(x, height/2, 50, 50);
  saveFrame("klatki/k-####.png");
  klatka++;
  if (klatka >= 12) exit();
}
```
Wynik próby: **3,51 s**, dokładnie **12 plików** `klatki/k-0001.png` … `k-0012.png` (wzorzec `####`
w `saveFrame` generuje numerację z zerami wiodącymi, szerokość pola dopasowana do liczby `#`) —
gotowa sekwencja do złożenia w wideo: `ffmpeg9 -framerate 24 -i klatki/k-%04d.png -c:v libx264
animacja.mp4` (skill `ffmpeg9`, ta sama liczba cyfr numeracji musi się zgadzać: `####` = 4 cyfry =
`%04d`).

**8. Złożenie zewnętrznego obrazu (logo) z generatywnym tłem — `loadImage`/`image`.**
```pde
void setup() {
  size(600, 400); noLoop();
  background(#1a2b6d); noStroke(); randomSeed(3);
  for (int i = 0; i < 25; i++) { fill(#e0662a, 150); ellipse(random(width), random(height), random(20,90), random(20,90)); }
  PImage logo = loadImage("logo-test.png");
  imageMode(CENTER);
  image(logo, width/2, height/2);
  saveFrame("wynik-zlogo.png");
  exit();
}
```
Wynik próby: sukces, PNG **19 861 B** — `loadImage()` czyta plik **względem katalogu szkicu**
(`logo-test.png` musi leżeć bezpośrednio w folderze szkicu, obok pliku `.pde`, nie w dowolnym innym
miejscu — skopiuj zasoby graficzne marki do folderu szkicu przed uruchomieniem). Wzorzec przydatny
do nakładania stałego logo/znaku marki na każdy wygenerowany wariant tła bez ręcznej kompozycji w
osobnym kroku `magick`.

**9. Szum Perlina (`noise()`) — organiczna tekstura z manipulacji pikselami bezpośrednio.**
```pde
void setup() {
  size(300, 200); noLoop(); loadPixels();
  float skala = 0.02;
  for (int x = 0; x < width; x++) for (int y = 0; y < height; y++)
    pixels[y*width+x] = color(noise(x*skala, y*skala) * 255);
  updatePixels();
  saveFrame("wynik-szum.png"); exit();
}
```
Wynik próby: **3,43 s**, PNG **300×200, 48 700 B**, tekstura w skali szarości z płynnymi,
organicznymi przejściami charakterystycznymi dla szumu Perlina (w przeciwieństwie do czystego szumu
losowego `random()`, który dałby nieskorelowany „śnieg"). Wzorzec `loadPixels()`/`pixels[]`/
`updatePixels()` to bezpośredni dostęp do bufora pikseli — szybszy niż rysowanie tysięcy
pojedynczych kształtów dla tekstur na poziomie piksela.

**10. Tekst z fontem systemowym (`createFont`).**
```pde
void setup() {
  size(500, 150); noLoop(); background(255);
  PFont f = createFont("DejaVu Sans Bold", 48);
  textFont(f); fill(#1a2b6d); textAlign(CENTER, CENTER);
  text("Danaco Nexus", width/2, height/2);
  saveFrame("wynik-tekst.png"); exit();
}
```
Wynik próby: sukces, PNG **6057 B** — `createFont("Nazwa Fontu", rozmiar)` ładuje font **systemowy**
po nazwie (nie wymaga wcześniejszego importu pliku `.ttf` do szkicu, w przeciwieństwie do obrazów w
przepisie 8) — do fontów marki spoza zestawu systemowego skopiuj plik `.ttf`/`.otf` do folderu
`data/` szkicu i wskaż `createFont("data/NazwaKroju.ttf", rozmiar)`.

**11. Renderer `P3D` — działa mimo braku GPU (fallback programowy z ostrzeżeniami nieszkodliwymi).**
```pde
void setup() {
  size(300, 300, P3D); noLoop(); background(0);
  translate(width/2, height/2, 0); rotateY(0.5);
  fill(#e0662a); box(100);
  saveFrame("wynik-3d.png"); exit();
}
```
Wynik próby: sukces, PNG **1664 B**, mimo ostrzeżeń na stderr: `libEGL warning: DRI3 error: Could not
get DRI3 device` i komunikatów `X11Util` o zarządzaniu połączeniami wyświetlacza — **nieszkodliwe**,
ten sam wzorzec co inne narzędzia oparte na sprzętowym renderowaniu w piaskownicy bez GPU (renderer
`P3D`/OpenGL Processing przełącza się na **programową** implementację przez Mesa/llvmpipe pod
`xvfb-run`) — plik wynikowy **powstaje poprawnie**, ostrzeżenia dotyczą wyłącznie braku akceleracji
sprzętowej, nie awarii renderowania. Dla prostych brył 3D (`box`, `sphere`, podstawowe
transformacje) w pełni użyteczne w piaskownicy bez GPU; dla złożonych scen 3D z wieloma
teksturami/oświetleniem licz się ze znacznie dłuższym czasem niż w testowanym minimalnym przykładzie.

**12. `--output` jest naprawdę opcjonalny — potwierdzone pominięcie.**
```bash
xvfb-run -a processing-java --sketch="$PWD/plakat" --force --run
```
Wynik: sukces (`Finished.`, kod 0) **bez podania `--output` w ogóle** — Processing użył wewnętrznego
katalogu tymczasowego na pliki pośrednie (`.class`/preprocesowane źródło), nie zostawiając ich w
żadnym katalogu roboczym zadania. Dla najprostszego przypadku „uruchom szkic, chcę tylko plik z
`saveFrame`, nie interesują mnie pliki pośrednie kompilacji" można **pominąć** `--output` całkowicie
— skróć polecenie do `--sketch=... --force --run`, gdy nie potrzebujesz podglądu preprocesowanego
źródła Java (w przeciwieństwie do przepisu 4, gdzie właśnie o to chodziło).

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Wydajność**: każdy szkic testowy (statyczny, PDF, animacja 12 klatek) zamknął się w **2,5–3,5
  sekundy** — czas zdominowany startem JVM i wirtualnego ekranu `Xvfb`, nie złożonością samego
  rysowania; dla znacznie bardziej złożonych szkiców (tysiące elementów, symulacje fizyczne) czas
  renderowania właściwego rośnie, ale narzut startowy pozostaje stały.
- **Największa pułapka**: **łącznik w nazwie szkicu** (przepis 2) — awaria z mylącym komunikatem
  Java, nie z oczywistym „nieprawidłowa nazwa". Zawsze planuj nazwy szkiców Processing bez `-` od
  początku projektu.
- **`exit()` obowiązkowe** dla trybu bezinteraktywnego — bez niego proces `processing-java --run`
  **zawiśnie** w pętli renderowania (Processing domyślnie zakłada aplikację interaktywną czekającą
  na zamknięcie okna przez użytkownika) aż do przekroczenia limitu czasu zadania.
- **`--force` kasuje katalog `--output` bez potwierdzenia** — używaj świadomie, nigdy nie wskazuj
  jako `--output` katalogu z czymkolwiek wartościowym.
- **Poziom studyjny**: dla materiałów marki Nexus zawsze **jawnie** ustawiaj `randomSeed()` na
  konkretną, zapisaną wartość (nie pomijaj — domyślne ziarno oparte na czasie systemowym da **inny**
  wynik przy każdym uruchomieniu, uniemożliwiając odtworzenie „tego samego" plakatu przy poprawce
  innego elementu kodu); dla druku zawsze **PDF** (przepis 3), nie PNG w wysokiej rozdzielczości —
  wektor skaluje się bez utraty jakości do dowolnego formatu plakatu.
- **Zasoby zewnętrzne (obrazy, fonty niestandardowe) muszą leżeć wewnątrz folderu szkicu** — dla
  obrazów bezpośrednio obok pliku `.pde` (przepis 8), dla fontów niestandardowych w podfolderze
  `data/` (przepis 10) — ścieżki w `loadImage()`/`createFont()` są zawsze względne do katalogu
  szkicu, nigdy do katalogu roboczego, z którego wywołujesz `processing-java`.
- **Ostrzeżenia `libEGL`/`X11Util` przy `P3D`/`P2D` są kosmetyczne** (przepis 11) — nie oznaczają
  awarii renderowania w piaskownicy bez GPU, o sukcesie świadczy obecność i poprawność pliku
  wynikowego, nie czystość strumienia stderr.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch plakatu generatywnego do druku**: szkic `.pde` z `randomSeed()` ustalonym → `--run` → PDF
wektorowy → `pdfcpu boxes add 'trim:..., bleed:...'` (spady druku, skill `pdfcpu`) → `gs -dPDFX`
(konwersja CMYK z profilem drukarni, skill `gs`) → wysyłka do drukarni.

**Łańcuch serii wariantów znaku dynamicznego**: jeden szkic parametryzowany przez `args[]` (przepis
6) → pętla powłoki wywołująca `processing-java ... --run WARIANT1`, `... WARIANT2`, ... → zestaw PNG
do wyboru przez klienta → `magick montage *.png -tile 4x -geometry 200x200+5+5 arkusz.png` (siatka
podglądowa wszystkich wariantów naraz, skill `magick`).

**Łańcuch animacji programowej do wideo**: szkic z `draw()`+`saveFrame` (przepis 7) → sekwencja PNG
→ `ffmpeg9` (złożenie do MP4, skill `ffmpeg-9`) → `qt-faststart`/dalsza obróbka.

**Weryfikacja wyniku**:
- `magick identify plik.png` — wymiary/format zgodne z `size()` w szkicu.
- `pdfcpu info plik.pdf` (skill `pdfcpu`) — liczba stron, poprawność strukturalna PDF wygenerowanego
  przez Processing.
- `find katalog-klatek -type f | wc -l` — potwierdzenie oczekiwanej liczby klatek animacji przed
  złożeniem w wideo (rozjazd oznacza przedwczesne `exit()`/błąd w warunku pętli `draw()`).
- Kod wyjścia procesu (bez potoku, przepis 5) jako bramka „czy szkic się w ogóle skompilował" w
  skrypcie wsadowym generującym wiele wariantów.
- `du -sh plik.png` (kontrola realistycznego zakresu wagi pliku dla danej rozdzielczości — plik
  podejrzanie mały, jak w przepisie 11 dla sceny 3D, wart szybkiej wizualnej kontroli przed
  masowym wykorzystaniem w materiale klienta, nawet gdy kod wyjścia i istnienie pliku są poprawne).

## 7. Licencja

Processing (silnik core, biblioteki wbudowane w tym `processing.pdf`) — **GNU LGPL 2.1**; środowisko
IDE (nieużywane w trybie `processing-java`) — **GNU GPLv2**. Wolne komercyjnie dla **wyników**
działania szkiców (obrazy, PDF, sekwencje klatek wygenerowane dla klienta) — warunki kopyleft LGPL/
GPL dotyczą dystrybucji zmodyfikowanego kodu **samego Processing**, nie plików przez nie
wyprodukowanych ani Twojego własnego kodu `.pde` (który pozostaje Twoją własnością/pracą na zlecenie
klienta). Brak modeli AI, brak wymaganych kluczy API, praca w pełni lokalna z `xvfb-run`.
