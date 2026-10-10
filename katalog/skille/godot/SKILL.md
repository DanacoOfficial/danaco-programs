---
name: godot
description: "Uruchamia silnik gier Godot 4.7.2 bez okna: logikę i narzędzia w GDScript (--headless, --script), testy mechanik z kodem wyjścia dla CI, kontrolę składni, import zasobów, wczytanie modeli glTF i GLB, zrzuty scen i krótkie filmy pod Xvfb z rendererem OpenGL oraz eksport gier dla Linuksa, Windows i przeglądarki (Web, WASM) z ręcznie pisanego export_presets.cfg. Używaj zawsze przy zleceniach: gra, prototyp gry, mechanika, scena Godot, GDScript, pliki .gd .tscn .tres, project.godot, eksport gry, gra w przeglądarce, test logiki gry, zrzut sceny, podgląd modelu glTF w silniku gry. Nie do renderu offline i filmów (blender) ani do pomiaru wydajności grafiki (serwer bez GPU)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: "danaco-id-0020"
  program: "godot"
  dziedzina: "3d"
  plik: "SKILL.md"
  wersja-programu: "4.7.2"
---

# godot

Godot to silnik gier i aplikacji 2D i 3D z językiem GDScript. Na serwerze działa wydanie edytorowe
4.7.2: ten sam plik uruchamia skrypt, scenę i eksport. Serwer nie ma ekranu ani GPU, więc `godot`
pracuje w dwóch trybach: `--headless` (sterownik atrapa, bez obrazu — logika, testy, eksport) albo pod
`xvfb-run` z `--rendering-driver opengl3` (Mesa llvmpipe na CPU — prawdziwe klatki do zrzutów i filmów).

## Kiedy `godot`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| logika gry, testy mechanik, narzędzia GDScript, eksport gry | `godot` |
| render offline, animacja filmowa, modelowanie | `blender` (mockup produktu: `blender-produkt`) |
| model CAD z wymiarów do druku 3D | `openscad` |
| przygotowanie modelu glTF do gry (kompresja, LOD) | `gltfpack`, `gltf-transform` |
| szybki podgląd modelu bez silnika gry | `f3d` |
| animacja z kodu do wideo | `manim`, `remotion` |
| test wersji Web w przeglądarce | `playwright` |
| uruchomienie wyeksportowanego `.exe` | strefa `windows` (`danaco-srodowisko`) |

Renderer llvmpipe wystarcza do zrzutów i regresji wizualnej, ale liczba klatek na sekundę z tego
serwera nie jest miarodajna. Eksport na Androida i iOS wymaga SDK i kluczy podpisu — tu go nie opisano.

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `godot` — nakładka `/danaco-nexus/danaco-programs/bin/godot` |
| silnik | `/danaco-nexus/danaco-programs/kod/godot/program/4.7.2/Godot_v4.7.2-stable_linux.x86_64` |
| wersja | `4.7.2.stable.official.ed1daf0bf` (`godot --headless --version`) |
| szablony eksportu | `/danaco-nexus/danaco-programs/kod/godot/program/4.7.2/export_templates/4.7.2.stable` (Linux, Windows, Web, macOS, Android, iOS) |
| dane `user://` | `$XDG_DATA_HOME/godot/app_userdata/<config/name>/` |

Nakładka zakłada przy pierwszym uruchomieniu dowiązanie szablonów w
`$XDG_DATA_HOME/godot/export_templates/4.7.2.stable`, więc `--export-release` działa na każdym koncie.
Pliki robocze trzymaj w `$TMPDIR`, projekty w katalogu projektu.

## Najważniejsze opcje

| Opcja | Działanie |
|---|---|
| `--headless` | bez okna i dźwięku; obowiązkowe dla logiki, testów i eksportu |
| `--no-header` | bez nagłówka z wersją — czyste wyjście do porównań |
| `--path KATALOG` | katalog z `project.godot` |
| `--script PLIK.gd` | samodzielny skrypt (klasa `extends SceneTree`); działa też ze ścieżką spoza projektu |
| `--check-only` | z `--script`: tylko parsowanie, kod 1 przy błędzie składni |
| `--import` | import zasobów i rejestr klas `class_name`, potem koniec |
| `--quit-after N` | koniec po N klatkach |
| `--rendering-driver opengl3` | renderer OpenGL — wymagany pod Xvfb |
| `--resolution SZERxWYS` | rozmiar okna |
| `--write-movie PLIK.avi`, `--fixed-fps N` | film Motion JPEG ze stałą liczbą klatek |
| `--export-release PRESET ŚCIEŻKA` | eksport według `export_presets.cfg` (`--export-debug`, `--export-pack` dla `.pck`) |
| `--main-pack PLIK.pck` | uruchomienie gry z pliku danych |
| `--dump-extension-api` | `extension_api.json` z pełnym API silnika |
| `-- ARG…` | argumenty dla skryptu: `OS.get_cmdline_user_args()` |

## Zasady i pułapki

1. **Każdy skrypt kończ `quit(kod)`** (w węźle: `get_tree().quit()`), a każde wywołanie owijaj
   w `timeout -k 3 N`. Silnik pracuje w pętli klatek i bez `quit` czeka bez końca; błąd składni
   w skrypcie sceny głównej też zawiesza proces (kod 124 z `timeout`), dlatego sprawdzaj skrypty
   `--check-only` przed uruchomieniem sceny.
2. **Zrzut obrazu tylko pod Xvfb**, bez `--headless`, i w projekcie z rendererem `gl_compatibility`:
   w trybie atrapy przechwycenie klatki zawiesza proces, a bez projektu zawiesza się pierwsza klatka 3D. Ostrzeżenia ALSA i V-Sync pod Xvfb są nieszkodliwe — filtruj wyjście.
3. **W `--headless` siatki nie mają obwiedni** (`MeshInstance3D.get_aabb()` zwraca zero, bo serwer
   renderowania jest atrapą). Wymiary modelu czytaj z danych CPU (`ImporterMesh.get_surface_arrays`),
   jak robi `scripts/model-info.gd`.
4. **Świeży projekt z `class_name` wymaga `--import`** przed pierwszym uruchomieniem, inaczej
   `Identifier "Koszyk" not declared`. Katalog `.godot/` dodaj do `.gitignore`, pliki `.uid` zatwierdzaj.
5. **Węzły dodane do `root` w `_init()` nie są jeszcze w drzewie**: `global_transform` i `Timer`
   zgłaszają błąd. Użyj `_initialize()` z `await process_frame` albo `create_timer()`.
6. **Preset eksportu musi mieć `include_filter` i `exclude_filter`** (mogą być puste), a katalog
   docelowy musi istnieć. `export_filter="all_resources"` zabiera do gry każdy plik projektu — także
   zrzuty i filmy — więc wykluczaj je w `exclude_filter`.
7. **Web bez wątków** (`variant/thread_support=false`) działa na zwykłym hostingu; wariant z wątkami
   wymaga nagłówków COOP i COEP. W projekcie dla przeglądarki ustaw `gl_compatibility`.
8. **Nie zgaduj API** z instrukcji do innych wersji — sprawdź klasę w `--dump-extension-api`.

## Przepisy

W GDScript wcięcia są tabulatorami. Każdy przepis działa w pustym katalogu.

### 1. Skrypt narzędziowy z argumentami

```bash przepis
printf 'extends SceneTree\n\nfunc _init():\n\tvar suma := 0\n\tfor a in OS.get_cmdline_user_args():\n\t\tsuma += int(a)\n\tprint("suma: ", suma)\n\tprint("wersja: ", Engine.get_version_info()["string"])\n\tquit()\n' > narzedzie.gd
timeout -k 3 30 godot --headless --no-header --script narzedzie.gd -- 5 7 30
# oczekiwane: suma: 42
# oczekiwane: 4.7.2-stable
```

### 2. Kontrola składni bez uruchamiania

```bash przepis
printf 'extends SceneTree\n\nfunc _init():\n\tprint("nie wypisze się")\n\tquit()\n' > dobry.gd
printf 'extends SceneTree\n\nfunc _init():\n\tvar x :=\n\tquit()\n' > zly.gd
timeout -k 3 30 godot --headless --no-header --check-only --script dobry.gd; echo "dobry: kod=$?"
timeout -k 3 30 godot --headless --no-header --check-only --script zly.gd > /dev/null 2>&1 || echo "zly: kod=$?"
# oczekiwane: dobry: kod=0
# oczekiwane: zly: kod=1
```

### 3. Testy logiki z kodem wyjścia dla CI

Projekt z klasą `Koszyk` i skryptem testowym, który zwraca `quit(1)` przy nieudanym teście.

```bash przepis
cp -r "$SKILL_DIR/assets/projekt-testy/." .
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
timeout -k 3 30 godot --headless --no-header --path . --script testy.gd; echo "kod=$?"
# oczekiwane: OK    suma koszyka
# oczekiwane: wynik: 0 błędów
# oczekiwane: kod=0
```

Kwoty porównuj przez `is_equal_approx` i zaokrąglaj `snappedf(x, 0.01)`, bo `float` nie jest dokładny.

### 4. Model glTF wczytany bez okna

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb .
timeout -k 3 60 godot --headless --no-header --script "$SKILL_DIR/scripts/model-info.gd" -- DamagedHelmet.glb
# oczekiwane: siatki: 1 materiały: 1 tekstury: 5
# oczekiwane: wierzchołki: 14556
```

`GLTFDocument` wczytuje glTF w czasie działania gry (bez importu edytora); 2026-10-10 hełm wczytał
się w 0,9 s, model Poly Haven `Camera_01` (2 siatki, 9 tekstur) podobnie.

### 5. Zrzut modelu glTF pod Xvfb

```bash przepis
cp "$SKILL_DIR/assets/project.godot" .
cp /danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb .
timeout -k 3 120 xvfb-run -a -s "-screen 0 1280x720x24" godot --no-header --rendering-driver opengl3 --path . \
  --resolution 640x480 --script "$SKILL_DIR/scripts/zrzut-modelu.gd" -- DamagedHelmet.glb helm.png > log.txt 2>&1
grep zapisano log.txt
python3 -c "import struct; d=open('helm.png','rb').read(24); print('PNG', *struct.unpack('>II', d[16:24]))"
# limit: 240
# oczekiwane: zapisano helm.png 640x480 siatek 1
# oczekiwane: PNG 640 480
```

Skrypt dopasowuje kamerę do obwiedni modelu, trzeci argument to azymut w stopniach. Uruchamiaj go
w katalogu z `project.godot` o rendererze `gl_compatibility` (`--path .`): bez projektu Godot 4.7
renderuje metodą `forward_plus`, a pod Xvfb z llvmpipe pierwsza klatka 3D nigdy się nie kończy
(`await RenderingServer.frame_post_draw` czeka do limitu `timeout`, sprawdzone 10.10.2026), a z glTF
powstają nierysowane węzły `ImporterMeshInstance3D` (skrypt zamienia je na `MeshInstance3D`).
Z projektem zrzut trwa około 2 s.

### 6. Zrzut sceny projektu 2D z polskim napisem

```bash przepis
cp "$SKILL_DIR/assets/project.godot" "$SKILL_DIR/assets/glowna.tscn" .
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
bash "$SKILL_DIR/scripts/zrzut-sceny.sh" res://glowna.tscn zrzut.png 2>&1 | grep -o 'zapisano .*'
# limit: 240
# oczekiwane: 640x360
```

### 7. Eksport do Linuksa i uruchomienie wyniku

```bash przepis
cp "$SKILL_DIR/assets/project.godot" "$SKILL_DIR/assets/glowna.tscn" "$SKILL_DIR/assets/export_presets.cfg" .
mkdir -p build/linux
timeout -k 3 180 godot --headless --no-header --path . --export-release Linux build/linux/gra.x86_64 > /dev/null 2>&1
echo "eksport: kod=$?"
timeout -k 3 30 ./build/linux/gra.x86_64 --headless --quit-after 3 | grep -o 'Godot Engine v4.7.2'
# limit: 300
# oczekiwane: eksport: kod=0
# oczekiwane: Godot Engine v4.7.2
```

`embed_pck=true` daje jeden plik około 73,5 MB (zawiera cały silnik).

### 8. Eksport do przeglądarki (Web, WASM)

```bash przepis
cp "$SKILL_DIR/assets/project.godot" "$SKILL_DIR/assets/glowna.tscn" "$SKILL_DIR/assets/export_presets.cfg" .
mkdir -p build/web
timeout -k 3 180 godot --headless --no-header --path . --export-release Web build/web/index.html > /dev/null 2>&1
echo "eksport web: kod=$?"; ls build/web
# limit: 300
# oczekiwane: eksport web: kod=0
# oczekiwane: index.wasm
# oczekiwane: index.pck
```

Podgląd: `python3 -m http.server --directory build/web 8000` w tle i zrzut przez `playwright`.
`index.wasm` ma 39,5 MB — na hostingu włącz kompresję Brotli albo gzip.

### 9. Krótki film ze sceny

```bash przepis
cp "$SKILL_DIR/assets/project.godot" "$SKILL_DIR/assets/glowna.tscn" .
timeout -k 3 60 godot --headless --no-header --path . --import > /dev/null 2>&1
timeout -k 3 90 xvfb-run -a godot --no-header --rendering-driver opengl3 --path . --write-movie film.avi --fixed-fps 10 --quit-after 20 > /dev/null 2>&1
echo "film: kod=$?"; head -c 12 film.avi | tail -c 4; echo
# limit: 240
# oczekiwane: film: kod=0
# oczekiwane: AVI
```

Film AVI (Motion JPEG) przekoduj `ffmpeg9 -i film.avi -c:v libx264 film.mp4`.

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (obciążenie 128 przy 32 rdzeniach): start skryptu `--headless`
około 1 s; wczytanie GLB 3,7 MB z pięcioma teksturami 0,9 s; zrzut modelu 640×480 pod Xvfb 4 s;
zrzut sceny 2D 2,5 s; eksport Linux 3,9 s (73,5 MB), Web 7,9 s (wasm 39,5 MB), Windows 5,2 s (109 MB).
GDScript jest interpretowany — ciężkie obliczenia przenieś do `WorkerThreadPool` albo poza silnik.
Pamięć podręczna importu `.godot/` przyspiesza kolejne uruchomienia; nie kasuj jej między krokami potoku.

## Pliki paczki

- `references/gdscript-wzorce.md` — czytaj, gdy piszesz skrypt GDScript bez okna: tryby uruchomienia,
  cykl życia, `class_name`, sygnały i czasomierze, zasoby `.tres` i JSON, AStarGrid2D, scena 3D z kodu,
  sprawdzanie API.
- `references/eksport.md` — czytaj przy eksporcie gry: klucze `export_presets.cfg`, `embed_pck`,
  Web z wątkami, `.pck`, komunikaty błędów eksportu, Windows.
- `references/pulapki-i-weryfikacja.md` — czytaj, gdy `godot` zgłasza błąd albo się zawiesza,
  i przed oddaniem wyniku (tabela objaw–przyczyna–naprawa, kontrola wyniku).
- `scripts/model-info.gd` — uruchamiaj `--headless --script … -- model.glb`, by poznać liczbę siatek,
  materiałów, tekstur, wierzchołków i obwiednię modelu glTF.
- `scripts/zrzut-modelu.gd` — uruchamiaj pod `xvfb-run` z `--rendering-driver opengl3` w katalogu z `project.godot`, by zrobić
  zrzut modelu glTF z kamerą dopasowaną do obwiedni.
- `scripts/zrzut-sceny.gd` — skrypt zrzutu sceny projektu; wywołuje go `scripts/zrzut-sceny.sh`.
- `scripts/zrzut-sceny.sh` — uruchamiaj, by zapisać PNG sceny `res://…` (Xvfb, OpenGL, limit czasu;
  zmienne `PROJEKT`, `LIMIT`).
- `scripts/uruchom-skrypt.sh` — uruchamiaj skrypt GDScript bez okna z limitem czasu i argumentami
  (zmienne `PROJEKT`, `LIMIT`); zwraca kod wyjścia skryptu.
- `assets/projekt-testy/project.godot`, `assets/projekt-testy/logika.gd`, `assets/projekt-testy/testy.gd` —
  wzorcowy projekt testów logiki (klasa `Koszyk` i testy z `quit(1)` przy błędzie); kopiuj jako start
  testów mechaniki gry.
- `assets/project.godot`, `assets/glowna.tscn` — minimalny projekt 640×360 z rendererem
  `gl_compatibility` do zrzutów, filmów i eksportu.
- `assets/export_presets.cfg` — presety Linux, Web (bez wątków) i Windows z filtrami; kopiuj do
  katalogu głównego projektu.

## Powiązane programy

`blender` (modele i render offline; eksportuj glTF do gry), `gltfpack` i `gltf-transform` (kompresja
modeli dla gry), `gltf-waliduj` (kontrola glTF przed importem), `f3d` (podgląd modelu), `playwright`
(test wersji Web), `ffmpeg9` (przekodowanie filmu), `magick` (porównanie zrzutów), `openscad`
(modele CAD; Godot nie czyta STL — konwertuj do glTF).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `SKILL.md`
