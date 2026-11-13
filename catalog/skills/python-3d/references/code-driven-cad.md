---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/code-driven-cad.md
temat: "CAD parametryczny w CadQuery i build123d: parametryzacja, kolejność operacji, selektory, wzorce otworów, profile i żebra, eksport"
---

# CAD z kodu: CadQuery i build123d

## Kiedy czytać ten plik

Gdy modelujesz część i potrzebujesz konkretnego zapisu: otwór w ścianie, wzór otworów, zaokrąglenie, wydrążenie,
profil wyciągnięty ze szkicu, żebro. Koncepcję i kolejność kroków opisuje `workflow.md`, luzy i otwory pod
wkręty `enclosures-and-fits.md`.

## Parametryzacja

Słownik na górze skryptu, nazwy opisowe po polsku, jednostka mm. Wartości pochodne liczone raz:

```python
P = {"plytka_dl": 65.0, "plytka_szer": 30.0, "scianka": 2.4, "luz_plytki": 1.0, "slupek": 7.0}
dl_wew = P["plytka_dl"] + 2 * P["luz_plytki"] + 2 * P["slupek"]
```

Test parametryzacji: zmień jedną liczbę i uruchom ponownie. Jeśli geometria nie przelicza się poprawnie bez
edycji kodu, parametr jest źle użyty. Argumenty wiersza poleceń (`argparse`) wystawiają te same parametry bez
edycji pliku; tak działają wzorce w `assets/`.

## Kolejność operacji w CadQuery

Zaokrąglaj krawędzie, gdy są jeszcze proste do wskazania (`edges("|Z").fillet(r)`), przed wnęką i dodaniem
słupków; po złożeniu wielu brył selektor łapie nadmiarowe krawędzie i fillet kończy się błędem. Otwory
wykonuj na ścianie wskazanej selektorem, nie przez przesuwanie w osi.

| Zamiar | Zapis |
|---|---|
| otwór w górnej ścianie | `.faces(">Z").workplane().hole(d, glebokosc)` |
| otwory w siatce lub w punktach | `.pushPoints([(x, y), ...]).circle(r).extrude(h)` (do wycięcia: `cut`) |
| otwory na okręgu | `.polarArray(promien, 0, 360, n)` |
| otwór z pogłębieniem walcowym | `.cboreHole(d, d_poglebienia, glebokosc_poglebienia)` |
| otwór ze stożkowym pogłębieniem | `.cskHole(d, d_stozka, kat)` |
| wydrążenie bryły | `.faces(">Z").shell(-grubosc)` (ujemna: do wnętrza) |
| zaokrąglenie krawędzi pionowych | `.edges("\|Z").fillet(r)` |
| ukosowanie | `.edges(">Z").chamfer(c)` |
| operacje logiczne | `.union(b)`, `.cut(b)`, `.intersect(b)` |
| bryła od zera w wybranym miejscu | `cq.Workplane("XY").workplane(offset=z).center(x, y)` |
| przekrój do DXF | `cq.exporters.export(bryla.section(), "przekroj.dxf")` |

Selektory: `>Z` najwyższa ściana, `<Z` najniższa, `|Z` krawędzie równoległe do osi, `#Z` prostopadłe.
Promień zaokrąglenia musi być mniejszy od połowy najkrótszej sąsiedniej ścianki; po wydrążeniu promień wnęki
to promień zewnętrzny minus grubość ścianki (wzór użyty we wzorcu obudowy).

Uwaga na `faces("<Z").workplane()`: płaszczyzna robocza ma normalną na zewnątrz ściany, więc ujemne
wyciągnięcie wchodzi do bryły. Gdy otwór ląduje w złym miejscu, powodem jest zwykle `workplane()` wyznaczone
od innej ściany niż zamierzona; wskaż ścianę selektorem tuż przed `workplane()`. Dla pewności buduj otwory
jako osobne bryły (`circle().extrude()`) i wycinaj `cut` — położenie jest jawne.

## Nakładka

Każde `union` brył, które mają się zrosnąć, nakładaj na 0,5 mm (zmienna `nakladanie`). Bryły dotykające
się samą powierzchnią albo krawędzią dają w STL siatkę nieszczelną; zmierzone: dwa prostopadłościany
stykające się krawędzią → dwie składowe, `is_watertight False`; po przesunięciu o 0,5 mm w obu osiach → jedna
składowa, szczelna.

## build123d

Zapis imperatywny w kontekście: `with BuildPart() as b:`, `Box(...)`, `with Locations((x, y, z)): Hole(radius=r)`.
Operatory `+`, `-`, `&` składają bryły (`bd.Box(20, 20, 20) - bd.Cylinder(8, 30)`). Wynik w `b.part`.

Profil ze szkicu wyciągnięty na szerokość (sprawdzone we wzorcu `assets/wspornik-build123d.py`):

```python
with bd.BuildPart() as wspornik:
    with bd.BuildSketch(bd.Plane.YZ) as profil:
        bd.Polygon((0, 0), (45, 0), (45, 4), (4, 4), (4, 35), (0, 35), align=None)
        bd.fillet(profil.vertices().filter_by_position(bd.Axis.Y, 3.99, 4.01).filter_by_position(bd.Axis.Z, 3.99, 4.01), radius=5)
    bd.extrude(amount=25, both=True)          # 50 mm szerokości, symetrycznie względem X = 0
```

Zasady build123d, które trzeba znać, żeby nie zgadywać:

| Zagadnienie | Zasada |
|---|---|
| płaszczyzny | `Plane.XY` normalna +Z, `Plane.YZ` normalna +X, `Plane.XZ` normalna −Y (lokalne y = +Z) |
| przesunięcie płaszczyzny | `Plane.XZ.offset(-g)` leży na y = +g, bo przesunięcie idzie wzdłuż normalnej (−Y) |
| wyciągnięcie | `extrude(amount=h)` wzdłuż normalnej szkicu; ujemne `amount` w drugą stronę; `both=True` symetrycznie |
| wycięcie | `extrude(..., mode=bd.Mode.SUBTRACT)` |
| otwór owalny | `SlotOverall(dlugosc, szerokosc, rotation=90)` w szkicu, potem wycięcie |
| wybór krawędzi/wierzchołków | `.filter_by(Axis.Z)`, `.filter_by_position(Axis.Y, min, max)`, `.sort_by(...)` |
| eksport | `bd.export_step(czesc, "x.step")`, `bd.export_stl(czesc, "x.stl", tolerance=0.02, angular_tolerance=0.1)` |
| rzut do DXF | `widoczne, ukryte = czesc.project_to_viewport((0, 0, 100))`, potem `ExportDXF` (`export-and-formats.md`) |
| gwinty | `from bd_warehouse.thread import IsoThread` (nie `bd.IsoThread`); przepis w `iso-threads.md` |

Wybór: CadQuery dla łańcuchów operacji na ścianach, build123d dla profili ze szkiców, składania brył z
pozycjonowaniem i rzutów do DXF.

## Wzorce w paczce

```bash
python-3d $SKILL_DIR/assets/obudowa-parametryczna.py --plytka-dl 65 --plytka-szer 30 --wyjscie pz
python-3d $SKILL_DIR/assets/wspornik-build123d.py --szerokosc 60 --wyjscie ws
```

`obudowa-parametryczna.py`: korpus, pokrywa, podstawki z kołkami, słupki, wycięcie, wentylacja; parametry w
`PARAMETRY` i jako opcje (`--scianka`, `--luz-plytki`, `--wyciecie-szer`, `--wentylacja` i inne; pełna lista
w `--help`). `wspornik-build123d.py`: profil L, żebro, owale, pogłębienia, STEP, STL i DXF.

## Błędy i objawy

| Objaw | Przyczyna | Poprawka |
|---|---|---|
| `StdFail_NotDone` przy `fillet` | promień za duży względem ścianki | zmniejsz promień albo zaokrąglaj przed wydrążeniem |
| `ValueError: Failed creating a fillet` (build123d) | jw. | mniejszy promień, `max_fillet()` |
| otwór w złym miejscu | `workplane()` od innej ściany | selektor ściany tuż przed `workplane()` albo jawny `cut` osobnej bryły |
| STL nieszczelny, STEP poprawny | styczność brył | nakładka 0,5 mm |
| bardzo duży STL z gładkich walców | domyślna tolerancja eksportu | `tolerance=0.02, angularTolerance=0.1` |
| `edges("\|Z")` łapie za dużo krawędzi | selektor po złożeniu wielu brył | zaokrąglaj każdy element osobno przed `union` |
| pogłębienie przecina całą ściankę | głębokość pogłębienia równa grubości ścianki | pogłębienie ≤ grubość − 2 mm |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/code-driven-cad.md`
