---
skill: verthor
danaco-id: danaco-id-1174
program: verthor
plik: references/diagnoza.md
temat: "Diagnoza verthor: objaw, przyczyna, naprawa i lista kontrolna przed oddaniem rolki"
---

# Diagnoza

## Kiedy czytać ten plik

Czytaj, gdy `rolka.sh` zwraca `sledzenie-slabe`, kadr zachowuje się nieprawidłowo albo praca trwa zbyt długo.

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `sledzenie-slabe`, mało klatek z obiektem | za wysoki próg wykrywania | `--conf 0.15–0.25` |
| kadr skacze między osobami | zbyt łatwe przełączanie | `--min-subject-hold-frames 25 --switch-score-threshold 1.5`, `--lock-first-subject` |
| kadr pływa | szybka reakcja | mniejszy `--max-step-x`, większe `--motion-damping` |
| skacze na plakat lub telewizor | fałszywe wykrycia | wyższy `--conf`, `--lock-first-subject` |
| ucięte głowy | zbyt duże zbliżenie | `--max-zoom 1.4` |
| tekst lub slajd ucięty | to nie materiał do śledzenia | `rozmyte-tlo.sh` |
| praca trwa godzinami | długi lub 4K materiał | wycięcie fragmentów, `scale=-2:1080` |
| wynik zawsze 1080×1920 | domyślny rozmiar | `--output-width`, `--output-height` |
| `yuvj420p` w wyniku kontroli | źródło w pełnym zakresie | `scale=out_range=tv,format=yuv420p` |
| napisy zasłonięte przez przyciski | za nisko | `MarginV` 60–120 |
| skoki głośności na złączeniach | normalizacja klipów osobno | jedna normalizacja po sklejeniu |
| komunikaty TensorFlow Lite i MediaPipe | biblioteki pomocnicze | pomiń; `--log-level WARNING` |

## Lista kontrolna

Przed: materiał nadaje się do śledzenia (bohater ruchomy), fragmenty wybrane, `--conf` dobrany.
Po: `rolka.sh` zwraca `sledzenie-ok`; podgląd diagnostyczny i 3–5 klatek wyniku obejrzane narzędziem Read (osoba w kadrze, oczy w górnej
jednej trzeciej); `kontrola-rolki.sh` zwraca `rolka-ok`; napisy wysoko, głośność −14 LUFS, okładka `ffmpeg -ss 1.5 -frames:v 1`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `verthor` · danaco-id-1174 · plik `references/diagnoza.md`
