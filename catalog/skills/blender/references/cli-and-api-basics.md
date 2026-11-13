---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/cli-and-api-basics.md
temat: "Wiersz poleceń Blendera 5.2.1 bez okna, API 5.x, szkielet sceny od zera, import i eksport modeli"
---

# Blender 5.2.1 bez okna: wiersz poleceń i API

**Kiedy czytać ten plik.** Gdy piszesz własny skrypt sceny, eksportujesz lub importujesz model,
musisz dobrać opcję wiersza poleceń albo trafiasz na błąd typu `TypeError` w nazwie silnika czy
operatora. Dotyczy wersji 5.2.1; wiele nazw z samouczków do wersji 4.x w niej nie działa.

## Polecenia z paczki Blendera

- `blender` (`/danaco-nexus/danaco-programs/3d/blender/program/blender`) to program właściwy.
- `blender-launcher` dopisuje własny katalog `lib/` i nowsze TBB; potrzebny tylko przy konflikcie
  bibliotek. Ma osobny skill.
- `blender-thumbnailer plik.blend mini.png` zapisuje miniaturę (około 128 px) zapisaną w pliku,
  bez renderu.
- `blender-system-info.sh` zbiera dane do zgłoszenia błędu; ma osobny skill.
- Python Blendera: `/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13`. To własny
  interpreter z własnymi pakietami; dane z innych bibliotek przekazuj plikiem, nie importem.

Na serwerze współdzielonym uruchamiaj `blender` przez `$SKILL_DIR/scripts/b8.sh`.

## Opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny, bez niego scena domyślna |
| `-P skrypt.py` | wykonanie skryptu Pythona po wczytaniu sceny |
| `--python-expr "…"` | jedno wyrażenie Pythona zamiast pliku |
| `--` | koniec opcji Blendera; dalsze argumenty czyta skrypt z `sys.argv[sys.argv.index("--")+1:]` |
| `-E CYCLES`, `-E BLENDER_EEVEE`, `-E BLENDER_WORKBENCH` | silnik renderu |
| `-o WZÓR` | ścieżka wyjścia; `####` zastępuje numer klatki |
| `-F PNG`, `-F JPEG`, `-F OPEN_EXR` | format obrazu |
| `-f N` | render pojedynczej klatki N |
| `-a` | render animacji z zakresu sceny |
| `-s N`, `-e N` | pierwsza i ostatnia klatka |
| `-t N` | liczba wątków (bez tego Cycles używa wszystkich) |
| `--factory-startup` | ustawienia fabryczne, powtarzalność wyniku |
| `-noaudio` | bez inicjalizacji dźwięku |
| `--python-exit-code N` | kod wyjścia przy błędzie skryptu (bez tego Blender kończy z 0) |
| `-- --cycles-device CPU` | wskazanie urządzenia Cycles po `--`; bez tego render szuka GPU |

Kolejność ma znaczenie: opcje są przetwarzane od lewej do prawej, więc plik `.blend` podaje się
przed `-E`, `-o` i `-f`, a skrypt `-P` uruchamia się po wczytaniu sceny. Wzorzec sprawdzony na
serwerze:

```bash
blender -b scena.blend -E CYCLES -o //render/klatka_#### -F PNG -f 1 -- --cycles-device CPU
```

## Fakty sprawdzone na serwerze (28.09–02.10.2026)

- Silniki: `CYCLES`, `BLENDER_EEVEE`, `BLENDER_WORKBENCH`. `BLENDER_EEVEE_NEXT` nie istnieje:
  w Pythonie to `TypeError`, a w `-E` render **po cichu** idzie domyślnym silnikiem. Silnik
  ustawiaj w skrypcie, a wynik sprawdzaj plikiem.
- EEVEE działa przez llvmpipe (programowy OpenGL) i wypisuje `EGL Error 0x3009`; to nieszkodliwe.
  Na prostych scenach nie jest szybszy od Cycles na CPU. Domyślny wybór: Cycles na CPU z
  odszumianiem.
- `//` w `-o` bez pliku `.blend` daje `Couldn't create directory`; używaj ścieżek bezwzględnych.
- `-b plik.png` zamiast `.blend` nie zgłasza błędu, a skrypt działa na scenie domyślnej.
- Operatory 5.x: `wm.stl_export`, `wm.stl_import`, `wm.obj_export`, `wm.obj_import`,
  `wm.ply_import`, `export_scene.gltf`, `import_scene.gltf`, `import_scene.fbx`. Stary
  `export_mesh.stl` nie istnieje.
- Animacja: `Action.fcurves` nie istnieje w 5.2 (akcje warstwowe). Krzywe zbierasz tak:
  `[fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]`.
  Domyślna interpolacja kluczy to `BEZIER`; do pętli obrotu ustaw `LINEAR`.
- Nazwy looków AgX mają przedrostek: `"AgX - Medium High Contrast"`, `"AgX - Punchy"`.
- Eksporter glTF ma kompresję Draco i meshoptimizer. Dalsza kompresja do sieci to `gltfpack -cc`.
- Czasy na 32 wątkach (28.09): sześcian w Cycles, 8 próbek, 320×240: 0,6 s; kula ze światłem i
  kamerą 480×360 przy 16 próbkach: 2,0 s; pięć klatek animacji 320×240 przy 8 próbkach: 2,5 s;
  eksport STL sceny z małpą: 0,78 ms.

## Szkielet sceny od zera

Wzorzec parametryczny leży w `$SKILL_DIR/scripts/scena-kula.py`. Kluczowe decyzje:

- Pustą scenę daje `bpy.ops.wm.read_factory_settings(use_empty=True)`; nie kasuj domyślnego
  sześcianu ręcznie.
- Materiał to `bpy.data.materials.new(...)` z `use_nodes = True`, a wejścia węzła `Principled
  BSDF` ustawiasz przez `node_tree.nodes["Principled BSDF"].inputs[...]`.
- Światło dodajesz operatorem `bpy.ops.object.light_add(type="AREA", ...)`; moc skaluj z
  kwadratem odległości.
- Kamerę dodaje `bpy.ops.object.camera_add(...)`, a przypisujesz ją przez `scena.camera`.
- Render pojedynczego obrazu to `bpy.ops.render.render(write_still=True)` przy ustawionym
  `scena.render.filepath`; ścieżka musi być bezwzględna.
- Argumenty skryptu czytaj po `--`, a przy ich braku zakończ skrypt czytelnym komunikatem
  (`sys.exit("…")`), żeby `--python-exit-code` przełożył to na kod wyjścia.

## Import modeli do sceny

| Format | Operator |
|---|---|
| glb, gltf | `bpy.ops.import_scene.gltf(filepath=…)` |
| obj | `bpy.ops.wm.obj_import(filepath=…)` |
| stl | `bpy.ops.wm.stl_import(filepath=…)` |
| ply | `bpy.ops.wm.ply_import(filepath=…)` |
| fbx | `bpy.ops.import_scene.fbx(filepath=…)` |

Po imporcie z glTF i FBX usuń z modelu kamery i światła (`o.type in ("CAMERA", "LIGHT")`), bo
psują własne studio; robi to `$SKILL_DIR/scripts/studio-produkt.py`. Zbiór importowanych
obiektów wyznacz różnicą zbioru `bpy.data.objects` sprzed i po imporcie.

## Eksport

| Cel | Operator |
|---|---|
| STL do druku 3D | `bpy.ops.wm.stl_export(filepath=…)` |
| OBJ | `bpy.ops.wm.obj_export(filepath=…)` |
| glTF, GLB | `bpy.ops.export_scene.gltf(filepath=…, export_format="GLB")` |
| scena Blendera | `bpy.ops.wm.save_as_mainfile(filepath=…)` |

Model na stronę internetową po eksporcie kompresuje `gltfpack`; podgląd takiego pliku w `f3d`
bywa niemożliwy (kwantyzacja, meshopt), więc podglądaj wersję bez kwantyzacji.

## Kontrola wyniku

Nie ufaj brakowi błędu, bo pułapki z tego pliku kończą się „sukcesem”. Sprawdzaj plik:
`magick identify`, dla wideo `ffprobe`, dla modeli `f3d model.glb --output podglad.png`.
Odchylenie standardowe jasności nie odróżnia pustej klatki od jednolitej sceny (scena testowa z
małpą na szarym tle miała odchylenie 0,0046, a obiekt był w kadrze), więc obraz trzeba obejrzeć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/cli-and-api-basics.md`
