---
name: processing-java
description: "Kompiluje i uruchamia szkice Processing 4.5.7 (.pde, dialekt Javy z biblioteką graficzną) bez ekranu: plakaty, wzory i tekstury generatywne z powtarzalnym ziarnem, eksport PNG i wektorowego PDF do druku, serie wariantów sterowane argumentami, sekwencje klatek animacji do wideo, szum Perlina, tekst z krojów systemowych, proste bryły P3D bez GPU. Używaj zawsze, gdy zadanie brzmi plakat albo wzór generatywny do druku, seria losowych wariantów znaku lub tekstury, szkic algorytmiczny do obrazu lub animacji, także gdy użytkownik nie wymienia Processing."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka sama dodaje xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0594
  program: processing-java
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "4.5.7"
---

# processing-java — szkice generatywne bez ekranu

Processing to język kreatywnego kodowania (uproszczona Java z kształtami, kolorem, transformacjami,
szumem i liczbami losowymi z ziarnem). `processing-java` to jego edycja wiersza poleceń: kompiluje
szkic `.pde` i uruchamia go bez okna, a szkic sam zapisuje wynik do pliku. Sięgaj po niego, gdy
sednem zadania jest algorytm tworzący obraz; gotowy filtr na istniejącym obrazie to `magick`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `processing-java` → `xvfb-run -a …/grafika/processing/program/Processing/bin/Processing cli` |
| wersja | Processing 4.5.7 (Java Mode) |
| ustawienia i szkicownik | `$DANACO_KONTO/processing-ustawienia`, `$DANACO_KONTO/processing` (nakładka ustawia sama) |
| czas | szkic statyczny 7–60 s zależnie od obciążenia serwera (start JVM i Xvfb) |
| kody wyjścia | 0 sukces; 1 błąd składni lub wyjątek w szkicu |

Kiedy co innego: grafika generatywna na żywej stronie — p5.js (biblioteki web); gotowe filtry
i kompozycja — `magick`, `gmic`; animacja z kluczami — `blender`; skład z tekstem — `scribus`;
wektory dla plotera — `vsk`.

## Wywołanie

```bash
processing-java --sketch=/bezwzgledna/sciezka/szkic [--output=KAT] [--force] (--build|--run) [argumenty szkicu…]
```

| Opcja | Działanie |
|---|---|
| `--sketch=` | katalog szkicu; plik główny musi nazywać się jak katalog (`plakat/plakat.pde`) |
| `--output=` | katalog plików pośrednich (`.class`, `source/*.java`); opcjonalny, inny niż katalog szkicu |
| `--force` | kasuje istniejący `--output` bez pytania — nigdy nie wskazuj katalogu z czymś cennym |
| `--build` | tylko kompilacja: szybka kontrola składni |
| `--run` | kompilacja i uruchomienie; wszystko po `--run` trafia do szkicu jako `args[]` |

Szkic w trybie bez ekranu musi sam zapisać wynik (`save()`, `saveFrame()`, renderer `PDF`) i wywołać
`exit()` — bez `exit()` proces czeka w pętli rysowania do limitu czasu zadania. Ścieżki w `save`,
`loadImage`, `createFont` liczą się od katalogu szkicu; zasoby kładź w jego podkatalogu `data/`.

`scripts/uruchom-szkic.sh plik.pde wyniki [argumenty]` omija dwie największe pułapki: buduje katalog
szkicu o nazwie zgodnej z Javą (myślnik w nazwie wywraca kompilację) i przenosi to, co szkic zapisał,
do wskazanego katalogu.

## Przepisy

### Plakat PNG i PDF z ziarna podanego w argumencie

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/uruchom-szkic.sh" "$SKILL_DIR/assets/plakat.pde" wyniki 7
ls wyniki
head -c 8 wyniki/plakat-7.pdf; echo
# oczekiwane: plakat-7.png
# oczekiwane: %PDF-1.4
```

`assets/plakat.pde` rysuje ten sam układ do PNG i do wektorowego `PGraphics` PDF; `dispose()` przed
`endDraw()` domyka plik PDF — bez tego plik bywa niekompletny.

### To samo ziarno daje identyczny obraz

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/uruchom-szkic.sh" "$SKILL_DIR/assets/plakat.pde" a 42 > /dev/null
bash "$SKILL_DIR/scripts/uruchom-szkic.sh" "$SKILL_DIR/assets/plakat.pde" b 42 > /dev/null
cmp a/plakat-42.png b/plakat-42.png && echo "powtarzalny"
# oczekiwane: powtarzalny
```

Zapisuj ziarno każdego materiału marki — bez `randomSeed()` ziarno pochodzi z zegara i poprawki
jednego elementu dadzą zupełnie inny plakat.

### Błąd składni wskazuje wiersz i kończy się kodem 1

```bash przepis
# limit: 240
mkdir -p bledny
printf 'void setup() {\n  size(400, 300)\n  exit();\n}\n' > bledny/bledny.pde
processing-java --sketch="$PWD/bledny" --build > log.txt 2>&1 || echo "kod=$?"
grep 'Syntax Error' log.txt
# oczekiwane: bledny.pde:3:1:3:1: Syntax Error - Missing ';'?
# oczekiwane: kod=1
```

Kod wyjścia sprawdzaj bez potoku — `processing-java … | tail` zwraca kod `tail`.

### Myślnik w nazwie szkicu wywraca kompilację

```bash przepis
# limit: 240
mkdir -p plakat-pdf
printf 'void setup() { exit(); }\n' > plakat-pdf/plakat-pdf.pde
processing-java --sketch="$PWD/plakat-pdf" --run > log.txt 2>&1 || echo "kod=$?"
grep -c 'Failed to invoke main method' log.txt
# oczekiwane: kod=1
```

Komunikat (`InternalError: Failed to invoke main method`) nie wskazuje przyczyny: szkic staje się
klasą Javy, a `-` nie jest dozwolony w identyfikatorze. Nazywaj szkice z podkreślnikiem albo
camelCase, albo uruchamiaj je przez `uruchom-szkic.sh`.

### Klatki animacji do wideo

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/uruchom-szkic.sh" "$SKILL_DIR/assets/klatki.pde" wyniki > /dev/null
ls wyniki/klatki | wc -l
ls wyniki/klatki | head -n 1 > pierwsza.txt; cat pierwsza.txt
# oczekiwane: 12
# oczekiwane: k-0001.png
```

Złożenie: `ffmpeg9 -framerate 24 -i wyniki/klatki/k-%04d.png -c:v libx264 -pix_fmt yuv420p anim.mp4`
— liczba `#` we wzorcu `saveFrame` musi odpowiadać `%04d`.

## Wzorce w kodzie szkicu

| Cel | Kod |
|---|---|
| wektorowy PDF całego szkicu | `import processing.pdf.*;` i `size(800, 600, PDF, "wynik.pdf");` … `((PGraphicsPDF) g).dispose(); exit();` |
| seria wariantów | `int ziarno = int(args[0]);` i pętla powłoki po ziarnach; arkusz podglądów `magick montage` |
| tekstura z szumu Perlina | `loadPixels(); pixels[y*width+x] = color(noise(x*0.02, y*0.02)*255); updatePixels();` |
| tekst krojem systemowym | `textFont(createFont("DejaVu Sans Bold", 48));` (krój marki: plik w `data/`) |
| logo na tle | `PImage logo = loadImage("logo.png"); imageMode(CENTER); image(logo, width/2, height/2);` |
| bryła 3D | `size(300, 300, P3D);` — działa programowo przez Mesa; ostrzeżenia `libEGL`, `X11Util` są nieszkodliwe |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| proces wisi do limitu | brak `exit()` | `exit()` na końcu `setup()` albo po ostatniej klatce `draw()` |
| `Failed to invoke main method` | myślnik w nazwie szkicu | nazwa bez `-` albo `uruchom-szkic.sh` |
| szkic nie startuje, nazwa pliku inna niż katalogu | wymóg struktury szkicu | `szkic/szkic.pde` |
| plik obrazu nie powstaje, „could not load” | zasób spoza katalogu szkicu | kopiuj do `data/` szkicu |
| ostrzeżenia `java.util.prefs`, „Could not lock User prefs” | dom zamknięty do zapisu | nieszkodliwe; o sukcesie świadczy plik |
| PDF uszkodzony | brak `dispose()` przed zakończeniem | `dispose()` renderera PDF przed `exit()` |

Druk: zawsze PDF wektorowy, potem spady (`pdfcpu`) i konwersja do CMYK z profilem drukarni (`gs`).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/uruchom-szkic.sh](scripts/uruchom-szkic.sh) | zawsze, gdy masz pojedynczy plik `.pde` i chcesz wyniki w wybranym katalogu bez pułapek nazwy |
| [assets/plakat.pde](assets/plakat.pde) | wzór plakatu generatywnego z ziarnem z argumentu, zapis PNG i PDF jednym przebiegiem |
| [assets/klatki.pde](assets/klatki.pde) | wzór animacji programowej zapisującej numerowane klatki PNG |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `processing-java` · danaco-id-0594 · plik `SKILL.md`
