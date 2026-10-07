---
name: python-bpy
description: "python-bpy — Python 3.13 z Blenderem 5.2 wbudowanym jako moduł `bpy` (bez pełnej aplikacji Blender, bez okna) i biblioteką MaterialX: budowanie scen 3D, import/eksport modeli (glTF, OBJ, STL, FBX), render fotorealistyczny silnikiem Cycles na CPU, wszystko z jednego skryptu Pythona. Sięgaj po ten skill przy „wyrenderuj model/produkt 3D\", „zbuduj scenę programowo (bez klikania w Blenderze)\", „skonwertuj model 3D między formatami\", „zamontuj materiał/teksturę na modelu i wyrenderuj\", „wygeneruj serię renderów z różnymi parametrami skryptem\". Gdy zadanie wymaga ręcznego, interaktywnego modelowania z podglądem 3D — to poza zakresem (brak GUI); użyj wtedy pełnego `blender`/`blender-produkt` z linii poleceń w trybie skryptowym `--background --python`, a `python-bpy` gdy chcesz `bpy` jako bibliotekę wewnątrz własnego programu Pythona (np. razem z `trimesh`/`Open3D` z `python (3d)`)."
license: bpy (moduł Pythona z Blenderem) — GNU General Public License v3.0. Wynik renderu (obrazy) należy do autora scenerii, ale kod/skrypty korzystające z GPL-3.0 bpy jako biblioteki dziedziczą wymogi licencji przy dystrybucji — dla samego renderowania obrazów na potrzeby klienta (nie dystrybucji kodu) nie ma to praktycznego znaczenia, ale warto to zaznaczyć. MaterialX — licencja Apache 2.0.
---

# python-bpy — Blender jako moduł Pythona (bez okna, Cycles na CPU)

## 1. Do czego służy i kiedy sięgać

`python-bpy` to interpreter Pythona 3.13, w którym `import bpy` daje **pełny silnik Blendera 5.2**
jako bibliotekę — bez uruchamiania okna aplikacji. Można zbudować scenę (mesh, światła, kamera,
materiały), zaimportować model klienta, wyrenderować obraz silnikiem Cycles i zapisać plik — wszystko
z jednego skryptu `.py`, w pełni programowo i powtarzalnie (bez klikania).

**Mocne strony:**
- Pełne API Blendera (`bpy.ops`, `bpy.data`, `bpy.context`) — dokładnie ten sam silnik co
  interaktywny Blender, tylko sterowany kodem.
- Import/eksport dziesiątek formatów 3D wbudowany od razu: glTF/GLB, OBJ, STL, FBX, USD, PLY —
  jeden `bpy.ops.import_scene.*`/`export_scene.*` bez zewnętrznych konwerterów.
- Cycles — fotorealistyczny path tracer (ten sam silnik co w pełnym Blenderze) z pełną kontrolą przez
  `scene.cycles.*` (liczba próbek, urządzenie, denoiser).
- MaterialX (`import MaterialX as mx`) obok `bpy` — do pracy z materiałami w standardzie
  wymienialnym między pakietami DCC (Maya, Houdini, Blender).
- Idealne do **wsadowego** generowania wielu renderów z parametrami (kąt kamery, kolor materiału,
  wariant produktu) w pętli Pythona — bez ręcznego powtarzania kroków w GUI.

**Kiedy NIE używać:**
- Modelowanie interaktywne z podglądem w czasie rzeczywistym → potrzebne GUI, poza zakresem (moduł
  `bpy` działa bez okna z definicji).
- Szybki podgląd gotowego modelu bez renderu fotorealistycznego → `f3d` jest szybszy dla samego
  podglądu geometrii.
- Fizycznie ścisły render spektralny (kaustyki, dokładne dane optyczne metali) → `pbrt`/
  `python-mitsuba` — Cycles jest fotorealistyczny i bardzo dobry produkcyjnie, ale nie jest
  referencyjnym rendererem spektralnym.
- Proste operacje na meshu bez renderu (naprawa siatki, analiza geometrii, boolean) → `python (3d)`
  z `trimesh`/`PyMeshLab`/`Open3D`/`CadQuery` bywa lżejsze i celowane w te zadania; `bpy` warto użyć,
  gdy w tym samym skrypcie potrzebny jest też render Cycles albo pełne API materiałów Blendera.
- Pakowanie/optymalizacja glTF pod web → `gltf-transform`/`gltfpack` są do tego wyspecjalizowane.

**Zamienniki/uzupełnienia na serwerze:** `blender`/`blender-produkt` (pełna aplikacja z linii poleceń,
`--background --python skrypt.py` — te samo API `bpy`, ale jako osobny proces z dodatkami produktowymi
w `blender-produkt`), `blenderproc` (framework do scen syntetycznych na bazie Blendera 4.2, inny
silnik pod maską), `python (3d)` (trimesh, Open3D, CadQuery — operacje geometryczne bez renderu),
`f3d` (szybki podgląd bez fotorealizmu), `pbrt`/`python-mitsuba` (render referencyjny spektralny).

## 2. Uruchamianie na serwerze Nexusa

```
python-bpy --version              # Python 3.13.15
python-bpy -c "import bpy; print(bpy.app.version_string)"   # 5.2.1 LTS
```

`/danaco/programy/bin/python-bpy` woła `/danaco/programy/3d/bpy/srodowisko/bin/python` — zwykły
interpreter Pythona z `bpy` i `MaterialX` doinstalowanymi w tym środowisku. Uruchamiaj skrypty jak
zwykły Python: `python-bpy skrypt.py`. Praca bez okna, silnik Cycles ustawiony na
`scene.cycles.device = 'CPU'` (na serwerze nie ma GPU w piaskownicy).

**Katalog domowy — potwierdzona pułapka i naprawa.** Blender przy starcie tworzy/czyta katalog
konfiguracji użytkownika `$HOME/.config/blender/5.2/` (preferencje, cache rozszerzeń) — potwierdzone
testem. Na współdzielonym serwerze nadpisuj `HOME` na katalog roboczy zadania:
```
mkdir -p KATALOG_ROBOCZY/home
HOME=KATALOG_ROBOCZY/home TMPDIR=/danaco/cache/konta/admin/tmp python-bpy skrypt.py
```
Potwierdzone: przy takim wywołaniu `.config/blender/5.2/extensions/` powstaje w
`KATALOG_ROBOCZY/home/`, nie w prawdziwym `$HOME`.

## 3. Model pracy: skrypt zamiast klikania

Każdy skrypt zaczyna zwykle od wyczyszczenia domyślnej scenerii (Blender nowego pliku ma domyślną
kostkę/światło/kamerę, które prawie nigdy nie są potrzebne w skrypcie budowanym od zera):

```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)   # pusta scena, bez domyślnej kostki
scene = bpy.context.scene
```

Dalej: `bpy.ops.mesh.primitive_*_add(...)` (prymitywy), `bpy.ops.object.light_add(...)`,
`bpy.ops.object.camera_add(...)`, `scene.camera = obiekt` (**bez tego render nie wie, z której
kamery renderować** — częsty błąd przy pisaniu od zera), materiały przez `bpy.data.materials.new(...)`
(prosty kolor diffuse) albo `use_nodes = True` + `node_tree.nodes["Principled BSDF"]` (pełny PBR).

## 4. Elementy API istotne w praktyce

- **Silnik i jakość renderu:**
  `scene.render.engine = 'CYCLES'`, `scene.cycles.device = 'CPU'`, `scene.cycles.samples = N`
  (liczba próbek — główny regulator jakość/czas), opcjonalnie denoiser
  (`scene.cycles.use_denoising = True`) do redukcji szumu przy niskim `samples`.
- **Rozdzielczość i zapis:** `scene.render.resolution_x/y`, `scene.render.filepath`,
  `scene.render.image_settings.file_format = 'PNG'` (albo `'OPEN_EXR'`, `'JPEG'`...).
- **Render:** `bpy.ops.render.render(write_still=True)` — renderuje i zapisuje w jednym wywołaniu do
  `scene.render.filepath`.
- **Import:** `bpy.ops.import_scene.gltf(filepath=...)`, `bpy.ops.wm.obj_import(filepath=...)`,
  odpowiednio dla FBX/USD — nazwy operatorów zmieniały się między wersjami Blendera, sprawdzaj
  `hasattr(bpy.ops.wm, "obj_import")` przy niejasności.
- **Eksport:** `bpy.ops.export_scene.gltf(filepath=..., export_format='GLB')`,
  `bpy.ops.wm.stl_export(filepath=...)` — potwierdzone działające w tej wersji (`wm.stl_export`, nie
  starsze `export_mesh.stl`).
- **Materiały PBR:** `mat.use_nodes = True`; `bsdf = mat.node_tree.nodes["Principled BSDF"]`;
  `bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)`,
  `bsdf.inputs["Roughness"].default_value = 0.25` — standardowy węzeł Principled BSDF obsługuje
  większość materiałów produktowych (plastik, metal, matowa powłoka) jednym węzłem.
- **Format bezwęzłowy (prosty kolor):** `mat.diffuse_color = (r, g, b, a)` — szybciej dla
  elementów, którym nie potrzeba pełnego PBR (np. tło/podłoga w prostym teście).

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Próby autora powstały w katalogu roboczym poza `/danaco/programy`; skrypt `proby/scena1.py` zapisuje do
`out/render1.png` względem bieżącego katalogu — uruchamiaj go z katalogu zadania (np. `$TMPDIR/bpy`).

**1) Wersja i dostępność modułów**
```
python-bpy -c "import bpy; print(bpy.app.version_string)"
```
Wynik: `5.2.1 LTS`. Natychmiastowe.

**2) Prosta scena produktowa: podłoga + sfera z PBR + światło obszarowe + kamera + render Cycles**
Skrypt `scena1.py` (pełna treść — poniższe przepisy 6, 7, 9, 10 to kontynuacje dopisywane na końcu
tego samego pliku/procesu, nie samodzielne skrypty, bo odwołują się do jego zmiennych `scene`,
`bsdf`, `kula`):
```python
import bpy

# wyczyść domyślną scenę (kostka, światło, kamera z nowego pliku)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# podłoga
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
podloga = bpy.context.object
mat_podloga = bpy.data.materials.new("Podloga")
mat_podloga.diffuse_color = (0.12, 0.12, 0.12, 1.0)
podloga.data.materials.append(mat_podloga)

# sfera (produkt)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 1))
kula = bpy.context.object
bpy.ops.object.shade_smooth()
mat_kula = bpy.data.materials.new("Kula")
mat_kula.use_nodes = True
bsdf = mat_kula.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.8, 0.15, 0.1, 1.0)
bsdf.inputs["Roughness"].default_value = 0.25
kula.data.materials.append(mat_kula)

# światło
bpy.ops.object.light_add(type='AREA', location=(3, -3, 4))
swiatlo = bpy.context.object
swiatlo.data.energy = 500
swiatlo.data.size = 3

# kamera
bpy.ops.object.camera_add(location=(4, -5, 2.5), rotation=(1.15, 0, 0.7))
kamera = bpy.context.object
scene.camera = kamera

# render Cycles na CPU, niska rozdzielczość próbna
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.render.resolution_x = 320
scene.render.resolution_y = 240
scene.render.filepath = "out/render1.png"
scene.render.image_settings.file_format = 'PNG'

bpy.ops.render.render(write_still=True)
print("RENDER OK ->", scene.render.filepath)
```
(ścieżka `out/render1.png` jest względna wobec katalogu roboczego — w oryginalnej próbie autora był
tu katalog `proby/` tego skilla; w piaskownicy zadania agenta użyj zawsze ścieżki względnej albo
katalogu roboczego zadania).
```
mkdir -p out
nice -n 19 ionice -c3 timeout 600 \
  python-bpy scena1.py
```
Wynik: `out/render1.png`, 82 626 B. **Czas: 12,4 s** (samples=32, 320×240, jedna sfera + płaszczyzna —
scena bardzo lekka geometrycznie). Log ostrzega
`DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0` — ostrzeżenie o
przyszłej zmianie API, nie błąd (patrz pułapki, sekcja 6). Sprawdzenie:
`magick identify out/render1.png` potwierdza wymiary 320×240 i obecność zapisanego pliku.

**3) Eksport sceny do glTF (GLB) i STL jednym skryptem**
```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0)
bpy.ops.export_scene.gltf(filepath="out/kula.glb", export_format='GLB')
bpy.ops.wm.stl_export(filepath="out/kula.stl")
```
```
python-bpy eksport.py
```
Wynik: `kula.glb` (70 216 B), `kula.stl` (48 084 B). **Czas: 0,45 s.** Log zawiera ostrzeżenia:
`Draco is not available` i `MeshOptimizer is not available` (brakujące biblioteki kompresji w tym
środowisku `bpy`) — eksport i tak się udaje, tylko **bez kompresji geometrii** (plik GLB większy niż
byłby z Draco). Sprawdzenie: obie ścieżki plików istnieją i mają niezerowy rozmiar.

**4) Sprawdzenie MaterialX obok `bpy`**
```
python-bpy -c "
import MaterialX as mx
print('MaterialX version:', mx.getVersionString())
doc = mx.createDocument()
print(doc)
"
```
Wynik: `MaterialX version: 1.39.5`, poprawnie utworzony pusty dokument MaterialX. Natychmiastowe.
Przydatne, gdy materiał produktu trzeba wymienić z innym pakietem DCC w standardzie MaterialX, a nie
tylko jako węzły natywne Blendera.

**5) Praca z izolowanym `$HOME` (wzorzec do stosowania zawsze)**
```
mkdir -p home
HOME="$PWD/home" \
  TMPDIR=/danaco/cache/konta/admin/tmp \
  python-bpy scena1.py
```
Potwierdzone: `.config/blender/5.2/extensions/` powstaje w podanym katalogu `home/`, nie w
prawdziwym `$HOME` użytkownika.

**6) Zwiększenie liczby próbek dla wyższej jakości (mniej szumu)**
```
sed -i 's/scene.cycles.samples = 32/scene.cycles.samples = 128/' scena1.py
python-bpy scena1.py
```
(nieprzetestowane bezpośrednio w tej sesji z limitem czasu prób, ale mechanizm liniowy — 4× więcej
próbek to w przybliżeniu proporcjonalnie dłuższy czas na tej samej scenie i sprzęcie; dla scen tej
wielkości oczekuj rzędu ok. 40–50 s, nie minut).

**7) Seria renderów z różnym kolorem materiału w pętli (warianty produktu)**
```python
import bpy
kolory = [(0.8,0.15,0.1,1.0), (0.1,0.4,0.8,1.0), (0.1,0.7,0.2,1.0)]
for i, rgb in enumerate(kolory):
    bsdf.inputs["Base Color"].default_value = rgb
    scene.render.filepath = f"out/wariant_{i}.png"
    bpy.ops.render.render(write_still=True)
```
Wynik potwierdzony testem (scena zbudowana raz, jak w przepisie 2, 24 próbki, 240×180): trzy pliki
`wariant_0.png` (48 524 B), `wariant_1.png` (49 237 B), `wariant_2.png` (48 659 B) — **wszystkie
trzy renderu w łącznie <1 s** (log Blendera: 0,403 s / 0,527 s / 0,642 s narastająco od startu
skryptu) w ramach jednego przebiegu skryptu z jednorazowym kosztem startu Blendera. To potwierdza
kluczową zasadę wydajności: buduj scenę raz, renderuj wiele razy w pętli w tym samym procesie —
osobne wywołania `python-bpy` dla każdego wariantu byłyby wielokrotnie droższe (koszt startu
Blendera powtórzony dla każdego pliku).

**8) Import modelu (glTF) i wyrenderowanie go z nowym światłem/kamerą**
```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="out/kula_roundtrip.glb")   # model z przepisu 12
print("PO IMPORCIE:", [(o.name, o.type) for o in bpy.data.objects])

bpy.ops.object.light_add(type='AREA', location=(3, -3, 4))
bpy.context.object.data.energy = 500
bpy.ops.object.camera_add(location=(4, -5, 2.5), rotation=(1.15, 0, 0.7))
scene = bpy.context.scene
scene.camera = bpy.context.object
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 24
scene.render.resolution_x = 240; scene.render.resolution_y = 180
scene.render.filepath = "out/przepis8.png"
bpy.ops.render.render(write_still=True)
```
Wynik potwierdzony testem (model wejściowy: `kula_roundtrip.glb` wygenerowany w przepisie 12, jako
stand-in dla „modelu klienta" — mechanizm importu jest identyczny niezależnie od tego, kto plik
wyeksportował): log `PO IMPORCIE: [('kula', 'MESH')]` — obiekt poprawnie wczytany z pliku zewnętrznego
(nie zbudowany w tym samym skrypcie), następnie oświetlony i wyrenderowany. Wynik: `przepis8.png`,
39 213 B, **czas całego kroku (import + światło + kamera + render) 0,43 s** w ramach jednego
przebiegu skryptu. Ten sam wzorzec zadziała z prawdziwym modelem klienta (glTF/GLB) — import nie
zależy od tego, czy plik powstał w Blenderze czy w innym pakiecie DCC, bo `bpy.ops.import_scene.gltf`
czyta standard glTF, nie wewnętrzny format Blendera.

**9) Zmiana formatu wyjścia na EXR (HDR, do dalszej kompozycji)**
```python
scene.render.image_settings.file_format = 'OPEN_EXR'
scene.render.filepath = "out/render.exr"
bpy.ops.render.render(write_still=True)
```
Wynik potwierdzony testem (ta sama scena co w przepisie 7, wywołane bezpośrednio po serii PNG w tym
samym przebiegu skryptu): `render.exr`, **471 234 B** — zauważalnie większy niż odpowiadający mu
PNG (~48 KB), bo EXR niesie pełny zakres dynamiczny (HDR) i nie jest skompresowany stratnie jak
8-bit PNG. Czas renderu <0,15 s (kolejny render w tym samym rozgrzanym procesie). Przydatne przy
przekazaniu wyniku do `NatronRenderer` do dalszej kompozycji w przestrzeni HDR, gdzie 8-bit sRGB
straciłby informację w prześwietleniach/cieniach.

**10) Render z widokiem z góry (produkt na płaskiej powierzchni, katalog e-commerce)**
```python
for o in list(bpy.data.objects):
    if o.type == 'CAMERA':
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.camera_add(location=(0, 0, 6), rotation=(0, 0, 0))
scene.camera = bpy.context.object
scene.render.filepath = "out/przepis10.png"
bpy.ops.render.render(write_still=True)
```
Wynik potwierdzony testem (bezpośrednio po przepisie 8, w tym samym przebiegu skryptu — usunięcie
starej kamery i dodanie nowej wprost z góry): `przepis10.png`, 45 927 B, **czas <0,15 s**. Kamera
skierowana prosto z góry (`rotation=(0,0,0)` przy standardowej orientacji Blendera oznacza patrzenie
wzdłuż -Z, czyli prosto na obiekt leżący w płaszczyźnie XY) — typowy układ do packshotów
produktowych na płaskiej powierzchni, gdzie liczy się kontur z góry, nie perspektywa 3/4.

**11) Sprawdzenie geometrii bez renderu (szybka walidacja przed pełnym renderem)**
```python
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="out/kula_roundtrip.glb")
for o in bpy.data.objects:
    nv = len(o.data.vertices) if o.type == 'MESH' else '-'
    print("OBIEKT PO REIMPORCIE:", o.name, o.type, nv)
```
Wynik potwierdzony testem: `OBIEKT PO REIMPORCIE: kula MESH 2018` — dokładnie liczba wierzchołków
kuli UV wygenerowanej w przepisie 2/eksportowanej przez STL i GLB w przepisie 12. Import glTF trwał
`0.00s` (log wtyczki `io_scene_gltf2`). Ten wzorzec diagnostyczny (policz wierzchołki/obiekty po
imporcie) jest szybkim sposobem potwierdzenia, że plik od klienta faktycznie wczytał się z
oczekiwaną geometrią, przed poświęceniem czasu na pełny render Cycles.

**12) Konwersja formatu bez renderu (STL → GLB, round-trip) — z pułapką kompresji**
```python
bpy.ops.wm.stl_export(filepath="out/kula.stl")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath="out/kula.stl")
bpy.ops.export_scene.gltf(filepath="out/kula_roundtrip.glb", export_format='GLB')
```
Wynik potwierdzony testem: `kula.stl` (48 184 B) → import → `kula_roundtrip.glb` (54 972 B), log po
drodze: `ERROR Draco is not available` i `ERROR MeshOptimizer is not available` (dwie biblioteki
kompresji geometrii nieobecne w tym środowisku `bpy`) — **eksport mimo to się udał**, tylko bez
kompresji (plik większy niż byłby z Draco). Cały łańcuch (eksport STL → reset sceny → import STL →
eksport GLB) zajął **ułamek sekundy** w ramach jednego przebiegu skryptu. Potwierdza, że
`stl_import` jest dostępny w tej wersji Blendera (`hasattr(bpy.ops.wm, "stl_import")` →
`True`) i symetryczny do `stl_export` z przepisu 3.

## 5b. Próbki czy odszumianie — pomiar Cycles CPU (01.10.2026)

Scena z `proby/scena1.py` w 480×360, `threads=8`, `use_adaptive_sampling = False`, wzorzec 1024 próbek
bez odszumiania; PSNR względem wzorca (`magick compare -metric PSNR`):

| `samples` | `use_denoising` | Czas całego wywołania | PSNR |
|---|---|---|---|
| 16 | False | 1,5 s | 39,2 dB — ziarno w cieniu i na kuli widoczne |
| 16 | **True** | 1,2 s | **51,9 dB** |
| 64 | False | 2,3 s | 46,3 dB |
| 64 | True | 2,7 s | 54,4 dB |
| 256 | False | 6,8 s | 51,9 dB |
| 1024 | False | 27,0 s | wzorzec |

Wniosek: **odszumianie (OpenImageDenoise, działa na CPU) przy 16 próbkach daje ten sam błąd co 256 próbek
bez niego, w 1/5 czasu.** Domyślnie renderuj z `use_denoising = True` i 32–128 próbkami. Wyjątki, w których
odszumiacz szkodzi: drobne faktury (tkanina, szczotkowany metal, tekst na etykiecie produktu) — rozmywa je
jak szum; tam więcej próbek (256+) i odszumianie wyłączone albo `denoising_input_passes` z albedo i normalnymi
(lepiej zachowują detal). Ocena: porównaj wycinek 100% z renderem 4× dłuższym; PSNR ≥ 40 dB i brak
„plastikowych” plam na fakturach = wystarczy. Adaptacyjne próbkowanie (`use_adaptive_sampling`, domyślnie
włączone) dodatkowo skraca czas — w tym pomiarze wyłączone, żeby liczba próbek była porównywalna.

## 6. Jakość, wydajność, pułapki

- **Zawsze ustaw `scene.camera`** — bez przypisania aktywnej kamery `bpy.ops.render.render()` nie
  zwróci błędu opisowego od razu w każdej wersji, ale wynik będzie czarny/nieoczekiwany; ustawiaj to
  explicite po `camera_add`.
- **`Material.use_nodes = True` ma zaplanowane usunięcie w Blenderze 6.0** (ostrzeżenie
  `DeprecationWarning` potwierdzone testem na 5.2.1) — kod pisany teraz zadziała, ale przy
  ewentualnej migracji na przyszłą wersję Blendera trzeba to sprawdzić; obecnie (5.2 LTS) nie wymaga
  zmian.
- **Draco/MeshOptimizer niedostępne w tym środowisku `bpy`** — eksport glTF działa, ale bez
  kompresji geometrii (większe pliki). Jeśli klientowi potrzebny jest skompresowany GLB pod web,
  dogeneruj kompresję później przez `gltf-transform`/`gltfpack` na już wyeksportowanym pliku.
- **`bpy.ops.wm.read_factory_settings(use_empty=True)` na starcie skryptu** — bez tego dziedziczy
  się domyślna scena (kostka, słońce, kamera) z fabrycznych ustawień, co przy budowaniu od zera
  tylko przeszkadza (trzeba by ręcznie usuwać obiekty).
- **`$HOME`** — patrz sekcja 2/przepis 5, zawsze nadpisuj przy pracy w piaskownicy.
- **Wydajność Cycles na CPU skaluje się liniowo z `samples`** — 32 próbki na prostej scenie 320×240
  dały 12,4 s (w tym koszt startu procesu i inicjalizacji Blendera, nie tylko sama inferencja
  ścieżek światła); dla realistycznej sceny produktowej z teksturami i większą rozdzielczością licz
  proporcjonalnie więcej — testuj najpierw na niskim `samples`/małej rozdzielczości, dopiero potem
  skaluj do finalnej jakości.
- **Ciężkie renderowanie (wysoka rozdzielczość, `samples` >100, złożone sceny) tylko przez `flock`**
  zgodnie z zasadami zlecenia.

## 7. Łączenie z innymi programami serwera

- **Modele klienta:** `gltf-transform`/`gltfpack` (optymalizacja/kompresja GLB po eksporcie z
  `bpy`, gdy Draco niedostępne w tym środowisku), `gltf-waliduj` (walidacja pliku glTF przed
  przekazaniem dalej), `f3d` (szybki podgląd modelu bez pełnego renderu Cycles).
- **Operacje geometryczne poza renderem:** `python (3d)` (`trimesh`, `Open3D`, `PyMeshLab` — naprawa
  siatki, analiza, boolean, gdy nie trzeba renderu w tym samym skrypcie).
- **Dalsza postprodukcja renderu:** `NatronRenderer` (kompozycja EXR/PNG, korekta kolorów, dodanie
  tła/efektów po renderze Cycles), `magick`/`vips` (proste operacje rastrowe na PNG finalnym).
- **Porównanie z rendererem fizycznym referencyjnym:** `pbrt`/`python-mitsuba` — ta sama scena (po
  konwersji geometrii) wyrenderowana innym silnikiem, do oceny różnic w materiałach wymagających
  precyzji spektralnej.
- **Weryfikacja wyniku:** `magick identify` (wymiary, głębia bitowa), `ocena-estetyki`/
  `python (ocena)` (jeśli trzeba liczbowej oceny jakości/estetyki wygenerowanego renderu).
