---
skill: vpype-vsketch
danaco-id: danaco-id-0623
program: vpype-vsketch
plik: references/optymalizacja-trasy.md
temat: "Optymalizacja trasy pisaka: pomiary i szacowanie czasu plotowania"
---

# Optymalizacja trasy pisaka: pomiary i szacowanie czasu plotowania

## Kiedy czytać ten plik

Czytaj go, gdy decydujesz, jak mocno optymalizować plik przed ploterem, gdy chcesz oszacować czas rysowania albo sprawdzić, czy plik nie wychodzi poza stronę. Brak plotera na serwerze sprawia,
że `stat` jest jedyną weryfikacją dostępną zdalnie.

## Pomiar

Szkic testowy: 600 krótkich kresek w losowej kolejności (`vpype-vsketch -s 0 random -n 600 -a 18cm 26cm layout a4`), długość rysowania 259 298 px (około 68,6 m):

| Wariant | Przejazdy pen-up | Uwaga |
|---|---|---|
| bez optymalizacji | 263 350 px (około 69,7 m) | pisak jeździ prawie tyle, ile rysuje |
| `linesort` | 12 125 px (około 3,2 m), minus 95,4% | obowiązkowe przed każdym plotowaniem |
| `linesort --two-opt` | 9 392 px (około 2,5 m), kolejne minus 22,5% | ułamek sekundy kosztu, zawsze dodawaj |
| `linemerge` | bez zmiany | pomaga dopiero przy liniach stykających się końcami (siatki, kontury z odcinków) |

Wniosek: przejazdy „w powietrzu” bez sortowania potrafią trwać wielokrotnie dłużej niż samo rysowanie. `scripts/przygotuj-do-plotera.sh` robi cały łańcuch i podaje przejazdy przed i po.

## Szacowanie czasu plotowania

`czas = długość / prędkość_rysowania + pen-up / prędkość_przejazdu + liczba_ścieżek × czas_podnoszenia`, gdzie 1 px = 0,2646 mm, a prędkości bierze się z dokumentacji plotera. Im większy udział
pen-up w sumie, tym więcej „powietrza” ploter przejeżdża bez rysowania.

## Kontrola granic strony

`vpype-vsketch read wynik.svg stat` wypisuje `Bounds: (xmin, ymin, xmax, ymax)` w px; po `layout --fit-to-margins 5mm a4` granice mieszczą się w 793,7 × 1122,5 px (A4) z zadanym marginesem
(21 px od lewej i 19 px od góry przy 5 mm). Nie wysyłaj na ploter pliku, którego granice wychodzą poza stronę.

## Dobór tolerancji

`linesimplify -t 0.02mm` nie zmienia widocznego kształtu przy pisaku 0,3 mm; większa tolerancja (0,1 mm) skraca gęste wzory z setek tysięcy segmentów, ale zaokrągla drobne detale.
Wielokolorowe rysunki sortuj per warstwa: `forlayer linesort end`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vpype-vsketch` · danaco-id-0623 · plik `references/optymalizacja-trasy.md`
