---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/cad-z-kodu.md
temat: "CAD parametryczny w CadQuery i build123d: kolejność operacji, selektory, wzorce otworów, obudowa z pokrywą, tolerancje druku, błędy"
---

# CAD z kodu: CadQuery i build123d

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy modelujesz część, obudowę albo opakowanie z wymiarów: tu jest kolejność
operacji, która nie psuje geometrii, selektory, wzorzec obudowy z `assets/obudowa-parametryczna.py`
i tolerancje, które decydują, czy wydruk się złoży.

## Koncepcja przed modelowaniem

1. **Funkcja i wymiary krytyczne.** Zapisz, co część ma robić i które wymiary są sztywne (rozstaw śrub,
   wymiar płytki, grubość ścianki), a które swobodne. Sztywne trafiają do słownika parametrów na górze skryptu.
2. **Jedna rodzina, nie jedna sztuka.** Skrypt ma przyjąć inne wymiary bez edycji geometrii; jeśli zmiana
   szerokości wymaga poprawki w trzech miejscach, parametr jest źle użyty.
3. **Podgląd przed eksportem.** Wygeneruj PNG (`scripts/podglad-vtk.py`) i obejrzyj: błędy kształtu
   (wnęka od złej strony, słupek poza korpusem) widać od razu, a w tabeli objętości nie.
4. **Kontrola szczelności** (`scripts/kontrola-siatki.py`) dla STL przed drukiem.

Banały do ominięcia: pudełko bez zaokrągleń i bez zakładek, wymiary wpisane w kilkunastu miejscach,
eksport bez obejrzenia.

## Kolejność operacji w CadQuery

Zaokrąglaj krawędzie wtedy, gdy są jeszcze proste do wskazania (`edges("|Z").fillet(r)`), przed wycięciem
wnęki i dodaniem słupków; po złożeniu wielu brył selektor krawędzi łapie nadmiarowe krawędzie i fillet
kończy się błędem. Operacje otworów wykonuj na ścianie wskazanej selektorem, a nie przez przesuwanie
w osi.

| Zamiar | Zapis |
|---|---|
| otwór w górnej ścianie | `.faces(">Z").workplane().hole(d, glebokosc)` |
| otwory w siatce lub na okręgu | `.pushPoints([(x, y), ...])`, `.polarArray(promien, 0, 360, n)` |
| otwór z pogłębieniem walcowym | `.cboreHole(d, d_poglebienia, glebokosc_poglebienia)` |
| wydrążenie bryły | `.faces(">Z").shell(-grubosc)` (ujemna wartość: do wnętrza) |
| zaokrąglenie krawędzi pionowych | `.edges("|Z").fillet(r)` |
| ukosowanie | `.edges(">Z").chamfer(c)` |
| operacje logiczne | `.union(b)`, `.cut(b)`, `.intersect(b)` |

Selektory: `>Z` najwyższa ściana, `<Z` najniższa, `|Z` krawędzie równoległe do osi, `#Z` prostopadłe.
Promień zaokrąglenia musi być mniejszy od połowy najkrótszej sąsiedniej ścianki; po wydrążeniu
promień wnęki wynosi promień zewnętrzny minus grubość ścianki (wzór użyty we wzorcu obudowy).

## Pułapka styczności

Bryły, które stykają się powierzchnią bez nakładania, dają po eksporcie do STL krawędzie wspólne dla czterech
ścianek i siatkę nieszczelną, choć CAD pokazuje bryłę poprawną. Zmierzone na obudowie wzorcowej: słupki
śrub styczne do ścianki dawały `is_watertight == False`; zakładka 0,5 mm wnikająca w ściankę naprawiła siatkę.
Zawsze nakładaj bryły łączone przez `union` na kilka dziesiątych milimetra.

## build123d

Ta sama geometria zapisem imperatywnym w kontekście: `with BuildPart() as b:`, `Box(...)`,
`with Locations((x, y, z)): Hole(radius=r)`, wynik w `b.part`. Operatory `+`, `-`, `&` składają bryły
(`bd.Box(20, 20, 20) - bd.Cylinder(8, 30)`). Wybór: CadQuery dla łańcuchów operacji na ścianach,
build123d dla składania wielu brył z pozycjonowaniem; obie dają bryły B-rep i eksportują STEP.

## Tolerancje druku i montażu

| Połączenie | Luz na stronę |
|---|---|
| pokrywa wpuszczana w korpus (druk FDM) | 0,2–0,4 mm; wzorzec używa 0,3 |
| otwór pod śrubę M3 gwintującą w plastiku | 2,5–2,8 mm |
| otwór przelotowy M3 | 3,2–3,4 mm |
| otwór pionowy mały (poniżej 5 mm) | zmniejsza się przy druku; dodaj 0,1–0,2 mm |
| ścianka nośna | co najmniej dwukrotna średnica dyszy (1,2 mm przy dyszy 0,4) |

Wartości są punktem wyjścia dla drukarki FDM; potwierdź je wydrukiem testowej próbki.

## Wzorzec obudowy

```bash
python-3d $SKILL_DIR/assets/obudowa-parametryczna.py --dlugosc 100 --szerokosc 60 --wysokosc 30 --wyjscie moja
```

Zapisuje `moja-korpus.step`, `moja-korpus.stl`, `moja-pokrywa.stl` i wypisuje objętości. Parametry:
`--dlugosc`, `--szerokosc`, `--wysokosc`, `--scianka`, `--promien`, `--otwor-sruby`, `--slupek`, `--luz-pokrywy`.
Rozstaw słupków wynika z wymiarów zewnętrznych; dla płytki o danym rozstawie otworów zmień
listę punktów słupków na jej wymiary.

## Błędy i objawy

| Objaw | Przyczyna | Poprawka |
|---|---|---|
| `StdFail_NotDone` przy `fillet` | promień za duży względem ścianki | zmniejsz promień albo zaokrąglaj przed wydrążeniem |
| otwór w złym miejscu | `workplane()` wyznaczone od innej ściany niż zamierzona | selektor ściany tuż przed `workplane()` |
| STL nieszczelny, STEP poprawny | styczność brył | zakładka, `union` z nakładaniem |
| bardzo duży STL z gładkich walców | domyślna tolerancja eksportu | `cq.exporters.export(b, "x.stl", tolerance=0.05, angularTolerance=0.1)` |
| `edges("|Z")` łapie za dużo krawędzi | selektor po złożeniu wielu brył | zaokrąglaj każdy element osobno przed `union` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/cad-z-kodu.md`
