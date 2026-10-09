---
name: openmvs
description: "OpenMVS 2.4 na serwerze Nexusa (InterfaceCOLMAP, DensifyPointCloud, ReconstructMesh, RefineMesh, TextureMesh) — dokańcza fotogrametrię zaczętą w COLMAP na CPU (bez CUDA): z rzadkiej chmury punktów i pozycji kamer buduje gęstą chmurę, siatkę trójkątów i nakłada teksturę z oryginalnych zdjęć, dając teksturowany model 3D (OBJ/PLY, dalej GLB). Zawiera przetestowany skrypt całego potoku, planowanie sesji zdjęciowej (pierścienie wysokości), pomiary 16 vs 48 zdjęć i obejście czarnej tekstury. Sięgaj po ten skill ZAWSZE PO `colmap` (nie zamiast niego), gdy z serii zdjęć produktu/obiektu trzeba zbudować pełny model 3D z teksturą — do wizualizacji web, podglądu klienta albo jako baza do obróbki w Blenderze."
---

# OpenMVS — gęsta rekonstrukcja, siatka i tekstura po COLMAP

## 1. Miejsce w potoku

```
zdjęcia ──colmap feature_extractor/matcher/mapper──► rzadka chmura + kamery
        ──colmap image_undistorter──► undist/ (obrazy bez dystorsji)
        ──InterfaceCOLMAP──► scena.mvs
        ──DensifyPointCloud──► gęsta chmura      (najdroższy krok obok RefineMesh)
        ──ReconstructMesh──► siatka (surowa, ciężka)
        ──RefineMesh──► siatka dopasowana do zdjęć, lżejsza
        ──TextureMesh──► OBJ + MTL + atlas JPG  ──Blender──► GLB ──gltf-transform──► WWW
```
- COLMAP (skill `colmap`) liczy kamery; jego faza gęsta wymaga CUDA — na tym serwerze bez GPU
  gęstą chmurę, siatkę i teksturę robi **tylko OpenMVS**.
- Nie do: modelowania od zera (`blender`, `openscad`), podglądu gotowych modeli (`f3d`).
- Polecenia w PATH (`/danaco-nexus/danaco-programs/bin` → `3d/openmvs/program`), CPU, bez okna. Wersja 2.4.0.

## 2. Najpierw zdjęcia — od nich zależy wynik

| Zasada | Dlaczego |
|---|---|
| **3 pierścienie wysokości** (np. −15°, +15°, +45°) × 16–24 ujęć (co 15–22,5°) | jeden pierścień zostawia górę i dół bez pokrycia, a COLMAP gubi część zdjęć (pomiar niżej) |
| nakładanie sąsiednich ujęć ≥ 60–70% | dopasowanie cech i mapy głębi |
| stałe, rozproszone światło; **obiekt się nie rusza** względem świateł | zmiana oświetlenia między ujęciami = błędne dopasowania i plamy w teksturze |
| bez odblasków i przezroczystości (szkło, chrom, lakier) | powierzchnie lustrzane nie mają stałej faktury — dziury i „bąble” w siatce; matuj (spray) albo pomiń |
| powierzchnia z fakturą; gładkie jednolite plastiki są trudne | brak punktów charakterystycznych |
| ostre zdjęcia, ta sama ogniskowa, bez zoomu między ujęciami | wspólna kalibracja w COLMAP |
| tło nieruchome albo jednolite; obiekt zajmuje ≥ 50% kadru | rozdzielczość na obiekcie |

Pomiar 02.10.2026 — DamagedHelmet wyrenderowany `f3d` z HDRI (światło stałe względem obiektu),
1200×900, potok `references/potok_colmap_openmvs.sh` (8 wątków, `nice`):

| Seria | Zarejestrowane | Gęsta chmura | Siatka po RefineMesh | Czas całkowity |
|---|---|---|---|---|
| 16 zdjęć, 1 pierścień (+15°) | **10/16** | 44 670 pkt (6 map głębi) | 7 645 wierz. — tylko pas z jednej strony | ~45 s |
| 48 zdjęć, 3 pierścienie | **47/48** | 575 164 pkt (44 mapy) | 42 431 wierz. — cały hełm | ~7,5 min |

Rozkład czasu dla 48 zdjęć: feature_extractor 5,6 s, exhaustive_matcher 31,7 s, mapper 15,8 s,
DensifyPointCloud 129 s, ReconstructMesh 18,6 s, **RefineMesh 236 s**, TextureMesh 4,5 s.
Pamięć szczytowa DensifyPointCloud ~3,9 GB. Matcher `exhaustive` rośnie kwadratowo — powyżej ~150
zdjęć użyj `sequential_matcher` (seria w kolejności) albo `vocab_tree_matcher` (skill `colmap`).

## 3. Przepis — cały potok jednym skryptem

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/openmvs/references/potok_colmap_openmvs.sh
nice -n 19 $S zdjecia/ praca/            # [3. argument: resolution-level, domyślnie 1]
# wynik: praca/scena_final.obj + .mtl + scena_final_material_00_map_Kd.jpg, logi praca/log_*.txt
```
Skrypt: COLMAP na CPU (8 wątków) → wybór modelu `sparse/N` z największą liczbą zarejestrowanych
zdjęć (`model_analyzer`) → `image_undistorter` → InterfaceCOLMAP → Densify → Reconstruct → Refine →
Texture (z obejściem z sekcji 4). Wypisuje czas każdego kroku. Ciężki proces: jeden naraz na serwerze.

Kroki ręcznie (gdy trzeba zmienić parametry):
```bash
colmap image_undistorter --image_path zdjecia --input_path praca/sparse/0 --output_path praca/undist
cd praca
InterfaceCOLMAP -i undist -o scena.mvs                      # wejście: wynik undistortera, nie sparse/N
DensifyPointCloud scena.mvs --resolution-level 1 --max-threads 8
ReconstructMesh scena_dense.mvs --max-threads 8
RefineMesh scena_dense.mvs --mesh-file scena_dense_mesh.ply -o scena_refined.mvs --max-threads 8
TextureMesh scena_dense.mvs --mesh-file scena_refined.ply --export-type obj --max-texture-size 4096 \
  --global-seam-leveling 0 --local-seam-leveling 0 -o scena_final.mvs --max-threads 8
```

## 4. Pułapka krytyczna: czarna tekstura (sprawdzone 02.10.2026)

Z domyślnymi ustawieniami `TextureMesh` (poziomowanie szwów globalne i lokalne włączone) model
48 zdjęć wyszedł **prawie cały czarny** (średnia jasność atlasu 0,25; w podglądzie czarna bryła
z kolorowymi plamkami) — mimo poprawnych zdjęć i kolorowej gęstej chmury (średni kolor punktów
0,37). Wyniki wariantów:

| Opcje TextureMesh | Średnia atlasu | Wygląd |
|---|---|---|
| domyślne | 0,251 | czarny |
| `--global-seam-leveling 0` | 0,267 | czarny z teksturą w szczelinach |
| `--local-seam-leveling 0` | 0,249 | czarny |
| **oba `0`** | **0,366** | **poprawna tekstura** (biały lakier, wizjer, żółte elementy) |

Zawsze dodawaj `--global-seam-leveling 0 --local-seam-leveling 0` i oglądaj wynik
(`f3d scena_final.obj --output podglad.png`). Koszt: widoczniejsze szwy jasności między łatami z
różnych zdjęć — przy stałym oświetleniu sesji są małe. Problem zgłoszony koordynatorowi
(do rozważenia nakładka z tymi opcjami domyślnie).

## 5. Parametry, które warto znać

| Krok | Opcja | Efekt (zmierzone na 48 zdjęciach 1200×900) |
|---|---|---|
| DensifyPointCloud | `--resolution-level 1` (domyślnie) | 575 164 pkt, 129 s |
| | `--resolution-level 2` | 599 096 pkt, **40 s** — przy zdjęciach ~1 Mpx `--min-resolution 640` ogranicza zmniejszenie, więc gęstość prawie ta sama; przy zdjęciach 12–24 Mpx poziom 2 to główny sposób na czas |
| | `--number-views 5` (domyślnie) | liczba sąsiadów do map głębi; więcej = dokładniej i wolniej |
| ReconstructMesh | — | 248 844 wierz., 497 576 trójkątów (surowa, ciężka) |
| RefineMesh | — | decymuje i dopasowuje do zdjęć: 42 431 wierz.; najdłuższy krok (236 s) |
| TextureMesh | `--max-texture-size` | domyślnie 8192; 2048–4096 wystarcza do WWW (atlas 48 zdjęć przy 4096 → JPG 1,5 MB) |
| | `--export-type obj\|ply` | OBJ: `<nazwa>_material_00_map_Kd.jpg`; PLY: `<nazwa>0.png` |
| | `--empty-color` | kolor ścian niewidocznych na żadnym zdjęciu (domyślnie pomarańcz) — pomarańczowe plamy w modelu = brak pokrycia zdjęciami |

RefineMesh czy nie? Teksturowanie surowej siatki (bez RefineMesh) trwało 20 s zamiast 236 + 4,5 s
i wizualnie dało podobny model, ale z 249 tys. wierzchołków (6× ciężej). Do WWW i tak zdecymujesz
model — wtedy RefineMesh można pominąć; do zbliżeń i druku 3D — zostaw (lepsza powierzchnia).

## 6. Kontrola wyniku

```bash
colmap model_analyzer --path praca/sparse/0      # "Registered images" ≥ 90% serii, błąd reprojekcji < 1 px
/usr/bin/grep -E "completed: [0-9]+ points" praca/log_DensifyPointCloud.txt    # setki tysięcy dla obiektu
f3d --output=p0.png --resolution=800,800 praca/scena_final.obj
f3d --output=p120.png --resolution=800,800 --camera-azimuth-angle=120 praca/scena_final.obj
magick praca/scena_final_material_00_map_Kd.jpg -format "%[fx:mean]\n" info:   # ~0 = czarna tekstura (sekcja 4)
```
Na co patrzeć: pomarańczowe łaty (kolor `--empty-color`) = brak zdjęć z danej strony; „bąble” i
dziury na błyszczących powierzchniach; tło (podłoga, ściana) doklejone do obiektu — wytnij w Blenderze
albo zawęź ROI; rozjechane jasności łat = zmienne światło w sesji.

## 7. Dalej: GLB do WWW

```bash
blender-produkt -b --python /danaco-nexus/danaco-programs/katalog/skille/openmvs/references/obj2glb.py -- \
  "$PWD/praca/scena_final.obj" "$PWD/model.glb"                     # sprawdzone: 0,1 s eksportu, 10,7 MB
gltf-transform optimize model.glb model-web.glb --texture-compress webp --simplify-ratio 0.25   # skill gltf-transform
```
Sprawdzone: 10,69 MB → 2,83 MB (meshopt + WebP + uproszczenie).
Ścieżki do `obj2glb.py` podawaj bezwzględne. Model z fotogrametrii ma zwykle zbyt wiele trójkątów i
skalę/oś w umownym układzie COLMAP (nie w metrach, „góra” dowolna) — przed publikacją wyprostuj
orientację i ustaw skalę w Blenderze (zmierz znany wymiar obiektu). Podgląd skompresowanego GLB:
`model-viewer-kadr` (f3d nie czyta Draco/Meshopt/WebP).

## 8. Drobne pułapki

- `InterfaceCOLMAP` potrzebuje katalogu z `image_undistorter` (obrazy + `stereo/patch-match.cfg`),
  nie `sparse/N`.
- COLMAP może zapisać kilka rozłącznych modeli (`sparse/0`, `sparse/1`) — bierz ten z największą liczbą
  zarejestrowanych zdjęć (skrypt robi to sam).
- Polskie ustawienia regionalne psują `printf "%05.1f" 22.5` w powłoce (przecinek dziesiętny →
  „nieprawidłowa liczba”) — przy generowaniu nazw plików używaj `LC_ALL=C printf`.
- Nazwy plików zdjęć bez przecinków i spacji (COLMAP i powłoka).

## 9. Licencja

OpenMVS: AGPL-3.0 — wewnętrzne użycie w produkcji bez obowiązków; udostępnianie rekonstrukcji jako
publicznej usługi sieciowej wymagałoby udostępnienia kodu. COLMAP: BSD. Model testowy DamagedHelmet:
**CC-BY 4.0 / CC-BY-NC 4.0** (wg `LICENSE.md` w `zasoby/3d/gltf-sample-assets/Models/DamagedHelmet/`) —
tylko do testów, nie do materiałów klienta. Model z fotogrametrii przedmiotu klienta: prawa do
zdjęć i obiektu po stronie klienta/autora zdjęć.
