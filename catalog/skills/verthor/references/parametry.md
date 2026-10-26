---
skill: verthor
danaco-id: danaco-id-1174
program: verthor
plik: references/parametry.md
temat: "Presety i opcje verthor z domyślnymi wartościami, dostrajanie wykrywania, ruchu kadru i przełączania obiektów"
---

# Parametry verthor

## Kiedy czytać ten plik

Czytaj, gdy kadr ucieka od bohatera, skacze między osobami, pływa albo ucina głowy, oraz gdy materiał wymaga innego presetu.

## Presety (wartości z kodu programu)

| Preset | Klasy | Zbliżenie min–max | Maks. krok kadru x / y (px na klatkę) |
|---|---|---|---|
| `talking_head` (domyślny) | person | 1,05–1,85 | 7 / 5 |
| `sports` | person, car, bicycle, motorcycle | 1,00–1,35 | 12 / 8 |
| `pets` | dog, cat, person | 1,00–1,55 | 10 / 7 |
| `cars` | car, truck, bus, motorcycle, person | 1,00–1,30 | 11 / 7 |

## Opcje i wartości domyślne

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--conf` | 0,30 | próg pewności wykrycia |
| `--classes` | z presetu | własne klasy COCO, np. `person dog` |
| `--output-width`, `--output-height` | 1080, 1920 | rozmiar wyniku (4:5 to 1080×1350, 1:1 to 1080×1080) |
| `--min-zoom`, `--max-zoom` | z presetu | granice zbliżenia (1,0 to pełna wysokość kadru) |
| `--max-step-x`, `--max-step-y` | z presetu | maksymalny ruch kadru na klatkę; mniejszy to spokojniejszy kadr |
| `--motion-response`, `--motion-damping` | 0,12 / 0,82 | szybkość reakcji i tłumienie ruchu |
| `--zoom-response`, `--zoom-damping` | 0,08 / 0,85 | to samo dla zbliżenia |
| `--zoom-alpha`, `--target-alpha` | 0,035 / 0,12 | wygładzanie wykładnicze |
| `--max-missed-frames` | 40 | ile klatek trzymać kadr po zgubieniu obiektu |
| `--min-subject-hold-frames` | 12 | minimalny czas na jednym obiekcie przed przełączeniem |
| `--switch-score-threshold` | 1,20 | o ile lepszy musi być nowy kandydat |
| `--lock-first-subject` | wył. | trzymaj pierwszy wykryty obiekt |
| `--two-person-framing`, `--two-person-threshold` | wył. / 0,78 | kadr obejmujący dwie osoby, gdy są blisko |
| `--scene-threshold`, `--min-scene-len` | 3,0 / 15 | czułość cięć scen i minimalna długość sceny w klatkach |
| `--saliency-model` | handcrafted | mapa uwagi; `deepgazemr` jest wielokrotnie wolniejszy |
| `--post-restore` | wył. | lekkie wyostrzenie i odszumienie przy kodowaniu |
| `--crf`, `--preset-ffmpeg`, `--audio-bitrate` | 18, medium, 192k | kodowanie wyniku |
| `--save-debug-preview`, `--debug-path` | wył. | film diagnostyczny: ramki kandydatów i okno kadru |

## Dostrajanie

| Problem | Zmiana |
|---|---|
| kadr między osobami, `tracked_id=None` w podglądzie | `--conf 0.15–0.25` |
| skoki na plakat lub telewizor z ludźmi | wyższy `--conf`, `--lock-first-subject` |
| kadr skacze między osobami | `--min-subject-hold-frames 25 --switch-score-threshold 1.5` albo `--lock-first-subject` |
| kadr pływa | `--max-step-x 4 --max-step-y 3 --motion-response 0.08 --motion-damping 0.9` |
| gubi mówcę przy szybkim ruchu | `--max-step-x 9 --max-zoom 1.5` |
| ucięte głowy przy zbliżeniu | `--max-zoom 1.4` |
| dwie osoby blisko siebie | `--two-person-framing` |
| mały bohater w szerokim planie | `--max-zoom 1.8` |

## Materiał a ustawienia startowe

| Materiał | Start |
|---|---|
| wywiad, jedna osoba, kamera statyczna | stały kadr `ffmpeg`; śledzenie z `--lock-first-subject` tylko gdy osoba się rusza |
| rozmowa dwóch osób | `--two-person-framing` albo dzielony ekran, gdy siedzą daleko |
| prelegent chodzi po scenie | `talking_head --max-step-x 9 --max-zoom 1.5` |
| sport, taniec | `sports`, `--classes person` i wyższy `--switch-score-threshold` |
| zwierzęta | `pets` |
| samochody | `cars`, wyższy `--conf` |
| ekran, slajdy | `rozmyte-tlo.sh`, nie śledzenie |

## Podgląd diagnostyczny

`--save-debug-preview --debug-path debug.mp4` zapisuje film diagnostyczny w rozmiarze wyniku z numerem klatki i sceny, `tracked_id`, klasą śledzonego
obiektu, zbliżeniem, ramką kandydata (zielona) i oknem kadru (żółta), nałożonymi na już skadrowany obraz. Wyciągnij 3–5 klatek
(`ffmpeg -ss 3 -i debug.mp4 -frames:v 1 -vf scale=480:-1 dbg.png`) i obejrzyj narzędziem Read: czy kadr trzyma właściwą osobę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `verthor` · danaco-id-1174 · plik `references/parametry.md`
