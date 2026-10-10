---
skill: f3d
danaco-id: danaco-id-0014
program: f3d
plik: references/kontrola-techniczna-i-regresja.md
temat: "Kontrola techniczna modelu 3D: statystyki sceny, krawędzie siatki, rzut ortograficzny, test regresji wyglądu"
---

# Kontrola techniczna i test regresji

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy po eksporcie z `blender`, `freecadcmd` lub `colmap` z `openmvs` trzeba
sprawdzić, czy model jest poprawny, gdy musisz odczytać liczbę punktów, wymiary i oś „w górę” bez
oglądania obrazu, gdy oceniasz jakość siatki albo gdy budujesz automatyczny test, że wygląd modelu
nie zmienił się względem zatwierdzonego wzorca.

## Statystyki sceny bez oglądania modelu

Opcja `--verbose=debug` wypisuje statystyki sceny, a `--no-render` kończy pracę zaraz po wczytaniu,
bez obrazu:

```bash
f3d --no-render --verbose=debug model.glb 2>&1 | \
  /usr/bin/grep -E "Number of (points|polygons)|bounding box"
# Number of points: 14556
# Number of polygons: 15452
# Scene bounding box: -0.947,0.942,-0.901,0.901,-1.187,0.813
```

Wartości z przykładu pochodzą z modelu DamagedHelmet.glb. Obwiednia ma kolejność
xmin, xmax, ymin, ymax, zmin, zmax. Liczby punktów i wielokątów podają czytniki glTF, GLB, STL i
PLY; czytnik OBJ w f3d 3.2 ich nie wypisuje. Pusty model ma obwiednię odwróconą `1,-1,1,-1,1,-1`.
Gotowe narzędzie to `$SKILL_DIR/scripts/kontrola-modelu.sh`: wypisuje statystyki i wymiary, kończy
się kodem 1, gdy `f3d` nie wczytał modelu, oraz kodem 2, gdy model jest pusty.

### Jak czytać wynik

| Obserwacja | Znaczenie | Co zrobić |
|---|---|---|
| 0 punktów | pusty eksport | powtórz eksport, sprawdź zaznaczenie obiektów w programie źródłowym |
| wymiar około 1000 razy za duży | milimetry zamiast metrów (glTF jest w metrach) | popraw jednostki przy eksporcie |
| największy wymiar leży w osi Z, a model powinien stać | model jest Z-up | renderuj z `--up=+Z` |
| liczba trójkątów powyżej 100 tysięcy | zbyt ciężki do WWW i AR | uproszczenie przez `gltf-transform simplify` |

Próg 100 tysięcy trójkątów dotyczy miniatury i rozszerzonej rzeczywistości. Dla innych zastosowań
(druk 3D, CAD) liczba wielokątów nie ma takiego limitu.

## Krawędzie siatki, osie i grid

Opcje `-e`, `-g` i `-x` pokazują topologię, siatkę podłoża i osie:

```bash
f3d --verbose=quiet --output=siatka.png --resolution=1200,1200 -e -g -x model.stl
```

Na krawędziach widać problemy, które zwykły render ukrywa:

- bardzo długie, cienkie trójkąty, czyli złą triangulację z CAD;
- zagęszczenia w niewidocznych miejscach, które marnują budżet wielokątów;
- dziury w siatce.

Osie i grid pomagają ocenić, gdzie jest początek układu współrzędnych i w którą stronę model
„patrzy”. Razem z odczytem obwiedni z poprzedniej sekcji rozstrzygają, czy model ma poprawną orientację.

## Rzut techniczny bez perspektywy

Widok ortograficzny z wybranego kierunku daje obraz porównywalny z rysunkiem technicznym:

```bash
f3d --verbose=quiet --output=rzut.png --resolution=1200,800 --camera-orthographic \
    --camera-direction=0,0,-1 model.stl
```

Kierunek `0,0,-1` to widok z góry. Zmieniając wektor w opcji `--camera-direction`, otrzymasz inne
rzuty tego samego modelu; wszystkie są pozbawione zniekształceń perspektywicznych.

## Kody wyjścia i komunikaty

| Kod | Sytuacja |
|---|---|
| 0 | render zapisany, a przy `--reference` różnica poniżej progu |
| 1 | plik modelu nie wczytany (`failed to load scene`) albo różnica z `--reference` powyżej progu |

Najczęstsze przyczyny kodu 1 przy wczytywaniu: ścieżka ze spacją bez cudzysłowu oraz model
skompresowany (Meshopt, Draco lub tekstury WebP), którego `f3d` nie otwiera. W skryptach zawsze
sprawdzaj `$?` albo używaj `set -e`.

## Test regresji wyglądu

Opcja `--reference` porównuje świeży render z obrazem wzorcowym, a `--reference-threshold` ustawia
dopuszczalną różnicę.

```bash
f3d --verbose=quiet --output=nowy.png --resolution=800,800 \
    --hdri-file="$H" --hdri-ambient -t \
    --reference=wzorzec.png --reference-threshold=0.04 model.glb
echo $?
```

Zachowanie sprawdzone w praktyce:

- identyczne ustawienia: komunikat `Image comparison success with an error difference of: 0` i kod 0;
- inne ustawienia: komunikat `difference … is higher than the threshold` i kod 1.

Zasady rzetelnego testu:

1. Wzorzec renderuj tymi samymi opcjami i w tej samej rozdzielczości, co obraz porównywany.
   Zmiana kąta, HDRI albo rozmiaru unieważnia wzorzec.
2. Wzorzec zatwierdza człowiek. Test regresji wykrywa zmianę, nie ocenia, czy nowy wygląd jest
   lepszy.
3. Próg 0,04 z przykładu to punkt wyjścia; zaostrzaj go, gdy chcesz wychwytywać drobne zmiany
   materiałów, a luzuj, gdy render zawiera elementy zmienne.
4. W potoku automatycznym uruchamiaj `f3d` ze `--verbose=quiet` i reaguj na kod wyjścia, a nie na tekst.

## Zestaw kontrolny po eksporcie

Sensowna kolejność, od najtańszej kontroli do najdroższej:

1. `$SKILL_DIR/scripts/kontrola-modelu.sh model.glb`: model się wczytuje, ma punkty, wymiary są
   sensowne.
2. Podgląd roboczy (600 × 600, FXAA): czy bryła wygląda tak, jak trzeba.
3. Krawędzie `-e -g -x`: jakość triangulacji i orientacja.
4. Test regresji względem zatwierdzonego wzorca, jeśli taki istnieje.

Dopiero po przejściu kontroli kompresuj model (`gltf-transform`, `gltfpack`); po kompresji `f3d` go
nie otworzy, więc kontrola musi poprzedzać kompresję.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `f3d` · danaco-id-0014 · plik `references/kontrola-techniczna-i-regresja.md`
