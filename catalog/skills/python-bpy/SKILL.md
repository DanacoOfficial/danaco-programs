---
name: python-bpy
description: "python-bpy: Python 3.13 z Blenderem 5.2 wbudowanym jako moduł bpy (bez okna aplikacji) i biblioteką MaterialX. Buduje sceny 3D kodem, importuje i eksportuje modele (glTF, GLB, OBJ, STL, FBX), renderuje silnikiem Cycles na CPU i robi wsadowe serie kadrów z jednego skryptu. Sięgaj po ten skill przy zleceniach: wyrenderuj model albo produkt 3D, zbuduj scenę programowo bez blender -b, skonwertuj model 3D między formatami, nałóż materiał i wyrenderuj, wygeneruj serię renderów z różnymi parametrami, przygotuj materiał marki jako .mtlx. Jednorazowy render gotowego pliku .blend to zadanie dla programu blender."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-bpy; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0028
  program: python-bpy
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# python-bpy — Blender jako moduł Pythona

Polecenie `python-bpy` uruchamia interpreter Pythona 3.13, w którym `import bpy` daje pełny
silnik Blendera 5.2 jako bibliotekę, bez okna aplikacji. W jednym skrypcie `.py` budujesz scenę
(siatki, światła, kamera, materiały), importujesz model klienta, renderujesz obraz silnikiem
Cycles i zapisujesz pliki. Obok `bpy` w tym samym środowisku jest biblioteka MaterialX.

Ten plik jest rdzeniem paczki: mówi, kiedy sięgnąć po `python-bpy`, jak go uruchamiać, jakie
ustawienia mają znaczenie, jak działają sprawdzone przepisy i gdzie leżą pułapki. Szczegóły
tematyczne są w plikach `references/`, a gotowe skrypty w `scripts/` (sekcja „Pliki paczki” na
końcu).

## 1. Do czego służy `python-bpy`

- Wsadowe kadry produktu z modeli 3D: scena zbudowana raz, render wielu wariantów w pętli.
- Zamiana formatów 3D w potoku: glTF, GLB, OBJ, STL, FBX, USD, PLY bez zewnętrznych konwerterów.
- Scena budowana kodem, bez `blender -b` i bez klikania w interfejsie.
- Materiał marki jako plik `.mtlx` (MaterialX) wymienialny między pakietami DCC.
- Kontrola modelu klienta po imporcie (liczba obiektów i wierzchołków) przed kosztownym renderem.

Mocne strony, które uzasadniają wybór `python-bpy`:

- Pełne API Blendera (`bpy.ops`, `bpy.data`, `bpy.context`) w tym samym silniku co interaktywny
  Blender, tylko sterowane kodem. Skrypt jest powtarzalny i daje się wersjonować.
- Cycles to fotorealistyczny path tracer z pełną kontrolą przez `scene.cycles.*`: liczba próbek,
  urządzenie, odszumianie.
- `import MaterialX as mx` działa w tym samym procesie co `import bpy`.
- Seria renderów w jednym procesie płaci koszt startu Blendera raz (sekcja „Wydajność w skrócie”).

## 2. Kiedy inny program zamiast `python-bpy`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Jednorazowy render gotowego pliku `.blend` | `blender` (`blender -b plik.blend -f 1`) | nie trzeba pisać skryptu |
| Skrypt uruchamiany jako osobny proces Blendera z dodatkami produktowymi | `blender`, `blender-produkt` (`--background --python skrypt.py`) | to samo API `bpy`, ale pełna aplikacja |
| Sceny syntetyczne dla uczenia maszynowego | `blenderproc` | osobny framework na Blenderze 4.2 |
| Naprawa siatki, analiza geometrii, operacje logiczne bez renderu | `python` z `trimesh`, `PyMeshLab`, `Open3D`, `CadQuery` | lżejsze i celowane |
| Szybki podgląd geometrii | `f3d` | bez fotorealizmu, ale natychmiast |
| Render referencyjny spektralny | `pbrt`, `python-mitsuba` | Cycles jest bardzo dobry produkcyjnie, ale nie jest rendererem referencyjnym |
| Pakowanie i kompresja glTF pod web | `gltf-transform`, `gltfpack` | do tego są wyspecjalizowane |
| Modelowanie interaktywne z podglądem | brak na serwerze | `bpy` działa bez okna z definicji |

Wybieraj `python-bpy`, gdy `bpy` ma być biblioteką wewnątrz własnego programu Pythona, na przykład
razem z `trimesh` albo `Open3D`, albo gdy w jednym skrypcie potrzebny jest zarówno import,
jak i render Cycles. Rozbudowane zestawienie granic między programami:
`references/delineation-from-other-programs.md`.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `python-bpy`, plik `/danaco-nexus/danaco-programs/bin/python-bpy` |
| Interpreter, który polecenie woła | `/danaco-nexus/danaco-programs/3d/bpy/srodowisko/bin/python` |
| Wersja Pythona | 3.13.15 (`python-bpy --version`) |
| Wersja Blendera | 5.2.1 LTS (`bpy.app.version_string`) |
| Wersja MaterialX | 1.39.5 (`mx.getVersionString()`) |
| Dział | 3d |
| Wywołanie | `python-bpy skrypt.py` |
| Sprawdzenie działania | `python-bpy -c 'import bpy, MaterialX'` |
| Serwer | działa tylko na danaco-nexus |

Środowisko to zwykły interpreter Pythona z doinstalowanymi `bpy` i `MaterialX`. Inne pakiety
Pythona muszą być zainstalowane w tym samym środowisku, bo system ich nie widzi. Nie zakładaj, że
pakiet z innego programu Pythona na serwerze jest tu dostępny.

Praca odbywa się bez okna. Silnik Cycles ustawiaj na CPU: `scene.cycles.device = 'CPU'`, bo w
piaskownicy serwera nie ma GPU.

### Katalog domowy

Blender przy starcie tworzy i czyta katalog konfiguracji użytkownika
`$HOME/.config/blender/5.2/` (preferencje, pamięć podręczna rozszerzeń). Katalog domowy konta na
serwerze jest zamknięty do zapisu i nie wolno w nim zakładać plików, więc każde uruchomienie
`python-bpy` przekieruj na katalog roboczy zadania:

```bash
mkdir -p home
HOME="$PWD/home" python-bpy skrypt.py
```

Potwierdzone: przy takim wywołaniu `.config/blender/5.2/extensions/` powstaje w podanym
katalogu `home/`, a nie w prawdziwym katalogu domowym. Wyniki pracy (obrazy, modele) zapisuj w
katalogu projektu albo w `$TMPDIR`, nigdy w `~` ani w `/danaco-nexus/danaco-programs`.

## 4. Szybki start

```bash
python-bpy --version
python-bpy -c "import bpy; print(bpy.app.version_string)"
python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render.png
```

Pierwsze polecenie podaje wersję Pythona, drugie wersję Blendera, trzecie buduje i renderuje
scenę produktową opisaną w sekcji „Ustawienia i skrypty paczki”. Pełna lista opcji skryptów jest w tej samej sekcji.

## 5. Model pracy: skrypt zamiast klikania

Każdy skrypt dla `python-bpy` ma pięć etapów, w tej kolejności:

1. Pusta scena: `bpy.ops.wm.read_factory_settings(use_empty=True)`. Nowy plik Blendera ma
   domyślną kostkę, światło i kamerę, które w skrypcie budowanym od zera tylko przeszkadzają.
2. Obiekty: prymitywy `bpy.ops.mesh.primitive_*_add(...)`, światła `bpy.ops.object.light_add(...)`,
   kamera `bpy.ops.object.camera_add(...)`, import modelu.
3. Materiały: `bpy.data.materials.new(...)` z prostym kolorem `diffuse_color` albo z
   `use_nodes = True` i węzłem `Principled BSDF`.
4. Kamera aktywna: `scene.camera = obiekt`. Bez tego render nie wie, z której kamery powstać.
5. Silnik i zapis: `scene.render.engine = 'CYCLES'`, `scene.cycles.device = 'CPU'`,
   `scene.cycles.samples`, rozdzielczość, `scene.render.filepath`, format,
   `bpy.ops.render.render(write_still=True)`.

Po `read_factory_settings` pobierz `bpy.context.scene` ponownie, bo obiekt sceny sprzed resetu
przestaje być aktualny. Obiekt dodany operatorem `*_add` jest dostępny jako
`bpy.context.object`; zapisz go do zmiennej od razu, zanim dodasz kolejny.

Gdy z jednej sceny potrzebujesz wielu obrazów, renderuj w pętli w jednym procesie
i zmieniaj tylko to, co się różni (kolor materiału, kamerę, ścieżkę wyjścia). Nie uruchamiaj
`python-bpy` osobno dla każdego wariantu.

## 6. Ustawienia i skrypty paczki

### 6.1. Najważniejsze ustawienia

| Ustawienie | Wartość | Uwagi |
|---|---|---|
| `scene.render.engine` | `'CYCLES'` | silnik fotorealistyczny |
| `scene.cycles.device` | `'CPU'` | jedyna opcja na serwerze |
| `scene.cycles.samples` | 32–128 przy odszumianiu | główny regulator jakość/czas |
| `scene.cycles.use_denoising` | `True` | odszumianie na CPU; szkodzi drobnym fakturom |
| `scene.render.resolution_x`, `scene.render.resolution_y` | piksele | próbnie 240×180 lub 320×240 |
| `scene.render.filepath` | ścieżka | katalog musi istnieć |
| `scene.render.image_settings.file_format` | `'PNG'`, `'JPEG'`, `'OPEN_EXR'` | EXR do kompozycji HDR |
| `bsdf.inputs["Base Color"].default_value` | `(r, g, b, 1.0)` | kolor materiału |
| `bsdf.inputs["Roughness"].default_value` | `0.25` | chropowatość |

Komplet właściwości i operatorów wraz z tabelami: `references/bpy-api-options.md`.

### 6.2. `scripts/scena-produktowa.py`

Buduje scenę: podłoga (szary materiał prosty), kula o promieniu 1 z Principled BSDF
(czerwień, `Roughness` 0,25), światło obszarowe o energii 500 i rozmiarze 3, kamera. Renderuje
Cycles na CPU i zapisuje obraz. Wywołanie:

```bash
python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render.png --probki 32
```

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `--wyjscie` | `out/render.png` | ścieżka pliku; katalog zostanie utworzony |
| `--probki` | `32` | `scene.cycles.samples` |
| `--szerokosc`, `--wysokosc` | `320`, `240` | rozdzielczość w pikselach |
| `--odszumianie` | wyłączone | ustawia `scene.cycles.use_denoising = True` |
| `--widok` | `skos` | `skos` to ujęcie trzy czwarte, `gora` to kamera nad obiektem |
| `--format` | `PNG` | `PNG`, `JPEG` albo `OPEN_EXR` |
| `--warianty` | wyłączone | trzy renderu z różnym kolorem kuli w jednym procesie, pliki `<nazwa>-0`, `-1`, `-2` |

Skrypt wypisuje wiersz `RENDER OK -> <ścieżka>` po każdym zapisanym obrazie.

### 6.3. `scripts/konwersje-3d.py`

Cztery podpolecenia do pracy z modelami:

| Podpolecenie | Opcje | Działanie |
|---|---|---|
| `eksport` | `--katalog` (domyślnie `out`) | kula UV do `kula.glb` i `kula.stl` |
| `konwersja` | `--wejscie`, `--wyjscie` | import STL i eksport GLB |
| `kontrola` | `--model` | import glTF i wiersz `OBIEKT PO REIMPORCIE: <nazwa> <typ> <liczba wierzchołków>` |
| `render` | `--model`, `--wyjscie`, `--probki` | import glTF, światło, kamera, render Cycles 240×180 |

Podpolecenie `render` wypisuje `PO IMPORCIE: [(nazwa, typ), ...]` zaraz po imporcie, więc od razu
widać, co faktycznie wczytano z pliku. Szczegóły i pomiary: `references/formats-and-conversions.md`.

## 7. Wydajność w skrócie

- Koszt startu Blendera płacisz raz na proces. Pojedynczy render sceny 320×240 przy 32
  próbkach trwał 12,4 s razem ze startem; trzy kolejne renderu w tym samym procesie zmieściły się
  w mniej niż sekundzie, a kolejny render w rozgrzanym procesie trwał poniżej 0,15 s.
- Czas Cycles na CPU rośnie w przybliżeniu liniowo z `samples`.
- Odszumianie przy 16 próbkach daje błąd taki jak 256 próbek bez odszumiania, w około jednej
  piątej czasu. Domyślnie ustawiaj odszumianie i 32–128 próbek.
- Najpierw niskie `samples` i mała rozdzielczość, dopiero po sprawdzeniu kadru skalowanie do
  jakości finalnej.

Pomiary, wyjątki od zasady i sposób oceny wyniku: `references/render-quality.md`.

## 8. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki. Przepisy 1–12 pochodzą ze sprawdzonego wcześniej skilla
`python-bpy` i są dopasowane do skryptów paczki.

### Przepis 1: wersja Blendera

Sprawdza, że moduł `bpy` się ładuje i jest w wersji 5.2.1.

```bash przepis
python-bpy -c "import bpy; print(bpy.app.version_string)"
# oczekiwane: 5.2.1
```

### Przepis 2: scena produktowa z izolowanym katalogiem domowym

Podłoga, kula z PBR, światło obszarowe, kamera i render Cycles w niskiej rozdzielczości. Wzorzec
`HOME="$PWD/home"` stosuj zawsze. Wynik: obraz PNG 320×240; zmierzony czas około 12 s.

```bash przepis
mkdir -p home out
HOME="$PWD/home" nice -n 19 timeout 600 python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render1.png
test -s out/render1.png && echo plik-utworzony
# oczekiwane: plik-utworzony
# oczekiwane: RENDER OK
# limit: 300
```

W logu pojawi się `DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0`.
To ostrzeżenie o przyszłej zmianie API, nie błąd (sekcja „Najczęstsze pułapki”).

### Przepis 3: eksport kuli do GLB i STL

Jeden skrypt zapisuje dwa formaty. Zmierzone rozmiary: GLB 70 216 B, STL 48 084 B.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/konwersje-3d.py eksport --katalog out
test -s out/kula.glb && test -s out/kula.stl && echo oba-pliki-zapisane
# oczekiwane: oba-pliki-zapisane
```

Od 10.10.2026 środowisko ma biblioteki pomostowe Draco i MeshOptimizer (skopiowane z Blendera
5.2.1 tej samej kompilacji), więc ostrzeżeń `Draco is not available` już nie ma, a eksport może
kompresować geometrię (przepis 12a).

### Przepis 4: MaterialX obok bpy

Sprawdza, że biblioteka MaterialX działa w tym samym środowisku i tworzy pusty dokument.

```bash przepis
python-bpy -c "
import MaterialX as mx
print('MaterialX version:', mx.getVersionString())
doc = mx.createDocument()
print(doc)
"
# oczekiwane: MaterialX version: 1.39.5
```

Używaj tej ścieżki, gdy materiał produktu ma być wymieniany z innym pakietem DCC w standardzie
MaterialX, a nie tylko jako węzły natywne Blendera.

### Przepis 5: katalog konfiguracji Blendera ląduje w katalogu roboczym

Dowód, że przekierowanie `HOME` działa: po uruchomieniu skryptu rozszerzenia Blendera są w
`home/`, a nie w prawdziwym katalogu domowym.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render.png --probki 8
test -d home/.config/blender/5.2/extensions && echo konfiguracja-w-katalogu-roboczym
# oczekiwane: konfiguracja-w-katalogu-roboczym
# limit: 300
```

### Przepis 6: więcej próbek dla mniejszego szumu

Ta sama scena co w przepisie 2, 128 próbek i odszumianie. Czas rośnie w przybliżeniu liniowo z
liczbą próbek; dla sceny tej wielkości oczekuj dziesiątek sekund, nie minut.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render128.png --probki 128 --odszumianie
test -s out/render128.png && echo plik-utworzony
# oczekiwane: plik-utworzony
# limit: 600
```

### Przepis 7: seria wariantów produktu w jednym procesie

Scena zbudowana raz, trzy kolory kuli renderowane w pętli. Zmierzone: trzy pliki PNG po około 48
KB, całość w mniej niż sekundę (24 próbki, 240×180). To pokazuje zasadę wydajności z sekcji „Wydajność w skrócie”.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/wariant.png --probki 24 --szerokosc 240 --wysokosc 180 --warianty
test -s out/wariant-0.png && test -s out/wariant-1.png && test -s out/wariant-2.png && echo trzy-warianty
# oczekiwane: trzy-warianty
# limit: 300
```

### Przepis 8: import modelu glTF i render z nowym światłem i kamerą

Model wejściowy powstaje w przepisie samym: eksport kuli, konwersja STL do GLB, następnie
import i render. Zmierzone: obiekt `kula` typu `MESH` wczytany z pliku, cały krok w 0,43 s.

```bash przepis
mkdir -p home
export HOME="$PWD/home"
python-bpy $SKILL_DIR/scripts/konwersje-3d.py eksport --katalog out
python-bpy $SKILL_DIR/scripts/konwersje-3d.py konwersja --wejscie out/kula.stl --wyjscie out/kula_roundtrip.glb
python-bpy $SKILL_DIR/scripts/konwersje-3d.py render --model out/kula_roundtrip.glb --wyjscie out/przepis8.png
test -s out/przepis8.png && echo obraz-zapisany
# oczekiwane: PO IMPORCIE: [('kula', 'MESH')]
# oczekiwane: obraz-zapisany
# limit: 300
```

Ten sam wzorzec działa z prawdziwym modelem klienta zapisanym jako glTF lub GLB: podmień
wartość `--model`. Światło i kamera w skrypcie pasują do obiektu o promieniu 1; dla innych
rozmiarów dostosuj `location` kamery i światła.

### Przepis 9: wynik w formacie EXR (HDR)

EXR niesie pełny zakres dynamiczny, więc plik jest wielokrotnie większy niż PNG (zmierzone około
471 KB wobec około 48 KB). Używaj go, gdy obraz idzie dalej do kompozycji w przestrzeni HDR.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/render.exr --format OPEN_EXR --probki 24
test -s out/render.exr && echo exr-zapisany
# oczekiwane: exr-zapisany
# limit: 300
```

### Przepis 10: widok z góry (packshot na płaskiej powierzchni)

Kamera nad obiektem w pozycji `(0, 0, 6)` z rotacją `(0, 0, 0)` patrzy wzdłuż osi -Z, czyli na
obiekt leżący w płaszczyźnie XY. To układ do packshotów, gdzie liczy się kontur z góry, a nie
perspektywa trzy czwarte.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/przepis10.png --widok gora --probki 24
test -s out/przepis10.png && echo obraz-z-gory
# oczekiwane: obraz-z-gory
# limit: 300
```

### Przepis 11: kontrola geometrii po imporcie, bez renderu

Szybka walidacja pliku przed kosztownym renderem: liczba obiektów i wierzchołków po imporcie
glTF. Zmierzony wynik dla kuli po przejściu STL, GLB i importu: `kula MESH 2020` (powtarzalnie, 10.10.2026).

```bash przepis
mkdir -p home
export HOME="$PWD/home"
python-bpy $SKILL_DIR/scripts/konwersje-3d.py eksport --katalog out
python-bpy $SKILL_DIR/scripts/konwersje-3d.py konwersja --wejscie out/kula.stl --wyjscie out/kula_roundtrip.glb
python-bpy $SKILL_DIR/scripts/konwersje-3d.py kontrola --model out/kula_roundtrip.glb
# oczekiwane: OBIEKT PO REIMPORCIE: kula MESH 2020
```

Liczba 2020 dotyczy kuli próbnej. Dla modelu klienta porównuj wynik z liczbami oczekiwanymi dla
tego modelu.

### Przepis 12: konwersja STL do GLB bez renderu

Łańcuch: eksport STL, reset sceny, import STL, eksport GLB. Zmierzone: `kula.stl` do
`kula_roundtrip.glb` (54 972 B) w ułamku sekundy. Potwierdza, że `stl_import` jest dostępny i
symetryczny do `stl_export`.

```bash przepis
mkdir -p home
export HOME="$PWD/home"
python-bpy $SKILL_DIR/scripts/konwersje-3d.py eksport --katalog out
python-bpy $SKILL_DIR/scripts/konwersje-3d.py konwersja --wejscie out/kula.stl --wyjscie out/kula_roundtrip.glb
test -s out/kula_roundtrip.glb && echo konwersja-zapisana
# oczekiwane: KONWERSJA OK
# oczekiwane: konwersja-zapisana
```

### Przepis 12a: GLB z kompresją Draco

Ta sama kula zapisana bez kompresji i z `export_draco_mesh_compression_enable=True`, potem
ponowny import pliku skompresowanego. Zmierzone dla kuli 64×32: 282 828 B wobec 40 988 B.

```bash przepis
mkdir -p home
HOME="$PWD/home" python-bpy -c "
import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32)
bpy.ops.export_scene.gltf(filepath=os.path.abspath('a.glb'), export_format='GLB')
bpy.ops.export_scene.gltf(filepath=os.path.abspath('d.glb'), export_format='GLB', export_draco_mesh_compression_enable=True)
print('MNIEJSZY', os.path.getsize('d.glb') < os.path.getsize('a.glb') / 4)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('d.glb'))
print('IMPORT', [o.type for o in bpy.data.objects])" > log.txt 2>&1
grep -E 'MNIEJSZY|IMPORT|not available' log.txt
# oczekiwane: MNIEJSZY True
# oczekiwane: IMPORT ['MESH']
```

Kompresja w eksporterze wystarcza do prostego GLB; pełną optymalizację pod web (tekstury KTX2,
upraszczanie, łączenie siatek) robią `gltf-transform` i `gltfpack`.

### Przepis 13: ciężki render pod flock

Render w wysokiej rozdzielczości i z dużą liczbą próbek uruchamiaj kolejkowo, z niskim
priorytetem i limitem czasu.

```bash przepis-bez-uruchomienia
# powód: render 1920x1080 przy 256 próbkach trwa dłużej niż maksymalny limit przepisu
mkdir -p home out
HOME="$PWD/home" flock "$TMPDIR/render-bpy.blokada" nice -n 19 ionice -c3 timeout 3600 \
  python-bpy $SKILL_DIR/scripts/scena-produktowa.py --wyjscie out/final.png --probki 256 --szerokosc 1920 --wysokosc 1080
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Czarny lub nieoczekiwany obraz | brak aktywnej kamery | po `camera_add` ustaw `scene.camera = bpy.context.object` |
| W scenie jest niechciana kostka, światło i kamera | start od domyślnego pliku | `bpy.ops.wm.read_factory_settings(use_empty=True)` na początku |
| Błąd zapisu `~/.config/blender` albo pliki Blendera w katalogu domowym | Blender zakłada konfigurację w `$HOME` | `HOME="$PWD/home"` przy każdym uruchomieniu |
| `DeprecationWarning: 'Material.use_nodes' ...` | węzły materiału są oznaczone do usunięcia w Blenderze 6.0 | zignoruj na 5.2.1; przy migracji na Blender 6.0 przejrzyj kod materiałów |
| `Draco is not available`, `MeshOptimizer is not available` | brak `libbf_intern_draco_bridge.so` i `libbf_intern_meshopt_bridge.so` w `bpy/lib` (pakiet bpy ich nie zawiera; uzupełnione 10.10.2026) | sprawdź obecność plików; przywróć kopią z `3d/blender/program/lib` (ta sama kompilacja) |
| `ModuleNotFoundError` dla pakietu Pythona | pakiet nie jest zainstalowany w środowisku `python-bpy` | `bpy` działa w Pythonie 3.13 tego środowiska; inne pakiety trzeba mieć w nim samym |
| Render trwa bardzo długo | zbyt wiele próbek, duża rozdzielczość, osobny proces na każdy wariant | niższe `samples` z odszumianiem; seria w jednym procesie; pod `flock` i `timeout` |
| Wynik rozmyty na tkaninie, szczotkowanym metalu, tekście | odszumiacz traktuje detal jak szum | 256 i więcej próbek bez odszumiania albo `denoising_input_passes` |
| `AttributeError` na operatorze importu lub eksportu | nazwy operatorów zmieniały się między wersjami | sprawdź `hasattr(bpy.ops.wm, "obj_import")`; na 5.2.1 użyj `wm.stl_export`, nie `export_mesh.stl` |
| Plik wyjściowy nie powstaje | katalog z `scene.render.filepath` nie istnieje | `os.makedirs` przed renderem; skrypty paczki robią to same |
| Obiekt po imporcie STL ma inną nazwę niż oczekiwana | importer nadaje nazwę pliku wejściowego | nazwij plik wejściowy tak, jak ma się nazywać obiekt |
| Render Cycles próbuje użyć GPU | `scene.cycles.device` nie ustawione | `scene.cycles.device = 'CPU'` |
| Skrypt użyty jako `python-bpy skrypt.py` nie widzi opcji | opcje stoją przed nazwą skryptu | opcje skryptu podaj po nazwie pliku |

## 10. Weryfikacja wyniku

Po każdym zleceniu sprawdź, że wynik istnieje i ma sens, zanim go oddasz:

1. Plik istnieje i nie jest pusty: `test -s out/render.png`. Rozmiary w tej paczce są
   orientacyjne (PNG 320×240 około 80 KB, wariant 240×180 około 48 KB, EXR około 471 KB), więc
   nie sprawdzaj równości co do bajta.
2. Wymiary i głębia: `magick identify out/render.png` powinno pokazać zadaną rozdzielczość.
3. Skrypt wypisał `RENDER OK -> <ścieżka>` po każdym obrazie; brak tego wiersza oznacza, że render
   się nie wykonał, nawet jeśli proces zakończył się kodem 0.
4. Import modelu klienta: wiersz `PO IMPORCIE:` pokazuje listę obiektów, a podpolecenie
   `kontrola` liczbę wierzchołków. Pusta lista albo zero wierzchołków oznacza błąd pliku.
5. Obraz obejrzyj w skali 100%. Jeśli widać ziarno, podnieś `--probki` albo włącz
   `--odszumianie`. Miara liczbowa i próg: `references/render-quality.md`.
6. Seria wariantów: policz pliki. Trzy warianty to trzy pliki o różnych kolorach, a nie trzy
   kopie tego samego obrazu.

## 11. Łączenie z innymi programami serwera

| Cel | Program |
|---|---|
| Optymalizacja lub kompresja GLB po eksporcie | `gltf-transform`, `gltfpack` |
| Walidacja pliku glTF przed przekazaniem dalej | `gltf-waliduj` |
| Szybki podgląd modelu bez renderu Cycles | `f3d` |
| Operacje na siatce bez renderu | `python` z `trimesh`, `Open3D`, `PyMeshLab` |
| Postprodukcja renderu: kompozycja EXR i PNG, korekta kolorów, tło | `NatronRenderer` |
| Proste operacje rastrowe na gotowym PNG, identyfikacja wymiarów | `magick`, `vips` |
| Render referencyjny tej samej sceny innym silnikiem | `pbrt`, `python-mitsuba` |
| Liczbowa ocena jakości estetycznej renderu | `ocena-estetyki` |
| Pełny Blender z linii poleceń | `blender`, `blender-produkt` |

## 12. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/bpy-api-options.md](references/bpy-api-options.md) | gdy piszesz własny skrypt i potrzebujesz nazw właściwości, operatorów i wartości dopuszczalnych formatów |
| [references/render-quality.md](references/render-quality.md) | gdy dobierasz próbki i odszumianie albo oceniasz, czy obraz jest dość czysty |
| [references/formats-and-conversions.md](references/formats-and-conversions.md) | gdy zamieniasz formaty 3D, importujesz model klienta albo widzisz ostrzeżenia o Draco |
| [references/delineation-from-other-programs.md](references/delineation-from-other-programs.md) | gdy wahasz się między `python-bpy`, `blender`, `blenderproc`, `trimesh`, `f3d`, `pbrt` |
| [scripts/scena-produktowa.py](scripts/scena-produktowa.py) | gdy chcesz wyrenderować scenę produktową albo serię wariantów bez pisania własnego skryptu |
| [scripts/konwersje-3d.py](scripts/konwersje-3d.py) | gdy chcesz wyeksportować, skonwertować, skontrolować albo wyrenderować model 3D z linii poleceń |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-bpy` · danaco-id-0028 · plik `SKILL.md`
