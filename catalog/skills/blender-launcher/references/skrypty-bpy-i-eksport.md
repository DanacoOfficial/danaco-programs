---
skill: blender-launcher
danaco-id: danaco-id-0007
program: blender-launcher
plik: references/skrypty-bpy-i-eksport.md
temat: "Skrypty bpy uruchamiane przez blender-launcher: scena od zera, import i eksport modeli, animacja kluczami w API 5.x"
---

# Skrypty bpy, import i eksport modeli

**Kiedy czytać ten plik.** Gdy budujesz scenę kodem, konwertujesz model między formatami
(glTF, GLB, STL, OBJ, PLY, FBX) albo animujesz obiekt kluczami. Zawiera nazwy operatorów
obowiązujące w Blenderze 5.2.1, które różnią się od starszych wersji.

## Szkielet sceny budowanej kodem

Wzorzec leży w `$SKILL_DIR/scripts/scena-kula.py` i jest użyty w przepisie renderu Cycles w
`SKILL.md`. Jego decyzje:

- Pusta scena: `bpy.ops.wm.read_factory_settings(use_empty=True)`; nie kasuje się domyślnego
  sześcianu ręcznie.
- Materiał: `bpy.data.materials.new(nazwa)`, `use_nodes = True`, a wejścia węzła
  `Principled BSDF` ustawia się przez `node_tree.nodes["Principled BSDF"].inputs[...]`.
  Nazwy wejść w 5.x: `Base Color`, `Roughness`, `Coat Weight`, `Sheen Weight`,
  `Transmission Weight`, `Emission Color`, `Emission Strength`.
- Światło: `bpy.ops.object.light_add(type="AREA", location=…)`, moc w
  `obiekt.data.energy`; moc skaluje się z kwadratem odległości.
- Kamera: `bpy.ops.object.camera_add(location=…, rotation=…)` i przypisanie
  `scena.camera = bpy.context.object`.
- Render: ustaw `scena.render.filepath` na ścieżkę **bezwzględną**, potem
  `bpy.ops.render.render(write_still=True)`.
- Argumenty skryptu: `sys.argv[sys.argv.index("--") + 1:]`; przy braku argumentu zakończ
  `sys.exit("komunikat")`, żeby `--python-exit-code` zwrócił błąd.

## Import modeli

| Format | Operator |
|---|---|
| glb, gltf | `bpy.ops.import_scene.gltf(filepath=…)` |
| obj | `bpy.ops.wm.obj_import(filepath=…)` |
| stl | `bpy.ops.wm.stl_import(filepath=…)` |
| ply | `bpy.ops.wm.ply_import(filepath=…)` |
| fbx | `bpy.ops.import_scene.fbx(filepath=…)` |

Po imporcie glTF i FBX z modelu trzeba usunąć kamery i światła (`o.type in ("CAMERA",
"LIGHT")`), bo przeszkadzają w budowie własnego oświetlenia. Zbiór importowanych obiektów
wyznacz różnicą zbioru `bpy.data.objects` sprzed i po imporcie; wtedy nie ruszasz niczego, co
było w scenie wcześniej.

## Eksport modeli

| Cel | Operator |
|---|---|
| STL do druku 3D | `bpy.ops.wm.stl_export(filepath=…)` |
| OBJ | `bpy.ops.wm.obj_export(filepath=…)` |
| glTF lub GLB | `bpy.ops.export_scene.gltf(filepath=…, export_format="GLB")` |
| scena Blendera | `bpy.ops.wm.save_as_mainfile(filepath=…)` |

Stary operator `export_mesh.stl` w wersji 5.x nie istnieje; pochodzi z API 2.x i 3.x.
Eksporter glTF ma kompresję Draco i meshoptimizer. Dalszą kompresję modelu do sieci robi
`gltfpack -cc`. Plik po kwantyzacji i meshopt nie otwiera się w `f3d`, więc do podglądu zachowaj
wersję bez kwantyzacji.

Przepisy sprawdzalne dla STL i GLB (z ponownym importem i zliczeniem siatek) są w `SKILL.md`.

## Animacja kluczami (API 5.x)

Klucze wstawia się metodą `keyframe_insert`, na przykład:

```python
o.keyframe_insert("location", frame=1)
o.location.z = 2
o.keyframe_insert("location", frame=24)
```

Dostęp do krzywych zmienił się w wersji 5.x: akcje są warstwowe, a `Action.fcurves` nie
istnieje (kod z samouczków do 4.x rzuca `AttributeError`). Krzywe zbiera się tak:

```python
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
```

Interpolacja kluczy to domyślnie `BEZIER` (wyhamowanie na końcach). Dla pętli i ruchu
jednostajnego ustaw `LINEAR` w `fc.keyframe_points[i].interpolation`; dla efektu sprężystości
`BACK` lub `ELASTIC` z `easing = "EASE_OUT"`.

Wzorzec animacji z renderem sekwencji: `$SKILL_DIR/scripts/klatki-animacji.py`. Ustawia klucze
położenia sześcianu w klatkach 1 i 3, zakres sceny 1–3, silnik Workbench i rozdzielczość 64×64,
po czym renderuje klatki do plików `k_0001.png`, `k_0002.png`, `k_0003.png`.

Szum Cycles między klatkami: `scena.cycles.seed = 0` i `scena.cycles.use_animated_seed = False`
(przy odszumianiu). Ruch szybki: `scena.render.use_motion_blur = True`.

## Wygląd i odwzorowanie kolorów

- Domyślny transform widoku to AgX. Nazwy looków mają przedrostek `"AgX - "`, na przykład
  `"AgX - Medium High Contrast"` i `"AgX - Punchy"`; poprawność nazwy sprawdza tylko
  przypisanie na scenie, bo enum `bl_rna` zwraca `NONE`.
- AgX odbarwia jasne, nasycone barwy. Barwę marki porównuj z próbką RGB; przy różnicy powyżej 15
  jednostek przyciemnij kolor wejściowy albo użyj looku „AgX - Base Contrast”.

## Wymiary i obwiednie

`obiekt.dimensions` jest nieaktualne do czasu `bpy.context.view_layer.update()`. Obwiednię
obiektów licz z rogów `bound_box` przemnożonych przez `matrix_world`, a po zmianie skali
wykonaj aktualizację widoku, zanim odczytasz nowe wymiary. Obiekt, który ma stać na podłożu,
ustaw dolną krawędzią obwiedni na z = 0, żeby nie „lewitował” i nie przenikał blatu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `references/skrypty-bpy-i-eksport.md`
