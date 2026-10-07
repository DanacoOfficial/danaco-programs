---
name: blender
description: "Blender 5.2.1 LTS bez okna (blender -b): render Cycles na CPU i EEVEE przez llvmpipe z plików .blend albo skryptów Pythona bpy, gotowe studio produktowe z modelu glb, obj, stl, fbx lub ply (cyklorama, światło trójpunktowe, HDRI, kadr i głębia ostrości liczone automatycznie, tło przezroczyste z cieniem), obrót 360 stopni do MP4 i WebM, szacunek czasu renderu przed finałem, mockupy identyfikacji, eksport glTF, GLB, STL i OBJ, animacja kluczami w API 5.x. Sięgaj po ten skill przy zleceniach: packshot, render produktu, zdjęcie produktu z modelu 3D, turntable, mockup wizytówki lub opakowania, scena 3D z kodu, ile potrwa render, eksport do glTF lub STL, miniatura z pliku .blend. Logo 3D robi logo3d, sam moduł bpy to python-bpy."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blender: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0006
  program: blender
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# blender – render i sceny 3D bez okna

## 1. Do czego służy polecenie blender

Polecenie `blender` uruchamia Blendera 5.2.1 LTS. Na serwerze danaco-nexus działa wyłącznie bez okna (opcja `-b`) i jest silnikiem powtarzalnego renderu sterowanego z kodu. Przyjmuje plik `.blend` albo skrypt Pythona (`-P`, `--python-expr`) i potrafi:

- zbudować scenę, materiały, światła i kamerę skryptem (moduł `bpy`);
- wyrenderować obraz albo sekwencję klatek silnikiem Cycles na CPU lub EEVEE (OpenGL przez programową bibliotekę llvmpipe);
- zrobić zdjęcie produktu z modelu 3D bez sesji fotograficznej (packshot), także na przezroczystym tle z cieniem;
- obrócić produkt o 360 stopni i zapisać wideo (turntable);
- przygotować mockup identyfikacji wizualnej: wizytówka, papier, kubek, szyld, ekran;
- wyeksportować model do glTF, GLB, STL albo OBJ i zaimportować glTF, OBJ, STL, PLY, FBX;
- policzyć z góry, ile potrwa finalny render.

Polecenie `blender` jest czystym Blenderem. Dodatki do renderu produktów ma program `blender-produkt`, a sam moduł `bpy` bez uruchamiania całej aplikacji – `python-bpy`. Skrypt `blender-launcher` i pomocnik `blender-system-info.sh` pochodzą z tej samej paczki Blendera i mają własne skille; ten skill opisuje wspólną wiedzę rodziny.

## 2. Kiedy użyć polecenia blender, a kiedy innego programu

| Zadanie | Program |
|---|---|
| render z pliku `.blend` do PNG albo animacji | `blender` |
| scena 3D budowana skryptem Pythona (`blender -b -P`) | `blender` |
| packshot, turntable, mockup, miniatura produktu | `blender` ze skryptami z tej paczki |
| eksport modelu do glTF, GLB, STL, OBJ | `blender` |
| szybki podgląd modelu bez sceny i świateł | `f3d` |
| fotorealistyczne szkło i metale referencyjnie | `python-mitsuba` albo `pbrt` |
| logo jako bryła 3D z dopracowanym studiem pod metal | `logo3d` |
| moduł `bpy` używany z własnego procesu Pythona | `python-bpy` |
| grafika 2D, maski, konwersje obrazów | `magick`, `inkscape` |
| animacja płaska | `lottie-narzedzia` |
| kompresja modelu na stronę | `gltfpack` |
| sceny biblioteczne mockupów | `mockup`, `blenderproc` |

Reguła praktyczna: jeżeli w zadaniu pada słowo „render”, „scena”, „model 3D”, „materiał”, „światło” albo „klatki”, a wynikiem ma być obraz lub plik modelu, zacznij od polecenia `blender`.

## 3. Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender` | `/danaco/programy/bin/blender` |
| program | `/danaco/programy/3d/blender/program/blender` |
| Python Blendera | `/danaco/programy/3d/blender/program/5.2/python/bin/python3.13` |
| HDRI Poly Haven (997 plików 2k) | `/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/<nazwa>_2k.hdr` |
| tekstury ambientCG | `/danaco/programy/zasoby/3d/ambientcg/<N>/…_Color`, `_Roughness`, `_NormalGL` (jpg) |
| tekstury Poly Haven | `/danaco/programy/zasoby/3d/polyhaven/tekstury/<n>/…_diff_`, `_rough_`, `_nor_gl_` |
| modele przykładowe | `/danaco/programy/zasoby/3d/gltf-sample-assets/Models/<Nazwa>/glTF-Binary/<Nazwa>.glb` |
| skrypty tej paczki | `/danaco/programy/katalog/skille/blender/scripts/` |

Python Blendera ma własne pakiety. Dane z innych bibliotek przekazuj plikiem, nie licz na ich import w skrypcie. Program nie zapisuje niczego w katalogu instalacji; zapisy kieruj do `$TMPDIR` albo do katalogu projektu. Pozostałe polecenia z paczki: `blender-launcher`, `blender-thumbnailer plik.blend mini.png` (miniatura około 128 px zapisana w pliku, bez renderu) i `blender-system-info.sh`.

## 4. Uruchamianie na serwerze współdzielonym

Bez ograniczeń Cycles bierze wszystkie 32 wątki serwera i blokuje innych. Do pracy używaj skryptu `scripts/b8.sh`:

```bash
bash scripts/b8.sh [plik.blend] [argumenty blendera]
```

Skrypt składa polecenie `blender -b --factory-startup -noaudio -t 8 --python-exit-code 1` z ograniczeniami:

- `nice -n 19` i `ionice -c3` – render nie dusi pozostałych procesów;
- `timeout` z limitem `LIMIT` sekund (domyślnie 1800);
- `WATKI` – liczba wątków (domyślnie 8);
- katalogi Blendera poza zamkniętym katalogiem domowym: `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` wskazują na pamięć konta w `/danaco/cache/konta/<konto>`.

Zasada: jeden ciężki render naraz. Jeżeli polecenie `blender` jest uruchamiane bez skryptu `b8.sh`, ustaw samodzielnie `-t`, `--python-exit-code 1` i zmienne katalogów, inaczej Blender spróbuje zapisać konfigurację w `~/.config/blender` i zgłosi `Permission denied`.

## 5. Najważniejsze opcje wiersza poleceń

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
| `--factory-startup` | ustawienia fabryczne, powtarzalność |
| `-noaudio` | bez urządzenia dźwiękowego |
| `--python-exit-code 1` | błąd w skrypcie kończy proces kodem różnym od zera |
| `--cycles-device CPU` po `--` | wymusza CPU w Cycles; bez tego render szuka GPU |
| `--version` | wersja programu |

Kolejność ma znaczenie: Blender wykonuje opcje po kolei, więc `-o`, `-F` i `-E` ustaw przed `-f` albo `-a`, a `--python-exit-code` przed `-P` i `--python-expr`.

Wzorzec z rejestru dla renderu z pliku:

```bash
blender -b scena.blend -E CYCLES -o //render/klatka_#### -F PNG -f 1 -- --cycles-device CPU
```

## 6. Fakty sprawdzone na serwerze (28.09–02.10.2026)

- Silniki w Pythonie i w opcji `-E`: `CYCLES` i `BLENDER_EEVEE`. Nazwa `BLENDER_EEVEE_NEXT` nie istnieje: w Pythonie daje `TypeError`, a w opcji `-E` Blender po cichu renderuje silnikiem domyślnym. Silnik ustawiaj w skrypcie.
- EEVEE działa przez llvmpipe, wypisuje `EGL Error 0x3009` i nie jest szybszy od Cycles CPU na prostych scenach. Domyślny wybór to Cycles CPU z odszumianiem.
- Znak `//` w `-o` bez pliku `.blend` kończy się błędem `Couldn't create directory`. Bez pliku używaj ścieżek bezwzględnych.
- Plik podany jako scena, który nie jest `.blend` (na przykład `-b plik.png`), nie daje błędu: skrypt działa na scenie domyślnej.
- Operatory 5.x: `wm.stl_export`, `wm.stl_import`, `wm.obj_export`, `wm.obj_import`, `wm.ply_import`, `export_scene.gltf`, `import_scene.gltf`, `import_scene.fbx`. Stary `export_mesh.stl` nie istnieje.
- Animacja: obiekt `Action` nie ma atrybutu `fcurves` (akcje warstwowe). Krzywe zbierasz tak: `[fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]`. Domyślna interpolacja kluczy to `BEZIER`; do pętli obrotu ustaw `LINEAR`.
- Nazwy look w AgX mają przedrostek: `"AgX - Medium High Contrast"`, `"AgX - Punchy"`. Enum zwraca `NONE`, więc poprawność nazwy sprawdzisz tylko przypisaniem na scenie.
- Eksporter glTF ma Draco i meshoptimizer; dalsza kompresja na stronę: `gltfpack -cc`.
- Czasy na 32 wątkach (28.09): sześcian Cycles, 8 próbek, 320×240 – 0,6 s; kula ze światłem i kamerą 480×360 przy 16 próbkach – 2,0 s; pięć klatek animacji 320×240 przy 8 próbkach – 2,5 s.
- STL sceny z jedną małpą powstaje w 0,78 ms.

## 7. Model mentalny przy renderze produktu

1. **Skala rzeczywista w metrach.** Od niej zależą głębia ostrości, miękkość cieni i odbicia. Butelka ma 0,26 m, zegarek 0,045 m, but 0,12 m.
2. **Światło opisuje kształt, HDRI daje odbicia, tło nie konkuruje.** Klucz z boku i góry pod kątem 45 stopni buduje bryłę, wypełnienie (25% klucza) otwiera cienie, kontra z tyłu rysuje krawędź. Metal i szkło potrzebują otoczenia do odbić.
3. **Ekspozycja liczy się na produkcie.** Prześwietlenia poniżej 0,5% pikseli. Zbyt jasno oznacza blade wszystko: zmierzono 37% przepaleń przy mocy 4,5 razy za dużej.
4. **Tanio iteruj, drogo finalizuj.** Podgląd w połowie rozdzielczości i 16–32 próbki (sekundy), potem akceptacja kadru, potem szacunek czasu, potem finał.
5. **Weryfikuj obraz, nie log.** Blender po cichu wybiera zły silnik i złą scenę, a przy błędzie skryptu bez `--python-exit-code` kończy się kodem 0. Sprawdzaj plik, pomiar i obraz.

## 8. Przepisy sprawdzalne

Każdy przepis tworzy własne dane w pustym katalogu. Zmienne `BLENDER_USER_RESOURCES` i `XDG_CACHE_HOME` kierują zapisy Blendera do katalogu przepisu.

### 8.1. Render szkicu silnikiem Workbench

Najtańszy sposób sprawdzenia, że polecenie `blender` renderuje: scena domyślna, silnik Workbench, jedna klatka PNG.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 8.2. Wersja programu

```bash przepis
blender --version | grep -q '5\.2\.1' && echo wersja-5.2.1
# oczekiwane: wersja-5.2.1
```

### 8.3. Scena z kodu i eksport STL

Skrypt czyści scenę, dodaje sześcian o boku 2 m i eksportuje go operatorem `wm.stl_export`. Ścieżkę wyjścia skrypt czyta z argumentów po `--`.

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
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P kostka-stl.py -- "$PWD/kostka.stl"
test -s kostka.stl && echo stl-utworzony
# oczekiwane: stl-utworzony
```

### 8.4. Błąd skryptu musi dać niezerowy kod wyjścia

Bez `--python-exit-code` Blender kończy z kodem 0 mimo wyjątku w skrypcie. Przepis przechwytuje kod i potwierdza, że błąd został zauważony.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
kod=0
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 --python-expr "raise RuntimeError('celowy-blad')" > log.txt 2>&1 || kod=$?
echo "kod=$kod"
test "$kod" -ne 0 && echo blad-wykryty
# oczekiwane: blad-wykryty
```

### 8.5. Render Cycles na CPU ze skryptu

Silnik, urządzenie i próbki ustawione w skrypcie, bo opcja `-E` z błędną nazwą działa po cichu na silniku domyślnym. Skrypt drukuje nazwę silnika, żeby potwierdzić wybór.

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
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P cycles-cpu.py -- "$PWD/cycles.png"
test -s cycles.png && echo render-gotowy
# oczekiwane: silnik=CYCLES
# oczekiwane: render-gotowy
```

### 8.6. Krzywe animacji w Blenderze 5.x

Klucze lokalizacji tworzą krzywe w akcji warstwowej. Przepis zlicza je właściwą ścieżką `layers → strips → channelbags → fcurves`, bo `Action.fcurves` w tej wersji nie istnieje.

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
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P krzywe.py
# oczekiwane: krzywe=3
```

### 8.7. Eksport GLB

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
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P kostka-glb.py -- "$PWD/kostka.glb"
test -s kostka.glb && echo glb-utworzony
# oczekiwane: glb-utworzony
```

### 8.8. Packshot z modelu skryptem studio-produkt.py

Przepis sam wytwarza model (sześcian zapisany jako STL), a potem renderuje go w studiu: cyklorama, trzy światła, HDRI, kadr liczony automatycznie. Wysokość 0,1 m to rzeczywisty rozmiar produktu.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > kostka-stl.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2.0)
bpy.ops.wm.stl_export(filepath=sciezka)
PY
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P kostka-stl.py -- "$PWD/kostka.stl"
bash "$SKILL_DIR/scripts/b8.sh" -P "$SKILL_DIR/scripts/studio-produkt.py" -- --model "$PWD/kostka.stl" --wysokosc 0.1 --rozdzielczosc 200x200 --probki 8 -o "$PWD/packshot.png"
test -s packshot.png && echo packshot-gotowy
# oczekiwane: studio-produkt: zapisano
# oczekiwane: packshot-gotowy
```

### 8.9. Obrót 360 stopni do MP4 i WebM (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: koduje wideo programem ffmpeg (libx264 i libvpx-vp9) i trwa dłużej niż pozostałe przepisy; wynik zmierzono wcześniej: 24 klatki 480×480 przy 16 próbkach w 45 s
ROZ=480x480 PROBKI=16 bash "$SKILL_DIR/scripts/turntable.sh" model.glb wynik/tt 24 -- --wysokosc 0.26
```

### 8.10. Szacunek czasu finału (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: wykonuje dwa dodatkowe rendery pomiarowe i wymaga modelu produktu
bash "$SKILL_DIR/scripts/budzet-renderu.sh" "$SKILL_DIR/scripts/studio-produkt.py" 1600x1600 128 -- --model produkt.glb --wysokosc 0.26
```

### 8.11. Mockup wizytówki gotową sceną (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: wymaga grafiki klienta wyeksportowanej programem inkscape i maski folii z magick
mockup wizytowka --front front.png --folia maska.png --kolor-folii zloto --blat Concrete025 --probki 64 -o wiz-mockup.png
```

## 9. Packshot krok po kroku

Sprawdzony przebieg dla produktu z modelu glTF (butelka `WaterBottle.glb`, 0,26 m, tło jasnoszare):

```bash
S=/danaco/programy/katalog/skille/blender/scripts
M=/danaco/programy/zasoby/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model $M --wysokosc 0.26
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 1600x1600 --probki 128 -o packshot.png
bash /danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh packshot.png
```

Wynik z 02.10.2026 (8 wątków): podgląd 6,9 s; szacunek budżetu 79 s przy narzucie 1,4 s; finał 95 s i 2,7 GB RAM; jasność średnia 83,1%, prześwietlenia 0,16%, czerń 0,0%, szum tła 0,09%. Skrypt zapisał w logu `wymiary 0.109 × 0.109 × 0.260 m` oraz `kamera 0.91 m od środka, 85 mm, f/8.0`. Miniatura finału: `examples/packshot-butelka.jpg`.

### 9.1. Opcje skryptu studio-produkt.py

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--model` | wymagana | plik glb, gltf, obj, stl, fbx lub ply |
| `--wysokosc` | jak w pliku | rzeczywista wysokość w metrach |
| `-o`, `--wyjscie` | wymagana | plik wynikowy; przy `--obrot` wzorzec prefiksu klatek |
| `--tlo` | `#d9d6d0` | barwa cykloramy w sRGB |
| `--hdri` | `studio_small_08` | nazwa z katalogu HDRI bez `_2k.hdr` |
| `--hdri-moc` | 0,4 | siła HDRI |
| `--kat` | 25 | azymut kamery w stopniach, 0 oznacza na wprost |
| `--elewacja` | 12 | wysokość kamery nad horyzontem w stopniach |
| `--ogniskowa` | 85 | ogniskowa w mm |
| `--przyslona` | 8 | f-stop, 0 wyłącza głębię ostrości |
| `--margines` | 1,35 | zapas kadru, 1 oznacza styk |
| `--rozdzielczosc` | 1600x1600 | rozmiar obrazu |
| `--probki` | 128 | próbki Cycles |
| `--klucz` | 1,0 | mnożnik światła kluczowego |
| `--przezroczyste` | wyłączone | PNG RGBA bez cykloramy, cień na shadow catcherze |
| `--obrot` | 0 | liczba klatek obrotu 360 stopni |
| `--blend` | brak | zapis sceny jako `.blend` |

Zmienna środowiskowa `STUDIO_E` ustawia moc bazową świateł (domyślnie 200 W na metr kwadratowy skali sceny).

### 9.2. Decyzje, które robią jakość

- `--wysokosc` zawsze podawaj rzeczywistą.
- Tło marki: `--tlo "#HEX"`, przygaszone, produkt jaśniejszy albo bardziej nasycony niż tło.
- Metal i szkło: HDRI studyjne (`white_studio_02`, `ferndale_studio_08`, `studio_small_08`) przy `--hdri-moc` 0,3–0,6. Samo światło Area na metalu daje czarne pola.
- Za jasno: `STUDIO_E=150` albo `--klucz 0.6`.
- Stosunek klucz do wypełnienia: 4:1 katalog, 8:1 dramatycznie, 2:1 płasko (e-commerce).

### 9.3. Pomiar mocy światła

| Moc bazowa `STUDIO_E` | Wynik |
|---|---|
| 900 | tło 240/255, 36,8% pikseli przepalonych, produkt bez rysunku |
| 400 | tło 224, 0,40% przepalonych |
| 200 (domyślna) | tło 209 przy zadanym 217, 0,16% przepalonych, złoto butelki z pełnym gradientem |

Porównanie mocy 400 i 200: `examples/moc-swiatla-400-vs-200.jpg`. Szacunek budżetu zaniżył czas o 17%, dlatego skrypt dolicza zapas 25%.

### 9.4. Kadry

| Kadr | Parametry | Do czego |
|---|---|---|
| trzy czwarte (domyślny) | `--kat 25 --elewacja 12` | główne zdjęcie, widać front i bok |
| front | `--kat 0 --elewacja 5` | etykieta, porównania wariantów |
| góra | `--elewacja 60` | zegarki, kosmetyki płaskie, flatlay |
| hero nisko | `--elewacja 3 --ogniskowa 50` | monumentalnie, kampania |
| detal | `--ogniskowa 135 --przyslona 2.8 --margines 0.6` | faktura, logo na produkcie |

Ogniskowa 85–135 mm nie zniekształca kształtu; 35–50 mm stosuj tylko świadomie, dla perspektywy.

### 9.5. Produkt na białym lub przezroczystym tle (sklep)

```bash
bash $S/b8.sh -P $S/studio-produkt.py -- --model produkt.glb --wysokosc 0.26 --przezroczyste --margines 1.18 -o alfa.png
magick alfa.png -background white -alpha remove -alpha off produkt.jpg
```

Cień z shadow catchera zostaje w kanale alfa i wygląda naturalniej niż „wycięty” produkt. Pomiar: 600×600 przy 32 próbkach – 4,6 s, PNG RGBA. Na granatowym tle produkt stoi, nie wisi (`examples/przezroczyste-na-tle.jpg`).

Typowe wymagania sklepów (sprawdź regulamin konkretnego): tło RGB 255,255,255, produkt około 85% dłuższego boku, bez napisów i ramek, 1000–1600 px na dłuższym boku, sRGB, JPEG albo PNG.

## 10. Obrót 360 stopni i animacja

Skrypt `scripts/turntable.sh` wywołuje `studio-produkt.py --obrot N`, składa klatki programem `ffmpeg` do MP4 (libx264, `yuv420p`, `+faststart`) i WebM (VP9) i kontroluje szew pętli.

- 72 klatki przy 24 kl./s to 3 s pełnego obrotu (spokojnie); 48 klatek – 2 s, dynamicznie; 120 klatek – luksus i biżuteria.
- Klucze obrotu stoją na pustym obiekcie-rodzicu w klatkach 1 i N+1. Wartość 360 stopni leży poza zakresem, więc ostatnia klatka nie dubluje pierwszej. Interpolacja `LINEAR`, stały seed szumu.
- Zmienne: `ROZ` (domyślnie 960x960), `PROBKI` (24), `FPS` (24).
- Pomiar z 02.10.2026: 24 klatki 480×480 przy 16 próbkach – 45 s (1,87 s na klatkę), MP4 35 105 B, WebM 54 741 B, RMSE sąsiednich klatek 6,06%, szew pętli 5,87%. Klatki 1, 7, 13 i 19: `examples/turntable-klatki.jpg`.

Klucze i interpolacja w API 5.x:

```python
o.keyframe_insert("location", frame=1); o.location.z = 2; o.keyframe_insert("location", frame=24)
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
for fc in krzywe:
    for k in fc.keyframe_points:
        k.interpolation = "BEZIER"   # LINEAR dla pętli; BACK albo ELASTIC z k.easing = "EASE_OUT" daje sprężystość
```

Render sekwencji:

- `s.render.filepath = "/abs/kat/k_"` i `bpy.ops.render.render(animation=True)` dają `k_0001.png` i kolejne.
- Szum między klatkami: `s.cycles.seed = 0`, `s.cycles.use_animated_seed = False` i odszumianie.
- Szybki ruch: `s.render.use_motion_blur = True` (render dłuższy, odbiór płynniejszy).
- Wideo: `ffmpeg -framerate 24 -i k_%04d.png -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart wyj.mp4` (CRF 18–20); WebM VP9 `-crf 32 -b:v 0` (CRF 32–34); z kanałem alfa (`film_transparent`) – `-pix_fmt yuva420p` dla VP9 albo ProRes 4444.
- Budżet policz przed startem: `budzet-renderu.sh … KLATKI`; długie serie uruchamiaj w tle z `LIMIT`.

Animacja logo 3D (błysk, kołysanie, wjazd) – skill `logo3d`. Animacja płaska – `lottie-narzedzia`. Montaż i dźwięk – `ffmpeg`.

## 11. Szacunek czasu finału

Skrypt `budzet-renderu.sh` robi dwa małe rendery w jednej czwartej rozdzielczości, z P i 2P próbkami, i z różnicy rozdziela narzut stały (start, BVH, ładowanie tekstur) od kosztu próbkowania. Model: czas ≈ narzut + k · piksele · próbki. Wynik podaje czas na klatkę, a przy animacji minuty całości, oraz wartość z zapasem 25%: odszumianie i pamięć rosną z pikselami szybciej niż w małym teście. Skrypt wymaga, żeby skrypt sceny przyjmował `--rozdzielczosc`, `--probki` i `-o`, jak `studio-produkt.py`.

## 12. Mockup identyfikacji

### 12.1. Zasady realizmu

- **Realna skala w metrach.** Wizytówka 0,085 × 0,055 × 0,00045 m, A4 0,21 × 0,297 m, kubek Ø 0,082 m. Wizytówka dziesięć razy za duża wygląda jak zabawka.
- **Grubość materiału zawsze widoczna.** Arkusz to prostopadłościan albo siatka z modyfikatorem Solidify; krawędź ma własny materiał (biały rdzeń kartonu).
- **Obiekt styka się z podłożem.** Cienie kontaktowe liczy Cycles; nie zostawiaj szczeliny i nie zatapiaj niczego w blacie.
- **Dwa ujęcia na nośnik:** całość (kontekst, kompozycja) i detal (zbliżenie na znak, folię, tłoczenie, płytka głębia ostrości).
- **Kompozycja jak zdjęcie produktowe:** 2–3 egzemplarze w różnych ustawieniach, oszczędne rekwizyty dla skali, bez pustego białego tła.

### 12.2. Render do mockupu

```python
s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
c.device = "CPU"; c.samples = 160; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.012
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
c.max_bounces = 10; c.glossy_bounces = 6; c.transmission_bounces = 10
c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 0.5
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.use_persistent_data = True   # kilka ujęć tej samej sceny bez ponownego ładowania
```

Czasy przy 1600×1067 i 160 próbkach: scena papierowa na wolnym serwerze 40–50 s na ujęcie, na współdzielonym 100–200 s; szkło z płynem albo wnętrze z wieloma światłami 2–3 razy dłużej. Na serwerze współdzielonym czasy rosną nawet 3–4 razy, więc zapisuj obciążenie razem z czasem.

### 12.3. Światło: HDRI, klucz, blenda

```python
w = bpy.data.worlds.new("swiat"); s.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri)
bg = n["Background"]; bg.inputs["Strength"].default_value = 0.35   # HDRI tylko wypełnia i daje odbicia
l.new(env.outputs["Color"], bg.inputs["Color"])
```

- HDRI na blat i studio: `studio_small_08`, `white_studio_02`, `ferndale_studio_08`; na miasto i wieczór: `potsdamer_platz`, `urban_street_01`, `modern_buildings_night`. Siła 0,3–0,6 przy dodatkowym kluczu.
- Klucz: Area z boku, 40–50 stopni nad blatem, 55–60 stopni od osi kamery; rozmiar około 0,7 skali sceny (mniejsze światło daje wyraźniejszy cień). Wypełnienie z przeciwnej strony z mocą około 6% klucza. Moc skaluj z kwadratem odległości: klucz w 0,7 m od wizytówek – około 25 W.
- Blenda na folię i połysk: metal i lakier odbijają tylko to, co leży w kierunku lustrzanym od kamery. Bez blendy folia jest czarna, a zbyt mocna blenda przepala ją na biało (AgX odbarwia światła, złoto robi się bladożółte). Ustaw ją po przeciwnej stronie kamery, na tej samej wysokości, i zrób widoczną tylko w odbiciach:

```python
o = bpy.data.objects.new("odblask", bpy.data.lights.new("odblask", "AREA")); s.collection.objects.link(o)
o.data.shape = "RECTANGLE"; o.data.size, o.data.size_y = 1.6*sk, 0.8*sk; o.data.energy = 0.07*moc_kluczowego
o.visible_diffuse = False; o.visible_transmission = False
```

- Cień okna albo liści: światło Sun (`angle` około 2,5 stopnia) i płaszczyzna z maską przezroczystości między nim a sceną, niewidoczna dla kamery i odbić (`visible_camera = visible_glossy = visible_diffuse = False`).
- Sceny architektoniczne (szyld, recepcja) wymagają bliskiej geometrii. HDRI 2k oglądane wprost jest nieostre, więc może być tylko dalekim rozmytym tłem. Żeby kamera nie widziała HDRI, a odbicia je zachowały, podmień tło na kolor węzłem Light Path (Is Camera Ray) i Mix Shader.

### 12.4. Kamera

```python
cd = bpy.data.cameras.new("kam"); cd.lens = 55; cd.sensor_width = 36; cd.clip_start = 0.005
cam = bpy.data.objects.new("kam", cd); s.collection.objects.link(cam); cam.location = poz
cam.rotation_euler = (Vector(cel) - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0; cd.dof.focus_distance = (Vector(fokus) - Vector(poz)).length
s.camera = cam
```

Całość: 50–55 mm, f/4–5,6, 30–40 stopni od pionu. Detal: 85–100 mm z 0,15–0,35 m, f/2,8–4, kąt 35–45 stopni; przy 20 stopniach krawędź karty zasłania kadr. Ostrość zawsze na znaku: punkt ostrości licz z położenia znaku na obróconym obiekcie, nie ze środka obiektu.

### 12.5. Materiały (Principled BSDF, Blender 5.x)

Nazwy wejść: `Coat Weight`, `Coat Roughness`, `Coat Normal`, `Sheen Weight`, `Specular IOR Level`, `Transmission Weight`, `Emission Color`, `Emission Strength`, `Thin Film Thickness`. Do mieszania kolorów używaj `ShaderNodeMix` z `data_type = "RGBA"`: wejścia A i B to indeksy 6 i 7, wyjście – indeks 2.

| Materiał | Wartości, które zadziałały |
|---|---|
| papier powlekany | roughness 0,62, specular 0,35; faktura: Noise skala około 900/m (współrzędne Object) → bump 0,004 i roughness ×0,85–1,1 |
| papier niepowlekany | roughness 0,78, specular 0,25 |
| kraft | roughness 0,85; szum nałożony na kolor trybem Overlay 0,25; tekstura `Paper004` z ambientCG |
| mat, satyna, połysk | roughness ×1,0; ×0,75 z Coat 0,35 (coat roughness 0,18); ×0,5 z Coat 1,0 (coat roughness 0,03) |
| softtouch | roughness ×1,15, Sheen 0,12, specular ×0,6; mocniejszy sheen szarzy ciemny karton |
| folia | osobny Principled: Metallic 1, kolor liniowy (złoto 0,95/0,68/0,30), roughness 0,2 z drobnym szumem (skala 2500), mieszany maską przez Mix Shader |
| folia holo | Metallic 1 i `Thin Film Thickness` 250–900 nm sterowana szumem; w samym materiale bywa szara, pomaga mocniejsza blenda albo tęczowy gradient w kolorze |
| lakier UV wybiórczy | `Coat Weight` z maski, coat roughness 0,03, bump maski do `Coat Normal` (0,06 mm) |
| ceramika szkliwiona | baza roughness 0,35 i Coat 1 (coat roughness 0,02, Coat IOR 1,52), Specular 0 |
| szkło | Transmission 1, IOR 1,5, roughness 0; kolor butelki przez Volume Absorption; płyn osobną bryłą; `transmission_bounces = 12` |
| metal szczotkowany | Metallic 1; rysy: szum rozciągnięty wzdłuż jednej osi (skala 180, detail 10) w roughness i lekkim bump; boki liter roughness 0,3 |
| dzianina | Poly Haven `cotton_jersey` albo `jersey_melange`; nadruk sitodrukiem to ta sama normalna tkaniny z nieco wyższą roughness |
| ekran | Base Color czarny, Emission z obrazu (moc około 1,35), roughness 0,04 |

Tekstury PBR: mapy koloru ładuj jako sRGB, pozostałe jako `Non-Color`; normalną podawaj przez `NormalMap` o sile 0,6–0,8. Tekstury są w rozdzielczości 1k, więc skaluj je do rzeczywistego rozmiaru (kafel dębu 0,8 m, betonu 1,2 m). Przed użyciem sprawdź, czy katalog tekstury istnieje – `Marble012` nie ma na serwerze.

Tłoczenie robi węzeł bump z rozmytej maski, nie przesunięcie geometrii:

```python
bump = n.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.00044   # około 0,2 mm reliefu
l.new(tex_tloczenia.outputs["Color"], bump.inputs["Height"])
l.new(bump.outputs["Normal"], papier.inputs["Normal"]); l.new(bump.outputs["Normal"], folia.inputs["Normal"])
```

Maska 0–1 z numpy (wiersz 0 to dół), rozmycie około szerokości w px podzielonej przez 450 (trzy rozmycia pudełkowe), zapis jako obraz `Non-Color` 0,5 + 0,5·m. Odległość bump 0,7 mm i słabe rozmycie dają znak podobny do żelu. Tłoczenie wklęsłe uzyskasz odwracając maskę.

### 12.6. Grafika klienta na UV

- Płaszczyzny i arkusze: siatka z UV 0–1 na całym licu (u wzdłuż X, v wzdłuż Y), na spodzie UV odbite. Grafika ma proporcje nośnika (85:55, 210:297, 220:110), inaczej się rozciągnie.
- Cylinder (kubek, etykieta): u = kąt / 2π, v = wysokość; szerokość pola nadruku to obwód razy wycinek kąta; nadruk nie przechodzi pod ucho.
- Rozdzielczość grafiki: około 20 px/mm na wizytówce, co najmniej 8 px/mm na A4; do makro daj grafikę gęstszą.
- Maski folii, tłoczenia i lakieru powstają z kanału alfa znaku w tym samym położeniu: `img.pixels.foreach_get(a)` (sRGB, wiersz 0 to dół), płótno = kolor·(1−alfa) + logo·alfa, maska = alfa.
- Obraz przypisuj przez `ShaderNodeTexImage` (interpolacja `Cubic`, `extension = "EXTEND"`), wektor z `TexCoord.UV`.
- Znak 3D (szyld, recepcja): SVG przez `bpy.ops.import_curve.svg` (PNG zamień najpierw w SVG programem `potrace -s` z maski alfa zapisanej jako PBM), konwersja `convert(target="MESH")` i `join`, usunięcie zdublowanych wierzchołków, wyciągnięcie grubości (`bmesh.ops.extrude_face_region` i `translate` w osi Z), Bevel, obrót X = 90 stopni, żeby lico patrzyło w −Y do kamery. Wartość `ob.dimensions` jest nieaktualna do czasu `view_layer.update()`.

### 12.7. Gotowa scena mockup wizytowka

```bash
inkscape wizytowka.svg -w 1700 -h 1100 --export-area-page -o front.png
magick front.png -fuzz 12% -fill white -opaque "#8BC34A" -fill black +opaque white maska.png
nice -n 19 ionice -c3 timeout 900 taskset -c 0-7 mockup wizytowka --front front.png --folia maska.png \
     --kolor-folii zloto --blat Concrete025 --probki 64 -o wiz-mockup.png
```

Pomiar z 02.10.2026: 25,9 s przy 8 rdzeniach (polecenie `mockup` nie przyjmuje `-t`, stąd `taskset`), 1600×1067, maska folii 4,3% pola. Miniatura: `examples/mockup-wizytowka.jpg`.

Ograniczenie: barwy wychodzą wyblakłe. Tło karty #1E2A23 (30,42,35) wyszło jako (93,110,101), jasny beton 233/255, złota folia matowa i blada. Przyczyna: scena biblioteczna `/danaco/programy/zasoby/sceny-mockupow/sceny/wizytowka.py` ma stałe światło Area 900 W i tło świata 0,35 bez parametru ekspozycji. Dla ciemnych projektów zbuduj scenę własną według sekcji 12.1–12.6 (biel około 90%, nie 100%) albo traktuj wynik jako szkic układu, nie jako wierny kolor.

## 13. Szkielet sceny od zera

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

Import modelu: `import_scene.gltf`, `wm.obj_import`, `wm.stl_import`, `wm.ply_import`, `import_scene.fbx`. Po imporcie z pliku usuń kamery i światła z modelu (`CAMERA`, `LIGHT`), bo psują studio; skrypt `studio-produkt.py` robi to sam.

## 14. Pułapki: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` albo `CYCLES` |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze silnik domyślny | silnik w skrypcie |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend`, bez błędu | sprawdzaj rozszerzenie |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers → strips → channelbags → fcurves` |
| render zajmuje cały serwer | brak `-t` | `scripts/b8.sh` (8 wątków, nice, timeout) |
| `Permission denied ~/.config/blender` | katalog domowy zamknięty do zapisu | `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` (robi to `b8.sh`) |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | `--python-exit-code 1` |
| render szuka GPU | brak `--cycles-device CPU` po `--` albo `device` w skrypcie | `s.cycles.device = "CPU"` |
| packshot blady, 37% przepalonych | moc świateł za duża dla skali | `STUDIO_E=200` (domyślne) |
| kamera i światła z pliku psują scenę | glTF lub FBX z własną kamerą | usuń `CAMERA` i `LIGHT` po imporcie |
| `export_mesh.stl` nie istnieje | API 2.x i 3.x | `wm.stl_export`, `wm.obj_export` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| szacunek czasu zaniżony | odszumianie i pamięć rosną z pikselami | `budzet-renderu.sh`, doliczaj 25% (79 s dało 95 s) |
| metal czarny lub płaski | brak czego odbijać | inne HDRI, `--hdri-moc 0.6`, obrót `--kat` |
| produkt „lewituje” | siatka z pustą przestrzenią pod modelem | skrypt stawia dół obwiedni na z = 0; sprawdź niewidoczne obiekty |
| ucięty kadr | `--margines` za mały przy szerokim produkcie | 1,3–1,5 |
| nieostry przód | f-stop za mały przy bliskim kadrze | `--przyslona 8–11` (detal 2,8–4 świadomie) |
| barwa produktu inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę; przygaś kolor bazowy albo look „AgX - Base Contrast” |
| biały papier bez faktury | za mocny klucz albo jasny blat | zmniejsz moc 2–3 razy; biel około 90% |
| folia jednolicie biała albo bladożółta | za mocna blenda | blenda około 0,07 mocy klucza |
| folia czarna | brak źródła w kierunku lustrzanym | dodaj blendę albo zmień kąt kamery |
| tłoczenie jak żel | za duży bump, za małe rozmycie | około 0,2 mm, rozmycie około szerokości/450 |
| obiekt po obrocie ląduje gdzie indziej | `transform_apply(location=True)` zmienił punkt odniesienia | obracaj siatkę albo ustaw origin przed obrotem |
| ostry blat, nieostry znak | fokus na środku obiektu | fokus na znaku |
| druk za szybą rozmyty | odszumianie zlewa detal za przezroczystą taflą | szyba jako warstwa Coat na plakacie |
| szum w szkle i płynie | mało próbek w transmisji | 12 odbić transmisji, 256 i więcej próbek |
| f3d nie otwiera GLB | GLB po `gltfpack` z kwantyzacją | podgląd z wersji `-noq` |
| konflikt bibliotek TBB | biblioteki systemowe | `blender-launcher` |

## 15. Wydajność

- Domyślnie 8 wątków przez `b8.sh`; `WATKI` podnoś tylko, gdy nikt inny nie renderuje.
- Cycles CPU z odszumianiem jest wyborem domyślnym; EEVEE przez llvmpipe nie daje przyspieszenia.
- Adaptacyjne próbkowanie (`adaptive_threshold` 0,01–0,012) skraca czas bez widocznej straty.
- `use_persistent_data = True` oszczędza ponowne ładowanie przy kilku ujęciach tej samej sceny.
- Iteracje w połowie rozdzielczości przy 16–32 próbkach; finał dopiero po akceptacji kadru i policzeniu budżetu.
- Przykładowy finał 1600×1600 przy 128 próbkach: 95 s i 2,7 GB RAM; planuj pamięć razem z czasem.
- Długie serie klatek uruchamiaj w tle z `LIMIT` i pilnuj, żeby w tym samym czasie nie szedł drugi ciężki render.

## 16. Łączenie z innymi programami

`inkscape` (grafika i maski na mockup) → `blender` (`mockup`, `studio-produkt.py`) → `magick` (tło, kadr, WebP i AVIF) → `ffmpeg` (wideo). Modele: `zasoby/3d` (gltf-sample-assets, Kenney, Poly Haven 863 tekstury, ambientCG), HDRI Poly Haven 997 plików 2k. Fotogrametria `colmap` i `openmvs` dają model do importu; `f3d` służy do podglądu; `gltfpack` i `gltf-transform` przygotowują model na stronę; `logo3d` daje logo jako bryłę do sceny; `blenderproc` obsługuje sceny biblioteczne `mockup`.

## 17. Weryfikacja wyniku

Brak błędu w logu niczego nie dowodzi, bo pułapki z sekcji 14 kończą się „sukcesem”. Sprawdzaj plik i obraz:

- `magick identify plik.png` – wymiary i przestrzeń barw;
- `/danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh plik.png` – prześwietlenia, czerń, szum;
- `ffprobe` dla wideo: kodek h264, `yuv420p`, liczba klatek;
- `f3d model.glb --output podglad.png` dla modeli;
- obejrzenie obrazu w 100% i w detalu. Odchylenie standardowe jasności nie odróżnia pustej klatki od jednolitej sceny (scena z małpą na szarym tle: 0,0046, a obiekt jest w kadrze).

### 17.1. Kryteria jakości

| Kryterium | Próg i metoda |
|---|---|
| prześwietlenia | poniżej 0,5% pikseli (`kontrola-renderu.sh`) |
| szum | tło poniżej 1,5%; finał 128 próbek około 0,1% |
| barwa produktu i marki | porównana z wzorem (próbka RGB); różnica powyżej 15 jednostek – korekta |
| kontakt z podłożem | cień kontaktowy, brak szczeliny (detal pod niskim kątem) |
| ostrość | na produkcie lub znaku: f/8 całość, f/2,8–4 detal |
| kadr | produkt 60–85% dłuższego boku, nieucięty |
| pętla turntable | szew podobny do kroku sąsiednich klatek |
| czas | finał policzony `budzet-renderu.sh` z zapasem 25% i uruchomiony z `LIMIT` |

### 17.2. Lista kontrolna przed oddaniem

- Uruchamiane przez `b8.sh`, jeden ciężki render naraz.
- Skala w metrach; kamery i światła z pliku modelu usunięte.
- Podgląd zaakceptowany, budżet policzony, finał w docelowej rozdzielczości.
- Pomiar: przepalenia, szum, barwa wzorcowa; obraz obejrzany w 100% i w detalu.
- Sklep: białe tło 255, produkt około 85%, sRGB.
- Wideo: `ffprobe`, szew pętli.
- Plik `.blend` sceny zachowany w projekcie; próby z `$TMPDIR` usunięte poleceniem `rm`.

## 18. Pliki paczki

| Plik | Rola |
|---|---|
| `scripts/b8.sh` | bezpieczne uruchomienie polecenia `blender` na serwerze współdzielonym |
| `scripts/studio-produkt.py` | studio produktowe: packshot, tło przezroczyste, obrót |
| `scripts/turntable.sh` | obrót 360 stopni do MP4 i WebM z kontrolą szwu |
| `scripts/budzet-renderu.sh` | szacunek czasu finału |
| `examples/packshot-butelka.jpg` | finał packshotu butelki |
| `examples/moc-swiatla-400-vs-200.jpg` | porównanie mocy światła |
| `examples/przezroczyste-na-tle.jpg` | produkt z kanałem alfa na ciemnym tle |
| `examples/turntable-klatki.jpg` | klatki 1, 7, 13 i 19 obrotu |
| `examples/mockup-wizytowka.jpg` | mockup wizytówki gotową sceną |

## 19. Licencja programu

Blender jest wydany na licencji GPL-2.0-or-later. Licencja dotyczy programu, nie wyników: wyrenderowane grafiki i modele należą do zamawiającego. Modele, tekstury i HDRI z katalogu `zasoby` mają własne licencje (gltf-sample-assets, Kenney, Poly Haven, ambientCG); przed użyciem komercyjnym sprawdź licencję konkretnego zasobu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `SKILL.md`
