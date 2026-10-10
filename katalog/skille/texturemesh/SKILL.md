---
name: texturemesh
description: "Nakłada na siatkę z fotogrametrii teksturę z oryginalnych zdjęć (OpenMVS TextureMesh): wybór zdjęcia dla każdej ściany, atlas tekstury, wyrównanie szwów, zapis OBJ z MTL i JPG, PLY z PNG albo GLB i glTF. Ostatni etap potoku colmap, InterfaceCOLMAP, DensifyPointCloud, ReconstructMesh, RefineMesh; paczka ma skrypt całego potoku od zdjęć do modelu i konwersję do GLB z osadzoną teksturą. Używaj zawsze, gdy z serii zdjęć ma powstać model 3D z teksturą, gdy tekstura wychodzi czarna albo w pomarańczowe łaty, gdy GLB nie wyświetla tekstury albo trzeba dobrać rozmiar atlasu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, bez okna); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0005
  program: TextureMesh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "OpenMVS 2.4.0"
---

# TextureMesh — tekstura ze zdjęć i model gotowy do oddania

`TextureMesh` dla każdej ściany siatki wybiera najlepsze zdjęcie, wycina łaty, układa je w atlas
i zapisuje model z teksturą. To ostatni krok fotogrametrii: wynik otwiera Blender, `f3d`, a po
konwersji do GLB — przeglądarka.

## Cały potok

| Etap | Program | Czas na zestawie próbnym (36 zdjęć 480×360, 4 wątki) |
|---|---|---|
| kamery i rzadka chmura | `colmap` (cechy, dopasowanie, mapper) | ok. 2 min (dopasowanie par) |
| zdjęcia bez dystorsji | `colmap image_undistorter` | 1 s |
| projekt OpenMVS | `InterfaceCOLMAP` | poniżej 1 s |
| gęsta chmura | `DensifyPointCloud` | 35–40 s |
| siatka | `ReconstructMesh` | 2 s |
| dopasowanie siatki (opcjonalnie) | `RefineMesh` | ok. 30 s |
| **tekstura** | **`TextureMesh`** | **ok. 2 s** |

Wszystko naraz: `scripts/potok-fotogrametrii.sh zdjecia praca` (przepis ostatni).
Na 48 zdjęciach 1200×900 cały potok trwał ok. 7,5 min.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `TextureMesh` (OpenMVS x64 v2.4.0, CPU) |
| formaty | `--export-type ply` (domyślnie, PNG), `obj` (MTL i JPG), `glb`, `gltf` |
| nazwy | `-o model.mvs` daje `model.obj`, `model.mtl`, `model_material_00_map_Kd.jpg` (dla GLB: `model.glb` i `model_0.png`) |
| dziennik | `TextureMesh-<znacznik>.log` w katalogu roboczym |
| zestaw próbny | `/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs` (siatka `scena_refined.ply`) |

## Opcje

| Opcja | Działanie |
|---|---|
| `scena_dense.mvs` | projekt z kamerami i zdjęciami |
| `-m`, `--mesh-file siatka.ply` | siatka z `ReconstructMesh` albo `RefineMesh` |
| `-o model.mvs`, `--export-type obj` | nazwa i format wyniku |
| `--max-texture-size 4096` | największy bok atlasu (domyślnie 8192; większy dzieli na kilka plików) |
| `--global-seam-leveling 0`, `--local-seam-leveling 0` | wyłączenie wyrównywania jasności łat (patrz pułapki) |
| `--empty-color` | kolor ścian, których nie widać na żadnym zdjęciu (domyślnie pomarańczowy 16744231) |
| `--resolution-level 0` | zmniejszenie zdjęć przed teksturowaniem |
| `--decimate 1` | decymacja siatki przed teksturowaniem (1 — wyłączona) |
| `--sharpness-weight 0.5` | wyostrzanie atlasu |
| `--max-threads 4` | limit wątków; na współdzielonym serwerze zawsze |

## Przepisy

### Wersja OpenMVS

```bash przepis
TextureMesh --help > pomoc.txt 2>&1 || true
grep -o 'OpenMVS x64 v2.4.0' pomoc.txt | head -n 1
grep -o '(ply, obj, glb or gltf)' pomoc.txt | head -n 1
# oczekiwane: OpenMVS x64 v2.4.0
# oczekiwane: (ply, obj, glb or gltf)
```

### Model OBJ z teksturą

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_refined.ply" . && cp -r "$F/images" .
TextureMesh scena_dense.mvs --mesh-file scena_refined.ply --export-type obj --max-texture-size 2048 \
  --global-seam-leveling 0 --local-seam-leveling 0 -o model.mvs --max-threads 4 > t.log 2>&1
grep -o "Mesh 'model.obj' saved: [0-9]* vertices, [0-9]* faces" t.log
ls model.obj model.mtl model_material_00_map_Kd.jpg
magick model_material_00_map_Kd.jpg -format 'jasnosc %[fx:mean>0.3]\n' info:
# oczekiwane: saved: 4920 vertices, 9836 faces
# oczekiwane: model_material_00_map_Kd.jpg
# oczekiwane: jasnosc 1
```

### GLB z TextureMesh ma teksturę w osobnym pliku

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_refined.ply" . && cp -r "$F/images" .
TextureMesh scena_dense.mvs --mesh-file scena_refined.ply --export-type glb --max-texture-size 1024 \
  --global-seam-leveling 0 --local-seam-leveling 0 -o model.mvs --max-threads 4 > t.log 2>&1
python3 -c "import json, struct; d = open('model.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; print(json.loads(d[20:20 + n])['images'])"
# oczekiwane: 'uri': 'model_0.png'
```

`model.glb` odwołuje się do `model_0.png` obok — wysłany sam pokaże model bez tekstury. Do
oddania klientowi albo na stronę zrób GLB z osadzoną teksturą z OBJ (przepis niżej).

### GLB z osadzoną teksturą przez Blendera

```bash przepis
# limit: 300
F=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/openmvs
cp "$F/scena_dense.mvs" "$F/scena_dense.ply" "$F/scena_refined.ply" . && cp -r "$F/images" .
TextureMesh scena_dense.mvs --mesh-file scena_refined.ply --export-type obj --max-texture-size 2048 \
  --global-seam-leveling 0 --local-seam-leveling 0 -o model.mvs --max-threads 4 > t.log 2>&1
blender -b --factory-startup --python-exit-code 1 --python "$SKILL_DIR/scripts/obj-do-glb.py" -- "$PWD/model.obj" "$PWD/model.glb" > b.log 2>&1
python3 -c "import json, struct; d = open('model.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; print(json.loads(d[20:20 + n])['images'])"
# oczekiwane: 'mimeType': 'image/jpeg'
```

Dalej `gltf-transform optimize model.glb model-web.glb --compress draco --texture-compress webp`
(10,7 MB → 2,8 MB w pomiarze na hełmie). Model z fotogrametrii ma skalę i oś „w górę” z COLMAP
(umowne) — wyprostuj i przeskaluj w `blender` przed publikacją.

### Cały potok od zdjęć do modelu

```bash przepis
# limit: 900
Z=/danaco-nexus/danaco-programs/zasoby/3d/fotogrametria-proba/zdjecia
BEZ_REFINE=1 ROZMIAR_TEKSTURY=2048 bash "$SKILL_DIR/scripts/potok-fotogrametrii.sh" "$Z" praca > potok.log 2>&1
cat potok.log
test -s praca/undist/scena_final.obj && echo model-gotowy
# oczekiwane: model: 
# oczekiwane: texture:
# oczekiwane: model-gotowy
```

Skrypt wybiera z `sparse/` model z największą liczbą zarejestrowanych zdjęć, usuwa mapy głębi
i wyłącza wyrównywanie szwów. `BEZ_REFINE=1` pomija `RefineMesh` (szybki podgląd).

## Zdjęcia — od nich zależy wynik

| Zasada | Dlaczego |
|---|---|
| trzy pierścienie wysokości (np. −15°, +15°, +45°) po 12–24 ujęcia | jeden pierścień zostawia górę i dół bez pokrycia; 16 zdjęć z jednej wysokości dało 10/16 zarejestrowanych |
| nakładanie sąsiednich ujęć 60–70% | dopasowanie cech i mapy głębi |
| stałe, rozproszone światło, obiekt się nie rusza | inaczej plamy jasności na teksturze |
| bez odblasków i przezroczystości | lustrzane powierzchnie dają dziury i „bąble” |
| ostre zdjęcia, stała ogniskowa | wspólna kalibracja w COLMAP |

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| prawie czarna tekstura | wyrównywanie szwów w OpenMVS 2.4 (na hełmie 48 zdjęć: średnia atlasu 0,25 zamiast 0,37) | `--global-seam-leveling 0 --local-seam-leveling 0`; zawsze obejrzyj wynik |
| pomarańczowe łaty | ściany niewidoczne na żadnym zdjęciu (`--empty-color`) | dołóż ujęcia z brakującej strony |
| GLB bez tekstury u odbiorcy | `--export-type glb` zapisuje teksturę w osobnym PNG | `scripts/obj-do-glb.py` z OBJ |
| widoczne szwy jasności | wyłączone wyrównywanie, zmienne światło w sesji | stałe światło przy zdjęciach |
| atlas dzielony na kilka plików | `--max-texture-size` mniejszy niż potrzeba | 4096 wystarcza do strony; większe podziel świadomie |
| model leży na boku, skala umowna | układ współrzędnych COLMAP | prostowanie i skala w `blender` |

Kontrola wyniku: `f3d --output=p.png --resolution=800,800 model.obj` z dwóch kątów
(`--camera-azimuth-angle=120`), średnia jasność atlasu (`magick … -format '%[fx:mean]'`) i
oględziny łat.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/potok-fotogrametrii.sh](scripts/potok-fotogrametrii.sh) | gdy z katalogu zdjęć ma powstać model z teksturą jednym poleceniem (COLMAP i wszystkie etapy OpenMVS) |
| [scripts/obj-do-glb.py](scripts/obj-do-glb.py) | gdy model ma trafić na stronę albo do klienta jako jeden plik GLB z osadzoną teksturą |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `texturemesh` · danaco-id-0005 · plik `SKILL.md`
