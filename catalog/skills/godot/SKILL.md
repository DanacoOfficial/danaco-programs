---
name: godot
description: "Godot 4.7.2 bez okna: projekt gry lub interaktywnej wizualizacji z kodu. Uczy pętli koncepcja, prototyp, zrzut, ocena, poprawka: mechanika i kadr z ideą przed kodem, struktura projektu i sceny .tscn pisane tekstowo, GDScript z typowaniem, sygnały, zasoby, mapa wejścia, motyw interfejsu, testy logiki z kodem wyjścia (--headless --script), zrzuty stanów gry pod Xvfb z OpenGL oglądane i mierzone przed oddaniem oraz eksport dla Linuksa, Windows i przeglądarki (Web, nagłówki COOP i COEP) z ręcznie pisanych presetów. Używaj zawsze przy zleceniach: gra, prototyp, mechanika, wizualizacja interaktywna, scena Godot, GDScript, .gd .tscn .tres, project.godot, eksport gry, gra w przeglądarce, zrzut sceny, podgląd modelu glTF w silniku. Nie do renderu offline i filmów (blender)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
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

## Jak pracować: od pomysłu do gry, którą widać

Model pisząc grę z głowy oddaje projekt, który się uruchamia, ale wygląda jak ćwiczenie: szary interfejs z domyślnym
motywem, kwadrat na jednolitym tle, logika wklejona w węzły (nie da się jej przetestować), eksport nigdy nieobejrzany
w przeglądarce. Ta paczka uczy pętli, w której każdy krok kończy się czymś mierzalnym albo obejrzanym:

1. **Rdzeń i ograniczenia**: co gracz ma czuć (jedno zdanie), platformy, sterowanie, długość rundy (30–60 s).
2. **Przegląd wzorców** (`wzorce-przegladaj`, grupa `web`): 3 cechy dobrych wykonań i 3 banały. Hook wymaga tego przed pracą wizualną.
3. **Koncepcja**: trzy kierunki różne ideą, test koncepcji, karta gry (rdzeń, pętla, kadr, paleta, krój, światło) → `references/game-concept.md`.
4. **Szkielet i logika przed grafiką**: `scripts/nowy-projekt.sh`, zasady w klasie bez węzłów, testy z kodem wyjścia → `references/logic-tests.md`.
5. **Sceny i interfejs pisane tekstowo**, mapa wejścia, motyw → `references/tscn-scenes-as-text.md`, `references/control-and-interface.md`.
6. **Zrzut stanów gry, pomiar, obejrzenie (Read), jedna poprawka na obrót** → `references/screenshots-and-evaluation.md` (najwyżej trzy obroty, potem wróć do koncepcji).
7. **Eksport i kontrola celu**: Linux uruchomiony, Web obejrzany w przeglądarce, Windows na strefie → `references/export.md`.

Wzorcowa gra **Latarnik** (granat, bursztyn i morski; poświata jako postać, iskry z licznikiem życia, mnożnik serii) leży w
`assets/gra-szablon/` i jest rozpracowana z pomiarami w `references/example-lighthouse-keeper.md`. Zmieniasz w niej zasady,
sceny i motyw zamiast zaczynać od pustego projektu. Typowe błędy agenta (29 wpisów, złe i dobre): `references/common-agent-mistakes.md`.
Progi jakości i lista kontrolna przed oddaniem: `references/quality-criteria.md`.

Trzy rzeczy, które agent pomija najczęściej: (a) logika w węzłach zamiast w `RefCounted`, więc nic nie testuje;
(b) interfejs bez `motyw.tres` i bez stylu fokusu; (c) zrzut nieobejrzany albo jeden zamiast stanów (start, ruch,
nagroda, koniec), przez co błąd wyglądu (gracz poza areną, zbyt słaba poświata) przechodzi do oddanej gry.

## Kiedy `godot`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| logika gry, testy mechanik, narzędzia GDScript, eksport gry | `godot` |
| render offline, animacja filmowa, modelowanie, model do gry | `blender` (mockup produktu: `blender-produkt`), siatki w Pythonie `python-3d` |
| model CAD z wymiarów do druku 3D | `openscad` |
| przygotowanie modelu glTF do gry (kompresja, LOD) | `gltfpack`, `gltf-transform` |
| szybki podgląd modelu bez silnika gry | `f3d` |
| animacja z kodu do wideo | `manim`, `remotion` |
| test wersji Web w przeglądarce | `playwright` (zrzut eksportu: `scripts/kontrola-web.sh`) |
| serwowanie eksportu Web z nagłówkami | `caddy` (`assets/Caddyfile.web`) |
| film z rozgrywki, przekodowanie | `ffmpeg9` |
| uruchomienie wyeksportowanego `.exe` | strefa `windows` (`danaco-vm`) |

Renderer llvmpipe wystarcza do zrzutów i regresji wizualnej, ale liczba klatek na sekundę z tego
serwera nie jest miarodajna. Eksport na Androida i iOS wymaga SDK i kluczy podpisu — tu go nie opisano.

## Instalacja i wywołanie

| Element | Wartość |
|---|---|
| polecenie | `godot` — nakładka `/danaco-nexus/danaco-programs/bin/godot` |
| silnik | `/danaco-nexus/danaco-programs/code/godot/program/4.7.2/Godot_v4.7.2-stable_linux.x86_64` |
| wersja | `4.7.2.stable.official.ed1daf0bf` (`godot --headless --version`) |
| szablony eksportu | `/danaco-nexus/danaco-programs/code/godot/program/4.7.2/export_templates/4.7.2.stable` (Linux, Windows, Web, macOS, Android, iOS) |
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
cp /danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb .
timeout -k 3 60 godot --headless --no-header --script "$SKILL_DIR/scripts/model-info.gd" -- DamagedHelmet.glb
# oczekiwane: siatki: 1 materiały: 1 tekstury: 5
# oczekiwane: wierzchołki: 14556
```

`GLTFDocument` wczytuje glTF w czasie działania gry (bez importu edytora); 2026-10-10 hełm wczytał
się w 0,9 s, model Poly Haven `Camera_01` (2 siatki, 9 tekstur) podobnie.

### 5. Zrzut modelu glTF pod Xvfb

```bash przepis
cp "$SKILL_DIR/assets/project.godot" .
cp /danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb .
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

### 10. Projekt gry z szablonu i testy logiki

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/nowy-projekt.sh" "$PWD/gra" "Probna gra"
cd gra
bash "$SKILL_DIR/scripts/testy.sh"; echo "kod=$?"
# oczekiwane: OK    seria: 10 + 20 + 30
# oczekiwane: OK    gracz porusza się w prawo po wciśnięciu akcji
# oczekiwane: wynik: 0 błędów
# oczekiwane: kod=0
```

`testy.sh` importuje zasoby, sprawdza składnię każdego `.gd` (w szablonie `untyped_declaration=2`, więc także brak typów)
i uruchamia `testy/testy.gd`. Szczegóły: `references/logic-tests.md`.

### 11. Zęby testów: celowo zepsuta zasada daje kod 1

```bash przepis
# limit: 240
bash "$SKILL_DIR/scripts/nowy-projekt.sh" "$PWD/gra" "Probna gra" > /dev/null
cd gra
sed -i 's/mnoznik = mini(mnoznik + 1, MAKS_MNOZNIK)/mnoznik = mnoznik/' skrypty/stan_gry.gd
bash "$SKILL_DIR/scripts/testy.sh" > wynik.txt || echo "kod=$?"
grep -E "BŁĄD|wynik" wynik.txt
# oczekiwane: kod=1
# oczekiwane: BŁĄD  seria: 10 + 20 + 30
```

### 12. Zrzuty stanów gry i pomiar

```bash przepis
# limit: 300
bash "$SKILL_DIR/scripts/nowy-projekt.sh" "$PWD/gra" "Probna gra" > /dev/null
cd gra
bash "$SKILL_DIR/scripts/zrzut-sekwencji.sh" res://sceny/plansza.tscn zrzuty/gra "30:-;90:ruch_prawo;150:x30;230:-" 2>&1 | grep -c zapisano
python-ocena "$SKILL_DIR/scripts/ocena-zrzutu.py" zrzuty/gra-0230.png --region wynik=50,30,200,80 --region przycisk=500,390,280,60
# oczekiwane: 4
# oczekiwane: caly 1280x720
# oczekiwane: przycisk
```

Kod `ocena-zrzutu.py` jest 1, gdy kontrast regionu spadnie poniżej 4,5 albo kadr jest pusty. Zrzuty `zrzuty/gra-*.png`
obejrzyj narzędziem Read: `references/screenshots-and-evaluation.md` (osiem pytań, progi).

### 13. Eksport Web z wątkami i kontrola w przeglądarce

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/nowy-projekt.sh" "$PWD/gra" "Probna gra" > /dev/null
cd gra
mkdir -p build/web-watki
timeout -k 3 180 godot --headless --no-header --path . --export-release Web-watki build/web-watki/index.html > /dev/null 2>&1
echo "eksport: kod=$?"
echo "plików import: $(ls build/web-watki | grep -c import || true)"
bash "$SKILL_DIR/scripts/kontrola-web.sh" build/web-watki web.png 5000 > kontrola.txt
head -2 kontrola.txt
# oczekiwane: eksport: kod=0
# oczekiwane: plików import: 0
# oczekiwane: caly 1280x720
```

`build/.gdignore` z szablonu sprawia, że obok wyniku nie powstają pliki `.import` (wiersz `plików import: 0`). Zrzut
`web.png` obejrzyj: ekran błędu silnika też daje pomiar `ok` (`references/screenshots-and-evaluation.md`, rozdział „Błąd wyglądający jak sukces”).

### 14. Serwer z nagłówkami COOP i COEP

```bash przepis
# limit: 60
mkdir -p www && printf 'x' > www/index.wasm
python3 "$SKILL_DIR/scripts/serwer-web.py" www 21450 > /dev/null 2>&1 &
P=$!
trap 'kill $P 2>/dev/null' EXIT
sleep 1
curl --noproxy '*' -sI --max-time 10 http://127.0.0.1:21450/index.wasm
# oczekiwane: Cross-Origin-Opener-Policy: same-origin
# oczekiwane: Cross-Origin-Embedder-Policy: require-corp
# oczekiwane: application/wasm
```

Wariant z wątkami bez tych nagłówków pokazuje ekran błędu zamiast gry; do wdrożenia użyj `assets/Caddyfile.web`
(`caddy validate --config assets/Caddyfile.web --adapter caddyfile`).

## Wydajność

Pomiary 2026-10-10 na danaco-nexus (obciążenie 128 przy 32 rdzeniach): start skryptu `--headless`
około 1 s; wczytanie GLB 3,7 MB z pięcioma teksturami 0,9 s; zrzut modelu 640×480 pod Xvfb 4 s;
zrzut sceny 2D 2,5 s; eksport Linux 3,9 s (73,5 MB), Web 7,9 s (wasm 39,5 MB), Windows 5,2 s (109 MB).
GDScript jest interpretowany — ciężkie obliczenia przenieś do `WorkerThreadPool` albo poza silnik.
Pamięć podręczna importu `.godot/` przyspiesza kolejne uruchomienia; nie kasuj jej między krokami potoku.

## Pliki paczki

Mapa: czytaj `SKILL.md`, potem plik odpowiedni do etapu.

| Plik | Kiedy sięgnąć |
|---|---|
| `references/workflow.md` | na początku zlecenia: kolejność kroków, czas, decyzje na każdym etapie |
| `references/game-concept.md` | przed kodem: rdzeń, trzy kierunki, test koncepcji, karta gry, reguły kadru i palety z progami |
| `references/typed-gdscript.md` | gdy piszesz skrypty: typowanie jako kontrola, sygnały, podział logiki i węzłów, `Resource`, składnia Godot 3 a 4 |
| `references/tscn-scenes-as-text.md` | gdy piszesz `.tscn` i `.tres` bez edytora: gramatyka, kontenery, motyw, weryfikacja |
| `references/control-and-interface.md` | gdy definiujesz wejście (`[input]`, kody klawiszy) i budujesz HUD, menu, stany ekranu |
| `references/logic-tests.md` | gdy dodajesz zasadę gry: determinizm, testy sceny z wejściem, zęby testów, CI |
| `references/screenshots-and-evaluation.md` | po każdej zmianie wyglądu: plan zrzutów, pomiar, osiem pytań, film, błąd wyglądający jak sukces |
| `references/quality-criteria.md` | przed oddaniem: progi liczbowe i lista kontrolna |
| `references/common-agent-mistakes.md` | po pierwszej wersji gry: 29 błędów, zapis zły i dobry |
| `references/example-lighthouse-keeper.md` | gdy chcesz zobaczyć cały obrót pracy z pomiarami na realnej grze |
| `references/gdscript-patterns.md` | gdy piszesz skrypt bez okna: tryby uruchomienia, cykl życia, `class_name`, AStarGrid2D, scena 3D z kodu, API silnika |
| `references/export.md` | przy eksporcie: klucze `export_presets.cfg`, `.pck`, Web z nagłówkami i kontrolą w przeglądarce, Windows |
| `references/pitfalls-and-verification.md` | gdy `godot` zgłasza błąd lub się zawiesza (objaw, przyczyna, naprawa) i przed oddaniem |
| `references/integrations.md` | gdy gra potrzebuje modelu, grafiki, kompresji, serwowania Web, filmu lub strefy Windows |
| `scripts/nowy-projekt.sh` | zakłada projekt gry z szablonu i importuje zasoby |
| `scripts/testy.sh` | import, składnia wszystkich `.gd`, testy z kodem wyjścia |
| `scripts/zrzut-sekwencji.sh` | zrzuty stanów gry z wstrzykiwanymi akcjami i przewijaniem czasu; zmienna `FILM` nagrywa AVI |
| `scripts/zrzut-sekwencji.gd` | skrypt wywoływany przez `zrzut-sekwencji.sh`: plan klatek, akcje, `Engine.time_scale` |
| `scripts/ocena-zrzutu.py` | kontrast regionów, udział treści, różnica dwóch zrzutów (przez `python-ocena`) |
| `scripts/kontrola-web.sh` | serwuje eksport Web, robi zrzut w Chromium i mierzy go |
| `scripts/serwer-web.py` | lokalny serwer z COOP, COEP i typem `application/wasm` |
| `scripts/zrzut-sceny.sh` | jeden zrzut sceny `res://…` (Xvfb, OpenGL, limit czasu) |
| `scripts/zrzut-sceny.gd` | skrypt wywoływany przez `zrzut-sceny.sh`: wczytuje scenę i zapisuje teksturę widoku |
| `scripts/zrzut-modelu.gd` | zrzut modelu glTF z kamerą dopasowaną do obwiedni |
| `scripts/model-info.gd` | siatki, materiały, tekstury, wierzchołki i obwiednia modelu glTF bez okna |
| `scripts/uruchom-skrypt.sh` | skrypt GDScript bez okna z limitem czasu (zmienne `PROJEKT`, `LIMIT`) |
| `assets/gra-szablon/project.godot` | wzór mapy wejścia (WASD i strzałki), rozdzielczości, `canvas_items`, `gl_compatibility`, typowanie jako błąd |
| `assets/gra-szablon/motyw.tres` | wzór motywu interfejsu: krój, kolory, styl panelu i czterech stanów przycisku z fokusem |
| `assets/gra-szablon/czcionki/sora.ttf` | krój Sora z polskimi znakami używany przez motyw |
| `assets/gra-szablon/export_presets.cfg` | presety Linux, Web, Web-watki i Windows z filtrami wykluczającymi testy i zrzuty |
| `assets/gra-szablon/.gitignore` | wykluczenia dla repozytorium projektu: `.godot/`, `build/`, `zrzuty/` |
| `assets/gra-szablon/build/.gdignore` | pusty znacznik, by silnik nie importował wyniku eksportu (brak plików `.import` w `build/`) |
| `assets/gra-szablon/sceny/plansza.tscn` | wzór sceny głównej: kontener obiektów, instancje gracza i HUD, czasomierz |
| `assets/gra-szablon/sceny/gracz.tscn` | wzór postaci z poświatą: gradient radialny i materiał addytywny |
| `assets/gra-szablon/sceny/iskra.tscn` | wzór obiektu do zebrania: `Area2D` z kształtem kolizji |
| `assets/gra-szablon/sceny/hud.tscn` | wzór HUD: kontenery, nazwy unikalne, trzy rozmiary tekstu, panel końca rundy |
| `assets/gra-szablon/skrypty/stan_gry.gd` | wzór logiki bez węzłów: punkty, mnożnik serii, czas, koniec, sygnały |
| `assets/gra-szablon/skrypty/generator_iskier.gd` | wzór funkcji statycznej: pozycja z ziarnem poza strefą gracza |
| `assets/gra-szablon/skrypty/plansza.gd` | wzór łączenia logiki, świata i interfejsu sygnałami; rysowanie siatki |
| `assets/gra-szablon/skrypty/gracz.gd` | wzór ruchu z przyspieszeniem na akcjach wejścia |
| `assets/gra-szablon/skrypty/iskra.gd` | wzór obiektu z licznikiem życia, pierścieniem i sygnałem zbiórki |
| `assets/gra-szablon/skrypty/hud.gd` | wzór widoku bez reguł: wyświetla stan, zgłasza ponowienie |
| `assets/gra-szablon/testy/testy.gd` | wzór testów: zasady, wczytanie scen, ruch gracza z wejściem; `quit(1)` przy błędzie |
| `assets/Caddyfile.web` | wzorzec serwowania eksportu z wątkami (nagłówki COOP i COEP, kompresja) |
| `assets/projekt-testy/project.godot` | konfiguracja najmniejszego projektu testów logiki |
| `assets/projekt-testy/logika.gd` | klasa `Koszyk` do przepisu 3 (test z `is_equal_approx`) |
| `assets/projekt-testy/testy.gd` | testy `Koszyk` z `quit(1)` przy błędzie |
| `assets/project.godot`, `assets/glowna.tscn` | minimalny projekt 640×360 `gl_compatibility` do zrzutów, filmów i eksportu |
| `assets/export_presets.cfg` | minimalne presety Linux, Web i Windows z filtrami |

## Powiązane programy

`blender` i `python-3d` (modele; eksportuj glTF do gry), `gltfpack` i `gltf-transform` (kompresja
modeli dla gry), `gltf-waliduj` (kontrola glTF przed importem), `f3d` (podgląd modelu), `playwright`
(test wersji Web), `caddy` (serwowanie eksportu Web), `ffmpeg9` (przekodowanie filmu), `magick` (porównanie zrzutów), `openscad`
(modele CAD; Godot nie czyta STL — konwertuj do glTF).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `godot` · danaco-id-0020 · plik `SKILL.md`
