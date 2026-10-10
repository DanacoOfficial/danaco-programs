---
name: python-3d
description: "Środowisko Pythona 3.12 do 3D z kodu na CPU bez okna: CAD parametryczny CadQuery 2.8 i build123d 0.12 z eksportem STEP, STL i DXF, siatki w trimesh (walidacja szczelności, operacje logiczne, glTF), Open3D (chmury punktów), PyMeshLab (dekymacja z pomiarem odległości Hausdorffa), xatlas (rozkładanie UV), scikit-image (marching cubes), VTK (podgląd PNG bez ekranu), ezdxf (rysunki 2D) oraz TripoSR, czyli model 3D z jednego zdjęcia. Sięgaj po ten skill przy zleceniach: zaprojektuj część albo opakowanie z wymiarów w kodzie, CAD w Pythonie, sprawdź czy STL jest szczelny, uprość siatkę, chmura punktów, UV do tekstury, przekrój do DXF, miniatura modelu, zrób model 3D ze zdjęcia produktu. CAD w oknie to freecad, skrypty FreeCAD freecadcmd, kompresja glTF gltfpack, render blender."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-3d (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0027
  program: python-3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "Python 3.12.14"
---

# python-3d — CAD z kodu i przetwarzanie siatek

`python-3d` uruchamia Pythona środowiska `3d/python-3d/srodowisko`: CAD parametryczny (geometria
z parametrów w kodzie, zmiana wymiaru przelicza całość), pełny stos siatek i chmur punktów oraz
TripoSR do rekonstrukcji modelu z jednego zdjęcia. Wszystko na CPU, bez okna.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/python-3d` → `3d/python-3d/srodowisko/bin/python` (Python 3.12.14) |
| CAD | cadquery 2.8.0, cadquery-ocp 7.9.3.1.1, build123d 0.12.0 — obie biblioteki działają w jednym procesie |
| siatki | trimesh 5.1.0, open3d 0.20.0, pymeshlab 2025.7.post1, xatlas 0.0.11, scikit-image 0.26.0, pygltflib 1.16.5 |
| 2D i podgląd | ezdxf 1.4.4, vtk 9.6.2 (bez `DISPLAY` przechodzi na EGL i renderuje poprawnie) |
| TripoSR | kod `3d/triposr/program/run.py`, wagi `modele/3d/triposr`, torch 2.14 CPU, transformers 4.57.6 |

## Koncepcja przed modelowaniem

Model 3D z kodu ma sens, gdy wymiary się zmieniają albo część trzeba odtworzyć. Przed pierwszą linią kodu:

1. Zapisz funkcję części i wymiary sztywne (rozstaw otworów, wymiar płytki) oddzielnie od swobodnych; sztywne trafiają do parametrów.
2. Zdecyduj, czy wynikiem jest STEP (dalsza obróbka w CAD), STL (druk) czy GLB (strona); od tego zależą tolerancje i eksport.
3. Zbuduj, wygeneruj podgląd PNG i obejrzyj go, zanim policzysz objętości; sprawdź szczelność STL.

Banały do ominięcia: bryła bez zaokrągleń i zakładek, wymiary rozsiane po kodzie, eksport bez oględzin.
Szczegóły i wzorzec obudowy: `references/cad-z-kodu.md`, `assets/obudowa-parametryczna.py`.

## Kiedy python-3d, a kiedy inny program

| Zadanie | Program |
|---|---|
| część, obudowa, opakowanie z wymiarów w Pythonie | `python-3d` (cadquery, build123d) |
| szczelność, objętość, boolean, konwersja siatek, glTF | `python-3d` (trimesh) |
| dekymacja z miarą jakości, chmury punktów, UV | `python-3d` (pymeshlab, open3d, xatlas) |
| model 3D z jednego zdjęcia produktu | `python-3d` z TripoSR |
| skrypty FreeCAD, PartDesign, kontrola przed drukiem | `freecadcmd`; okno i MES — `freecad` |
| proste bryły w języku OpenSCAD | `openscad` |
| kompresja glTF pod stronę | `gltfpack`, `gltf-transform` |
| render produktu, scena | `blender`, `blender-produkt`; podgląd — `f3d` |
| rekonstrukcja z serii zdjęć | `colmap`, OpenMVS (`RefineMesh`, `TextureMesh`) |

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

Selektory `>Z` (najwyżej położona ściana) i `|Z` (krawędzie równoległe do Z) wskazują, gdzie działa
kolejna operacja. Zawsze sprawdzaj `is_watertight` przed drukiem i operacjami logicznymi.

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

build123d liczy na dokładnej geometrii B-rep; trimesh na siatce (walec przybliżony 256 bokami),
więc objętości różnią się o ułamek procenta.

### Dekymacja z pomiarem odległości Hausdorffa

```bash przepis
# opcja-spoza-pomocy: --cele — opcja skryptu paczki dekymacja-hausdorff.py
# opcja-spoza-pomocy: --zapisz — opcja skryptu paczki dekymacja-hausdorff.py
H=/danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb
python-3d "$SKILL_DIR/scripts/dekymacja-hausdorff.py" "$H" --cele 0.5,0.2 --zapisz helm-20.ply > wynik.txt
cat wynik.txt
test -s helm-20.ply && echo zapisano
# oczekiwane: cel 0.20: 15452 -> 3090 trojkatow
# oczekiwane: zapisano
```

Liczba trójkątów nic nie mówi o kształcie — miarą jest Hausdorff w % przekątnej: poniżej 0,5%
różnica niewidoczna, do 1% miniatury i podgląd, powyżej 2% widoczna zmiana sylwetki. Skrypt
domyślnie scala bliskie wierzchołki (inaczej siatka z glTF „utyka” na szwach UV), co niszczy UV —
modele z teksturą upraszczaj `gltfpack -si`.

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

### Podgląd PNG przez VTK i przekrój do DXF

```bash przepis
python-3d - <<'PY'
import cadquery as cq, ezdxf
czesc = cq.Workplane("XY").box(60, 40, 10).faces(">Z").workplane().hole(12)
cq.exporters.export(czesc, "czesc.stl"); cq.exporters.export(czesc.section(), "przekroj.dxf")
print("encje dxf", len(ezdxf.readfile("przekroj.dxf").modelspace()))
PY
env -u DISPLAY python-3d "$SKILL_DIR/scripts/podglad-vtk.py" czesc.stl podglad.png --rozmiar 400x300 2>/dev/null
# oczekiwane: encje dxf
# oczekiwane: zapisano podglad.png 400x300
```

### Obudowa parametryczna ze wzorca, kontrola druku i podgląd

```bash przepis
python-3d $SKILL_DIR/assets/obudowa-parametryczna.py --dlugosc 90 --szerokosc 55 --wyjscie ob
python-3d $SKILL_DIR/scripts/kontrola-siatki.py ob-korpus.stl
python-3d $SKILL_DIR/scripts/kontrola-siatki.py ob-pokrywa.stl | tail -n 1
env -u DISPLAY python-3d $SKILL_DIR/scripts/podglad-vtk.py ob-korpus.stl ob.png --rozmiar 400x300 2>/dev/null
# oczekiwane: korpus
# oczekiwane: wymiary 90.0 x 55.0 x 25.0
# oczekiwane: wynik: nadaje sie do druku
# oczekiwane: zapisano ob.png 400x300
```

Słupki śrub wnikają w ściankę o 0,5 mm: styczność bez nakładania dawała siatkę nieszczelną.

### Kontrola wykrywa nieszczelną siatkę i naprawia dziurę

```bash przepis
python-3d - <<'PY'
import trimesh
m = trimesh.creation.box((10, 10, 10))
m.faces = m.faces[:-2]
m.export("dziura.stl")
PY
python-3d $SKILL_DIR/scripts/kontrola-siatki.py dziura.stl || echo "kod=$?"
python-3d $SKILL_DIR/scripts/kontrola-siatki.py dziura.stl --napraw naprawiona.stl | tail -n 1
python-3d $SKILL_DIR/scripts/kontrola-siatki.py naprawiona.stl | tail -n 1
# oczekiwane: siatka nieszczelna
# oczekiwane: kod=1
# oczekiwane: wynik: nie nadaje sie do druku
# oczekiwane: wynik: nadaje sie do druku
```

### Model 3D z jednego zdjęcia (TripoSR)

```bash przepis
# limit: 400
# opcja-spoza-pomocy: --no-remove-bg — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --device — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --pretrained-model-name-or-path — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --mc-resolution — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --model-save-format — pomoc run.py TripoSR (python-3d run.py --help)
# opcja-spoza-pomocy: --output-dir — pomoc run.py TripoSR (python-3d run.py --help)
T=/danaco-nexus/danaco-programs/3d/triposr/program
mkdir -p tsr/0
OMP_NUM_THREADS=8 python-3d "$T/run.py" "$T/examples/chair.png" --no-remove-bg --device cpu \
  --pretrained-model-name-or-path /danaco-nexus/danaco-programs/modele/3d/triposr \
  --mc-resolution 128 --model-save-format glb --output-dir tsr > tsr.log 2>&1
python-3d -c 'import trimesh; m = trimesh.load("tsr/0/mesh.glb", force="mesh"); print("trojkatow powyzej 1000", len(m.faces) > 1000)'
# oczekiwane: trojkatow powyzej 1000
```

Pod `nice` z 8 wątkami: około 33 s przy `--mc-resolution 128`, około 80 s przy domyślnym 256.
Zdjęcie własne przygotuj: produkt na jednolitym szarym tle, wycięty (`rembg`), wyśrodkowany;
z `--no-remove-bg` katalog `<wyjście>/0` musi istnieć przed uruchomieniem. `--bake-texture` daje
atlas tekstury zamiast kolorów wierzchołków.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FileNotFoundError` przy eksporcie TripoSR | brak katalogu `<wyjście>/0` przy `--no-remove-bg` | `mkdir -p wyjscie/0` przed uruchomieniem |
| TripoSR próbuje pobierać z Hugging Face | nie podano lokalnych wag | `--pretrained-model-name-or-path /danaco-nexus/danaco-programs/modele/3d/triposr` |
| dekymacja zatrzymuje się na połowie | siatka z glTF pocięta na szwach UV | scalenie wierzchołków (niszczy UV) albo `gltfpack -si` |
| `pymeshlab.__version__` daje `AttributeError` | atrybutu nie ma | `importlib.metadata.version("pymeshlab")` |
| ostrzeżenie VTK „bad X server connection” | brak `DISPLAY` | informacja: VTK przechodzi na EGL i renderuje poprawnie |
| obraz VTK z obciętymi narożnikami | zakres odcinania kamery po obrocie | `ResetCamera()` po `Azimuth`/`Elevation` (robi to skrypt paczki) |
| xatlas zwiększa liczbę wierzchołków | duplikaty na szwach UV | zachowanie poprawne |
| STL nieszczelny, choć CAD pokazuje bryłę poprawną | bryły styczne bez nakładania | zakładka kilku dziesiątych milimetra przy `union` (`references/cad-z-kodu.md`) |
| boolean daje nieszczelny wynik | wejście nieszczelne | `trimesh.repair.fill_holes`, kontrola `is_watertight` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/cad-z-kodu.md` | modelujesz część albo obudowę: kolejność operacji, selektory, tolerancje druku, błędy CadQuery |
| `references/siatki-naprawa-i-kontrola.md` | masz cudzą siatkę: kontrola, naprawa, operacje logiczne, uproszczenie z miarą, UV, chmury punktów |
| `references/model-ze-zdjecia.md` | robisz model z jednego zdjęcia: przygotowanie, ocena, wady i poprawki TripoSR |
| `scripts/kontrola-siatki.py` | przed drukiem i operacją logiczną: szczelność, części, objętość, opcjonalna naprawa |
| `scripts/dekymacja-hausdorff.py` | upraszczasz siatkę i musisz wiedzieć, ile kształtu tracisz |
| `scripts/podglad-vtk.py` | potrzebujesz miniatury PNG siatki STL, OBJ, PLY albo GLB bez Blendera |
| `assets/obudowa-parametryczna.py` | wzorzec obudowy z pokrywą do zmiany parametrów (korpus STEP i STL, pokrywa STL) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `SKILL.md`
