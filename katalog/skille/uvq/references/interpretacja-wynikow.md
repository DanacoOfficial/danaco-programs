---
skill: uvq
danaco-id: danaco-id-1262
program: uvq
plik: references/interpretacja-wynikow.md
temat: "Skala ocen UVQ 1.5 i 1.0, oceny cząstkowe, wyniki na klatkach, progi decyzji"
---

# Interpretacja wyników UVQ

Kiedy czytać ten plik: gdy liczbę z `uvq` trzeba zamienić na decyzję (publikować, kodować ponownie,
odrzucić materiał), gdy UVQ 1.5 i 1.0 dają różne obrazy jakości albo gdy ocena na klatkach ma wskazać
miejsce problemu.

## Skala

Obie wersje przewidują średnią ocenę widzów (MOS) w skali 1–5: 1 — zły, 3 — przeciętny, 5 — znakomity.
Model uczono na materiałach użytkowników YouTube, więc ocena opisuje odczucie widza, nie zgodność
z oryginałem. Wynik zależy od treści: statyczna plansza i dynamiczny sport o tej samej jakości technicznej
dostają różne liczby. **Porównuj warianty tej samej treści**, a nie filmy o różnej treści.

## Pomiary na tym serwerze (10.10.2026, 8 wątków)

| Materiał (5 s, 1280×720, `testsrc2`) | UVQ 1.5 | UVQ 1.0 (łączna) | 1.0 `compression` | 1.0 `distortion` |
|---|---|---|---|---|
| czysty, x264 CRF 18 | 3,13 | 3,73 | 3,19 | 3,36 |
| zmniejszony do 160×90, CRF 45 | 1,89 | 2,41 | 2,63 | 2,55 |
| silny szum (`noise=alls=40`) | 3,33 | 2,09 | 3,29 | 1,43 |
| ten sam czysty materiał, CRF 20 / 35 / 51 | 3,09 / 2,74 / 2,18 | — | — | — |

Wnioski:

- Spadek o **0,3–0,4** w UVQ 1.5 między wariantami tej samej treści to widoczna różnica (CRF 20 → 35).
  Różnice poniżej 0,05 są szumem pomiaru (różna liczba próbkowanych klatek daje 3,131 i 3,115).
- **UVQ 1.5 nie wykrył szumu** (wynik nawet wzrósł), a ocena cząstkowa `distortion` z UVQ 1.0 spadła
  do 1,43. Przy materiale z kamer, nagraniach przy słabym świetle i po agresywnym wyostrzaniu uruchom
  także `--model_version 1.0 --output_all_stats` i patrz na `distortion`.

## Oceny cząstkowe UVQ 1.0

| Pole | Co mierzy | Kiedy spada |
|---|---|---|
| `compression` | artefakty kodowania | bloki, rozmycie od niskiej przepływności |
| `content` | atrakcyjność i złożoność treści | treść nudna lub nieczytelna — nie jest wadą techniczną |
| `distortion` | zniekształcenia przechwytywania | szum, nieostrość, prześwietlenie, drgania |
| `compression_content_distortion` | ocena łączna (domyślna liczba UVQ 1.0) | — |

Pola mieszane (`compression_distortion` i podobne) to modele z dwiema cechami; do raportu używaj
oceny łącznej i trzech cech pojedynczych.

## Wyniki na klatkach (UVQ 1.5)

`--output_all_stats` daje `per_frame_scores` i `frame_indices` (indeksy klatek źródła, co
`fps_źródła / --fps`). Czas próbki = indeks / klatkaż źródła; liczy to `scripts/najslabsze-fragmenty.py`.

Ocena próbki uwzględnia sąsiedztwo, więc granica pogorszenia bywa przesunięta: w filmie, w którym
od 4. sekundy obraz był zdegradowany, próbki 4 s i 5 s miały 3,05, a 6 s i 7 s — 2,14 i 2,09. Traktuj
wynik na klatkach jako wskazówkę, gdzie szukać, i sprawdź miejsce zrzutem klatki
(`ffmpeg -ss <s> -i film.mp4 -frames:v 1 klatka.png`).

## Progi decyzji (praktyka)

| Sytuacja | Reguła |
|---|---|
| dobór CRF albo przepływności | najmniejszy plik, którego UVQ 1.5 nie spada więcej niż 0,1 wobec wariantu najlepszego |
| kontrola wsadu kodowania | oznacz pliki o wyniku niższym o ponad 0,3 od mediany wsadu tej samej serii |
| materiał od klienta bez oryginału | UVQ 1.5 poniżej 2,5 albo `distortion` z 1.0 poniżej 2,0 — zgłoś przed montażem |

Progi bezwzględne traktuj ostrożnie: dla innej treści dobierz je na kilku przykładach ocenionych wzrokowo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uvq` · danaco-id-1262 · plik `references/interpretacja-wynikow.md`
