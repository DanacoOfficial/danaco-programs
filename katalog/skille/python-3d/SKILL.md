---
name: python-3d
description: "Środowisko Pythona „3d\" na serwerze Nexusa — pełny stos CAD i przetwarzania siatek 3D bez okna: cadquery (parametryczny CAD z kodu — DZIAŁA), trimesh (wczytywanie/naprawa/operacje logiczne na siatkach), Open3D (chmury punktów), PyMeshLab (dekymacja/upraszczanie, licencja GPL3), VTK (render offscreen), skimage/marching cubes (siatka z pola skalarnego), xatlas (rozkładanie UV), pygltflib/glTF, ezdxf (rysunki 2D DXF). UWAGA — `build123d` NIE DZIAŁA na tym serwerze (konflikt pakietów OCP, zweryfikowany błąd importu) i `TripoSR` (obraz→3D) też NIE DZIAŁA (niezgodność wersji `transformers` z wgranym checkpointem) — użyj `cadquery` zamiast `build123d` do CAD parametrycznego. Sięgaj po ten skill do MODELOWANIA PARAMETRYCZNEGO Z KODU (produkt, część mechaniczna, opakowanie), NAPRAWY/UPRASZCZANIA/KONWERSJI siatek 3D, przygotowania modeli pod web (glTF, UV) albo druk (STL/STEP), rysunków technicznych 2D z przekroju bryły. Słowa kluczowe: CAD, cadquery, trimesh, mesh, STL, STEP, glTF, Open3D, PyMeshLab, VTK, marching cubes, UV unwrap, DXF, model 3D."
---

# Środowisko „3d" (CAD i przetwarzanie siatek) na serwerze Nexusa

## 1. Do czego służy, mocne strony, kiedy NIE używać

To środowisko Pythona (172 pakiety — największe pod względem liczby zależności w tej partii)
łączy **CAD parametryczny z kodu** (`cadquery`, teoretycznie też `build123d` — patrz pułapka
niżej) z **kompletnym stosem przetwarzania siatek 3D**: `trimesh` (operacje ogólnego przeznaczenia,
naprawa, boolean), `Open3D` (chmury punktów, rejestracja), `PyMeshLab` (dekymacja/upraszczanie
wysokiej jakości), `VTK` (render offscreen, wizualizacja naukowa), `scikit-image` (marching cubes —
siatka z danych wolumetrycznych), `xatlas` (UV unwrapping — przygotowanie tekstur), `pygltflib`
(format glTF/GLB — standard web/AR/gier) i `ezdxf` (rysunki techniczne 2D). To jest **jedyne
środowisko Nexusa z pełnym CAD parametrycznym** — modelowanie „z kodu" (parametry → geometria),
nie ręczne rysowanie w interfejsie graficznym.

**Mocne strony (sprawdzone na tym serwerze, rozdział 4):**
- **`cadquery` w pełni działa** — parametryczna część (płytka z otworem i fazowaniem) zbudowana i
  wyeksportowana do STEP+STL w **0,24 s łącznie** (przepis 1), wynik zweryfikowany jako szczelny
  (`watertight`) przez `trimesh` (przepis 2).
- **`trimesh.boolean` (operacje logiczne) działa od razu**, bez dodatkowej konfiguracji backendu —
  różnica brył (box minus cylinder) dała poprawną, szczelną siatkę (przepis 3).
- **`Open3D` i `PyMeshLab` razem dają pełny potok upraszczania/próbkowania** — z jednej siatki:
  chmura punktów Poissona, downsampling wokselowy, dekymacja quadric do 25% trójkątów przy
  zachowaniu kształtu (przepisy 4–5).
- **`VTK` renderuje bez widocznego okna (offscreen) do PNG w ułamku sekundy** (przepis 6),
  przydatne do automatycznych podglądów/miniatur modeli — **wymaga jednak działającego
  `DISPLAY`** (zweryfikowana pułapka, patrz przepis 6), nie jest w pełni bezokienny.
- **Cały łańcuch CAD → siatka → glTF → UV → rysunek 2D działa jedną biblioteką za drugą** bez
  ręcznej konwersji formatów pośrednich (przepisy 7–9, 12).

**Stan po naprawie 28.09.2026 (sprawdzone uruchomieniem):**
- **`cadquery` i `build123d` działają w jednym procesie** — zestaw: cadquery 2.8.0, cadquery-ocp
  7.9.3.1.1 (z VTK), **build123d 0.12.0** (ostatnie wydanie na OCP 7.9; 0.13 wymaga OCP 8 bez VTK
  i psuje cadquery). Ten sam prostopadłościan z otworem w obu bibliotekach: 520 ścian, 937,19 mm³.
- **`TripoSR` (zdjęcie → siatka 3D) działa** — środowisko ma przypięte transformers 4.57.6 (TripoSR
  wczytuje wagi DINO wprost; transformers 5 zmienił nazwy kluczy). Z `examples/chair.png` powstaje
  siatka ok. 42 tys. wierzchołków w ok. 16 s na CPU. Dwie pułapki: (1) tło usuwaj sam (`rembg`,
  model `u2net` albo domyślny) i uruchamiaj `run.py --no-remove-bg`; (2) przy tej opcji `run.py` nie
  zakłada katalogu `<wyjście>/0` — załóż go przed uruchomieniem, inaczej eksport kończy się
  `FileNotFoundError`.

**Kiedy NIE używać / czym zastąpić:**
- **Render fotorealistyczny/animacja** — `blender` (osobny skill/program), nie `VTK` (VTK tu tylko
  do szybkich podglądów technicznych, nie do jakości produkcyjnej).
- **Fotogrametria (zdjęcia → chmura punktów)** — `colmap`/`openmvs` (osobne skille), nie to
  środowisko.
- **Prosta konwersja formatu bez edycji geometrii** — `gltf-transform`/`gltfpack` (Node, osobne
  skille) bywają szybsze do samej optymalizacji glTF niż pisanie tego w Pythonie.
- **Usuwanie tła ze zdjęcia** — mimo że `rembg` jest zainstalowany W TYM środowisku (zależność
  potoku TripoSR), używaj dedykowanego skilla `rembg`, nie importuj go stąd do niezwiązanych zadań.

## 2. Uruchamianie na serwerze Nexusa

Środowisko leży pod `/danaco-nexus/danaco-programs/3d/python-3d/srodowisko`. **Polecenie `python-3d`
istnieje w `/danaco-nexus/danaco-programs/bin` i działa poprawnie** (stan po naprawie 28.09 — skrypt-uruchamiacz
`exec`, nie dowiązanie symboliczne; zweryfikowano: `python-3d -c "import trimesh"` → działa).
Równoważna pełna ścieżka:
```bash
/danaco-nexus/danaco-programs/3d/python-3d/srodowisko/bin/python skrypt.py
```

**Wersje (sprawdzone):** Python 3.12.14, **cadquery 2.8.0**, **cadquery-ocp 7.9.3.1.1** (+
`cadquery-ocp-novtk`/`cadquery-ocp-proxy`, konflikt opisany wyżej), **trimesh 5.1.0**,
**open3d 0.20.0**, **pymeshlab 2025.7.post1**, **vtk 9.6.2**, **scikit-image 0.26.0**,
**xatlas 0.0.11**, **pygltflib 1.16.5**, **ezdxf 1.4.4**, **build123d 0.12.0**, **torch 2.14.0+cpu**/**torchvision**/**transformers 4.57.6**
(przypięte dla TripoSR), **numba**/**scipy**/**matplotlib** (obliczenia
pomocnicze).

**Modele na dysku:** `/danaco-nexus/danaco-programs/modele/3d/triposr` (1,6 GB, checkpoint TripoSR; `config.json` DINO w
`HF_HOME=/danaco-nexus/danaco-cache/huggingface`). Katalog `/danaco-nexus/danaco-programs/3d/triposr/program` zawiera kod źródłowy
narzędzia (`run.py`, moduł `tsr`).

**Piaskownica, bez GPU, offline gdzie to możliwe:** wszystkie testy poniżej działały w pełni
lokalnie i offline, poza próbą uruchomienia TripoSR, która próbowała pobrać dodatkowy komponent
`facebook/dino-vitb16` z Hugging Face — ta sama pułapka `HF_HUB_OFFLINE=1` co w skillach
`python-wiedza`/`python-obrazy` (domyślnie włączony offline blokuje pobranie z czytelnym błędem;
po naprawie wszystko potrzebne leży na dysku i TripoSR działa bez sieci).

## 3. Przegląd operacji istotnych w praktyce

| Operacja | Biblioteka | Kiedy |
|---|---|---|
| `cq.Workplane("XY").box(...).faces(">Z")...` | cadquery | CAD parametryczny — DZIAŁAJĄCE narzędzie na tym serwerze |
| `trimesh.load(plik)` | trimesh | wczytanie dowolnego formatu siatki (STL/OBJ/glTF/PLY...) |
| `mesh.is_watertight`/`.volume`/`.area` | trimesh | walidacja jakości siatki przed drukiem 3D/dalszą obróbką |
| `trimesh.boolean.difference/union/intersection([...])` | trimesh | operacje logiczne na bryłach |
| `o3d.io.read_triangle_mesh`/`sample_points_poisson_disk` | Open3D | konwersja siatka→chmura punktów, próbkowanie |
| `pymeshlab.MeshSet()` + `meshing_decimation_quadric_edge_collapse` | pymeshlab | wysokiej jakości upraszczanie siatki |
| `vtk.vtkRenderWindow().SetOffScreenRendering(1)` | VTK | render podglądu do PNG bez okna |
| `skimage.measure.marching_cubes(pole, level=0)` | scikit-image | siatka z danych wolumetrycznych/pola skalarnego |
| `xatlas.parametrize(vertices, faces)` | xatlas | rozkładanie UV pod tekstury |
| `mesh.export("plik.glb")` | trimesh | eksport do glTF binarnego (web/AR/gry) |
| `ezdxf.new()`/`msp.add_lwpolyline(...)` | ezdxf | rysunek techniczny 2D (DXF) |
| `cq.exporters.export(czesc.section(), "plik.dxf")` | cadquery+ezdxf | przekrój bryły CAD jako rysunek 2D |

## 4. Przepisy krok po kroku (przetestowane na tym serwerze)

### 1. cadquery: parametryczna część (płytka z otworem i fazowaniem), eksport STEP+STL

```python
import cadquery as cq
czesc = (cq.Workplane("XY").box(60, 40, 10)
         .faces(">Z").workplane().hole(12)
         .edges("|Z").chamfer(1.5))
cq.exporters.export(czesc, "czesc.step")
cq.exporters.export(czesc, "czesc.stl")
```
Wynik próby: budowa geometrii **0,217 s**, eksport obu formatów **0,026 s**, STEP **34 370 B**,
STL **26 884 B**. Składnia „fluent" (łańcuch wywołań, selektory `>Z`/`|Z` do wyboru
ścian/krawędzi względem osi) jest zwięzła do parametrycznych części mechanicznych — zmiana
wymiaru to zmiana jednej liczby w kodzie, cała geometria przelicza się od nowa.

### 2. trimesh: walidacja siatki po eksporcie z CAD

```python
mesh = trimesh.load("czesc.stl")
print(mesh.is_watertight, mesh.volume, mesh.area, mesh.bounds)
```
Wynik próby: **536 trójkątów, 268 wierzchołków**, `watertight=True`, objętość **22 824,50 mm³**,
pole powierzchni **6 906,70 mm²**, bounding box zgodny z zadanymi wymiarami (60×40×10 mm, z
uwzględnieniem fazowania krawędzi). **Zawsze sprawdzaj `is_watertight` po eksporcie z CAD/przed
drukiem 3D** — siatka nieszczelna (dziury w powierzchni) psuje druk 3D i wiele dalszych operacji
(np. `trimesh.boolean`, przepis 3, wymaga szczelnych wejść dla poprawnego wyniku).

### 3. trimesh: operacja logiczna (boolean) między dwiema bryłami

```python
box = trimesh.creation.box(extents=[20, 20, 20])
cyl = trimesh.creation.cylinder(radius=8, height=30)
wynik = trimesh.boolean.difference([box, cyl])
```
Wynik próby: **zadziałało bez dodatkowej konfiguracji** (żadnego osobnego silnika boolean do
zainstalowania) — wynikowa siatka **272 trójkąty**, `watertight=True`. Przydatne do szybkich
operacji logicznych na prymitywach bez pełnego CAD (`cadquery` ma własne, bardziej rozbudowane
operacje logiczne przez `.cut()`/`.union()`, ale `trimesh.boolean` jest wygodniejsze, gdy dane
wejściowe już są siatkami, nie parametrycznym CAD).

### 4. Open3D: chmura punktów z siatki, downsampling, normalne

```python
import open3d as o3d
o3d_mesh = o3d.io.read_triangle_mesh("czesc.stl")
chmura = o3d_mesh.sample_points_poisson_disk(number_of_points=3000)
chmura_ds = chmura.voxel_down_sample(voxel_size=2.0)
chmura_ds.estimate_normals()
o3d.io.write_point_cloud("chmura.ply", chmura_ds)
```
Wynik próby: 3000 punktów próbkowania Poissona → **1690 punktów** po redukcji wokselowej (2 mm) —
spadek o 44% przy zachowaniu równomiernego pokrycia powierzchni (redukcja wokselowa, w
odróżnieniu od losowego podpróbkowania, nie zostawia „dziur" w gęściej próbkowanych obszarach).
Przydatne do przygotowania chmury punktów pod dalszą analizę (rejestracja, porównanie kształtów)
z siatki CAD/skanu.

### 5. PyMeshLab: dekymacja (uproszczenie) siatki metodą quadric edge collapse

```python
import pymeshlab
ms = pymeshlab.MeshSet()
ms.load_new_mesh("czesc.stl")
ms.meshing_decimation_quadric_edge_collapse(targetfacenum=ms.current_mesh().face_number() // 4)
ms.save_current_mesh("czesc_uproszczona.stl")
```
Wynik próby: **536 → 134 trójkątów** (redukcja do dokładnie zadanych 25%), plik **6 784 B**
(wobec 26 884 B oryginału). Algorytm quadric edge collapse zachowuje kształt lepiej niż proste
losowe usuwanie trójkątów — standardowy wybór do redukcji liczby wielokątów pod web/gry (LOD —
level of detail) albo przed operacjami wymagającymi mniejszej siatki (symulacje, druk szybkiego
podglądu). **Uwaga:** `pymeshlab.__version__` NIE ISTNIEJE jako atrybut (`AttributeError`) —
sprawdzaj wersję przez `importlib.metadata`, nie przez atrybut modułu.

### 6. VTK: render offscreen do PNG (bez okna/DISPLAY)

```python
reader = vtk.vtkSTLReader(); reader.SetFileName("czesc.stl"); reader.Update()
mapper = vtk.vtkPolyDataMapper(); mapper.SetInputConnection(reader.GetOutputPort())
actor = vtk.vtkActor(); actor.SetMapper(mapper)
renderer = vtk.vtkRenderer(); renderer.AddActor(actor); renderer.SetBackground(1, 1, 1)
render_window = vtk.vtkRenderWindow()
render_window.SetOffScreenRendering(1)          # KLUCZOWE — bez tego próbuje otworzyć okno
render_window.AddRenderer(renderer); render_window.SetSize(400, 300)
renderer.ResetCamera(); render_window.Render()
w2if = vtk.vtkWindowToImageFilter(); w2if.SetInput(render_window); w2if.Update()
writer = vtk.vtkPNGWriter(); writer.SetFileName("render_vtk.png")
writer.SetInputConnection(w2if.GetOutputPort()); writer.Write()
```
Wynik próby: PNG **2 718 B**, obraz poprawny — bryła w kolorze lawendowym z widocznym otworem i
fazowanymi krawędziami. **Zweryfikowana pułapka: `SetOffScreenRendering(1)` NIE zwalnia z
potrzeby działającego `DISPLAY`.** Powtórzono test z `env -u DISPLAY` (bez zmiennej) — polecenie
zakończyło się bez błędu i zapisało plik PNG podobnego rozmiaru (2 201 B), ale ze stderr
`WARN| bad X server connection. DISPLAY=`, a **obraz wynikowy był pusty** (widoczny tylko okrąg
otworu jako cienka linia, brak wypełnienia bryły kolorem/cieniowaniem — porównano oba PNG
wizualnie). Wniosek: wheel PyPI `vtk` na Linuksie jest oparty o GLX i **realnie potrzebuje
działającego serwera X** (na tym serwerze `DISPLAY=:99`, działający stale) — `SetOffScreenRendering
(1)` unika tworzenia WIDOCZNEGO okna, ale nie eliminuje zależności od X. Zawsze uruchamiaj skrypty
z VTK z `DISPLAY=:99` ustawionym, nie zakładaj pełnej niezależności od serwera X.

### 7. Eksport glTF (.glb) + weryfikacja struktury

```python
mesh.export("czesc.glb")
from pygltflib import GLTF2
gltf = GLTF2().load("czesc.glb")
print(len(gltf.meshes), len(gltf.accessors), len(gltf.buffers))
```
Wynik próby: `czesc.glb` **10 512 B**, struktura zweryfikowana: **1 mesh, 2 accessory, 1 bufor** —
`trimesh.export()` generuje poprawny, zgodny ze specyfikacją plik glTF binarny bez dodatkowych
kroków; `pygltflib` służy tu jako niezależna weryfikacja poprawności struktury (nie tylko „plik
się zapisał", ale „plik parsuje się z powrotem zgodnie ze specyfikacją glTF").

### 8. xatlas: rozkładanie UV (przygotowanie pod teksturowanie)

```python
import xatlas
vmapping, indices, uvs = xatlas.parametrize(mesh.vertices, mesh.faces)
```
Wynik próby: **268 → 552 wierzchołków** po rozdzieleniu na atlas UV (wierzchołki na szwach UV
muszą być zduplikowane — normalne zjawisko przy unwrappingu, nie błąd), współrzędne UV w
prawidłowym zakresie **0,000–1,000**. Krok obowiązkowy przed nałożeniem tekstury na model bez
gotowych współrzędnych UV (np. wygenerowany proceduralnie albo z CAD, gdzie UV nie istnieją z
definicji).

### 9. ezdxf: rysunek techniczny 2D (niezależnie od CAD 3D)

```python
doc = ezdxf.new("R2010")
msp = doc.modelspace()
msp.add_lwpolyline([(0, 0), (60, 0), (60, 40), (0, 40), (0, 0)], dxfattribs={"layer": "obrys"})
msp.add_circle((30, 20), radius=6, dxfattribs={"layer": "otwor"})
doc.saveas("przekroj.dxf")
```
Wynik próby: plik **15 533 B**, odczyt z powrotem (`ezdxf.readfile`) dał **2 encje** (polilinia +
okrąg) — round-trip bez utraty danych. Przydatne do generowania rysunków 2D niezależnie od modelu
3D (np. szablon do cięcia laserowego/CNC z samych wymiarów, bez przechodzenia przez CAD 3D).

### 10. Marching cubes (scikit-image): siatka z pola skalarnego bez CAD

```python
from skimage import measure
xx, yy, zz = np.mgrid[-1:1:40j, -1:1:40j, -1:1:40j]
pole = xx**2 + yy**2 + zz**2 - 0.6**2
werteksy, trojkaty, normalne, _ = measure.marching_cubes(pole, level=0)
kula = trimesh.Trimesh(vertices=werteksy, faces=trojkaty)
```
Wynik próby: siatka kuli **2592 wierzchołki, 5180 trójkątów**, `watertight=True` — poprawna,
zamknięta siatka wygenerowana z czystej matematyki (funkcja odległości/pole skalarne), nie z
gotowej geometrii CAD. Wzorzec przydatny do wizualizacji wyników symulacji/danych wolumetrycznych
(np. skan CT, pole gęstości) jako siatki 3D gotowej do dalszej obróbki tym samym stosem narzędzi.

### 11. matplotlib: szybki podgląd 3D siatki bez otwierania w programie CAD

```python
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
fig = plt.figure(figsize=(5, 5)); ax = fig.add_subplot(111, projection="3d")
ax.add_collection3d(Poly3DCollection(mesh.vertices[mesh.faces], alpha=0.6, facecolor="lightblue"))
plt.savefig("podglad_mpl.png", dpi=100)
```
Wynik próby: PNG **89 125 B** — cięższy niż render VTK (przepis 6). **Obejrzano wynik:**
ogólny gabaryt bryły widoczny poprawnie, ale wokół krawędzi otworu widać wyraźne artefakty
przenikania powierzchni („kolce") — `Poly3DCollection` nie robi poprawnego sortowania głębi
(z-ordering) dla wklęsłej geometrii (otwór, fazowania), w odróżnieniu od VTK, który renderuje
przez prawdziwy silnik graficzny z buforem głębi. **Praktyczny wniosek:** ten podgląd nadaje się
do zgrubnej kontroli gabarytów/proporcji wprost w skrypcie Pythona (bez zapisywania pliku
pośredniego), ale NIE do oceny jakości powierzchni ani prezentacji klientowi — do tego zawsze
VTK (przepis 6) albo `f3d`/Blender.

### 12. cadquery: eksport przekroju 2D bryły do DXF (CAD 3D → rysunek techniczny)

```python
czesc = cq.Workplane("XY").box(60, 40, 10).faces(">Z").workplane().hole(12)
cq.exporters.export(czesc.section(), "przekroj_cadquery.dxf")
```
Wynik próby: plik **15 906 B** — `.section()` daje płaski przekrój bryły 3D w bieżącej płaszczyźnie
roboczej, eksportowany bezpośrednio do DXF przez `cadquery` (wewnętrznie korzysta z `ezdxf`).
Domyka łańcuch CAD parametryczny → rysunek techniczny bez ręcznego przepisywania wymiarów do
osobnego narzędzia 2D — jedno źródło prawdy (kod CAD) dla modelu 3D i jego dokumentacji 2D.

### 13. Dekymacja z miarą jakości: odległość Hausdorffa (sprawdzone 01.10.2026)

Liczba trójkątów po uproszczeniu nic nie mówi o tym, czy kształt się zachował. Miarą jest **odległość
Hausdorffa** między siatką uproszczoną a oryginałem, wyrażona w % przekątnej bryły otaczającej
(`ms.get_hausdorff_distance(sampledmesh=…, targetmesh=…, samplenum=200000)` → `max`, `mean`, `RMS`).
Pomiar na `DamagedHelmet.glb` (15 452 trójkątów, eksport `trimesh` → PLY, skrypt
`references/dekymacja_hausdorff.py`, każdy wariant < 0,2 s):

| Przygotowanie | Cel | Wynik | Hausdorff max / RMS |
|---|---|---|---|
| bez scalania wierzchołków | 50% / 20% / 5% | **zawsze 10 286** (utknęło) | 3,26% / 0,42% |
| `meshing_merge_close_vertices()` | 50% | 7 726 | 0,31% / 0,05% |
| scalone | 20% | 3 090 | 0,91% / 0,17% |
| scalone | 5% | 772 | 2,93% / 0,64% |
| scalone, `preserveboundary=True` | 5% | 1 850 | **13,68%** / 2,75% |

Wnioski:
- **Siatka z glTF/OBJ jest pocięta na szwach UV i krawędziach normalnych** — te same punkty występują
  wielokrotnie, więc dla algorytmu to setki „brzegów”. Dekymacja zatrzymuje się (tu na 10 286) i psuje
  okolice szwów. Najpierw `meshing_merge_close_vertices()` — ale to **niszczy UV**, więc tak upraszczaj
  tylko modele bez tekstur (druk 3D, kolizje, analiza). Modele teksturowane upraszczaj narzędziami
  świadomymi atrybutów: `gltfpack -si 0.2` albo `gltf-transform simplify` (skille obok).
- `preserveboundary=True` na siatce z otworami przy agresywnym celu potrafi dać gorszy wynik niż bez niego
  (13,68% vs 2,93%) — sprawdzaj miarą, nie zakładaj.
- Progi praktyczne: **max < 0,5% przekątnej** — różnica niewidoczna w typowym kadrze; < 1% — miniatury,
  podgląd WWW; > 2% — widoczne zmiany sylwetki, tylko do kolizji/LOD z daleka.

## 5. Jakość na poziomie studia i wydajność

- **`cadquery`, nie `build123d`, do WSZYSTKICH zadań CAD parametrycznego** na tym serwerze
  (rozdział 1) — to nie jest preferencja stylistyczna, `build123d` faktycznie nie działa.
- **Zawsze `is_watertight` po eksporcie z CAD, przed jakąkolwiek dalszą operacją** (przepis 2) —
  nieszczelna siatka psuje ciche błędy w boolean/decymacji/druku 3D dalej w potoku.
- **PyMeshLab do wysokiej jakości upraszczania z zachowaniem kształtu**, `trimesh`/proste
  metody do szybkich operacji ogólnego przeznaczenia — dobór narzędzia zależy od tego, czy
  jakość geometrii po operacji ma krytyczne znaczenie (produkt finalny) czy nie (podgląd roboczy).
- **VTK offscreen do automatycznych miniatur/podglądów** (przepis 6) — rzędu milisekund, znacznie
  szybszy niż uruchamianie pełnego Blendera do samego podglądu kontrolnego, ale zawsze z
  `DISPLAY=:99` ustawionym (patrz pułapka w rozdziale 6 — bez `DISPLAY` render jest pusty).
- **Batch/wektoryzacja gdzie to możliwe** (np. `xatlas`/`trimesh` operują na całych tablicach
  numpy naraz) — unikaj pętli Pythona po pojedynczych wierzchołkach/trójkątach, biblioteki tego
  środowiska są zoptymalizowane pod operacje wsadowe (C++/Cython pod spodem).

## 6. Pułapki i typowe błędy

- **`build123d` nie importuje się** — `ModuleNotFoundError: OCP.OCP.collections` (rozdział 1) —
  używaj `cadquery`.
- **`VTK` `SetOffScreenRendering(1)` NIE eliminuje zależności od `DISPLAY`** (przepis 6,
  zweryfikowano `env -u DISPLAY`: render pusty, ostrzeżenie „bad X server connection") — zawsze
  uruchamiaj z `DISPLAY=:99` ustawionym na tym serwerze.
- **`TripoSR` nie ładuje checkpointu** — niezgodność architektury DINO ViT z aktualną wersją
  `transformers` (rozdział 1) — obecnie brak działającej ścieżki obraz→3D w tym środowisku.
- **`pymeshlab.__version__` nie istnieje** (przepis 5) — użyj `importlib.metadata.version
  ("pymeshlab")` do sprawdzenia wersji.
- **Polecenie `python-3d` działa poprawnie w PATH** (naprawiono 28.09, wcześniej gubiło venv —
  rozdział 2) — obie formy są teraz równoważne.
- **`HF_HUB_OFFLINE=1` blokuje TripoSR z czytelnym błędem** (rozdział 2) — w odróżnieniu od
  mylącego komunikatu „gated" w `python-obrazy`, tutaj `LocalEntryNotFoundError` od razu wskazuje
  na problem z siecią/cache, ale i tak nie pomoże — awaria niezgodności wag występuje niezależnie
  od trybu offline (rozdział 1).
- **`xatlas.parametrize` zwiększa liczbę wierzchołków** (przepis 8) — to poprawne zachowanie
  (duplikacja na szwach UV), nie błąd/uszkodzenie siatki.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`gltf-transform`/`gltfpack`** (Node, osobne skille) — dalsza optymalizacja pliku `.glb`
  wyeksportowanego w przepisie 7 (kompresja geometrii meshopt, tekstury KTX2) pod stronę WWW.
- **`f3d`** (osobny skill) — szybki podgląd modeli 3D (glTF/STL/OBJ) z wiersza poleceń, alternatywa
  dla ręcznego renderu VTK (przepis 6), gdy wystarczy gotowe narzędzie CLI.
- **`freecadcmd`/`openscad`** (osobne skille) — inne podejścia do CAD z kodu na tym serwerze,
  warte rozważenia jako alternatywa, jeśli `cadquery` czegoś nie pokrywa.
- **`blender`** — render fotorealistyczny/animacja modeli przygotowanych tym stosem (eksport z
  `trimesh`/`cadquery` do formatu, który Blender wczyta — OBJ/glTF/STL).
- **Weryfikacja wyniku:** `mesh.is_watertight` (przepis 2) to podstawowy, tani test poprawności
  geometrii po KAŻDEJ operacji (eksport z CAD, boolean, decymacja, marching cubes) — traktuj
  `False` jako sygnał do zatrzymania się i naprawy (np. `trimesh.repair.fill_holes(mesh)`), nie
  ignoruj i nie przekazuj dalej nieszczelnej siatki do kolejnego kroku potoku.

## 8. Licencja

**cadquery** — Apache-2.0. **cadquery-ocp** (wiązania OpenCascade) — Apache-2.0 (deklarowana
licencja pakietu; sam silnik geometryczny OpenCascade bazowo jest LGPL-2.1 z wyjątkiem
linkującym). **trimesh** — MIT. **Open3D** — MIT. **VTK** — BSD. **scikit-image** —
BSD-3-Clause. **xatlas** — MIT. **pygltflib** — MIT. **ezdxf** — MIT. **build123d** — Apache-2.0
(niezależnie od tego, że pakiet obecnie nie działa na tym serwerze, rozdział 1). **torch** — BSD.

**WYJĄTEK COPYLEFT — `PyMeshLab` to GPL-3.0** (zweryfikowano w metadanych pakietu: `License:
GPL3`) — jedyna biblioteka silnie copyleft w tym środowisku, w odróżnieniu od reszty stosu
(permisywne MIT/BSD/Apache). Używanie jej jako narzędzia wsadowego (import + wywołanie funkcji,
jak w przepisie 5) do przetwarzania własnych plików jest bezpieczne, ale **dystrybucja
oprogramowania, które STATYCZNIE łączy/rozszerza kod PyMeshLab, podlega wymogom GPL-3.0**
(obowiązek udostępnienia źródeł pochodnego dzieła na tej samej licencji) — świadomie to
odnotuj, jeśli kod korzystający z PyMeshLab miałby trafić do dystrybucji poza samym serwerem
Nexusa, nie traktuj tego jak resztę biblioteki tego środowiska.
