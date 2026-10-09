---
name: drawio
description: "draw.io (diagrams.net) 31 w trybie wiersza poleceń — eksportuje pliki `.drawio` (diagramy procesów, architektury, UML, mapy myśli), a także Mermaid (.mmd) i CSV, do SVG, PNG, PDF, XML i HTML bez otwierania okna; umie sam ułożyć diagram (`--layout verticalFlow`, ELK). Sięgaj po ten skill, gdy trzeba wyeksportować/wyrenderować diagram `.drawio` do obrazu albo PDF (dokumentacja, prezentacja, strona), przekonwertować wsadowo katalog diagramów, wygenerować edytowalny diagram draw.io z listy węzłów i krawędzi (skrypt + automatyczny układ) albo zamienić Mermaid na edytowalny plik draw.io. Na serwerze wymaga `xvfb-run -a` i `--no-sandbox`. Do diagramów pisanych od razu jako tekst bez potrzeby edycji w draw.io prostsze są `d2`/`mmdc`/`plantuml`/`dot`."
---

# drawio — eksport, automatyczny układ i generowanie diagramów draw.io

## 1. Kiedy draw.io, a kiedy coś innego

| Sytuacja | Wybór | Dlaczego |
|---|---|---|
| klient/zespół ma pliki `.drawio` i trzeba je wyeksportować | **drawio** | jedyny wierny renderer formatu |
| diagram ma potem być **edytowany ręcznie** w draw.io (Confluence, diagrams.net, VS Code) | **drawio**: generuj `.drawio` skryptem + `--layout` | wynik to zwykły, edytowalny plik |
| Mermaid od modelu, a klient chce edytować | **drawio** (`-x … plik.mmd`) | konwersja do edytowalnych kształtów |
| diagram tylko do obejrzenia, opis tekstem, automatyczny układ | `d2`, `mmdc`, `dot`, `plantuml` | szybciej, tekst w repozytorium |
| duże grafy (setki węzłów) | `dot` (Graphviz) | lepsze algorytmy układu dużych grafów |

Wersja: **draw.io 31.4.5** (`xvfb-run -a drawio --no-sandbox --version`, sprawdzone 02.10.2026).

## 2. Uruchamianie

```bash
xvfb-run -a drawio --no-sandbox -x -f FORMAT [opcje] -o WYJŚCIE WEJŚCIE
```
- `xvfb-run -a` — obowiązkowe zawsze (Electron potrzebuje serwera X; bez niego proces pada z
  „Missing X server or $DISPLAY”). `-a` daje każdemu wywołaniu własny ekran — bezpieczne równolegle.
- `--no-sandbox` — obowiązkowe (piaskownica Chromium nie ma uprawnień).
- Owijaj w `timeout 60` — Electron pod Xvfb potrafi się nie zakończyć.
- Szum na stderr do zignorowania: `Fontconfig warning…`, `ERROR:gpu/ipc/client/command_buffer_proxy_impl.cc…
  kTransientFailure` (brak GPU; eksport i tak się udaje).
- Czas: 0,4–0,6 s SVG/PDF, 1,4–1,9 s PNG `-s 2` z `--layout`. Lekki proces.

## 3. Opcje — stan faktyczny z `--help` 31.4.5 (sprawdzone 02.10.2026)

| Opcja | Działanie | Uwaga |
|---|---|---|
| `-x` | eksport | wejście: `.drawio`, `.vsdx`, `.csv`, `.mmd`/`.mermaid` |
| `-f` | `pdf`, `png`, `jpg`, `svg`, `xml`, `html` | rozszerzenie `-o` ma pierwszeństwo; nieznany format (np. `-o x.drawio`) → **cicho PDF** |
| `--layout NAZWA\|JSON` | **automatyczny układ** przed eksportem: `verticalFlow`, `horizontalFlow`, `verticalTree`, `horizontalTree`, `radialTree`, `organic` albo JSON np. `[{"layout":"elkLayered","config":{"elk.direction":"RIGHT"}}]` | sprawdzone niżej |
| `-p N` | strona **od 1** (nie od 0) | `-p 0` → błąd X i brak pliku |
| `-a` | wszystkie strony (PDF, HTML) | bez `-a` PDF ma tylko 1. stronę |
| `--crop` | przycina **PDF** do diagramu | bez niej PDF ma stronę A4 |
| `--size diagram\|page` | PNG/JPG/SVG: domyślnie `diagram` (przycięte do treści) | `page` = cała strona |
| `-s N`, `--width`, `--height` | skala / dopasowanie do szerokości/wysokości | do rastrów |
| `-b N` | margines w px przed skalowaniem | |
| `-t` | przezroczyste tło (PNG i SVG) | sprawdzone: `srgba` |
| `--theme dark\|light\|auto` | motyw | `dark`: tło PNG #121212 |
| `-e` | osadza źródło diagramu w PNG/SVG/PDF (da się otworzyć do edycji) | |
| `--embed-svg-fonts false` | SVG bez osadzonych krojów | 91 KB → 13 KB w próbie |
| `-u` | nieskompresowany XML (`-f xml`) | do odczytu skryptem |
| `-r` | rekurencyjnie dla katalogu | |
| `-l 0,1` | tylko wybrane warstwy | warianty diagramu z jednego pliku |

## 4. Generowanie diagramu skryptem + automatyczny układ (sprawdzone 02.10.2026)

Format `.drawio` to XML mxGraph. Najtrudniejsze w ręcznym pisaniu są współrzędne — **nie licz ich**:
zapisz węzły w (0,0), a układ policzy `--layout`.

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/drawio/references/generuj_drawio.py
cat > opis.json <<'E'
{"wezly": [["start","Zamówienie złożone","start"],["plat","Płatność OK?","decyzja"],
           ["mag","Kompletacja\nw magazynie","proces"],["wys","Wysyłka kurierem","proces"],
           ["anul","Anulowanie i zwrot","proces"],["kon","Koniec","start"]],
 "krawedzie": [["start","plat",""],["plat","mag","tak"],["plat","anul","nie"],
               ["mag","wys",""],["wys","kon",""],["anul","kon",""]]}
E
python3 $S opis.json > proces.drawio
timeout 60 xvfb-run -a drawio --no-sandbox -x -f svg --layout verticalFlow -b 10 -o proces.svg proces.drawio
timeout 60 xvfb-run -a drawio --no-sandbox -x -f png -s 2 --layout verticalFlow -b 10 -o proces.png proces.drawio
```
Wynik: czytelny schemat z gałęziami „tak/nie”, PNG 815×1063 px. Bez `--layout` ten sam plik daje
435×219 px — wszystkie kształty nałożone na siebie (sprawdzone).

Wybór układu:
- **`verticalFlow`** — procesy, przepływy decyzji (czytanie z góry na dół); domyślny wybór.
- **`horizontalFlow`** — potoki danych, etapy (w próbie 1947×335 px — dobre na slajd 16:9, złe na A4).
- **`verticalTree`/`horizontalTree`** — hierarchie (organigram, struktura serwisu); graf musi być drzewem.
- **`radialTree`** — mapy myśli.
- **`organic`** — sieci bez kierunku (zależności); wynik mniej przewidywalny.
- **ELK** (`[{"layout":"elkLayered","config":{"elk.direction":"DOWN"}}]`) — warstwowy z lepszym
  prowadzeniem krawędzi przy wielu połączeniach.

**Układ nie zapisuje się w źródle** — `--layout` działa przy eksporcie. Gdy klient ma dostać plik do
edycji z już ułożonymi kształtami, eksportuj do XML i zmień rozszerzenie:
```bash
timeout 60 xvfb-run -a drawio --no-sandbox -x -f xml -u --layout verticalFlow -o ulozony.xml proces.drawio
mv ulozony.xml ulozony.drawio     # współrzędne policzone (x="57" y="102" …), plik otwiera się w edytorze
```
Uwaga: `-o ulozony.drawio` (bez `-f xml`) zapisuje **PDF** z rozszerzeniem `.drawio` — sprawdzone
(`file` → `PDF document`).

### Mermaid → edytowalny draw.io
```bash
timeout 60 xvfb-run -a drawio --no-sandbox -x -f xml -u -o diagram.xml diagram.mmd && mv diagram.xml diagram.drawio
timeout 60 xvfb-run -a drawio --no-sandbox -x -f png -s 2 -o diagram.png diagram.mmd
```
Sprawdzone: flowchart z 4 węzłami → XML z 16 elementami `mxCell` i policzonymi współrzędnymi,
PNG 543×715.
`--mermaid-image true` wstawia Mermaid jako nieedytowalny obraz.

## 5. Przenośność SVG — najważniejsza pułapka (zmierzone 02.10.2026)

Etykiety z `html=1` (domyślne w draw.io i we wszystkim, co rysuje się w edytorze) trafiają do SVG jako
`<foreignObject>` z HTML, z zapasowym `<text>` w `<switch>`. Przeglądarka pokaże je dobrze, ale
**rsvg-convert, Inkscape, WeasyPrint, edytory biurowe** pokażą tekst zapasowy (inny krój, bez zawijania)
plus dopisek „Text is not SVG - cannot display” u dołu rysunku.

| Styl etykiet | `<foreignObject>` | `<text>` | Rozmiar SVG | rsvg |
|---|---|---|---|---|
| `html=1;whiteSpace=wrap;` | 8 | 1 | 90 838 B (osadzone kroje) | tekst zapasowy + ostrzeżenie |
| `html=0;whiteSpace=wrap;` | 6 | 3 | 84 894 B | nadal foreignObject |
| `html=0;` bez `whiteSpace=wrap` | **0** | 8 | **7 314 B** | poprawnie |

Decyzja:
- SVG do przeglądarki/strony → można `html=1`; dodaj `--embed-svg-fonts false`, jeśli strona ma własny krój.
- SVG do PDF/druku/Inkscape/dokumentu → **`html=0` bez `whiteSpace=wrap`**, łamanie wierszy jawne
  (`&#xa;` w `value`; generator zamienia `\n`). Albo eksportuj od razu **PDF** (kroje osadzone jako
  podzbiór, w próbie `Arimo`, sprawdzone `pdffonts`).
- Sprawdzenie: `/usr/bin/grep -c '<foreignObject' diagram.svg` → 0 dla SVG przenośnego.

## 6. Kryteria dobrego diagramu

1. **Jeden kierunek czytania**, decyzje z jednoznacznymi etykietami gałęzi („tak/nie”, nie puste).
2. **Kształty niosą znaczenie**: owal = początek/koniec, romb = decyzja, prostokąt = czynność; bez
   ozdobnych kształtów bez znaczenia.
3. **Najwyżej 3–4 kolory wypełnień** z legendą znaczeń; tekst #111827 na jasnym wypełnieniu
   (kontrast ≥ 4,5:1 — sprawdź `apca`/skill `narzedzia-koloru-i-tekstur`).
4. **Tekst ≥ 12 pt w skali 1** (po `-s 2` czytelny na slajdzie); etykiety krawędzi z
   `labelBackgroundColor`, żeby linia ich nie przecinała.
5. **≤ 15–20 węzłów na stronę** — więcej: podziel na strony (`<diagram>` w jednym pliku) albo warstwy.
6. **Krawędzie ortogonalne** (`edgeStyle=orthogonalEdgeStyle`) bez krzyżowań; po `--layout` obejrzyj wynik.
7. **Rozdzielczość**: slajd 1920 px szer. → `--width 1800`; druk 300 ppi przy szerokości 160 mm →
   ~1900 px (`--width 1900`) albo PDF/SVG.

## 7. Przepisy eksportu

```bash
X="timeout 60 xvfb-run -a drawio --no-sandbox -x"
$X -f svg -o d.svg d.drawio                       # strona WWW (0,4–0,6 s)
$X -f png -s 2 -b 20 -o d.png d.drawio            # prezentacja; -b margines
$X -f png -s 2 -t -o d_alfa.png d.drawio          # na kolorowe tło
$X -f png -s 2 --theme dark -o d_ciemny.png d.drawio
$X -f pdf -a --crop -o d.pdf d.drawio             # wszystkie strony, przycięte do treści
$X -f png -p 2 -s 2 -o strona2.png d.drawio       # druga strona (numeracja od 1)
$X -f svg -e -o d_edytowalny.svg d.drawio         # SVG z osadzonym źródłem do dalszej edycji
$X -f svg -o wsad/ wsad/                          # cały katalog (z -r rekurencyjnie)
$X -f xml -u -o d.xml d.drawio                    # rozpakowany XML (pliki z edytora bywają skompresowane)
```
Wyniki prób: PDF bez `-a` — 1 strona A4 z 2; z `-a` — 2 strony; z `-a --crop` — 2 strony
w rozmiarze diagramu. `-p 1` → strona pierwsza, `-p 2` → druga.

Plik z edytora bywa zapisany jako skompresowany ciąg (deflate+base64) w `<diagram>` — do odczytu
i modyfikacji skryptem najpierw `-f xml -u`.

## 8. Kontrola wyniku

```bash
$X -f png -s 2 -o d.png d.drawio 2>&1 | /usr/bin/grep -E "^Error|->"   # "WEJŚCIE -> WYJŚCIE" = sukces
test -s d.png && magick identify d.png                                 # plik istnieje, wymiary
/usr/bin/grep -c '<foreignObject' d.svg                                 # 0 dla SVG przenośnego
pdfinfo d.pdf | /usr/bin/grep -E "Pages|Page size"; pdffonts d.pdf      # strony, kroje osadzone (emb=yes)
```
- Uszkodzony plik: `Error: Export failed: zly.drawio`, kod wyjścia 1, pliku brak (sprawdzone). W skryptach
  i tak sprawdzaj komunikat i `test -s` — przy zawieszeniu Electrona `timeout` zwróci 124.
- `file wynik.*` — rozszerzenie nie gwarantuje formatu (patrz `-f`).
- Wymiary podejrzanie małe (np. 435×219 przy 6 węzłach) = kształty nałożone, brak `--layout`.
- Zawsze obejrzyj PNG: metryki nie wykryją nakładających się etykiet.

## 9. Łączenie z innymi programami

- Diagram „tylko do obejrzenia”: `d2`, `mmdc`, `dot`, `plantuml` (skille o tych nazwach).
- Obróbka rastra: `magick`, `oxipng`; SVG→PNG bez Electrona: `resvg`/`rsvg-convert` (tylko dla SVG
  bez `foreignObject`).
- Dokumenty: PDF z drawio → `pdfcpu`/`qpdf` (łączenie), SVG/PNG → `weasyprint`, `typst`, `quarto`.
- Kolory diagramu z tokenów marki: skill `tokeny-projektowe`.

## 10. Licencja

draw.io desktop: Apache-2.0 — użycie komercyjne bez ograniczeń. Kroje osadzane w eksporcie
(Arimo/Liberation, Helvetica→Arimo) mają licencje pozwalające na osadzanie w dokumentach.
