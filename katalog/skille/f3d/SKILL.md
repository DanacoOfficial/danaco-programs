---
name: f3d
description: "Renderuje modele 3D (glTF/GLB, OBJ, STL, FBX, DAE, 3MF, DXF i inne) do obrazu PNG bez okna — szybki podgląd, miniatura produktu z oświetleniem HDRI (biblioteka Poly Haven na serwerze), kontrola techniczna siatki (krawędzie, osie, grid, liczba punktów, wymiary), materiały PBR, kamera orbitalna/ortograficzna, test regresji obrazu. Program `f3d` (wersja 3.2.0, silnik VTK) na serwerze Danaco. Użyj, gdy trzeba wygenerować miniaturę/podgląd modelu 3D bez Blendera, zrobić serię klatek turntable do GIF/wideo, sprawdzić wynik eksportu z FreeCAD/Blendera/COLMAP albo automatycznie skontrolować geometrię. Nie do modelowania/edycji (Blender/FreeCAD), nie do fotorealizmu (Cycles w `blender-produkt`) i nie do modeli skompresowanych Draco/Meshopt/WebP — f3d ich nie otwiera."
---

# f3d — szybki podgląd, miniatury i kontrola modeli 3D

## 1. Kiedy f3d, a kiedy coś innego

| Zadanie | Wybór |
|---|---|
| podgląd/miniatura modelu w < 1 s, kontrola po eksporcie | **f3d** |
| test regresji: „czy model nadal wygląda jak zatwierdzony wzorzec” | **f3d `--reference`** |
| liczba punktów, wymiary, oś „w górę” bez oglądania | **f3d `--verbose=debug`** |
| packshot fotorealistyczny, cienie, kolor marki | `blender-produkt` (Cycles) |
| model po kompresji Draco/Meshopt/WebP (WWW) | `model-viewer-kadr` (skill `generatory-grafiki-web-marketingowej`) |
| edycja, naprawa siatki | `blender`, `python-3d`, `freecad` |

Wersja: **F3D 3.2.0**, VTK 9.5.2; moduły: ImGui ON, **OpenEXR OFF**, **Raytracing OFF**.
Render programowy na CPU, bez okna (`--output`).

## 2. Uruchamianie i szum w wyjściu

```bash
f3d --output=podglad.png --resolution=800,800 model.glb
```
- Komunikat `Configuration file for "config" could not be found` pojawia się zawsze i idzie na
  **stdout** — nieszkodliwy. W skryptach `--verbose=quiet` (kod wyjścia bez zmian).
- **Kody wyjścia** (sprawdzone 02.10.2026): 0 = sukces; 1 = plik nie wczytany
  (`failed to load scene`) albo różnica z `--reference` powyżej progu. Zawsze sprawdzaj `$?`.
- Ścieżki zawsze w cudzysłowie — w bibliotece Kenney katalogi mają spacje (`Models/STL format/`);
  niecytowana ścieżka = `failed to load scene`, kod 1.
- Lekki proces; dla wielu klatek i tak `nice -n 19`.

## 3. Wiedza: co decyduje o jakości podglądu (zmierzone 02.10.2026 na DamagedHelmet.glb)

### Oświetlenie — HDRI to podstawa dla modeli PBR

Domyślne światło f3d (jedno źródło przy kamerze, szare tło #333333) robi z metalicznych modeli PBR
**ciemną, płaską plamę** — metal nie ma czego odbijać. Średnia jasność kadru:

| Wariant | Jasność (0–1) | Czas 800×800 |
|---|---|---|
| domyślny | 0,16 | 0,63 s |
| `-q -t -a` (SSAO + tone mapping + FXAA) | 0,15 (ciemniej) | 1,11 s |
| `--hdri-file=… --hdri-ambient -t -a` | 0,23, metal z odbiciami | 0,9–2,4 s |
| to samo + `--hdri-skybox` | 0,40 (tło = zdjęcie otoczenia) | 0,87 s |

Na serwerze jest **997 map HDRI Poly Haven 2K** (CC0):
`/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/*.hdr`. Do produktu — studyjne:
```bash
ls /danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne | /usr/bin/grep -iE "studio|softbox"
# brown_photostudio_01…07_2k.hdr, blue_photo_studio_2k.hdr, blocky_photo_studio_2k.hdr, art_studio_2k.hdr …
```
Tylko `.hdr` (OpenEXR wyłączony — `.exr` się nie wczyta). Plenerowe HDRI (`*_puresky`, parkingi)
barwią produkt kolorem nieba/otoczenia — do miniatury sklepowej wybieraj studyjne, neutralne.
`--hdri-skybox` pokazuje otoczenie jako tło — do sklepu raczej nie; zamiast tego `--no-background`
albo `--background-color=#FFFFFF` (HDRI dalej oświetla, `--hdri-ambient`).

### Antyaliasing — renderuj 2× i pomniejszaj

SSIMULACRA2 względem odniesienia (render 3200 px z SSAA pomniejszony do 800 px):

| Metoda (800×800, HDRI) | Czas | SSIMULACRA2 |
|---|---|---|
| bez AA | 0,74 s | 51,5 |
| `-a` (FXAA) | 0,78 s | 54,8 |
| `-a --anti-aliasing-mode=ssaa` | 0,98 s | 55,7 |
| **render 1600×1600 bez AA → `magick -resize 800x800`** | 1,01 s | **75,3** |

Wniosek: miniatura finalna = render w 2× rozdzielczości i pomniejszenie (ostrzejsze detale tekstur,
czystsze krawędzie) — przy tym samym czasie co SSAA. FXAA wystarczy do podglądu roboczego.

### Kadr
- f3d sam kadruje model (cały w kadrze, z marginesem). `--camera-zoom-factor=1.3` przybliża.
- Kąt: **azymut 30–45°, elewacja 15–25°** pokazuje bryłę (front + bok + góra); 0/0 spłaszcza.
  `--camera-azimuth-angle=35 --camera-elevation-angle=20`.
- Model „leży” → oś w górę: `--up=+Z` (modele z CAD/STL często Z-up).
- Miniatura sklepowa: kwadrat (`--resolution=2000,2000` → pomniejszenie do 1000), tło białe lub
  przezroczyste (`--no-background`).

## 4. Przepisy

**1. Miniatura produktu (jakość finalna)**
```bash
H=/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr
f3d --verbose=quiet --output=duza.png --resolution=2000,2000 --hdri-file=$H --hdri-ambient -t \
    --background-color=#FFFFFF --camera-azimuth-angle=35 --camera-elevation-angle=20 model.glb \
  && magick duza.png -resize 1000x1000 -strip miniatura.png
```

**2. Podgląd roboczy (najszybciej)**
```bash
f3d --verbose=quiet --output=podglad.png --resolution=600,600 -a model.stl
```
STL/OBJ bez materiału: `--color=0.8,0.8,0.82 --roughness=0.5` + `-q` (SSAO pokazuje wklęsłości).

**3. Turntable 36 klatek → MP4/GIF**
```bash
H=/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr
mkdir -p tt
for i in $(seq 0 35); do
  f3d --verbose=quiet --output=$(printf 'tt/k_%03d.png' $i) --resolution=1000,1000 \
      --hdri-file=$H --hdri-ambient -t --camera-azimuth-angle=$((i*10)) model.glb
done
ffmpeg9 -y -framerate 24 -i tt/k_%03d.png -vf scale=500:500 -c:v libx264 -pix_fmt yuv420p -crf 20 obrot.mp4
gifski -o obrot.gif --fps 12 --width 400 tt/k_*.png
```
Sprawdzone 02.10.2026: 36 klatek 1000 px w 40 s (~1,1 s/klatkę — każde wywołanie od nowa wczytuje
HDRI), MP4 500×500 — 498 KB. Nazwy z zerami wiodącymi (`%03d`) — inaczej ffmpeg i sortowanie powłoki
pomieszają kolejność. Kadr przesuwa się między klatkami (bbox obiektu w kadrze: 724×770 przy 0°,
822×744 przy 180°) — f3d kadruje wg tej samej kuli otaczającej, więc obrót jest płynny, ale zostaw
margines. Klatki 0 i 360° nie dubluj (`seq 0 35`).

**4. Kontrola techniczna (wymiary, punkty, oś)**
```bash
f3d --output=/dev/null --resolution=10,10 --verbose=debug model.glb 2>&1 | \
  /usr/bin/grep -E "Number of (points|polygons)|bounding box"
# Number of points: 14556 / Number of polygons: 15452
# Scene bounding box: -0.947,0.942,-0.901,0.901,-1.187,0.813   (xmin,xmax,ymin,ymax,zmin,zmax)
```
Reguły: 0 punktów = pusty eksport; wymiar ~1000× za duży = milimetry zamiast metrów (glTF jest
w metrach); największy wymiar w Z przy modelu, który powinien stać = Z-up (podgląd z `--up=+Z`).
Liczba wielokątów do WWW: miniatura/AR zwykle < 100 tys. trójkątów — więcej → uproszczenie
(`gltf-transform simplify`, skill `python-3d`).

**5. Krawędzie siatki i rzut techniczny**
```bash
f3d --verbose=quiet --output=siatka.png --resolution=1200,1200 -e -g -x model.stl     # topologia, osie, grid
f3d --verbose=quiet --output=rzut.png --resolution=1200,800 --camera-orthographic \
    --camera-direction=0,0,-1 model.stl                                              # widok z góry bez perspektywy
```
Na krawędziach widać: bardzo długie, cienkie trójkąty (zła triangulacja CAD), zagęszczenia w
niewidocznych miejscach (marnowany budżet), dziury.

**6. Test regresji wyglądu**
```bash
f3d --verbose=quiet --output=nowy.png --resolution=800,800 --hdri-file=$H --hdri-ambient -t \
    --reference=wzorzec.png --reference-threshold=0.04 model.glb; echo $?
```
Sprawdzone: identyczne ustawienia → `Image comparison success with an error difference of: 0`, kod 0;
inne ustawienia → `difference … 1 is higher than the threshold`, kod 1. Wzorzec renderuj tymi samymi
opcjami i rozdzielczością.

**7. Tekstury nadpisane z plików (model bez materiałów)**
```bash
f3d --verbose=quiet --output=z_tekstura.png --texture-base-color=kolor.png \
    --texture-normal=normalna.png --texture-material=orm.png model.obj
```
`orm.png` = kanały R occlusion, G roughness, B metallic (konwencja glTF).

## 5. Ograniczenia i pułapki

- **Nie otwiera skompresowanych glTF**: Meshopt (`EXT_meshopt_compression`, `gltfpack -c`), Draco
  (`KHR_draco_mesh_compression`) i tekstur WebP (`EXT_texture_webp`) — `failed to load scene`, kod 1
  (sprawdzone 01.10.2026). Podgląd przed kompresją albo `model-viewer-kadr`.
- **Brak ray tracingu** — cienie rzucane i odbicia między obiektami nie istnieją; packshot z cieniem
  kontaktowym → `blender-produkt`.
- `-t` (tone mapping) przyciemnia scenę z domyślnym światłem — używaj go z HDRI, nie samodzielnie.
- Pierwszy render z danym HDRI bywa wolniejszy (2,4 s vs 0,9 s) — przetwarzanie mapy.
- Animacje: `--animation-time=1.5` renderuje stan w danej sekundzie (sprawdzone na Fox.glb: klatki
  0,5 s i 1,0 s różnią się w 9,8% pikseli); sekwencję
  animacji renderuj pętlą jak w przepisie 3, zmieniając `--animation-time`.

## 6. Kontrola wyniku

```bash
f3d … ; test $? -eq 0 || echo "BŁĄD wczytania/regresji"
magick identify miniatura.png                                                # wymiary
magick miniatura.png -colorspace gray -format "%[fx:mean]\n" info:           # < 0,1 = za ciemno (brak HDRI?)
magick miniatura.png -alpha off -fuzz 2% -trim -format "%wx%h\n" info:       # wielkość produktu w kadrze
```
Progi: produkt zajmuje 70–90% krótszego boku kadru; jasność średnia 0,2–0,6 na tle ciemnym,
produkt bez czarnych plam metalu; krawędzie bez schodków przy 100% powiększenia.

## 7. Łączenie z innymi programami

- Eksport: `blender`/`freecadcmd`/`colmap`+`openmvs` → **f3d** (kontrola) → `gltf-transform`/`gltfpack`
  (kompresja; po niej f3d już nie otworzy).
- Klatki → `ffmpeg9` (MP4/WebM), `gifski` (GIF).
- Ocena: `ssimulacra2`, skill `jakosc-obrazu-metryki`.
- Modele próbne: `/danaco/programy/zasoby/3d/gltf-sample-assets/Models/*/glTF-Binary/*.glb`, `kenney`.

## 8. Licencja

F3D: BSD-3-Clause; VTK i assimp: BSD. HDRI Poly Haven: CC0. Modele z `gltf-sample-assets` mają
licencje per model (część CC-BY 4.0 — wymagany podpis autora; sprawdź `README.md` modelu).
