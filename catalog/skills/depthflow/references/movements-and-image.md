---
skill: depthflow
danaco-id: danaco-id-1128
program: depthflow
plik: references/movements-and-image.md
temat: "Parametry ruchów, siła, pętle, dodatki state z zakresami, enkodery i jakość dostawy DepthFlow"
---

# Ruchy, obraz i dostawa

## Kiedy czytać ten plik

Czytaj, gdy gotowe ruchy nie wystarczają: potrzebna jest winieta, rozmycie tła, własna prędkość, inny kodek albo
pionowy format, a także gdy wynik trzeba dostarczyć w konkretnej jakości.

## Jak działa `scripts/ruch-paralaksy.py`

Skrypt dziedziczy po `DepthScene` i w metodzie `update` ustawia stan kamery: `offset` (przesunięcie), `isometric`
(równoległość promieni), `steady` i `focus` (punkt obrotu), `zoom`, `height` (siła paralaksy). `self.cycle`
biegnie od 0 do 2π przez cały czas filmu, więc ruchy sinusoidalne zapętlają się bez szwu; `self.tau` biegnie od 0 do 1
i napędza ruchy jednokierunkowe. Wiersz poleceń po ruchu i sile trafia do `DepthScene.cli` bez zmian, więc działają
wszystkie podpolecenia `depthflow`: `input`, `state`, enkoder (`h264`, `h265`, `av1-svt`), `main`.

## Dodatki obrazu (`state`) z zakresami

Wpisz przed `main`. Zakresy są sprawdzane przez walidator; wartość spoza zakresu przerywa pracę bez pliku.

| Opcja | Zakres | Działanie |
|---|---|---|
| `--vignette.intensity` | 0–1 | ściemnienie krawędzi |
| `--blur.intensity` | 0–2 | rozmycie według głębi (jak obiektyw); `--blur.start` 0–1 wskazuje, od jakiej głębi |
| `--lens.intensity` | 0–2 | rozmycie krawędzi kadru |
| `--color.saturation`, `--color.contrast`, `--color.brightness` | 0–200 | 100 = bez zmiany |
| `--color.sepia` | 0–100 | ton sepii |
| `--inpaint.limit` | od 0 | wypełnianie stromych krawędzi (heurystyka) |

Przykład: `… input -i foto.jpg -d glebia.png state --vignette.intensity 0.3 --blur.intensity 1 --blur.start 0.6 main -o ruch.mp4`.
Rozmycie `--blur` jest najwolniejsze: 320×320 spada z ok. 80 do ok. 28 kl./s.
Ruchy ustawiają własne `isometric`, `steady`, `focus`, `zoom` i `height`; te opcje w `state` zostaną nadpisane.

## Enkodery i jakość dostawy

| Cel | Wiersz przed `main` |
|---|---|
| uniwersalny MP4 na stronę | `h264 --crf 20` (domyślny to `--preset slow`); do podglądu `--preset veryfast` |
| mniejszy plik | `h265 --crf 26` albo `av1-svt --crf 35 --preset 8` |
| tło strony | `h264 --crf 28 --preset veryfast`, 960×540, 10 s, `-f 30` |

Sprawdzone przy 480×480, 2 s: `h264 --crf 28 --preset veryfast` 37 kB, `h265 --crf 26` 66 kB, `av1-svt --crf 35 --preset 8` 77 kB.
Wszystkie dały `yuv420p`, czyli odtwarzalny w przeglądarkach i telefonach format pikseli. Dźwięku nie ma.

## Czas

320×320: 80–250 kl./s (bez rozmycia); 1920×1080 kilka razy wolniej niż czas rzeczywisty, więc film 6 s w HD to
kilkanaście sekund do minut. Próbuj na 2 s w 320 px, potem render docelowy z `nice -n 10 timeout`. Opcja `--raw`
pomija wygładzanie krawędzi na GPU i przyspiesza CPU; do dostawy zostaw domyślne, `--ssaa 1.5` poprawia krawędzie
kosztem czasu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depthflow` · danaco-id-1128 · plik `references/movements-and-image.md`
