---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/mesh-repair-and-verification.md
temat: "Siatki 3D w trimesh, PyMeshLab i Open3D: kontrola szczelności, naprawa, boolean, dekymacja z miarą, UV, chmury punktów, glTF"
---

# Siatki: kontrola, naprawa, uproszczenie

## Kiedy czytać ten plik

Gdy dostajesz cudzą siatkę (STL, OBJ, GLB, PLY) albo wynik skanu, rekonstrukcji lub modelu ze zdjęcia i musisz ją
sprawdzić, naprawić, uprościć, przekonwertować albo przygotować pod teksturę. Siatkę z CAD kontroluje
`3d-print-verification.md`; tu jest wszystko, co zaczyna się od pliku siatki.

## Kolejność pracy

1. **Kontrola:** `python-3d $SKILL_DIR/scripts/kontrola-siatki.py plik.stl` — szczelność, spójność orientacji,
   części, ścianki zdegenerowane; kod 1 oznacza usterkę. Analiza idzie na kopii ze scalonymi wierzchołkami,
   więc szwy UV w GLB nie udają dziur (model sf3d: 294 „części” przed scaleniem, 1 po).
2. **Naprawa:** `--napraw poprawiona.stl` scala wierzchołki, usuwa ścianki zdegenerowane, ujednolica normalne
   i zasypuje małe dziury. Dużych dziur (brakujące płaty) to nie naprawia.
3. **Uproszczenie** (`scripts/dekymacja-hausdorff.py`) z pomiarem odległości, nigdy „na oko”.
4. **Podgląd** (`scripts/podglad-vtk.py`) po każdej naprawie lub uproszczeniu: liczby nie pokazują dziury w
   ścianie ani odwróconej powierzchni.
5. **Konwersja** i eksport (`export-and-formats.md`).

## Szczelność i naprawa

| Wynik kontroli | Znaczenie | Działanie |
|---|---|---|
| nieszczelna, brak krawędzi otwartych | krawędź wspólna dla czterech ścianek (styczność brył) | popraw źródło w CAD (nakładka 0,5 mm); naprawa siatki to obejście |
| nieszczelna, są otwarte krawędzie | dziury | `trimesh.repair.fill_holes`; duże dziury: PyMeshLab `meshing_close_holes` |
| ujemna objętość | normalne odwrócone | `trimesh.repair.fix_normals`, `fix_inversion` |
| wiele części | wyspy, odpryski ze skanu lub rekonstrukcji | zostaw największą: `max(m.split(), key=lambda x: len(x.faces))` |
| ścianki zdegenerowane | trójkąty o zerowym polu | `m.update_faces(m.nondegenerate_faces())` |
| nieszczelna po `kontrola-siatki`, a model ma teksturę | szwy UV | nic do naprawy; kontrola scala wierzchołki sama |

Zmierzone: sześcian z usuniętymi dwoma ściankami jest nieszczelny, po `fill_holes` szczelny. Model TripoSR
(siatka 256, 110 tys. trójkątów) po scaleniu nadal nieszczelny i złożony z 12 części — takiej siatki nie
naprawia się „na pewno”, tylko ocenia podglądem i używa jako szkicu (`model-from-photo.md`).

## Operacje logiczne

`trimesh.boolean.difference/union/intersection` wymagają siatek szczelnych; wynik nieszczelny oznacza wadę
wejścia. W tym środowisku silnikiem jest `blender` z PATH (`trimesh.boolean.engines_available`), więc każde
wywołanie uruchamia Blendera, a manifold3d nie jest zainstalowany. Dla brył z CAD wykonuj operacje w CadQuery lub
build123d (dokładny B-rep), siatki zostaw na eksport. Walec w trimesh to wielokąt (`sections=`): objętość
różni się od dokładnej o ułamek procenta (zmierzone dla `sections=256`: wynik różnicy sześcianu i walca różnił się
o mniej niż 1%).

## Uproszczenie z miarą

```bash
python-3d $SKILL_DIR/scripts/dekymacja-hausdorff.py plik.glb --cele 0.5,0.2 --zapisz wynik.ply
```

Wypisuje liczbę trójkątów i odległość Hausdorffa w procentach przekątnej obwiedni dla każdego celu (ułamek
trójkątów do zachowania). Progi: poniżej 0,5% różnica niewidoczna, do 1% miniatury i podgląd, powyżej 2%
widoczna zmiana sylwetki. Zmierzone: DamagedHelmet 15 452 → 3090 trójkątów przy Hausdorffie 0,91% przekątnej.
Siatka po wygładzeniu (np. po fotogrametrii z dużą wagą regularyzacji) znosi decymację do 30% ścian z odległością
rzędu 0,03% przekątnej; siatka szorstka gubi detal szybciej. Modele z teksturą upraszczaj `gltfpack -si`:
scalanie wierzchołków niszczy UV.

## UV i tekstura

`xatlas.parametrize(wierzcholki, scianki)` zwraca mapowanie wierzchołków, ścianki i współrzędne UV w zakresie
0–1. Liczba wierzchołków rośnie (duplikaty na szwach) — to zachowanie poprawne. Atlas nakładaj na siatkę przed
eksportem do GLB; teksturę rysuj poza tym środowiskiem (Blender: wypiekanie, `blender`). Model, który ma już UV
i teksturę z `sf3d`, zostaw w spokoju.

## Chmury punktów (Open3D)

| Zadanie | Zapis |
|---|---|
| próbkowanie siatki | `mesh.sample_points_poisson_disk(n)` (równomierne) |
| zmniejszenie gęstości | `chmura.voxel_down_sample(rozmiar)` |
| normalne przed rekonstrukcją | `chmura.estimate_normals()` |
| siatka z chmury | `TriangleMesh.create_from_point_cloud_poisson(chmura, depth=8)` |
| siatka z pola skalarnego | `skimage.measure.marching_cubes(pole, level=0)` → `trimesh.Trimesh(v, f)` |
| promienie, odległość do powierzchni | `o3d.t.geometry.RaycastingScene` (szybkie; trimesh ray nie działa bez rtree) |

## glTF i konwersje

`trimesh.load(plik, force="mesh")` czyta STL, OBJ, PLY, GLB; `m.export("x.glb")` zapisuje GLB. glTF ma oś Y do góry
— do podglądu użyj `podglad-vtk.py plik.glb:y`. Przed wysłaniem GLB na stronę: `gltfpack -cc` albo
`gltf-transform` (`integrations.md`). Siatka z CAD (STL) nie ma kolorów ani UV; GLB z niej to sama geometria.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/mesh-repair-and-verification.md`
