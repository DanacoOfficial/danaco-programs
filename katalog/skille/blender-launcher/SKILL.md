---
name: blender-launcher
description: "Skrypt startowy z paczki Blendera 5.2.1 LTS: blender-launcher dopisuje własny katalog lib do LD_LIBRARY_PATH, ładuje systemową bibliotekę TBB, jeśli jest nowsza, i uruchamia blender z tymi samymi opcjami, więc na serwerze działa tak samo jak blender. Sięgaj po ten skill, gdy zlecenie mówi o uruchomieniu Blendera jak ze skrótu w menu (launcher), o konflikcie biblioteki TBB przy starcie Blendera albo o renderze z pliku blend, skrypcie Pythona bpy i eksporcie glTF, STL, OBJ przez blender-launcher. Do zwykłej pracy i renderu używaj polecenia blender; do packshotów, turntable i mockupów skilla blender; logo 3D robi logo3d, sam moduł bpy to python-bpy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blender-launcher: GPL-2.0-or-later (skrypt z paczki Blendera)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0007
  program: blender-launcher
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# blender-launcher – uruchamianie Blendera z bibliotekami paczki

## 1. Do czego służy polecenie blender-launcher

Polecenie `blender-launcher` to skrypt startowy dołączony do paczki Blendera 5.2.1 LTS. Robi trzy rzeczy, po czym przekazuje wszystkie argumenty dalej:

1. dopisuje własny katalog `lib` paczki Blendera do zmiennej `LD_LIBRARY_PATH`;
2. ładuje systemową bibliotekę TBB, jeżeli jest nowsza niż ta z paczki;
3. uruchamia `blender` z dokładnie tymi samymi opcjami, z jakimi wywołano `blender-launcher`.

Na serwerze danaco-nexus `blender-launcher` działa tak samo jak `blender`: nie dodaje niczego ponad to, co daje samo polecenie `blender`. Ma sens w dwóch sytuacjach: gdy zlecenie wprost nazywa launcher (uruchomienie jak ze skrótu w menu) albo gdy `blender` kończy się konfliktem bibliotek, w szczególności TBB, a `blender-launcher` ten konflikt omija.

Uwaga katalogowa: polecenie `blender-launcher` przyszło jako zależność innego środowiska (skrypt startowy z paczki Blendera) i może zniknąć przy przebudowie tego środowiska. Skrypty i przepisy własne projektu opieraj na poleceniu `blender`, a `blender-launcher` zachowaj na przypadek konfliktu bibliotek.

## 2. Kiedy użyć polecenia blender-launcher, a kiedy innego programu

| Zadanie | Program |
|---|---|
| uruchomienie Blendera jak ze skrótu w menu | `blender-launcher` |
| konflikt biblioteki TBB lub innej biblioteki przy starcie Blendera | `blender-launcher` |
| zwykły render, skrypt `-P`, eksport modelu | `blender` (to samo, bez dodatkowej warstwy skryptu) |
| packshot, turntable, mockup, szacunek czasu renderu | skill `blender` i jego skrypty |
| logo jako bryła 3D z dopracowanym studiem pod metal | `logo3d` |
| moduł `bpy` używany z własnego procesu Pythona | `python-bpy` |
| szybki podgląd modelu bez sceny i świateł | `f3d` |
| fotorealistyczne szkło i metale referencyjnie | `python-mitsuba` albo `pbrt` |
| dodatki do renderu produktów | `blender-produkt` |
| zgłoszenie błędu Blendera do twórców | `blender-system-info.sh` |

Reguła praktyczna: zacznij od `blender`. Jeżeli proces kończy się komunikatem o bibliotece (brakującej, w złej wersji, w konflikcie z systemową), powtórz to samo wywołanie, zamieniając `blender` na `blender-launcher`.

## 3. Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender-launcher` | `/danaco/programy/bin/blender-launcher` |
| polecenie `blender` | `/danaco/programy/bin/blender` |
| program Blender | `/danaco/programy/3d/blender/program/blender` |
| Python Blendera | `/danaco/programy/3d/blender/program/5.2/python/bin/python3.13` |
| HDRI Poly Haven (997 plików 2k) | `/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/<nazwa>_2k.hdr` |
| tekstury ambientCG | `/danaco/programy/zasoby/3d/ambientcg/<N>/…_Color`, `_Roughness`, `_NormalGL` (jpg) |
| tekstury Poly Haven | `/danaco/programy/zasoby/3d/polyhaven/tekstury/<n>/…_diff_`, `_rough_`, `_nor_gl_` |
| modele przykładowe | `/danaco/programy/zasoby/3d/gltf-sample-assets/Models/<Nazwa>/glTF-Binary/<Nazwa>.glb` |
| skrypty i przykłady skilla `blender` | `/danaco/programy/katalog/skille/blender/` |

Program nie zapisuje niczego w katalogu instalacji. Python Blendera ma własne pakiety; dane z innych bibliotek przekazuj plikiem. Zapisy kieruj do `$TMPDIR` albo do katalogu projektu.

## 4. Uruchamianie na serwerze współdzielonym

Bez ograniczeń Cycles bierze wszystkie 32 wątki serwera. Przy każdym wywołaniu `blender-launcher` podaj więc:

- `-t N` – liczba wątków (na serwerze współdzielonym 4–8);
- `--python-exit-code 1` – błąd w skrypcie kończy proces kodem różnym od zera (bez tego Blender zwraca 0 mimo wyjątku);
- `-noaudio` i `--factory-startup` – bez urządzenia dźwiękowego i z ustawieniami fabrycznymi, dla powtarzalności;
- `BLENDER_USER_RESOURCES` i `XDG_CACHE_HOME` wskazujące na katalog poza zamkniętym katalogiem domowym, na przykład w `$TMPDIR`; inaczej Blender próbuje zapisać konfigurację w `~/.config/blender` i zgłasza `Permission denied`;
- `nice -n 19` i `ionice -c3` dla długich renderów oraz `timeout` z rozsądnym limitem.

Szablon wywołania:

```bash
mkdir -p "$TMPDIR/zasoby-blendera" "$TMPDIR/pamiec"
export BLENDER_USER_RESOURCES="$TMPDIR/zasoby-blendera" XDG_CACHE_HOME="$TMPDIR/pamiec"
nice -n 19 ionice -c3 timeout 1800 blender-launcher -b --factory-startup -noaudio -t 8 --python-exit-code 1 -P scena.py -- argumenty
```

Gotowy skrypt `b8.sh` ze skilla `blender` robi to samo dla polecenia `blender`; jeden ciężki render naraz.

## 5. Najważniejsze opcje wiersza poleceń

Polecenie `blender-launcher` przekazuje argumenty bez zmian, więc obowiązują te same opcje co dla `blender`.

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny, bez niego wczytywana jest scena domyślna |
| `-P skrypt.py` | wykonaj skrypt Pythona po wczytaniu sceny |
| `--python-expr "kod"` | wykonaj wyrażenie Pythona |
| `--` | koniec opcji Blendera; argumenty skryptu czytasz z `sys.argv[sys.argv.index("--")+1:]` |
| `-E CYCLES` albo `-E BLENDER_EEVEE` | silnik renderu |
| `-o WZÓR` | wzór wyjścia; `####` to numer klatki; `//` oznacza katalog pliku `.blend` |
| `-F PNG`, `JPEG`, `OPEN_EXR` | format obrazu |
| `-f N` | wyrenderuj klatkę N |
| `-a` | wyrenderuj całą animację |
| `-s`, `-e` | klatka początkowa i końcowa |
| `-t N` | liczba wątków |
| `--factory-startup` | ustawienia fabryczne |
| `-noaudio` | bez urządzenia dźwiękowego |
| `--python-exit-code 1` | błąd w skrypcie kończy proces kodem różnym od zera |
| `--cycles-device CPU` po `--` | wymusza CPU w Cycles; bez tego render szuka GPU |
| `--version` | wersja programu |

Kolejność ma znaczenie: opcje wykonywane są po kolei, więc `-o`, `-F` i `-E` ustaw przed `-f` albo `-a`, a `--python-exit-code` przed `-P` i `--python-expr`.

Wzorzec z rejestru, w wersji z launcherem:

```bash
blender-launcher -b scena.blend -f 1
blender-launcher -b scena.blend -E CYCLES -o //render/klatka_#### -F PNG -f 1 -- --cycles-device CPU
```

## 6. Fakty sprawdzone na serwerze (28.09–02.10.2026)

- Silniki w Pythonie i w opcji `-E`: `CYCLES` i `BLENDER_EEVEE`. Nazwa `BLENDER_EEVEE_NEXT` nie istnieje: w Pythonie daje `TypeError`, a w opcji `-E` Blender po cichu renderuje silnikiem domyślnym. Silnik ustawiaj w skrypcie.
- EEVEE działa przez llvmpipe, wypisuje `EGL Error 0x3009` (nieszkodliwe) i nie jest szybszy od Cycles CPU na prostych scenach. Domyślny wybór to Cycles CPU z odszumianiem.
- `//` w `-o` bez pliku `.blend` kończy się błędem `Couldn't create directory`. Bez pliku używaj ścieżek bezwzględnych.
- Plik podany jako scena, który nie jest `.blend` (na przykład `-b plik.png`), nie daje błędu: skrypt działa na scenie domyślnej.
- Operatory 5.x: `wm.stl_export`, `wm.stl_import`, `wm.obj_export`, `wm.obj_import`, `wm.ply_import`, `export_scene.gltf`, `import_scene.gltf`, `import_scene.fbx`. Stary `export_mesh.stl` nie istnieje.
- Animacja: obiekt `Action` nie ma atrybutu `fcurves` (akcje warstwowe). Krzywe zbierasz tak: `[fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]`. Domyślna interpolacja kluczy to `BEZIER`; do pętli obrotu ustaw `LINEAR`.
- Nazwy look w AgX mają przedrostek: `"AgX - Medium High Contrast"`, `"AgX - Punchy"`.
- Eksporter glTF ma Draco i meshoptimizer; dalsza kompresja na stronę: `gltfpack -cc`.
- Czasy na 32 wątkach (28.09): sześcian Cycles, 8 próbek, 320×240 – 0,6 s; kula ze światłem i kamerą 480×360 przy 16 próbkach – 2,0 s; pięć klatek animacji 320×240 przy 8 próbkach – 2,5 s.

## 7. Przepisy sprawdzalne

Każdy przepis tworzy własne dane w pustym katalogu. Zmienne `BLENDER_USER_RESOURCES` i `XDG_CACHE_HOME` kierują zapisy Blendera do katalogu przepisu.

### 7.1. Render szkicu silnikiem Workbench przez blender-launcher

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 7.2. Wersja programu uruchomionego przez launcher

```bash przepis
blender-launcher --version | grep -q '5\.2\.1' && echo wersja-5.2.1
# oczekiwane: wersja-5.2.1
```

### 7.3. Launcher przekazuje argumenty do skryptu

Skrypt dostaje po `--` dwa argumenty i drukuje je. Potwierdza to, że `blender-launcher` przekazuje opcje bez zmian, tak jak `blender`.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > argumenty.py <<'PY'
import sys
arg = sys.argv[sys.argv.index("--") + 1:]
print("argumenty=" + ",".join(arg))
PY
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P argumenty.py -- pierwszy drugi
# oczekiwane: argumenty=pierwszy,drugi
```

### 7.4. Scena z kodu i eksport STL

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > kostka-stl.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2.0)
bpy.ops.wm.stl_export(filepath=sciezka)
print("eksport-stl:", sciezka)
PY
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P kostka-stl.py -- "$PWD/kostka.stl"
test -s kostka.stl && echo stl-utworzony
# oczekiwane: stl-utworzony
```

### 7.5. Błąd skryptu daje niezerowy kod wyjścia

Przepis przechwytuje kod wyjścia launchera po celowym wyjątku w skrypcie.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
kod=0
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 --python-expr "raise RuntimeError('celowy-blad')" > log.txt 2>&1 || kod=$?
echo "kod=$kod"
test "$kod" -ne 0 && echo blad-wykryty
# oczekiwane: blad-wykryty
```

### 7.6. Render Cycles na CPU ze skryptu

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > cycles-cpu.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = 8
s.render.resolution_x, s.render.resolution_y = 320, 240
s.render.resolution_percentage = 100
s.render.filepath = sciezka
print("silnik=" + s.render.engine)
bpy.ops.render.render(write_still=True)
PY
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P cycles-cpu.py -- "$PWD/cycles.png"
test -s cycles.png && echo render-gotowy
# oczekiwane: silnik=CYCLES
# oczekiwane: render-gotowy
```

### 7.7. Krzywe animacji w Blenderze 5.x

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > krzywe.py <<'PY'
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
o = bpy.context.object
o.keyframe_insert("location", frame=1)
o.location.z = 2
o.keyframe_insert("location", frame=24)
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
print("krzywe=%d" % len(krzywe))
PY
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P krzywe.py
# oczekiwane: krzywe=3
```

### 7.8. Eksport GLB

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > kostka-glb.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2.0)
bpy.ops.export_scene.gltf(filepath=sciezka)
PY
blender-launcher -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P kostka-glb.py -- "$PWD/kostka.glb"
test -s kostka.glb && echo glb-utworzony
# oczekiwane: glb-utworzony
```

### 7.9. Render z pliku blend klienta (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: wymaga pliku scena.blend dostarczonego przez zamawiającego
blender-launcher -b scena.blend -f 1
```

### 7.10. Packshot skryptem skilla blender (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: wymaga modelu produktu i skryptów ze skilla blender spoza tej paczki; skrypt b8.sh uruchamia polecenie blender, nie launcher
S=/danaco/programy/katalog/skille/blender/scripts
bash $S/b8.sh -P $S/studio-produkt.py -- --model produkt.glb --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
```

## 8. Model mentalny przy renderze produktu

Wspólna wiedza całej rodziny Blendera, potrzebna także wtedy, gdy start przechodzi przez `blender-launcher`:

1. **Skala rzeczywista w metrach.** Od niej zależą głębia ostrości, miękkość cieni i odbicia. Butelka ma 0,26 m, zegarek 0,045 m, but 0,12 m.
2. **Światło opisuje kształt, HDRI daje odbicia, tło nie konkuruje.** Klucz z boku i góry pod kątem 45 stopni buduje bryłę, wypełnienie (25% klucza) otwiera cienie, kontra z tyłu rysuje krawędź. Stosunek klucz do wypełnienia: 4:1 katalog, 8:1 dramatycznie, 2:1 płasko (e-commerce). Metal i szkło potrzebują otoczenia do odbić.
3. **Ekspozycja liczy się na produkcie.** Prześwietlenia poniżej 0,5% pikseli. Zmierzono 37% przepaleń przy mocy świateł 4,5 razy za dużej (tło 240/255, produkt bez rysunku).
4. **Tanio iteruj, drogo finalizuj.** Podgląd w połowie rozdzielczości i 16–32 próbki (sekundy), akceptacja kadru, dopiero potem finał. Przykład: podgląd 800×800 przy 32 próbkach – 6,9 s, finał 1600×1600 przy 128 próbkach na 8 wątkach – 95 s i 2,7 GB RAM.
5. **Weryfikuj obraz, nie log.** Blender po cichu wybiera zły silnik i złą scenę, a przy błędzie skryptu bez `--python-exit-code` kończy się kodem 0.

Szkielet sceny od zera:

```python
import bpy, sys
arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)   # pusta scena zamiast kasowania sześcianu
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

Import modelu: `import_scene.gltf`, `wm.obj_import`, `wm.stl_import`, `wm.ply_import`, `import_scene.fbx`. Po imporcie usuń kamery i światła z pliku (`CAMERA`, `LIGHT`), bo psują studio.

## 9. Światło, kamera, materiały

### 9.1. Światło

- HDRI na blat i studio: `studio_small_08`, `white_studio_02`, `ferndale_studio_08`; na miasto i wieczór: `potsdamer_platz`, `urban_street_01`, `modern_buildings_night`. Siła tła z HDRI 0,3–0,6 przy dodatkowym kluczu.
- Klucz: Area z boku, 40–50 stopni nad blatem, 55–60 stopni od osi kamery; rozmiar około 0,7 skali sceny. Wypełnienie z przeciwnej strony z mocą około 6% klucza. Moc skaluj z kwadratem odległości.
- Blenda na folię i połysk: metal odbija tylko to, co leży w kierunku lustrzanym od kamery. Bez blendy folia jest czarna, przy zbyt mocnej – biała (AgX odbarwia światła). Blenda około 0,07 mocy klucza po przeciwnej stronie kamery, widoczna tylko w odbiciach (`visible_diffuse = False`, `visible_transmission = False`).
- Moc świateł w studiu produktowym: 200 W na metr kwadratowy skali sceny dało tło 209/255 i 0,16% przepaleń; 400 – 0,40%; 900 – 36,8%.

### 9.2. Kamera

- Całość: 50–55 mm, f/4–5,6, 30–40 stopni od pionu.
- Detal: 85–100 mm z 0,15–0,35 m, f/2,8–4, kąt 35–45 stopni.
- Produkt: 85–135 mm nie zniekształca kształtu; 35–50 mm tylko świadomie.
- Ostrość zawsze na znaku lub na produkcie, nie na środku obiektu.

### 9.3. Materiały Principled BSDF (Blender 5.x)

Nazwy wejść: `Coat Weight`, `Coat Roughness`, `Coat Normal`, `Sheen Weight`, `Specular IOR Level`, `Transmission Weight`, `Emission Color`, `Emission Strength`, `Thin Film Thickness`.

| Materiał | Wartości, które zadziałały |
|---|---|
| papier powlekany | roughness 0,62, specular 0,35 |
| papier niepowlekany | roughness 0,78, specular 0,25 |
| kraft | roughness 0,85, tekstura `Paper004` z ambientCG |
| satyna | roughness ×0,75 i Coat 0,35 (coat roughness 0,18) |
| połysk | roughness ×0,5 i Coat 1,0 (coat roughness 0,03) |
| softtouch | roughness ×1,15, Sheen 0,12, specular ×0,6 |
| folia | osobny Principled: Metallic 1, kolor liniowy złota 0,95/0,68/0,30, roughness 0,2 |
| ceramika szkliwiona | roughness 0,35 i Coat 1 (coat roughness 0,02, Coat IOR 1,52), Specular 0 |
| szkło | Transmission 1, IOR 1,5, roughness 0, `transmission_bounces = 12` |
| metal szczotkowany | Metallic 1, rysy z szumu rozciągniętego wzdłuż jednej osi |
| ekran | Base Color czarny, Emission z obrazu (moc około 1,35), roughness 0,04 |

Mapy koloru ładuj jako sRGB, pozostałe jako `Non-Color`; normalną przez `NormalMap` o sile 0,6–0,8. Tekstury są w 1k, więc skaluj je do rzeczywistego rozmiaru. Przed użyciem sprawdź, czy katalog tekstury istnieje – `Marble012` nie ma na serwerze.

## 10. Animacja i wideo z klatek

- Obrót 360 stopni: klucze obrotu na pustym obiekcie-rodzicu w klatkach 1 i N+1 (360 stopni leży poza zakresem, więc ostatnia klatka nie dubluje pierwszej), interpolacja `LINEAR`, stały seed szumu: `s.cycles.seed = 0`, `s.cycles.use_animated_seed = False`.
- 72 klatki przy 24 kl./s to 3 s pełnego obrotu; 48 klatek – 2 s; 120 klatek – luksus i biżuteria.
- Render sekwencji: `s.render.filepath = "/abs/kat/k_"` i `bpy.ops.render.render(animation=True)` dają `k_0001.png` i kolejne.
- Szybki ruch: `s.render.use_motion_blur = True`.
- Wideo: `ffmpeg -framerate 24 -i k_%04d.png -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart wyj.mp4` (CRF 18–20); WebM VP9 `-crf 32 -b:v 0` (CRF 32–34); z kanałem alfa – `-pix_fmt yuva420p` dla VP9 albo ProRes 4444.
- Gotowy turntable ze skryptem `turntable.sh` opisuje skill `blender`.

## 11. Pułapki: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `blender` kończy się błędem biblioteki lub konfliktem TBB | biblioteki systemowe przesłaniają te z paczki | to samo wywołanie przez `blender-launcher` |
| `blender-launcher` zachowuje się jak `blender` i nic nie zmienia | brak konfliktu bibliotek | używaj `blender`; launcher niczego nie dodaje |
| polecenie `blender-launcher` nie istnieje | skrypt przyszedł jako zależność innego środowiska i zniknął przy jego przebudowie | użyj `blender` |
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` albo `CYCLES` |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze silnik domyślny | silnik w skrypcie |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend`, bez błędu | sprawdzaj rozszerzenie |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers → strips → channelbags → fcurves` |
| render zajmuje cały serwer | brak `-t` | `-t 4` do `-t 8`, `nice`, `timeout` |
| `Permission denied ~/.config/blender` | katalog domowy zamknięty do zapisu | `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` poza `~` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | `--python-exit-code 1` |
| render szuka GPU | brak `--cycles-device CPU` po `--` albo `device` w skrypcie | `s.cycles.device = "CPU"` |
| `export_mesh.stl` nie istnieje | API 2.x i 3.x | `wm.stl_export`, `wm.obj_export` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| blady produkt, wiele przepaleń | moc świateł za duża dla skali | zmniejsz moc 2–4 razy |
| metal czarny lub płaski | brak czego odbijać | inne HDRI, siła 0,6, obrót produktu |
| barwa produktu inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę RGB; przygaś kolor bazowy albo użyj look „AgX - Base Contrast” |
| f3d nie otwiera GLB | GLB po `gltfpack` z kwantyzacją | podgląd z wersji `-noq` |

## 12. Wydajność

- Cycles CPU z odszumianiem jest wyborem domyślnym; EEVEE przez llvmpipe nie przyspiesza.
- Adaptacyjne próbkowanie (`adaptive_threshold` 0,01–0,012) skraca czas bez widocznej straty.
- `use_persistent_data = True` oszczędza ponowne ładowanie przy kilku ujęciach tej samej sceny.
- Iteracje w połowie rozdzielczości przy 16–32 próbkach; finał po akceptacji kadru. Szacunek czasu finału daje `budzet-renderu.sh` ze skilla `blender`; doliczaj zapas 25% (szacunek 79 s dał finał 95 s).
- Czasy scen papierowych przy 1600×1067 i 160 próbkach: 40–50 s na wolnym serwerze, 100–200 s na współdzielonym; szkło z płynem 2–3 razy dłużej.
- Wywołanie `blender-launcher` nie przyspiesza ani nie spowalnia renderu; różni się wyłącznie ładowaniem bibliotek przy starcie.

## 13. Łączenie z innymi programami

`inkscape` (grafika i maski) → `blender` albo `blender-launcher` (scena, render) → `magick` (tło, kadr, WebP i AVIF) → `ffmpeg` (wideo). Modele: `zasoby/3d` (gltf-sample-assets, Kenney, Poly Haven, ambientCG). Fotogrametria `colmap` i `openmvs` dają model do importu; `f3d` służy do podglądu; `gltfpack` i `gltf-transform` przygotowują model na stronę; `logo3d` daje logo jako bryłę do sceny; `blenderproc` obsługuje sceny biblioteczne `mockup`; `blender-produkt` ma dodatki do renderu produktów.

## 14. Weryfikacja wyniku

Brak błędu w logu niczego nie dowodzi. Sprawdzaj plik i obraz:

- `magick identify plik.png` – wymiary i przestrzeń barw;
- `/danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh plik.png` – prześwietlenia, czerń, szum;
- `ffprobe` dla wideo: kodek h264, `yuv420p`, liczba klatek;
- `f3d model.glb --output podglad.png` dla modeli;
- obejrzenie obrazu w 100% i w detalu.

Progi jakości: prześwietlenia poniżej 0,5% pikseli, szum tła poniżej 1,5% (finał przy 128 próbkach około 0,1%), produkt 60–85% dłuższego boku kadru, cień kontaktowy bez szczeliny, różnica barwy względem wzoru poniżej 15 jednostek RGB.

Lista kontrolna przed oddaniem:

- ograniczone wątki (`-t`), `--python-exit-code 1`, jeden ciężki render naraz;
- skala w metrach; kamery i światła z pliku modelu usunięte;
- podgląd zaakceptowany przed finałem;
- plik `.blend` sceny zachowany w projekcie; próby z `$TMPDIR` usunięte poleceniem `rm`.

## 15. Licencja programu

Skrypt `blender-launcher` pochodzi z paczki Blendera, który jest wydany na licencji GPL-2.0-or-later. Licencja dotyczy programu, nie wyników: wyrenderowane grafiki i modele należą do zamawiającego. Modele, tekstury i HDRI z katalogu `zasoby` mają własne licencje (gltf-sample-assets, Kenney, Poly Haven, ambientCG); przed użyciem komercyjnym sprawdź licencję konkretnego zasobu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `SKILL.md`
