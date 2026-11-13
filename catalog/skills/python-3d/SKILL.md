---
name: python-3d
description: "Środowisko Pythona 3.12 do 3D z kodu na CPU bez okna: CAD parametryczny CadQuery 2.8 i build123d 0.12 (część i obudowa z wymiarów: otwory, zaokrąglenia, fazowania, gwinty ISO M3–M6, gniazda nakrętek, tolerancje pasowania pod druk 3D, eksport STEP, STL, DXF), siatki w trimesh (szczelność, naprawa, boolean, glTF), kontrola przed drukiem (grubość ścianek, nawisy, pole robocze), PyMeshLab (dekymacja z pomiarem Hausdorffa), xatlas (UV), Open3D (chmury punktów), VTK (podgląd PNG w czterech widokach, który oglądasz przed oddaniem) i TripoSR (model z jednego zdjęcia, porównany z hunyuan3d i sf3d). Pętla: koncepcja części, model, pomiar objętości, wymiarów i szczelności, podgląd, poprawka. Sięgaj po ten skill przy zleceniach: zaprojektuj część, obudowę, uchwyt z wymiarów, STL do druku, sprawdź czy siatka jest szczelna, uprość siatkę, przekrój do DXF, model ze zdjęcia. Skrypty FreeCAD to freecadcmd, render blender, kompresja glTF gltfpack."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-3d (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0027
  program: python-3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "Python 3.12.14"
---

# python-3d — część z wymiarów, siatka do druku, model ze zdjęcia

`python-3d` to Python środowiska `3d/python-3d/srodowisko`. Daje to, czego agent nie zrobi z głowy: bryłę o
dokładnej geometrii (B-rep) z parametrów, pomiar tej bryły w milimetrach i gramach, kontrolę, czy wydruk się uda,
i obraz, na którym widać błąd, którego tabela liczb nie pokaże. Model Claude pisze poprawny kod CAD, ale zwykle:
nie myśli o tym, jak część będzie wytworzona, nie mierzy wyniku i nie ogląda go. Ta paczka uczy trzech nawyków:
**koncepcja przed kodem, pomiar po kodzie, oględziny przed oddaniem.**

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-3d` → `3d/python-3d/srodowisko/bin/python` (Python 3.12.14) |
| CAD | cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, build123d 0.12.0 (obie w jednym procesie), bd_warehouse 0.4.0 (prawdziwe gwinty ISO: `references/iso-threads.md`; gwint jako otwór w obudowie FDM: `references/enclosures-and-fits.md`) |
| siatki | trimesh 5.1.0 (bez rtree i embree: promienie liczy Open3D), open3d 0.20.0, pymeshlab 2025.7, xatlas 0.0.11, scikit-image 0.26.0, pygltflib 1.16.5 |
| 2D i podgląd | ezdxf 1.4.4, vtk 9.6.2 (bez `DISPLAY` renderuje przez EGL), Pillow 12.2 |
| TripoSR | kod `3d/triposr/program/run.py`, wagi `modele/3d/triposr`, torch 2.14 CPU |
| CPU | próby lekkie z `nice -n 10` i `OMP_NUM_THREADS=4`; TripoSR przy 4 wątkach 59 s (siatka 128) i 93 s (256) |

## Pętla pracy (każde zlecenie na część)

1. **Koncepcja** (`references/workflow.md`): do czego służy część, jak będzie wytworzona (druk FDM, żywica, CNC),
   które wymiary są sztywne, jaki ma być wynik (STEP, STL, DXF). Napisz to w kilku zdaniach, zanim powstanie kod.
2. **Model**: parametry w słowniku na górze skryptu, geometria z parametrów, zaokrąglenia przed wnęką, bryły łączone z nakładką.
3. **Pomiar**: `scripts/pomiar-bryly.py` (objętość, wymiary, masa), `scripts/kontrola-druku.py` (szczelność, ścianki, nawisy).
4. **Podgląd**: `scripts/podglad-vtk.py -o podglad.png`, potem **Read na PNG**. Cztery widoki, wymiary w podpisie.
5. **Poprawka**: nazwij, co zobaczyłeś źle (wnęka od złej strony, otwór w złym miejscu), popraw parametr, powtórz od pomiaru.
6. **Oddanie**: STEP dla CAD, STL dla druku, rzut DXF dla rysunku, plus jedno zdanie o pasowaniu i kierunku druku.

Progi, po których wynik jest dobry, i lista kontrolna: `references/quality-criteria.md`.

## Kiedy python-3d, a kiedy inny program

| Zadanie | Program |
|---|---|
| część, obudowa, uchwyt z wymiarów w Pythonie | `python-3d` (cadquery, build123d) |
| szczelność, kontrola przed drukiem, boolean, konwersja siatek | `python-3d` (trimesh, kontrola-druku) |
| dekymacja z miarą jakości, chmury punktów, UV | `python-3d` (pymeshlab, open3d, xatlas) |
| model 3D z jednego zdjęcia: szkic z kolorem wierzchołków | `python-3d` z TripoSR |
| model ze zdjęcia: czysta geometria z detalem, druk | `hunyuan3d` |
| model ze zdjęcia: lekki GLB z UV, teksturą i PBR | `sf3d` |
| skrypty FreeCAD, PartDesign, okno, MES | `freecadcmd`, `freecad` |
| proste bryły w języku OpenSCAD | `openscad` |
| kompresja glTF pod stronę | `gltfpack`, `gltf-transform` |
| render produktu, scena, mockup | `blender` |
| szybki podgląd modelu w oknie lub PNG z oświetleniem studyjnym | `f3d` |
| rekonstrukcja z serii zdjęć | `colmap`, OpenMVS |

Odesłania i potoki: `references/integrations.md`.

## Przepisy

### Część parametryczna w CadQuery: STEP, STL i kontrola szczelności

```bash przepis
python-3d - <<'PY'
import cadquery as cq, trimesh
czesc = cq.Workplane("XY").box(60, 40, 10).faces(">Z").workplane().hole(12).edges("|Z").chamfer(1.5)
cq.exporters.export(czesc, "czesc.step"); cq.exporters.export(czesc, "czesc.stl")
m = trimesh.load("czesc.stl")
print("szczelna", m.is_watertight, "objetosc", round(m.volume, 1))
PY
test -s czesc.step && echo step-zapisany
# oczekiwane: szczelna True objetosc 22824.5
# oczekiwane: step-zapisany
```

Selektory `>Z` (najwyżej położona ściana) i `|Z` (krawędzie równoległe do Z) wskazują, gdzie działa kolejna
operacja. Zawsze sprawdzaj `is_watertight` przed drukiem i operacjami logicznymi.

### build123d i trimesh: ta sama bryła dwiema drogami

```bash przepis
python-3d - <<'PY'
import build123d as bd, trimesh
b = bd.Box(20, 20, 20) - bd.Cylinder(8, 30)
print("build123d", round(b.volume, 1))
s = trimesh.boolean.difference([trimesh.creation.box(extents=[20, 20, 20]), trimesh.creation.cylinder(radius=8, height=30, sections=256)])
print("trimesh szczelna", s.is_watertight, "rozni sie o", round(abs(s.volume - b.volume) / b.volume * 100, 1), "%")
PY
# oczekiwane: build123d 3978.8
# oczekiwane: trimesh szczelna True
```

build123d liczy na dokładnej geometrii B-rep, trimesh na siatce (walec przybliżony 256 bokami), więc objętości
różnią się o ułamek procenta. Dokładne wymiary i STEP rób w CAD, na siatce tylko to, co jest siatką.

### Obudowa płytki z jej wymiarów, kontrola druku i podgląd czterech widoków

```bash przepis
# opcja-spoza-pomocy: --plytka-dl — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --plytka-szer — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --otwor-plytki-srednica — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --nad-plytka — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --wyciecie-szer — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --wyciecie-przesuniecie — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --wyjscie — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --gestosc — opcja skryptu paczki obudowa-parametryczna.py albo pomiar-bryly.py
python-3d "$SKILL_DIR/assets/obudowa-parametryczna.py" --plytka-dl 65 --plytka-szer 30 --otwor-plytki-srednica 2.75 --nad-plytka 8 --wyciecie-szer 10 --wyciecie-przesuniecie -10 --wyjscie pz
python-3d "$SKILL_DIR/scripts/kontrola-druku.py" pz-korpus.stl
python-3d "$SKILL_DIR/scripts/pomiar-bryly.py" pz-korpus.step --gestosc 1.24
env -u DISPLAY python-3d "$SKILL_DIR/scripts/podglad-vtk.py" pz-korpus.stl pz-pokrywa.stl -o pz.png --rozmiar 480x360
# oczekiwane: obrys 85.8 x 36.8 x 17.0 mm
# oczekiwane: wymiary 85.8 x 36.8 x 17.0 mm
# oczekiwane: wynik: nadaje sie do druku
# oczekiwane: masa przy 1.24 g/cm3: 21.2 g
# oczekiwane: zapisano pz.png 960x360
```

Wymiary korpusu wynikają z płytki (65 × 30 mm, Raspberry Pi Zero), a nie z domysłu. Po przepisie zrób
`Read pz.png` i sprawdź: wycięcie na złącze nad płytką, dwa słupki pod wkręty pokrywy, pokrywa z zakładką.

### Wspornik w build123d: STEP, STL i rzut z góry do DXF

```bash przepis
# opcja-spoza-pomocy: --wyjscie — opcja skryptu paczki wspornik-build123d.py albo pomiar-bryly.py
# opcja-spoza-pomocy: --gestosc — opcja skryptu paczki wspornik-build123d.py albo pomiar-bryly.py
python-3d "$SKILL_DIR/assets/wspornik-build123d.py" --wyjscie ws
python-3d "$SKILL_DIR/scripts/pomiar-bryly.py" ws.step --gestosc 2.70 | head -n 2
python-3d -c "import ezdxf; print('encje dxf', len(ezdxf.readfile('ws.dxf').modelspace()))"
env -u DISPLAY python-3d "$SKILL_DIR/scripts/podglad-vtk.py" ws.stl -o ws.png --widok front --rozmiar 480x300
# oczekiwane: wspornik 50.0 x 45.0 x 35.0 mm
# oczekiwane: brył 1, poprawna topologia True
# oczekiwane: encje dxf
# oczekiwane: zapisano ws.png 480x300
```

### Styczność brył daje nieszczelny STL; nakładka go naprawia

```bash przepis
python-3d - <<'PY'
import cadquery as cq
podstawa = cq.Workplane("XY").box(20, 20, 10)
cq.exporters.export(podstawa.union(cq.Workplane("XY").box(10, 10, 10).translate((15, 0, 10))), "styk.stl")
cq.exporters.export(podstawa.union(cq.Workplane("XY").box(10, 10, 10).translate((14.5, 0, 9.5))), "nakladka.stl")
PY
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" styk.stl | tail -n 1 || echo "kod=$?"
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" nakladka.stl | tail -n 1
# oczekiwane: wynik: nie nadaje sie do druku: siatka nieszczelna
# oczekiwane: kod=1
# oczekiwane: wynik: nadaje sie do druku
```

Bryły stykające się tylko krawędzią (bez nakładania) dają w STL krawędź wspólną dla czterech ścianek. CAD pokazuje
bryłę poprawną, drukarka dostaje siatkę nieszczelną. Zakładka 0,5 mm rozwiązuje to u źródła.

### Próbnik pasowań: najpierw wydruk testowy, potem luz w parametrach

```bash przepis
# opcja-spoza-pomocy: --srednica — opcja skryptu paczki probnik-pasowan.py
# opcja-spoza-pomocy: --wyjscie — opcja skryptu paczki probnik-pasowan.py
python-3d "$SKILL_DIR/assets/probnik-pasowan.py" --srednica 8 --wyjscie pr
python-3d "$SKILL_DIR/scripts/kontrola-druku.py" pr-plytka.stl | tail -n 1
# oczekiwane: plytka 6 otworow, srednice 8.00, 8.10, 8.20, 8.30, 8.40, 8.50 mm
# oczekiwane: wynik: nadaje sie do druku
```

### Śruba i nakrętka z prawdziwym gwintem ISO: STEP, STL, szczelność i pasowanie

```bash przepis
# opcja-spoza-pomocy: --gwint — opcja skryptu paczki gwint-sruba-nakretka.py
# opcja-spoza-pomocy: --pasowanie — opcja skryptu paczki gwint-sruba-nakretka.py
# opcja-spoza-pomocy: --wyjscie — opcja skryptu paczki gwint-sruba-nakretka.py
OMP_NUM_THREADS=4 nice -n 10 taskset -c 0-3 python-3d "$SKILL_DIR/assets/gwint-sruba-nakretka.py" --gwint M3 --pasowanie --wyjscie m3
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" m3-srubka.stl | tail -n 1
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" m3-nakretka.stl | tail -n 1
test -s m3-srubka.step && test -s m3-nakretka.step && echo step-zapisany
# oczekiwane: srubka: objetosc 150.8 mm3, brył 1
# oczekiwane: objetosc wspolna sruby i nakretki: najmniejsza 0.00
# oczekiwane: wynik: nadaje sie do druku
# oczekiwane: step-zapisany
```

Gwint w tym środowisku daje `bd_warehouse.thread.IsoThread`, nie `build123d`. Rdzeń śruby i otwór nakrętki muszą
nachodzić na gwint o 0,05 mm (przy równych promieniach boolean zwraca bryłę pustą), a pasowanie sprawdza się
przesuwając nakrętkę o ułamki skoku. Reguły, M4–M6, kompensacja pod FDM i czasy: `references/iso-threads.md`.

### Dekymacja z pomiarem odległości Hausdorffa

```bash przepis
# opcja-spoza-pomocy: --cele — opcja skryptu paczki dekymacja-hausdorff.py
# opcja-spoza-pomocy: --zapisz — opcja skryptu paczki dekymacja-hausdorff.py
H=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb
python-3d "$SKILL_DIR/scripts/dekymacja-hausdorff.py" "$H" --cele 0.5,0.2 --zapisz helm-20.ply > wynik.txt
cat wynik.txt
test -s helm-20.ply && echo zapisano
# oczekiwane: cel 0.20: 15452 -> 3090 trojkatow
# oczekiwane: zapisano
```

Liczba trójkątów nic nie mówi o kształcie, miarą jest Hausdorff w % przekątnej: poniżej 0,5% różnica niewidoczna,
do 1% miniatury i podgląd, powyżej 2% widoczna zmiana sylwetki. Skrypt domyślnie scala bliskie wierzchołki
(inaczej siatka z glTF „utyka” na szwach UV), co niszczy UV — modele z teksturą upraszczaj `gltfpack -si`.

### Chmura punktów, UV i siatka z pola skalarnego

```bash przepis
python-3d - <<'PY' 2>/dev/null
import numpy as np, open3d as o3d, trimesh, xatlas
from skimage import measure
x, y, z = np.mgrid[-1:1:40j, -1:1:40j, -1:1:40j]
v, f, _, _ = measure.marching_cubes(x**2 + y**2 + z**2 - 0.36, level=0)
kula = trimesh.Trimesh(vertices=v, faces=f); kula.export("kula.stl")
print("kula szczelna", kula.is_watertight)
chmura = o3d.io.read_triangle_mesh("kula.stl").sample_points_poisson_disk(2000)
print("punktow", len(chmura.points))
_, _, uv = xatlas.parametrize(kula.vertices, kula.faces)
print("uv w zakresie", bool(uv.min() >= 0 and uv.max() <= 1))
PY
# oczekiwane: kula szczelna True
# oczekiwane: punktow 2000
# oczekiwane: uv w zakresie True
```

### Kontrola wykrywa nieszczelną siatkę i naprawia dziurę

```bash przepis
# opcja-spoza-pomocy: --napraw — opcja skryptu paczki kontrola-siatki.py
python-3d - <<'PY'
import trimesh
m = trimesh.creation.box((10, 10, 10))
m.faces = m.faces[:-2]
m.export("dziura.stl")
PY
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" dziura.stl || echo "kod=$?"
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" dziura.stl --napraw naprawiona.stl | tail -n 1
python-3d "$SKILL_DIR/scripts/kontrola-siatki.py" naprawiona.stl | tail -n 1
# oczekiwane: siatka nieszczelna
# oczekiwane: kod=1
# oczekiwane: wynik: nie nadaje sie do druku
# oczekiwane: wynik: nadaje sie do druku
```

### Model 3D z jednego zdjęcia (TripoSR) i porównanie z hunyuan3d i sf3d

```bash przepis
# limit: 500
# opcja-spoza-pomocy: --no-remove-bg — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --device — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --pretrained-model-name-or-path — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --mc-resolution — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --model-save-format — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --output-dir — pomoc run.py TripoSR (python-3d run.py --help)
T=/danaco-nexus/danaco-programs/3d/triposr/program
mkdir -p tsr/0
OMP_NUM_THREADS=4 nice -n 10 python-3d "$T/run.py" "$T/examples/chair.png" --no-remove-bg --device cpu \
  --pretrained-model-name-or-path /danaco-nexus/danaco-programs/models/3d/triposr \
  --mc-resolution 128 --model-save-format glb --output-dir tsr > tsr.log 2>&1
python-3d -c 'import trimesh; m = trimesh.load("tsr/0/mesh.glb", force="mesh"); print("trojkatow powyzej 1000", len(m.faces) > 1000)'
env -u DISPLAY python-3d "$SKILL_DIR/scripts/podglad-vtk.py" tsr/0/mesh.glb -o tsr.png --widok izometria
# oczekiwane: trojkatow powyzej 1000
# oczekiwane: zapisano tsr.png 480x360
```

Zdjęcie własne przygotuj: produkt na jednolitym szarym tle, wycięty (`rembg`), wyśrodkowany; z `--no-remove-bg`
katalog `<wyjście>/0` musi istnieć przed uruchomieniem. Wyniki trzech modeli na tym samym zdjęciu i wybór:
`references/model-from-photo.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FileNotFoundError` przy eksporcie TripoSR | brak katalogu `<wyjście>/0` przy `--no-remove-bg` | `mkdir -p wyjscie/0` przed uruchomieniem |
| TripoSR próbuje pobierać z Hugging Face | nie podano lokalnych wag | `--pretrained-model-name-or-path /danaco-nexus/danaco-programs/models/3d/triposr` |
| model z glTF leży na boku w podglądzie | glTF ma oś Y do góry, CAD i STL oś Z | `podglad-vtk.py model.glb:y` |
| `cq.exporters.export(..., "x.glb")` rzuca `Unknown extensions` | CadQuery nie eksportuje GLB | STL, potem `trimesh.load(...).export("x.glb")` |
| dekymacja zatrzymuje się na połowie | siatka z glTF pocięta na szwach UV | scalenie wierzchołków (niszczy UV) albo `gltfpack -si` |
| `pymeshlab.__version__` daje `AttributeError` | atrybutu nie ma | `importlib.metadata.version("pymeshlab")` |
| STL nieszczelny, choć CAD pokazuje bryłę poprawną | bryły styczne bez nakładania | zakładka kilku dziesiątych milimetra przy `union` |
| śruba z gwintem ma objętość 0 i zero brył, bez błędu | rdzeń o promieniu równym dnu bruzdy gwintu: styczne ściany | rdzeń mniejszy o 0,05 mm (`references/iso-threads.md`) |
| boolean daje nieszczelny wynik | wejście nieszczelne | `kontrola-siatki.py --napraw`, kontrola `is_watertight` |
| `trimesh` ray: `No module named rtree` | brak rtree i embree | pomiar grubości przez Open3D (`scripts/kontrola-druku.py`) |

Pełna tabela objawów: `references/diagnosis.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/workflow.md` | zaczynasz zlecenie na część: koncepcja, kolejność kroków, decyzje na każdym etapie |
| `references/quality-criteria.md` | oceniasz wynik: progi liczbowe, lista kontrolna przed oddaniem |
| `references/common-agent-mistakes.md` | piszesz kod CAD: błędy, które model robi najczęściej, złe i dobre zapisy |
| `references/code-driven-cad.md` | modelujesz: CadQuery i build123d, kolejność operacji, selektory, parametryzacja |
| `references/iso-threads.md` | potrzebna śruba, nakrętka albo gwint M3–M6 jako bryła: przepis, kompensacja druku, pomiar szczelności, objętości i pasowania, czasy |
| `references/enclosures-and-fits.md` | część ma się złożyć: luzy druku, otwory pod wkręty i wkładki, gniazda nakrętek, gwinty jako otwory, zatrzaski |
| `references/3d-print-verification.md` | przed wydrukiem: ścianki, nawisy, orientacja, mostki, kolejność kontroli |
| `references/mesh-repair-and-verification.md` | masz cudzą siatkę: naprawa, boolean, uproszczenie z miarą, UV, chmury punktów, glTF |
| `references/export-and-formats.md` | wybierasz format i tolerancję eksportu: STEP, STL, DXF, GLB, jednostki, osie |
| `references/model-from-photo.md` | model ze zdjęcia: przygotowanie, TripoSR wobec hunyuan3d i sf3d (pomiar), ocena, wady |
| `references/examples-parts.md` | potrzebujesz rozpracowanych zleceń: obudowa płytki, wspornik, pasowanie, nieszczelna siatka |
| `references/diagnosis.md` | coś nie działa: objaw, przyczyna, naprawa |
| `references/integrations.md` | potok z innymi programami: freecadcmd, openscad, blender, f3d, gltfpack, gltf-transform, hunyuan3d, sf3d |
| `scripts/kontrola-siatki.py` | szczelność, części, objętość, opcjonalna naprawa (kod 1 przy usterce) |
| `scripts/kontrola-druku.py` | grubość ścianek, nawisy w sześciu orientacjach, pole robocze, werdykt |
| `scripts/pomiar-bryly.py` | objętość, wymiary, środek i masa ze STEP albo siatki |
| `scripts/dekymacja-hausdorff.py` | upraszczasz siatkę i musisz wiedzieć, ile kształtu tracisz |
| `scripts/podglad-vtk.py` | PNG z czterech widoków albo rząd wariantów do porównania; zawsze obejrzyj Read |
| `assets/obudowa-parametryczna.py` | wzorzec obudowy płytki: podstawki, słupki, wycięcie, wentylacja, pokrywa |
| `assets/wspornik-build123d.py` | wzorzec w build123d: profil, żebro, owale, pogłębienia, DXF |
| `assets/probnik-pasowan.py` | próbnik luzów do wydruku, zanim ustalisz tolerancje części |
| `assets/gwint-sruba-nakretka.py` | śruba z łbem walcowym i nakrętka sześciokątna z gwintem ISO M3–M6: STEP, STL, pomiar pasowania |
| `assets/otwory-wkretow.tsv` | średnice otworów pod wkręty M2–M6: gwintowany, przelotowy, pogłębienie, nakrętka, wkładka |
| `assets/porownanie-krzeslo-triposr-hunyuan3d-sf3d.png` | trzy modele z jednego zdjęcia obok siebie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `SKILL.md`
