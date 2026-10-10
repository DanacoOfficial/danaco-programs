---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/siatki-naprawa-i-kontrola.md
temat: "Siatki 3D w trimesh, PyMeshLab i Open3D: kontrola szczelności, naprawa, operacje logiczne, dekymacja, UV, konwersje i chmury punktów"
---

# Siatki: kontrola, naprawa, uproszczenie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dostajesz cudzą siatkę (STL, OBJ, GLB, PLY) albo wynik skanowania i musisz ją
sprawdzić, naprawić, uprościć, przekonwertować albo przygotować pod tekstury.

## Kolejność pracy

1. **Kontrola:** `python-3d $SKILL_DIR/scripts/kontrola-siatki.py plik.stl` — szczelność, spójność orientacji,
   części, ścianki zdegenerowane; kod 1 oznacza usterkę.
2. **Naprawa:** `--napraw poprawiona.stl` scala wierzchołki, usuwa ścianki zdegenerowane, ujednolica normalne
   i zasypuje małe dziury. Dziur dużych (brakujące płaty) to nie naprawia.
3. **Uproszczenie** (`scripts/dekymacja-hausdorff.py`) z pomiarem odległości, nigdy „na oko”.
4. **Konwersja** i eksport: STL do druku, GLB do strony, PLY do dalszej obróbki, STEP tylko z CAD.

## Szczelność i naprawa

| Wynik kontroli | Znaczenie | Działanie |
|---|---|---|
| nieszczelna, brak krawędzi otwartych | krawędź wspólna dla czterech ścianek (styczność brył) | popraw źródło, nałóż bryły; naprawa siatki jest obejściem |
| nieszczelna, są otwarte krawędzie | dziury | `fill_holes`; duże dziury domknij w PyMeshLab (`meshing_close_holes`) |
| ujemna objętość | normalne odwrócone | `trimesh.repair.fix_normals`, `fix_inversion` |
| wiele części | wyspy, odpryski ze skanu | zostaw największą: `max(m.split(), key=lambda x: len(x.faces))` |
| ścianki zdegenerowane | trójkąty o zerowym polu | `m.update_faces(m.nondegenerate_faces())` |

Sprawdzone na serwerze: sześcian z usuniętymi dwoma ściankami jest nieszczelny, a po `fill_holes` szczelny.

## Operacje logiczne

`trimesh.boolean.difference/union/intersection` wymagają siatek szczelnych; wynik nieszczelny oznacza
wadę wejścia. Dla brył z CAD wykonuj operacje w CadQuery lub build123d (dokładny B-rep), a siatki zostaw
na eksport. Walec w trimesh to wielokąt (`sections=`): objętość różni się od dokładnej o ułamek procenta.

## Uproszczenie z miarą

`scripts/dekymacja-hausdorff.py plik --cele 0.5,0.2 --zapisz wynik.ply` wypisuje liczbę trójkątów i odległość
Hausdorffa w procentach przekątnej. Progi: poniżej 0,5% różnica niewidoczna, do 1% miniatury i podgląd,
powyżej 2% widoczna zmiana sylwetki. Siatka po wygładzeniu (np. po fotogrametrii z dużą wagą regularyzacji)
znosi decymację do 30% ścian z odległością rzędu 0,03% przekątnej; siatka szorstka gubi detal szybciej.
Modele z teksturą upraszczaj `gltfpack -si`: scalanie wierzchołków niszczy UV.

## UV i tekstura

`xatlas.parametrize(wierzcholki, scianki)` zwraca mapowanie wierzchołków, ścianki i współrzędne UV
w zakresie 0–1. Liczba wierzchołków rośnie (duplikaty na szwach) — to zachowanie poprawne. Atlas
nakładaj na siatkę przed eksportem do GLB; teksturę rysuj poza tym środowiskiem.

## Chmury punktów (Open3D)

Próbkowanie: `mesh.sample_points_poisson_disk(n)` daje równomierne punkty; `estimate_normals()` przed
rekonstrukcją powierzchni; `voxel_down_sample(rozmiar)` zmniejsza gęstość. Siatka z pola skalarnego:
`skimage.measure.marching_cubes` zwraca wierzchołki i ścianki, które trimesh składa w siatkę.

## Podgląd

`env -u DISPLAY python-3d $SKILL_DIR/scripts/podglad-vtk.py plik.stl podglad.png --rozmiar 800x600`
(`--azymut`, `--elewacja`). Obejrzyj PNG po każdej naprawie lub uproszczeniu: liczby nie pokazują
dziury w ścianie ani odwróconej powierzchni.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/siatki-naprawa-i-kontrola.md`
