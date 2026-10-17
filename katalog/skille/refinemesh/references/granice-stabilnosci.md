---
skill: refinemesh
danaco-id: danaco-id-0004
program: RefineMesh
plik: references/granice-stabilnosci.md
temat: "Rozbieg numeryczny przy dużej wadze regularyzacji, pomiary pozostałych opcji i kontrola stabilności wyniku"
---

# Granice stabilności RefineMesh i pomiary pozostałych opcji

## Kiedy czytać ten plik

Czytaj go, gdy rozważasz `--regularity-weight` powyżej 3, gdy wynik ma dziwne wymiary albo nieszczelność,
gdy dobierasz `--max-views`, `--rigidity-elasticity-ratio`, `--close-holes` lub `--export-type`, albo gdy
potrzebujesz automatycznej kontroli odrzucającej zepsuty wynik. Pomiary wykonano na zestawie próbnym
`fotogrametria-proba/openmvs` (36 zdjęć 480×360, siatka wejściowa 30 518 wierzchołków), jedna skala,
bez decymacji, `nice -n 19`, rdzenie 0–3, cztery wątki.

## Rozbieg przy dużej wadze regularyzacji

Program nie zgłasza błędu, gdy wynik jest bezużyteczny: `RefineMesh` kończy się normalnie i zapisuje siatkę
o tej samej liczbie ścian. Na zestawie próbnym:

| `--regularity-weight` | Pole powierzchni po/przed | Wynik |
|---|---|---|
| 0,2 (domyślna) | 1,02 | poprawny, szum na gładkich powierzchniach |
| 3 | 0,97 | poprawny, najczystszy |
| 4 | 3,5·10⁶ | rozbieg: średni kąt między ścianami 149,7°, odległość od wejścia rzędu 10⁴ % przekątnej |
| 5 | 3·10²¹ | rozbieg: współrzędne rzędu 10⁸ |
| 6 | 1,6·10³² | rozbieg: wierzchołków 674 po scaleniu, siatka nieszczelna |

Na tym zestawie bezpieczna granica to wartość 3; od 4 wzwyż siatka rozbiega się liczbowo. Nie zakładaj, że
większa waga daje gładszy wynik — przy innej geometrii granica może leżeć niżej, więc każdy wynik sprawdzaj kontrolą.

## Kontrola stabilności

`python-3d "$SKILL_DIR/scripts/sprawdz-stabilnosc.py" PRZED.ply PO.ply` porównuje pole powierzchni i względną
długość krawędzi (mediana krawędzi podzielona przez pierwiastek ze średniego pola ściany, więc decymacja jej
nie zmienia). Kod 0 oznacza stosunki po/przed w przedziale od 1/1,5 do 1,5 (`--prog` zmienia próg), kod 1
rozbieg, kod 2 błąd pliku. Wartości dla zestawu próbnego:

| Wariant | Pole po/przed | Względna krawędź po/przed | Wynik |
|---|---|---|---|
| wagi domyślne, bez decymacji | 1,02 | 0,999 | stabilny |
| decymacja automatyczna | 1,01 | 1,07 | stabilny |
| waga 3 | 0,974 | 1,02 | stabilny |
| waga 4 | 3,5·10⁶ | 0,129 | rozbieg |
| waga 5 | 3·10²¹ | 0,133 | rozbieg |

Kontrola wykrywa rozbieg, ale nie ocenia jakości powierzchni; ocenę szorstkości i odległości robi
`porownaj-siatki.py` i oględziny (`references/ocena-wyniku.md`).

## Pozostałe opcje

Wszystkie przebiegi: `--decimate 1 --scales 1`, waga domyślna, jeśli nie podano inaczej.

| Opcja | Ściany | Czas | Średni kąt | p99 odległości | Wniosek |
|---|---|---|---|---|---|
| bez zmian (wzorzec) | 61 334 | 14 s | 5,36° | 1,57% | punkt odniesienia |
| `--rigidity-elasticity-ratio 0.5` | 61 334 | 14 s | 5,18° | 1,59% | różnica niewielka; zostaw 0,9 |
| `--max-views 2` | 61 308 | 7 s | 4,57° | 1,61% | dwukrotnie szybciej, ścian nieco mniej; do prób |
| `--close-holes 0` | 61 334 | 13 s | 5,36° | 1,58% | siatka szczelna, więc bez znaczenia |
| `--export-type obj` | 61 334 | 14 s | — | — | zapisuje `nazwa.obj` i `nazwa.mtl` zamiast `nazwa.ply` |

Czasy mierzono na serwerze mało obciążonym (zajętość procesora poniżej 10%); przy większym obciążeniu rosną
(14–50 s w pomiarach głównego pliku paczki).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `refinemesh` · danaco-id-0004 · plik `references/granice-stabilnosci.md`
