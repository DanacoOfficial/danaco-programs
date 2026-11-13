---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/integrations.md
temat: "Potoki z innymi programami serwera: freecadcmd, openscad, blender, f3d, gltfpack, gltf-transform, hunyuan3d, sf3d, rembg"
---

# Integracje

## Kiedy czytać ten plik

Gdy wynik `python-3d` ma trafić do innego programu albo gdy zadanie leży na granicy dziedzin. Zasada: odsyłaj, nie
powielaj — każdy program ma swoją paczkę.

## Granice

| Zadanie | Program | Co robi `python-3d` w potoku |
|---|---|---|
| część z wymiarów, STEP, STL, DXF | `python-3d` | to jest jego zadanie |
| skrypt FreeCAD, PartDesign, kontrola przed drukiem w FreeCAD | `freecadcmd` | dostarcza STEP; FreeCAD przeprowadza dalsze operacje |
| CAD w oknie, MES | `freecad` | STEP do otwarcia |
| proste bryły w języku OpenSCAD | `openscad` | alternatywa dla prostych brył; po STL kontrola szczelności i podglądu tu |
| render produktu, scena, mockup, turntable | `blender` | dostarcza STL lub GLB, kontrolę siatki i podgląd poglądowy |
| szybki podgląd modelu z oświetleniem studyjnym lub w oknie | `f3d` | `podglad-vtk.py` jest wystarczający dla kontroli geometrii |
| kompresja glTF pod stronę | `gltfpack` (`-cc`, `-si` dla modeli z UV), `gltf-transform` | przygotowuje GLB; kompresja należy do nich |
| model ze zdjęcia: czysta geometria | `hunyuan3d` | kontrola siatki i podgląd |
| model ze zdjęcia: lekki z UV, teksturą i PBR | `sf3d` | kontrola, dekymacja nie jest potrzebna |
| wycięcie tła zdjęcia | `rembg` | PNG z alfą dla hunyuan3d i sf3d |
| rekonstrukcja z serii zdjęć | `colmap`, OpenMVS | siatkę po rekonstrukcji kontrolujemy i upraszczamy tu |

Opisy i parametry tych programów: `opis <nazwa>` w MCP `danaco-programy` albo ich własne skille.

## Potoki

**Część → druk.** `python-3d` (CadQuery lub build123d) → STEP i STL → `pomiar-bryly.py` → `kontrola-druku.py` →
`podglad-vtk.py` → oddanie STL (slicer poza środowiskiem).

**Część → rysunek lub cięcie.** build123d `project_to_viewport` → `ExportDXF` → kontrola `ezdxf` → przekazanie DXF.

**Część → render produktu.** `python-3d` → STL (tolerancja 0,02) lub GLB przez trimesh → `blender` (materiały,
światło, kamera). Do GLB z CAD dodaj w Blenderze materiały; sam STL nie ma kolorów.

**Zdjęcie → model → strona.** `rembg` → `sf3d` (kolor, UV) → `kontrola-siatki.py` → `gltf-transform` albo `gltfpack -si`
→ GLB na stronie. Dla geometrii bez koloru: `rembg` → `hunyuan3d` → `kontrola-siatki.py` → STL lub GLB.

**Szkic koncepcji.** `rembg` → TripoSR (siatka 128) → `podglad-vtk.py` → decyzja, czy zdjęcie nadaje się do pełnego
modelu w `hunyuan3d` lub `sf3d`.

**Skan lub fotogrametria → siatka użytkowa.** `colmap` + OpenMVS → `kontrola-siatki.py` → `--napraw` →
`dekymacja-hausdorff.py` (Hausdorff poniżej 0,5%) → `podglad-vtk.py` → eksport.

**Siatka cudza → część przerobiona.** Siatka (STL) nie nadaje się do edycji parametrycznej; odtwórz część w CAD z
wymiarów zmierzonych `pomiar-bryly.py` i `kontrola-siatki.py` (wymiary, objętość), a siatkę wykorzystaj jako
odniesienie wizualne w podglądzie.

## Zasady współpracy

- Nie dubluj pracy: render robi `blender`, kompresję glTF `gltfpack`, a szczegółowe opcje modeli ze zdjęcia ich paczki.
- Pliki przekazuj w katalogu roboczym sesji; wyniki trwałe do katalogu projektu.
- W odpowiedzi podawaj, który program zrobił który etap.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/integrations.md`
