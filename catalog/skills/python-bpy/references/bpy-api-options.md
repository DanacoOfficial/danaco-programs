---
skill: python-bpy
danaco-id: danaco-id-0028
program: python-bpy
plik: references/bpy-api-options.md
temat: "Ustawienia bpy w skryptach: silnik, Cycles, rozdzielczość, formaty zapisu, materiały, obiekty, kamera"
---

# Ustawienia bpy w skryptach python-bpy

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własny skrypt dla `python-bpy` i potrzebujesz nazwy właściwości
albo operatora `bpy`, wartości dopuszczalnych dla formatu pliku, albo chcesz wiedzieć, które
ustawienia są sprawdzone w skryptach paczki. Rdzeń pracy (kolejność kroków, przepisy) jest w
`SKILL.md`; tu są tabele do wyszukiwania.

## Spis treści

1. Stan początkowy i dostęp do sceny
2. Obiekty: prymitywy, światło, kamera
3. Materiały
4. Silnik i Cycles
5. Rozdzielczość, format i zapis
6. Import i eksport
7. MaterialX
8. Zasada nazw operatorów między wersjami

## 1. Stan początkowy i dostęp do sceny

| Wywołanie | Działanie |
|---|---|
| `bpy.ops.wm.read_factory_settings(use_empty=True)` | pusta scena, bez domyślnej kostki, światła i kamery |
| `bpy.context.scene` | aktywna scena; po `read_factory_settings` pobierz ją ponownie, bo poprzedni obiekt sceny przestaje być aktualny |
| `bpy.context.object` | obiekt aktywny, czyli ostatnio dodany operatorem `*_add` |
| `bpy.data.objects` | wszystkie obiekty pliku; służy do kontroli po imporcie |
| `bpy.data.materials.new(nazwa)` | nowy materiał |
| `bpy.app.version_string` | wersja Blendera (`5.2.1 LTS` na danaco-nexus) |

Dlaczego pusta scena: nowy plik Blendera ma kostkę, światło i kamerę, które w skrypcie
budowanym od zera trzeba byłoby usuwać ręcznie. Skrypt zaczynający od `use_empty=True` ma
przewidywalny stan początkowy i nie dziedziczy niczego po poprzedniej scenie.

## 2. Obiekty: prymitywy, światło, kamera

| Wywołanie | Uwagi |
|---|---|
| `bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))` | podłoga |
| `bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 1))` | kula UV; domyślne podziały dają siatkę o 960 trójkątach po eksporcie do STL |
| `bpy.ops.object.shade_smooth()` | gładkie cieniowanie aktywnego obiektu |
| `bpy.ops.object.light_add(type='AREA', location=(3, -3, 4))` | światło obszarowe; `swiatlo.data.energy = 500`, `swiatlo.data.size = 3` |
| `bpy.ops.object.camera_add(location=..., rotation=...)` | kamera; rotacja w radianach |
| `scene.camera = obiekt` | wskazanie kamery renderującej; bez tego render nie ma z czego powstać |

Ustawienia kamery używane w paczce:

| Widok | `location` | `rotation` | Zastosowanie |
|---|---|---|---|
| skos | `(4, -5, 2.5)` | `(1.15, 0, 0.7)` | ujęcie trzy czwarte produktu |
| góra | `(0, 0, 6)` | `(0, 0, 0)` | kamera patrzy wzdłuż osi -Z, czyli prosto na obiekt leżący w płaszczyźnie XY; packshot z góry |

Zmiana kamery w istniejącej scenie: usuń poprzednią przez
`bpy.data.objects.remove(o, do_unlink=True)` dla obiektów typu `CAMERA`, dodaj nową i przypisz
ją do `scene.camera`.

## 3. Materiały

| Sposób | Kiedy |
|---|---|
| `mat.diffuse_color = (r, g, b, a)` | elementy, którym nie potrzeba pełnego PBR: podłoga, tło, scena próbna |
| `mat.use_nodes = True` i węzeł `mat.node_tree.nodes["Principled BSDF"]` | materiały produktowe: plastik, metal, matowa powłoka |
| `bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)` | kolor podstawowy |
| `bsdf.inputs["Roughness"].default_value = 0.25` | chropowatość |
| `obiekt.data.materials.append(mat)` | przypisanie materiału do siatki |

Ostrzeżenie `DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0`
pojawia się w logu na wersji 5.2.1 i nie oznacza błędu. Jest informacją, że przy przenoszeniu
skryptów na Blender 6.0 trzeba ten fragment sprawdzić.

## 4. Silnik i Cycles

| Ustawienie | Wartość | Skutek |
|---|---|---|
| `scene.render.engine` | `'CYCLES'` | path tracer |
| `scene.cycles.device` | `'CPU'` | jedyna dostępna opcja na serwerze, bo piaskownica nie ma GPU |
| `scene.cycles.samples` | liczba całkowita | główny regulator jakość/czas; czas rośnie w przybliżeniu liniowo |
| `scene.cycles.use_denoising` | `True` / `False` | odszumianie OpenImageDenoise na CPU |
| `scene.cycles.use_adaptive_sampling` | domyślnie `True` | skraca czas; w pomiarach porównawczych wyłączony, żeby liczba próbek była porównywalna |
| `scene.render.threads_mode`, `scene.render.threads` | `'FIXED'`, liczba | stała liczba wątków; pomiary w `references/render-quality.md` wykonano na 8 |

Wartości `samples` do wyboru według celu (pełne uzasadnienie i pomiary: `references/render-quality.md`):

| Cel | `samples` | `use_denoising` |
|---|---|---|
| podgląd próbny | 16–32 | `True` |
| render produktowy | 32–128 | `True` |
| faktury drobne, szczotkowany metal, tekst | 256 i więcej | `False` albo przebiegi albedo i normalne |

## 5. Rozdzielczość, format i zapis

| Ustawienie | Uwagi |
|---|---|
| `scene.render.resolution_x`, `scene.render.resolution_y` | piksele |
| `scene.render.filepath` | ścieżka pliku; względna jest liczona od katalogu bieżącego procesu |
| `scene.render.image_settings.file_format` | `'PNG'`, `'JPEG'`, `'OPEN_EXR'` |
| `bpy.ops.render.render(write_still=True)` | renderuje i zapisuje obraz do `scene.render.filepath` |

Katalog wyjściowy musi istnieć przed renderem; skrypty paczki tworzą go przez `os.makedirs`.
Rozmiar pliku zależy od formatu: ta sama scena dała około 48 KB w PNG i 471 KB w EXR, bo EXR
niesie pełny zakres dynamiczny. Wynik w EXR wybieraj, gdy obraz idzie dalej do kompozycji w
przestrzeni HDR.

## 6. Import i eksport

| Operator | Format |
|---|---|
| `bpy.ops.import_scene.gltf(filepath=...)` | glTF, GLB |
| `bpy.ops.export_scene.gltf(filepath=..., export_format='GLB')` | GLB |
| `bpy.ops.wm.stl_import(filepath=...)` | STL |
| `bpy.ops.wm.stl_export(filepath=...)` | STL; w tej wersji to jest operator `wm`, nie starszy `export_mesh.stl` |
| `bpy.ops.wm.obj_import(filepath=...)` | OBJ |

Szczegóły konwersji, ostrzeżenia o kompresji i diagnostyka po imporcie: `references/formats-and-conversions.md`.

## 7. MaterialX

```python
import MaterialX as mx
print(mx.getVersionString())   # 1.39.5
dokument = mx.createDocument()
```

Moduł `MaterialX` jest zainstalowany w tym samym środowisku co `bpy`, więc oba importy działają
w jednym skrypcie. Używaj go, gdy materiał marki ma być wymieniany z innym pakietem DCC jako
plik `.mtlx`, a nie tylko jako węzły natywne Blendera.

## 8. Zasada nazw operatorów między wersjami

Nazwy operatorów importu i eksportu zmieniały się między wersjami Blendera. Gdy nie masz
pewności, czy operator istnieje, sprawdź go w skrypcie przed użyciem, na przykład
`hasattr(bpy.ops.wm, "obj_import")` albo `hasattr(bpy.ops.wm, "stl_import")`. Na wersji 5.2.1
oba operatory są dostępne. Nie przenoś nazw operatorów z innych wersji bez takiego sprawdzenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-bpy` · danaco-id-0028 · plik `references/bpy-api-options.md`
