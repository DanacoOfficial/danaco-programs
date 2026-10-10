---
name: drawio
description: "Eksportuje diagramy draw.io (diagrams.net 31.4.5, Electron bez okna) do PNG, SVG, PDF, XML i HTML — także pliki Mermaid i CSV — i sam układa diagram (--layout verticalFlow, drzewa, ELK); skrypt paczki generuje edytowalny plik .drawio z listy węzłów i krawędzi bez liczenia współrzędnych. Używaj zawsze, gdy klient ma pliki .drawio do eksportu, diagram procesu lub architektury ma być potem edytowany w draw.io, Confluence albo VS Code, trzeba wyeksportować wszystkie strony do PDF albo zamienić Mermaid na edytowalny draw.io — także gdy użytkownik mówi tylko „diagram”. Diagram tylko do obejrzenia z tekstu: d2, mmdc, dot; szkic odręczny: excalidraw-eksport."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie przez xvfb-run -a z --no-sandbox; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0547
  program: drawio
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "31.4.5"
---

# drawio — eksport, automatyczny układ i generowanie diagramów draw.io

Format `.drawio` to XML mxGraph, który klient otworzy w diagrams.net, Confluence albo VS Code.
draw.io desktop renderuje go wiernie i bez okna; potrafi też sam rozmieścić kształty, więc agent
nie musi liczyć współrzędnych.

## Kiedy draw.io, a kiedy coś innego

| Sytuacja | Wybór |
|---|---|
| pliki `.drawio` od klienta do PNG, SVG, PDF | **drawio** |
| diagram ma być potem edytowany ręcznie w draw.io | **drawio**: `scripts/generuj-drawio.py` + `--layout` |
| Mermaid od modelu, a klient chce edytować | **drawio** (`-x … plik.mmd`) |
| diagram tylko do obejrzenia, opis tekstem | `d2`, `mmdc`, `dot`, `plantuml` |
| setki węzłów | `dot` (Graphviz) |
| szkic w stylu odręcznym | `excalidraw-mcp`, `excalidraw-eksport` |

## Uruchamianie

`timeout 60 xvfb-run -a drawio --no-sandbox -x -f FORMAT [opcje] -o WYJŚCIE WEJŚCIE`

- `xvfb-run -a` zawsze (Electron potrzebuje serwera X; `-a` daje każdemu wywołaniu własny ekran),
  `--no-sandbox` zawsze, `timeout`, bo Electron pod Xvfb potrafi się nie zakończyć.
- Sukces to wiersz `WEJŚCIE -> WYJŚCIE`; ostrzeżenia Fontconfig, dbus i GPU na stderr są nieszkodliwe.
- Czas: 0,5–6 s zależnie od obciążenia serwera.

## Opcje (`--help` 31.4.5)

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

## Przepisy

### 1. Diagram procesu z listy węzłów, ułożony automatycznie

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-drawio.py" "$SKILL_DIR/assets/proces.json" > proces.drawio
timeout 90 xvfb-run -a drawio --no-sandbox -x -f png -s 2 --layout verticalFlow -b 10 -o proces.png proces.drawio 2>&1 | grep -- '->'
magick identify -format '%h\n' proces.png
# oczekiwane: proces.drawio -> proces.png
# oczekiwane: 1063
```

Węzły mają współrzędne (0,0); bez `--layout` wszystkie kształty leżą na sobie (PNG ok. 435×219).
Układy: `verticalFlow` — procesy i decyzje; `horizontalFlow` — potoki na slajd 16:9;
`verticalTree`, `horizontalTree` — hierarchie; `radialTree` — mapy myśli; `organic` — sieci;
ELK `[{"layout":"elkLayered","config":{"elk.direction":"DOWN"}}]` — wiele połączeń. Obejrzyj PNG.

### 2. Plik do edycji z zapisanym układem i pułapka rozszerzenia

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-drawio.py" "$SKILL_DIR/assets/proces.json" > proces.drawio
timeout 90 xvfb-run -a drawio --no-sandbox -x -f xml -u --layout verticalFlow -o ulozony.xml proces.drawio > /dev/null 2>&1
mv ulozony.xml ulozony.drawio
grep -c 'x="[1-9]' ulozony.drawio | awk '{print ($1 > 3) ? "współrzędne policzone" : "brak układu"}'
timeout 90 xvfb-run -a drawio --no-sandbox -x -o zly.drawio proces.drawio > /dev/null 2>&1
head -c 4 zly.drawio; echo
# oczekiwane: współrzędne policzone
# oczekiwane: %PDF
```

`--layout` działa tylko przy eksporcie — plik z układem dla klienta to eksport `-f xml -u` ze zmienionym
rozszerzeniem. `-o x.drawio` bez `-f` zapisuje **PDF** z rozszerzeniem `.drawio`.

### 3. SVG przenośny i błędny plik

```bash przepis
python3 "$SKILL_DIR/scripts/generuj-drawio.py" "$SKILL_DIR/assets/proces.json" > proces.drawio
timeout 90 xvfb-run -a drawio --no-sandbox -x -f svg --layout verticalFlow -o proces.svg proces.drawio > /dev/null 2>&1
echo "foreignObject: $(grep -c '<foreignObject' proces.svg || true)"
echo '<mxfile>zepsuty' > zly.drawio
timeout 90 xvfb-run -a drawio --no-sandbox -x -f png -o zly.png zly.drawio 2>&1 | grep -o 'Export failed' || true
test -e zly.png || echo "plik nie powstał"
# oczekiwane: foreignObject: 0
# oczekiwane: Export failed
# oczekiwane: plik nie powstał
```

Generator domyślnie pisze etykiety `html=0` — SVG bez `<foreignObject>` renderuje się poprawnie także
w rsvg, Inkscape i WeasyPrint (sekcja niżej).

## Przenośność SVG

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

## Kryteria dobrego diagramu

1. **Jeden kierunek czytania**, decyzje z jednoznacznymi etykietami gałęzi („tak/nie”, nie puste).
2. **Kształty niosą znaczenie**: owal = początek/koniec, romb = decyzja, prostokąt = czynność; bez
   ozdobnych kształtów bez znaczenia.
3. **Najwyżej 3–4 kolory wypełnień** z legendą znaczeń; tekst #111827 na jasnym wypełnieniu
   (sprawdź `apca-kontrast`).
4. **Tekst ≥ 12 pt w skali 1** (po `-s 2` czytelny na slajdzie); etykiety krawędzi z
   `labelBackgroundColor`, żeby linia ich nie przecinała.
5. **≤ 15–20 węzłów na stronę** — więcej: podziel na strony (`<diagram>` w jednym pliku) albo warstwy.
6. **Krawędzie ortogonalne** (`edgeStyle=orthogonalEdgeStyle`) bez krzyżowań; po `--layout` obejrzyj wynik.
7. **Rozdzielczość**: slajd 1920 px szer. → `--width 1800`; druk 300 ppi przy szerokości 160 mm →
   ~1900 px (`--width 1900`) albo PDF/SVG.

## Pułapki

- `-p` liczy strony od 1; `-p 0` kończy się błędem i brakiem pliku.
- PDF bez `-a` ma tylko pierwszą stronę, bez `--crop` — format A4.
- Plik z edytora bywa skompresowany (deflate+base64 w `<diagram>`) — do odczytu skryptem najpierw `-f xml -u`.
- Ustawienia Electrona trafiają do `~/.config/draw.io`.

## Pliki paczki

- `scripts/generuj-drawio.py` — plik `.drawio` z opisu JSON (węzły z typem `start`, `proces`, `decyzja`
  i krawędzie z etykietą), bez współrzędnych; sięgnij przy każdym diagramie tworzonym przez agenta
  (`--html` daje etykiety HTML z zawijaniem).
- `assets/proces.json` — przykładowy opis procesu z decyzją (przepisy 1–3).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `drawio` · danaco-id-0547 · plik `SKILL.md`
