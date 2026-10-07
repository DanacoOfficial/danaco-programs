# Blender 5.2.1 bez okna – CLI, API i sprawdzone przepisy podstawowe

Polecenia: `blender` (`/danaco/programy/3d/blender/program/blender`), `blender-launcher` (dopisuje
własne `lib/` i nowsze TBB – przy konfliktach bibliotek), `blender-thumbnailer plik.blend out.png`
(miniatura ~128 px zapisana w pliku, bez renderu), `blender-system-info.sh`. Python Blendera:
`/danaco/programy/3d/blender/program/5.2/python/bin/python3.13` (własne pakiety – danych z innych
bibliotek nie licz tutaj, przekaż plikiem). **Na serwerze uruchamiaj przez `scripts/b8.sh`.**

## Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna (plik opcjonalny – bez niego scena domyślna) |
| `-P skrypt.py`, `--python-expr "…"` | Python po wczytaniu sceny; argumenty skryptu po `--` (`sys.argv[sys.argv.index("--")+1:]`) |
| `-E CYCLES` / `BLENDER_EEVEE` | silnik |
| `-o WZÓR` (`####` = numer), `-F PNG/JPEG/OPEN_EXR`, `-f N`, `-a`, `-s/-e` | wyjście i klatki |
| `-t N` | wątki (bez tego Cycles bierze wszystkie 32) |
| `--factory-startup`, `-noaudio` | powtarzalność, bez dźwięku |
| `--python-exit-code 1` | błąd w skrypcie = kod wyjścia ≠ 0 (inaczej Blender kończy z 0) |

## Fakty sprawdzone (28.09–02.10.2026)

- Silniki: `CYCLES`, `BLENDER_EEVEE`. `BLENDER_EEVEE_NEXT` nie istnieje – w Pythonie `TypeError`,
  w `-E` **po cichu** render domyślnym silnikiem. Ustawiaj silnik w skrypcie.
- EEVEE działa przez llvmpipe (programowy OpenGL), wypisuje `EGL Error 0x3009` – nieszkodliwe;
  nie jest szybszy od Cycles CPU na prostych scenach. Domyślny wybór: **Cycles CPU + odszumianie**.
- `//` w `-o` bez pliku `.blend` → `Couldn't create directory` – ścieżki bezwzględne.
- Zły plik jako scena (`-b plik.png`) – brak błędu, skrypt działa na scenie domyślnej.
- Operatory 5.x: `wm.stl_export/import`, `wm.obj_export/import`, `wm.ply_import`,
  `export_scene.gltf`, `import_scene.gltf`, `import_scene.fbx` (stare `export_mesh.stl` nie istnieje).
  STL sceny z małpą: 0,78 ms.
- **Animacja: `Action.fcurves` nie istnieje w 5.2** (akcje warstwowe). Krzywe:
  `[fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]`.
  Domyślna interpolacja kluczy: `BEZIER` (wyhamowanie) – do pętli obrotu ustaw `LINEAR`.
- Nazwy look AgX z przedrostkiem: `"AgX - Medium High Contrast"`, `"AgX - Punchy"`.
- glTF: eksporter ma Draco i meshoptimizer; dalsza kompresja: `gltfpack -cc` (skill `logo3d`, `glb-web.sh`).
- Czasy (32 wątki, 28.09): sześcian Cycles 8 próbek 320×240 – 0,6 s; scena kula+światło+kamera
  480×360/16 – 2,0 s; 5 klatek animacji 320×240/8 – 2,5 s.

## Szkielet sceny od zera (wzorzec parametryczny)

```python
import bpy, sys
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)          # pusta scena (zamiast kasowania sześcianu)
s = bpy.context.scene
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0); kula = bpy.context.object
mat = bpy.data.materials.new("mat"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.29, 0.35, 0.95, 1); b.inputs["Roughness"].default_value = 0.25
kula.data.materials.append(mat)
bpy.ops.object.light_add(type="AREA", location=(3, -3, 4)); bpy.context.object.data.energy = 500
bpy.ops.object.camera_add(location=(4, -4, 3), rotation=(1.1, 0, 0.78)); s.camera = bpy.context.object
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 64; s.cycles.use_denoising = True
s.render.filepath = "/bezwzgledna/sciezka/wynik.png"; bpy.ops.render.render(write_still=True)
```

## Kontrola wyniku

Nie ufaj brakowi błędu (pułapki wyżej dają „sukces”). Sprawdzaj plik: `magick identify`,
`/danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh` (prześwietlenia, czerń, szum), `ffprobe` dla
wideo, `f3d model.glb --output podglad.png` dla modeli (f3d nie czyta GLB po `gltfpack` z kwantyzacją).
Odchylenie standardowe jasności nie odróżnia pustej klatki od jednolitej sceny (scena testowa z małpą
na szarym tle: std 0,0046 – a obiekt jest w kadrze) – oglądaj obraz.
