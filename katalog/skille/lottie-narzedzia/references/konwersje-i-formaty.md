# Konwersje i formaty – `lottie-convert` (python-lottie 0.7.2)

Sprawdzone na serwerze (wcześniejsze próby 30-klatkowej animacji 200×200 i ponownie 01–02.10.2026
na logo „Brzoza” 406×104, 96 klatek @ 60 fps).

## Formaty

| Format | Rozszerzenie | Czym jest | Kiedy |
|---|---|---|---|
| Lottie JSON | `.json` | animacja wektorowa (Bodymovin) | strona (lottie-web), aplikacje (lottie-android/ios) |
| dotLottie | `.lottie` | ZIP (method=store) z JSON + manifest (+ obrazy, motywy) | kilka animacji/motywów w jednym pliku; dotlottie-web |
| TGS | `.tgs` | Lottie JSON w gzip, ograniczony podzbiór | naklejki Telegram (`scripts/naklejka-tgs.py`) |
| GIF / WebP | | raster animowany | poczta, komunikatory, podgląd |
| MP4 / WebM / MOV | | wideo | social, montaż (`scripts/lottie-do-wideo.py`) |
| SVG | | statyczna klatka | miniatura, druk |

## Polecenia

```bash
lottie-convert anim.json anim.gif                   # podgląd (GIF 126 kB dla logo 1,6 s – 25× więcej niż JSON w gzip)
lottie-convert anim.json klatka.png --frame 48      # jedna klatka (0,4 s)
lottie-convert anim.json anim.lottie                # dotLottie (22 808 B z 32 666 B JSON)
lottie-convert anim.json anim.tgs                   # TGS (BEZ dopasowania do 512×512 – użyj naklejka-tgs.py)
lottie-convert anim.json anim.webp                  # WebP animowany
lottie-convert logo.svg logo.json                   # SVG → statyczna Lottie (grupy zachowują id z SVG)
lottie-convert anim.json duzy.gif --width 400 --height 400   # skalowanie na etapie renderu (ostre)
lottie-convert anim.json min.json --optimize 2      # optymalizacja struktury
```
Opcje: `-if/--input-format`, `--output-format`, `--frame`, `--width/--height`, `--fps`,
`--optimize {0,1,2}`, `--pretty`, `--gif-skip-frames`, `--webp-lossless/--webp-quality`,
`--dotlottie-author`, `--bmp-mode`. Formaty wejścia: lottie svg sif tnz aep aepx dotlottie kra bmp py.

## Pułapki (sprawdzone)

| Pułapka | Skutek | Zamiast |
|---|---|---|
| `lottie-convert anim.json anim.mp4` | kodek **mpeg4 (MPEG-4 part 2)** – przeglądarki go nie odtworzą; 97 klatek zamiast 96 (renderuje też klatkę `op`) | `scripts/lottie-do-wideo.py` (H.264 + VP9 z alfą + ProRes 4444) |
| `--svg-animated` | `NameError: name 'glaxnimate' is not defined` – brak modułu w środowisku | statyczny SVG działa; animowany SVG – aplikacja `glaxnimate` |
| `--optimize 2 --pretty` razem | plik większy (2572 B z 479 B) | `--pretty` tylko do czytania; do wagi `scripts/kontrola-lottie.py --zaokraglij 2` (−45% na logo, RMSE 0,14%) |
| `--width 512 --height 512` dla nie-kwadratu | płótno 512×512, ale animacja w lewym górnym rogu przy krawędzi | `scripts/naklejka-tgs.py` (wyśrodkowanie, margines) |
| plik z warstwą tekstową → PNG | `AttributeError: 'TextDocument' object has no attribute 'color'` | render przez przeglądarkę: `anim-klatki` |
| nieznane rozszerzenie wyjścia | `Unknown exporter` | podaj `--output-format` |
| ostrzeżenia OpenCV/FFmpeg przy MP4 | nieszkodliwe | oceniaj plik (`ffprobe`), nie stderr |

## Wierność renderu

python-lottie (cairo) vs odtwarzacz webowy (`anim-klatki`, Chromium + runtime web): na logo
w klatkach statycznych RMSE 0,34–0,42% (zgodne); w fazie szybkiej zmiany krycia (styl
„rysowanie”, klatka 72) 2,8–5,4% – różnica o ułamek klatki w interpolacji. Porównuj w klatkach,
w których nic się szybko nie zmienia; ostateczny odbiór – zawsze w odtwarzaczu docelowym.

## Mapa narzędzi Lottie na serwerze

| Zadanie | Program |
|---|---|
| konwersja, budowa kodem, audyt | `lottie-convert`, `python-lottie`, skrypty tego pakietu |
| wiele animacji → jeden `.lottie` | `lottie-pakuj` (skill `biblioteki-dodatki-web`) |
| klatki z prawdziwego odtwarzacza (Lottie, dotLottie, Rive) | `anim-klatki plik.json -o kat -r 512x512 -t 0,0.5,1.2 --tlo '#FFFFFF'` |
| edycja wizualna, Lottie ↔ Rive/SVG animowany | `glaxnimate` (osobny skill) |
| odtwarzacze do strony | `lottie-web` 5.13.0 i `@lottiefiles/dotlottie-web` 0.80.0 w `/danaco-nexus/danaco-programs/zasoby/web-biblioteki/inne/node_modules/.pnpm/` |
| gotowe animacje (MIT/Apache) | `/danaco-nexus/danaco-programs/zasoby/motion/lottie/` (348 plików) |
