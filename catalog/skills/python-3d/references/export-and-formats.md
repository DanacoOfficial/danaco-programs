---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/export-and-formats.md
temat: "Formaty wyjściowe: STEP, STL, DXF, GLB, PLY; tolerancje eksportu, jednostki, osie, rzut i przekrój do DXF"
---

# Eksport i formaty

## Kiedy czytać ten plik

Gdy wybierasz format wyjściowy albo plik trafia do innego programu (slicer, CAD, frez, laser, strona WWW) i
musi tam wejść poprawnie za pierwszym razem.

## Wybór formatu

| Odbiorca | Format | Dlaczego |
|---|---|---|
| dalsza obróbka w CAD (FreeCAD, SolidWorks) | STEP | dokładny B-rep, zachowuje otwory i zaokrąglenia jako powierzchnie |
| slicer, druk FDM i żywica | STL (szczelny), jednostka mm | siatka trójkątów; bez jednostek w pliku — slicer zakłada mm |
| frezarka, laser, plotter, rysunek | DXF (2D) | kontury; przekrój albo rzut |
| strona WWW, konfigurator | GLB (po `gltfpack` / `gltf-transform`) | lekki, z materiałami |
| skan, dalsza obróbka siatki | PLY | punkty i kolory wierzchołków |
| wymiana bez utraty dokładności | STEP, nie STL | STL jest przybliżeniem |

## STEP i STL w CadQuery i build123d

```python
cq.exporters.export(czesc, "czesc.step")
cq.exporters.export(czesc, "czesc.stl", tolerance=0.02, angularTolerance=0.1)   # gładkie walce bez facetów
bd.export_step(czesc, "czesc.step")
bd.export_stl(czesc, "czesc.stl", tolerance=0.02, angular_tolerance=0.1)
```

`tolerance` to dopuszczalne odchylenie siatki od powierzchni w mm, `angularTolerance` w radianach. Domyślne
wartości dają facetowane otwory i walce; 0,02 mm i 0,1 rad to dobry punkt dla druku (większy STL, ale otwory
okrągłe). Dla modeli na stronę (GLB) większa tolerancja (0,1) daje mniejszy plik.

Odczyt STEP: `cq.importers.importStep("x.step")`; `scripts/pomiar-bryly.py` robi to i liczy objętość, wymiary,
środek i masę. STEP z kilku brył zachowuje je osobno (`solids()`).

## Jednostki i osie

| Zagadnienie | Zasada |
|---|---|
| jednostka CAD | milimetry; `pomiar-bryly.py` i `kontrola-druku.py` zakładają mm |
| oś pionowa CAD i STL | Z do góry |
| oś pionowa glTF/GLB | Y do góry (zmierzone: hunyuan3d i sf3d); GLB z TripoSR ma oś Z do góry, więc dla niego bez przyrostka `:y` |
| podgląd GLB | `podglad-vtk.py model.glb:y` obraca do osi Z |
| STL z wyniku modelu ze zdjęcia | skala bezwymiarowa (np. 0,5 × 0,83 × 0,93); przeskaluj `m.apply_scale(k)` do wymiaru rzeczywistego |

## DXF: rzut i przekrój

**Przekrój** CadQuery (kontur w płaszczyźnie przekroju):

```python
cq.exporters.export(czesc.section(), "przekroj.dxf")
```

**Rzut z góry** build123d (widoczne krawędzie, bez linii ukrytych):

```python
widoczne, ukryte = czesc.project_to_viewport((0, 0, 100))   # punkt widzenia nad częścią
dxf = bd.ExportDXF(unit=bd.Unit.MM)
dxf.add_layer("kontur", line_type=bd.LineType.CONTINUOUS)
dxf.add_shape(widoczne, layer="kontur")
dxf.write("rzut.dxf")
```

Linie ukryte dodaj na osobną warstwę z `LineType.HIDDEN`, jeśli rysunek ma je pokazywać. Odczyt kontrolny:
`ezdxf.readfile("rzut.dxf").modelspace()` — liczba encji większa od zera. Dla cięcia laserem: tylko kontur
zewnętrzny i otwory, bez wymiarów, jedna warstwa na rodzaj cięcia; rysunek wymiarowany (ezdxf `add_linear_dim`)
tworzysz osobno.

## GLB z CAD

CadQuery nie eksportuje GLB wprost (`Unknown extensions`). Droga: STL → `trimesh.load("x.stl").export("x.glb")`
(zmierzone: 520 trójkątów dla płytki z otworem, szczelna). Kolory i materiały dodasz w Blenderze (`blender`).

## Kontrola po eksporcie

```bash
test -s czesc.step && test -s czesc.stl && echo pliki-istnieja
python-3d $SKILL_DIR/scripts/pomiar-bryly.py czesc.step
python-3d $SKILL_DIR/scripts/kontrola-siatki.py czesc.stl
```

Wymiary ze STEP i ze STL zgadzają się co do 0,01 mm; objętość różni się o ułamek procenta (siatka przybliża krzywe).
Większa różnica oznacza złą tolerancję eksportu albo nieszczelną siatkę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/export-and-formats.md`
