---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/dodatki-operatory.md
temat: "17 rozszerzeń: identyfikatory, operatory i sprawdzone wywołania, materiały ambientCG, kontrola do druku 3D, płaskorzeźba"
---

# Rozszerzenia programu i ich operatory

## Kiedy czytać ten plik

Czytaj, gdy zadanie wymaga konkretnego dodatku: rigu światła, kamery obrotowej, materiału z ambientCG,
naklejki, płaskorzeźby z obrazu, kontroli modelu do druku 3D albo formatu papieru. Czytaj też, gdy operator
dodatku zwraca błąd parametrów lub dodatek „nie istnieje” w skrypcie. Stan opisano po naprawie
z 2 października 2026.

## Spis treści

1. Włączanie i stan dodatków
2. Tabela 17 rozszerzeń
3. Zasady wywoływania operatorów
4. Materiał z ambientCG
5. Kontrola modelu do druku 3D
6. Płaskorzeźba z obrazu
7. Dodatki, które nie działają bez okna

## 1. Włączanie i stan dodatków

Rozszerzenia leżą w repozytorium wskazanym zmienną `BLENDER_SYSTEM_EXTENSIONS`
(`/danaco-nexus/danaco-programs/3d/blender-dodatki/program/extensions`), tylko do odczytu. Identyfikator każdego ma
postać `bl_ext.system.<id>`. Dwa sposoby włączenia:

```bash
blender-produkt -b --factory-startup --addons bl_ext.system.light_it_up,bl_ext.system.turntable_camera --python skrypt.py
```

```python
import addon_utils
addon_utils.enable("bl_ext.system.light_it_up", default_set=True, persistent=False)
```

Test z 2 października 2026: pętla `addon_utils.enable` po katalogu `extensions/system` włączyła
wszystkie 17 dodatków (wynik `OK 17`). Do 1 października dwa dodatki, `print3d_toolbox` i `BAM`, kończyły
się `PermissionError`, bo przy imporcie zapisywały plik w swoim katalogu, dostępnym tylko do odczytu.
Poprawiono to, owijając zapis w `try/except OSError`. Presety dodatku BAM leżą w
`~/.config/blender/5.2/config/BAM/presets`.

## 2. Tabela 17 rozszerzeń

| Dodatek (`bl_ext.system.<id>`) | Do czego | Wywołanie |
|---|---|---|
| `light_it_up` | rigi światła portretowego | `bpy.ops.light_it_up.split_light()` tworzy 2 światła w czasie krótszym niż 0,01 s |
| `Quick_Studio_Light`, `rolllux` | szybkie zestawy świateł | operatory `lighting_gadgets.*`, `wm.rolllux_generate` (nie testowane głębiej) |
| `add_camera_rigs` | rig kamery (dolly, crane) | `bpy.ops.object.build_camera_rig()` |
| `camera_aspect_ratio_guides` | prowadnice kadru | `bpy.ops.camera_guides.add_guide()`, wymaga aktywnej kamery |
| `turntable_camera` | kamera obrotowa | panele UI na `OBJECT_PG_turntable`; programowo prościej animować obrót produktu |
| `ambientcg_material_importer` | materiał PBR z ambientcg.com (CC0, sieć) | właściwości sceny + `bpy.ops.material.fetch_and_create()` |
| `bas_relief` | płaskorzeźba z obrazu | `basrelief.create_depth_map`, potem `basrelief.run_bas_relief` |
| `BAM_Decalit` | naklejki i etykiety na siatce | `bam_decalit.create_decal_collection`, potem `bam_decalit.add_decal` |
| `BAM` | AutoMat, materiał z kompletu tekstur | operatory `bam.*` |
| `print3d_toolbox` | kontrola siatki do druku 3D | `bpy.ops.mesh.print3d_check_all()` i raport |
| `add_std_paper_size`, `printing_helper` | formaty papieru, presety wydruku | `bpy.ops.mesh.add_paper_mesh()`; `render.set_preset` wymaga argumentu `preset` |
| `k_tools_render_preset_manager` | presety renderu | `render_preset.load_default()`; na czystym starcie 0 presetów |
| `amaranth` | narzędzia pomocnicze | na przykład `bpy.ops.mesh.make_symmetric()` bez argumentów |
| `export_render_as_dng` | DNG z renderu | nie działa w trybie `-b`; zapisuj EXR albo PNG |
| `BL_FastStart` | `moov` na początek MP4 po renderze | preferencje dodatku, nie operator |

## 3. Zasady wywoływania operatorów

1. Nie zgaduj nazw parametrów. Wywołaj operator bez argumentów. `amaranth` `make_symmetric` z
   argumentem `direction=` kończy się `TypeError`, a `render.set_preset` bez `preset` także nie
   zadziała.
2. Dodatki pisane najpierw jako panel UI często czytają konfigurację z właściwości **sceny**, nie z
   argumentów operatora. Przykład: ambientCG (punkt 4).
3. Gdy operator zawodzi, szukaj w źródle dodatku:
   `grep -n "context.scene\.\|bpy.props" /danaco-nexus/danaco-programs/3d/blender-dodatki/program/extensions/system/<id>/*.py`.
4. Preset światła `light_it_up` celuje w obiekt aktywny, więc przed wywołaniem ustaw
   `bpy.context.view_layer.objects.active = obiekt`.

## 4. Materiał z ambientCG

Dodatek `ambientcg_material_importer` pobiera materiał PBR z ambientcg.com na licencji CC0. Wymaga sieci.
Operator nie przyjmuje argumentów, czyta trzy właściwości sceny:

```python
sc = bpy.context.scene
sc.ambientcg_material_name = "Concrete025"
sc.ambientcg_resolution = "1K"
sc.ambientcg_format = "JPG"
bpy.ops.material.fetch_and_create()
assert "Concrete025" in bpy.data.materials
```

Czas z pobraniem: 1,7 s. Do blatu pod produktem wystarcza rozdzielczość 1K, a 2K i 4K potrzebne są
dopiero przy zbliżeniach. Bez sieci użyj lokalnej kopii w zasobach serwera (`zasoby/3d/ambientcg`).

## 5. Kontrola modelu do druku 3D

Dodatek `print3d_toolbox` działa od 2 października 2026:

```python
import importlib
bpy.context.view_layer.objects.active = obj
bpy.ops.mesh.print3d_check_all()
rap = importlib.import_module("bl_ext.system.print3d_toolbox.report")
for poz in rap.get(): print(poz.name, poz.value)
```

Wynik dla małpki Suzanne: `Non-manifold Edges 42`, `Intersect Faces 52`, `Shells 3`, `Thin Faces 17`,
`Overhang Faces 58`. Taki model nie jest szczelny. Do druku wymagane jest 0 krawędzi
nierozmaitościowych i 0 przecięć. Naprawa: operator `print3d_clean_non_manifold`; dalsza obróbka w
programach `python-3d`, `freecad` i `openscad`.

## 6. Płaskorzeźba z obrazu

Ścieżka: `basrelief.create_depth_map`, potem `basrelief.run_bas_relief`. Sprawdzono ją tylko na poziomie
włączenia dodatku, więc pierwsze uruchomienie na własnym obrazie traktuj jako próbę. Tłoczenie
oświetlaj jednym źródłem pod kątem 10–20° nad płaszczyzną (światło grabiące). Przy innym oświetleniu
relief jest niewidoczny.

## 7. Dodatki, które nie działają bez okna

`export_render_as_dng` czyta `context.space_data` edytora obrazu, którego w trybie `-b` nie ma. Render
zapisuj do EXR lub PNG. `BL_FastStart` nie ma operatora: to ustawienie preferencji, które działa po
zapisie MP4.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/dodatki-operatory.md`
