---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/diagnosis.md
temat: "Diagnoza: objaw, przyczyna, naprawa dla CadQuery, build123d, trimesh, Open3D, PyMeshLab, VTK i TripoSR"
---

# Diagnoza

## Kiedy czytać ten plik

Gdy skrypt rzuca wyjątek, wynik wygląda źle albo wydruk się nie udaje. Najpierw ustal grupę objawu.

## Geometria (CadQuery, build123d)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `StdFail_NotDone` przy `fillet` | promień za duży względem ścianki albo sąsiednich krawędzi | mniejszy promień, zaokrąglanie przed wydrążeniem |
| `Failed creating a fillet with radius` (build123d) | jw. | mniejszy promień, `max_fillet()` |
| otwór w złym miejscu | `workplane()` od innej ściany niż zamierzona | selektor ściany tuż przed `workplane()` albo jawna bryła do `cut` |
| operacja nie działa na wyniku `union` | selektor łapie więcej krawędzi niż oczekiwano | zaokrąglaj każdy element przed `union` |
| wynik pusty po `cut` | bryła do wycięcia poza częścią | sprawdź `bounding box` obu brył |
| `Unknown extensions, specify export type` | eksport `.glb` w CadQuery | STL, potem trimesh → GLB |
| `bd.IsoThread` nie istnieje | gwint jest w osobnej bibliotece | `from bd_warehouse.thread import IsoThread` (`iso-threads.md`) |
| śruba z gwintem ma objętość 0, brył 0 | rdzeń o promieniu równym dnu bruzdy: styczne ściany, boolean pusty | rdzeń mniejszy o 0,05 mm (`iso-threads.md`) |
| `Null TopoDS_Shape object` przy nakrętce | otwór korpusu równy podstawie gwintu wewnętrznego | otwór mniejszy o 0,05 mm (`iso-threads.md`) |
| pogłębienie na wylot | głębokość pogłębienia równa grubości ścianki | głębokość ≤ grubość − 2 mm |
| wymiary nie zgadzają się z parametrami | zaokrąglenie lub nakładka zmieniły obrys | `pomiar-bryly.py`, nakładka w głąb, nie na zewnątrz |

## Siatki (trimesh, PyMeshLab, Open3D)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| STL nieszczelny, STEP poprawny | styczność brył | nakładka 0,5 mm w CAD |
| boolean daje nieszczelny wynik | wejście nieszczelne | `kontrola-siatki.py --napraw`; dla brył z CAD boolean w B-rep |
| boolean trwa kilka sekund | silnik to `blender` uruchamiany z PATH | B-rep w CadQuery; w trimesh tylko, gdy konieczne |
| `ModuleNotFoundError: rtree` przy `ray` | brak rtree i embree | Open3D `RaycastingScene` |
| `pymeshlab.__version__` — `AttributeError` | atrybutu nie ma | `importlib.metadata.version("pymeshlab")` |
| dekymacja zatrzymuje się na połowie | siatka z glTF pocięta na szwach UV | scalenie wierzchołków (niszczy UV) albo `gltfpack -si` |
| xatlas zwiększa liczbę wierzchołków | duplikaty na szwach UV | zachowanie poprawne |
| `kontrola-siatki.py` nie widzi dziury w modelu z UV | szwy scalone przed analizą | oczekiwane; dziurę pokaże podgląd |
| ujemna objętość | normalne do wnętrza | `fix_normals`, `fix_inversion` |

## Podgląd (VTK, EGL)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ostrzeżenie „bad X server connection” | brak `DISPLAY` | informacja; VTK renderuje przez EGL; `env -u DISPLAY` w poleceniu |
| model leży na boku | glTF z osią Y do góry | `plik.glb:y` |
| obcięte narożniki | zakres odcinania kamery | skrypt ustawia kamerę z `ResetCamera()` po zmianie pozycji |
| widok z góry odwrócony lub z ostrzeżeniem | kierunek patrzenia równoległy do „góry” kamery | skrypt ustawia „górę” (0, 1, 0) dla widoku z góry |
| plik `_podglad.stl` w katalogu | stara wersja skryptu | obecny skrypt nie zapisuje plików pośrednich |

## TripoSR

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `FileNotFoundError` przy eksporcie | brak katalogu `<wyjście>/0` przy `--no-remove-bg` | `mkdir -p wyjscie/0` |
| próba pobierania z Hugging Face | brak lokalnych wag w wywołaniu | `--pretrained-model-name-or-path /danaco-nexus/danaco-programs/models/3d/triposr` |
| bryła-tło za przedmiotem | tło nie usunięte | `rembg`, szare tło |
| model zlany, nieszczelny | ograniczenie TripoSR | `hunyuan3d` dla geometrii, `sf3d` dla koloru |
| wolno przy wielu zadaniach | wątki konkurują | `OMP_NUM_THREADS=4`, `nice -n 10` |

## Druk

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kołek nie wchodzi w otwór | otwór pionowy kurczy się o 0,1–0,3 mm | luz na średnicy otworu, próbnik pasowań |
| wkręt się nie wkręca | średnica otworu za mała | `assets/otwory-wkretow.tsv` |
| pokrywa nie wchodzi | brak luzu na stronę lub „słoń” pierwszej warstwy | luz 0,3 mm, fazka 0,4 mm u dołu zakładki |
| ścianka rozwarstwia się | obciążenie w osi Z | zmiana orientacji, żebra wzdłuż warstw |
| podpory wszędzie | nawisy > 45° | `kontrola-druku.py`, orientacja, fazy zamiast okapów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/diagnosis.md`
