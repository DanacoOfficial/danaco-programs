---
skill: python-bpy
danaco-id: danaco-id-0028
program: python-bpy
plik: references/formaty-i-konwersje.md
temat: "Import, eksport i konwersje formatów 3D w bpy: glTF, GLB, STL, OBJ; kompresja Draco; kontrola po imporcie"
---

# Formaty 3D i konwersje w python-bpy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zamieniasz format modelu 3D w potoku, importujesz model klienta
przed renderem, eksportujesz GLB pod dalszą obróbkę albo widzisz w logu ostrzeżenia o Draco i
MeshOptimizer. Operatory z tabelami wartości są w `references/opcje-api-bpy.md`.

## Spis treści

1. Obsługiwane formaty
2. Ostrzeżenia o Draco i MeshOptimizer
3. Eksport sceny do GLB i STL
4. Konwersja STL do GLB
5. Kontrola modelu po imporcie
6. Import modelu klienta i render
7. Wyniki pomiarów
8. Co dalej z plikiem

## 1. Obsługiwane formaty

`bpy` ma wbudowany import i eksport formatów 3D: glTF i GLB, OBJ, STL, FBX, USD, PLY. Nie
potrzeba zewnętrznych konwerterów. Operatory użyte i opisane w paczce:

| Format | Import | Eksport |
|---|---|---|
| glTF, GLB | `bpy.ops.import_scene.gltf` | `bpy.ops.export_scene.gltf(export_format='GLB')` |
| STL | `bpy.ops.wm.stl_import` | `bpy.ops.wm.stl_export` |
| OBJ | `bpy.ops.wm.obj_import` | operator `wm` o analogicznej nazwie, po sprawdzeniu `hasattr` |

## 2. Ostrzeżenia o Draco i MeshOptimizer

W log pojawiają się wiersze `Draco is not available` i `MeshOptimizer is not available`, w tym
jako `ERROR` w wyjściu wtyczki `io_scene_gltf2`. Oznaczają, że w tym środowisku `bpy` brakuje
bibliotek kompresji geometrii. Eksport mimo to się udaje, ale plik GLB jest większy niż byłby z
kompresją.

Gdy potrzebny jest skompresowany GLB pod web, wyeksportuj go z `bpy` bez kompresji, a kompresję
dodaj później na gotowym pliku programami `gltf-transform` albo `gltfpack`. Nie szukaj w
skrypcie opcji kompresji eksportera: bez bibliotek nie zadziała.

## 3. Eksport sceny do GLB i STL

```
python-bpy $SKILL_DIR/scripts/konwersje-3d.py eksport --katalog out
```

Podpolecenie `eksport` buduje kulę UV o promieniu 1,0 w pustej scenie i zapisuje
`out/kula.glb` i `out/kula.stl`. Zmierzone rozmiary: GLB 70 216 B, STL 48 084 B. Czas:
0,45 s. STL jest binarny: 84 bajty nagłówka plus 50 bajtów na trójkąt, więc 48 084 B odpowiada
960 trójkątom kuli o domyślnych podziałach.

## 4. Konwersja STL do GLB

```
python-bpy $SKILL_DIR/scripts/konwersje-3d.py konwersja --wejscie out/kula.stl --wyjscie out/kula_roundtrip.glb
```

Łańcuch: reset sceny, `stl_import`, `export_scene.gltf`. Wynik w zmierzonej próbie:
`kula_roundtrip.glb` 54 972 B, całość w ułamku sekundy. Potwierdzono, że operator `stl_import`
istnieje w tej wersji i jest symetryczny do `stl_export`.

Obiekt po `stl_import` dostaje nazwę od nazwy pliku wejściowego (bez rozszerzenia). Plik
`kula.stl` daje obiekt `kula`, i ta nazwa trafia do GLB. Jeśli kolejny krok szuka obiektu po
nazwie, nazwij plik wejściowy tak, jak ma się nazywać obiekt.

## 5. Kontrola modelu po imporcie

```
python-bpy $SKILL_DIR/scripts/konwersje-3d.py kontrola --model out/kula_roundtrip.glb
```

Wynik zmierzony: `OBIEKT PO REIMPORCIE: kula MESH 2018`. To liczba wierzchołków po przejściu
STL → GLB → import (jest większa niż liczba wierzchołków kuli
przed konwersją, więc nie porównuj jej z siatką wyjściową). Import glTF trwał `0.00s` według logu wtyczki.

Sens kontroli: policz obiekty i wierzchołki zaraz po imporcie, zanim zaczniesz kosztowny render
Cycles. Jeśli plik od klienta wczytał się z inną liczbą obiektów niż oczekujesz albo z zerem
wierzchołków, naprawa pliku jest tańsza przed renderem niż po nim. Porównuj liczby z wartościami
oczekiwanymi dla danego modelu, nie z liczbą 2018, która dotyczy kuli próbnej.

## 6. Import modelu klienta i render

```
python-bpy $SKILL_DIR/scripts/konwersje-3d.py render --model out/kula_roundtrip.glb --wyjscie out/model.png
```

Podpolecenie `render` importuje model, dodaje światło obszarowe i kamerę, ustawia Cycles na CPU
i zapisuje obraz 240×180. Zmierzone: log `PO IMPORCIE: [('kula', 'MESH')]`, obraz 39 213 B,
czas całego kroku (import, światło, kamera, render) 0,43 s w jednym procesie.

Mechanizm importu nie zależy od tego, w jakim programie powstał plik: `import_scene.gltf` czyta
standard glTF, a nie wewnętrzny format Blendera. Ten sam wzorzec działa z modelem klienta
zapisanym jako glTF lub GLB. Kamerę i światło dobierz do rozmiarów modelu: wartości w skrypcie
pasują do obiektu o promieniu 1.

## 7. Wyniki pomiarów

| Krok | Plik | Rozmiar | Czas |
|---|---|---|---|
| eksport GLB | `kula.glb` | 70 216 B | 0,45 s (z STL) |
| eksport STL | `kula.stl` | 48 084 B | w tym samym wywołaniu |
| STL → GLB | `kula_roundtrip.glb` | 54 972 B | ułamek sekundy |
| import + render | `przepis8.png` (obraz próbny) | 39 213 B | 0,43 s |

Rozmiary mogą się nieznacznie różnić między przebiegami (np. 48 084 B i 48 184 B dla STL w dwóch
zmierzonych próbach); do kontroli używaj warunku, że plik istnieje i nie jest pusty, a nie
równości co do bajta.

## 8. Co dalej z plikiem

| Potrzeba | Program |
|---|---|
| kompresja i optymalizacja GLB pod web | `gltf-transform`, `gltfpack` |
| walidacja pliku glTF przed przekazaniem dalej | `gltf-waliduj` |
| szybki podgląd geometrii bez renderu | `f3d` |
| naprawa siatki, analiza, operacje logiczne bez renderu | `python` z `trimesh`, `Open3D`, `PyMeshLab` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-bpy` · danaco-id-0028 · plik `references/formaty-i-konwersje.md`
