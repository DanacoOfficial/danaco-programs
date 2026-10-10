---
name: f3d
description: "Renderuje modele 3D (glTF/GLB, OBJ, STL, FBX, DAE, 3MF, DXF, STEP/IGES, PLY, 3DS i inne) do obrazu PNG bez okna: szybki podgląd, miniatura produktu z oświetleniem HDRI (mapy Poly Haven na serwerze), kontrola techniczna siatki (krawędzie, osie, grid, liczba punktów, wymiary), materiały PBR, kamera perspektywiczna i ortograficzna, serie klatek turntable, test regresji obrazu. Program f3d 3.2.0 (silnik VTK). OBOWIĄZKOWO użyj, gdy zlecenie dotyczy miniatury, podglądu albo kontroli pliku modelu 3D bez Blendera, sprawdzenia wyniku eksportu z FreeCAD, Blendera lub COLMAP albo automatycznej kontroli geometrii. Nie do modelowania i edycji (blender, freecad), nie do fotorealizmu (Cycles w blender) i nie do modeli skompresowanych Draco, Meshopt lub WebP, których f3d nie otwiera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie f3d; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0014
  program: f3d
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "3.2.0"
---

# f3d: podgląd, miniatury i kontrola modeli 3D

Polecenie `f3d` wczytuje model 3D i zapisuje jego obraz do pliku PNG bez otwierania okna. Używasz go
tam, gdzie liczy się czas rzędu sekundy: miniatura do sklepu, podgląd po eksporcie, kontrola
geometrii w potoku, test regresji wyglądu. Silnik to VTK, program działa na serwerze danaco-nexus
po nazwie `f3d` (ścieżka `/danaco-nexus/danaco-programs/bin/f3d`).

Ten plik jest rdzeniem paczki: mówi, kiedy sięgnąć po `f3d`, jak go wywołać, jakie opcje są
najważniejsze i jak sprawdzić wynik. Szczegóły tematyczne leżą w plikach z sekcji „Pliki paczki”.

## 1. Kiedy f3d, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| podgląd albo miniatura modelu w około sekundę, kontrola po eksporcie | `f3d` |
| test regresji: czy model nadal wygląda jak zatwierdzony wzorzec | `f3d` z opcją `--reference` |
| liczba punktów, wymiary i oś „w górę” bez oglądania modelu | `f3d --no-render --verbose=debug` (`scripts/kontrola-modelu.sh`) |
| packshot fotorealistyczny, cienie, kolor marki | `blender` (Cycles) albo `python-mitsuba` |
| model po kompresji Draco, Meshopt lub WebP (WWW) | `model-viewer-kadr` |
| edycja i naprawa siatki | `blender`, `freecadcmd` |
| kompresja i uproszczenie modelu glTF | `gltf-transform` |

Wersja: F3D 3.2.0, VTK 9.5.2. Moduły: ImGui włączony, OpenEXR wyłączony, Raytracing wyłączony.
Konsekwencje: mapy HDRI muszą być w formacie `.hdr` (pliki `.exr` się nie wczytają), a w obrazie nie
ma cieni rzucanych ani odbić między obiektami.

## 2. Uruchamianie i kody wyjścia

Minimalne wywołanie, które zapisuje obraz bez okna:

```bash
f3d --output=podglad.png --resolution=800,800 model.glb
```

Bez opcji `--output` program próbuje otworzyć okno, a na serwerze go nie ma. Opcja `--output` przełącza
`f3d` w tryb bezokienny.

- Komunikat `Configuration file for "config" could not be found` pojawia się zawsze i trafia na
  standardowe wyjście. Jest nieszkodliwy. W skryptach dodawaj `--verbose=quiet`; kod wyjścia się
  nie zmienia.
- Kod wyjścia 0 oznacza sukces. Kod 1 oznacza, że plik nie został wczytany (`failed to load scene`)
  albo że różnica z `--reference` przekroczyła próg. Po każdym wywołaniu w skrypcie sprawdzaj `$?`.
- Ścieżki podawaj w cudzysłowie. W bibliotece Kenney katalogi mają spacje (`Models/STL format/`),
  a ścieżka bez cudzysłowu kończy się komunikatem `failed to load scene` i kodem 1.
- Proces jest lekki. Przy wielu klatkach z rzędu uruchamiaj go przez `nice -n 19`.

## 3. Najważniejsze opcje

Wszystkie poniższe opcje występują w źródłach paczki; pełne omówienie ich skutków jest w plikach
tematycznych.

| Opcja | Działanie |
|---|---|
| `--output=plik.png` | zapis obrazu bez okna |
| `--resolution=SZER,WYS` | rozdzielczość obrazu, na przykład `1200,800` |
| `--verbose=quiet` albo `--verbose=debug` | brak komunikatów albo statystyki sceny |
| `--hdri-file=plik.hdr` | oświetlenie mapą HDRI |
| `--hdri-ambient` | HDRI oświetla scenę (odbicia na metalu), bez pokazywania otoczenia |
| `--hdri-skybox` | otoczenie z HDRI widoczne jako tło |
| `-t` | tone mapping; używaj razem z HDRI |
| `-a`, `--anti-aliasing-mode=ssaa` | antyaliasing FXAA albo SSAA |
| `-q` | SSAO, ambient occlusion, pokazuje wklęsłości |
| `-e`, `-g`, `-x` | krawędzie siatki, siatka podłoża (grid), osie |
| `--no-background`, `--background-color=#FFFFFF` | tło przezroczyste albo jednolite |
| `--camera-azimuth-angle`, `--camera-elevation-angle` | kąty kamery orbitalnej |
| `--camera-zoom-factor=1.3` | przybliżenie kadru |
| `--camera-orthographic`, `--camera-direction=0,0,-1` | rzut ortograficzny z wybranego kierunku |
| `--up=+Z` | oś „w górę” dla modeli z CAD i STL |
| `--color=0.8,0.8,0.82`, `--roughness=0.5` | materiał dla modeli bez materiału |
| `--texture-base-color`, `--texture-normal`, `--texture-material` | tekstury z plików |
| `--animation-time=1.5` | stan animacji w podanej sekundzie |
| `--reference=wzorzec.png`, `--reference-threshold=0.04` | porównanie z wzorcem i próg różnicy |

## 4. Zasady jakości w skrócie

1. Dla modeli PBR używaj HDRI. Domyślne światło f3d (jedno źródło przy kamerze, tło #333333) robi z
   metalicznych modeli ciemną, płaską plamę. Szczegóły i pomiary: `references/oswietlenie-i-antyaliasing.md`.
2. Miniaturę finalną renderuj w podwójnej rozdzielczości i pomniejszaj. Jest ostrzejsza niż render z
   FXAA lub SSAA w tym samym czasie. FXAA wystarcza do podglądu roboczego.
3. Do miniatury sklepowej wybieraj studyjne, neutralne HDRI i tło białe lub przezroczyste, nie
   skybox z otoczeniem.
4. Kąt kamery do pokazania bryły: azymut 30–45°, elewacja 15–25°. Kąty 0 i 0 spłaszczają model.
5. Model „leży” na boku: dodaj `--up=+Z`.

## 5. Przepisy

Przepisy uruchamiane przez `danaco-skill-test` tworzą dane wejściowe same. Model testowy to
`$SKILL_DIR/assets/prostopadloscian.obj` (bryła 2 × 1 × 3, osiem punktów, sześć ścian).

**Podgląd roboczy: najszybszy obraz modelu**

```bash przepis
f3d --verbose=quiet --output=podglad.png --resolution=600,600 -a "$SKILL_DIR/assets/prostopadloscian.obj"
test -s podglad.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

**Miniatura z HDRI w podwójnej rozdzielczości i z pomniejszeniem**

```bash przepis
HDRI=/danaco-nexus/danaco-programs/zasoby/media/blender/polyhaven-hdri-pelne/brown_photostudio_02_2k.hdr \
  bash "$SKILL_DIR/scripts/miniatura.sh" "$SKILL_DIR/assets/prostopadloscian.obj" miniatura.png 400
magick identify -format "%wx%h\n" miniatura.png
# oczekiwane: 400x400
```

**Kontrola techniczna: obwiednia, wymiary i odrzucenie pustego eksportu**

```bash przepis
bash "$SKILL_DIR/scripts/kontrola-modelu.sh" "$SKILL_DIR/assets/prostopadloscian.obj"
: > pusty.obj
bash "$SKILL_DIR/scripts/kontrola-modelu.sh" pusty.obj || echo "kod=$?"
# oczekiwane: Wymiary (x, y, z): 2 x 1 x 3
# oczekiwane: model pusty
# oczekiwane: kod=2
```

Dla glTF, GLB, STL i PLY skrypt wypisuje też `Number of points` i `Number of polygons`; czytnik OBJ
w f3d 3.2 tych liczb nie podaje, dlatego pusty model rozpoznaje się po odwróconej obwiedni
(`1,-1,1,-1,1,-1`), a nie po liczbie punktów.

**Krawędzie siatki, osie i grid**

```bash przepis
f3d --verbose=quiet --output=siatka.png --resolution=800,800 -e -g -x "$SKILL_DIR/assets/prostopadloscian.obj"
test -s siatka.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

**Test regresji wyglądu: wzorzec i porównanie tymi samymi opcjami**

```bash przepis
M="$SKILL_DIR/assets/prostopadloscian.obj"
f3d --verbose=quiet --output=wzorzec.png --resolution=400,400 "$M"
f3d --verbose=quiet --output=nowy.png --resolution=400,400 --reference=wzorzec.png --reference-threshold=0.04 "$M"
echo kod=$?
# oczekiwane: kod=0
```

**Turntable: sześć klatek i film MP4**

```bash przepis
bash "$SKILL_DIR/scripts/turntable.sh" "$SKILL_DIR/assets/prostopadloscian.obj" tt 6 400
ls tt/k_*.png | wc -l
test -s tt/obrot.mp4 && echo film-utworzony
# oczekiwane: 6
# oczekiwane: film-utworzony
```

**Tekstury nadpisane z plików (model bez materiałów)**

```bash przepis-bez-uruchomienia
# powód: wymaga modelu OBJ z mapami UV i trzech plików tekstur, których paczka nie zawiera
f3d --verbose=quiet --output=z_tekstura.png --texture-base-color=kolor.png \
    --texture-normal=normalna.png --texture-material=orm.png model.obj
```

Plik `orm.png` ma kanały: R occlusion, G roughness, B metallic (konwencja glTF).

**Stan animacji w wybranej sekundzie**

```bash przepis-bez-uruchomienia
# powód: wymaga modelu z animacją (Fox.glb z gltf-sample-assets), którego paczka nie zawiera
f3d --verbose=quiet --output=klatka.png --animation-time=1.5 Fox.glb
```

## 6. Najczęstsze pułapki

- `f3d` nie otwiera skompresowanych glTF: Meshopt (`EXT_meshopt_compression`, `gltfpack -c`), Draco
  (`KHR_draco_mesh_compression`) i tekstur WebP (`EXT_texture_webp`). Wynik to `failed to load scene` i
  kod 1. Rób podgląd przed kompresją albo użyj `model-viewer-kadr`.
- Brak ray tracingu: nie ma cieni rzucanych ani odbić między obiektami. Packshot z cieniem
  kontaktowym zrób w `blender`.
- Opcja `-t` przyciemnia scenę z domyślnym światłem. Używaj jej z HDRI, nie samodzielnie.
- Pierwszy render z danym HDRI bywa wolniejszy (2,4 s wobec 0,9 s), bo mapa jest przetwarzana.
- Pliki `.exr` jako HDRI się nie wczytają (OpenEXR wyłączony); używaj `.hdr`.
- Plenerowe HDRI (`*_puresky`, parkingi) barwią produkt kolorem nieba. Do miniatury sklepowej
  wybieraj studyjne.
- Każde wywołanie wczytuje HDRI od nowa, więc seria klatek kosztuje około 1,1 s na klatkę.

## 7. Weryfikacja wyniku

```bash
f3d --verbose=quiet --output=miniatura.png --resolution=1000,1000 model.glb; test $? -eq 0 || echo "BŁĄD wczytania"
magick identify miniatura.png                                                # wymiary
magick miniatura.png -colorspace gray -format "%[fx:mean]\n" info:           # poniżej 0,1: za ciemno (brak HDRI?)
magick miniatura.png -alpha off -fuzz 2% -trim -format "%wx%h\n" info:       # wielkość produktu w kadrze
```

Progi kontrolne: produkt zajmuje 70–90% krótszego boku kadru; średnia jasność 0,2–0,6 na tle
ciemnym i brak czarnych plam na metalu; krawędzie bez schodków przy powiększeniu 100%.

## 8. Łączenie z innymi programami

- Eksport z `blender`, `freecadcmd` albo `colmap` z `openmvs`, potem kontrola w `f3d`, potem
  kompresja w `gltf-transform` lub `gltfpack`. Po kompresji `f3d` modelu już nie otworzy.
- Klatki turntable: `ffmpeg9` (MP4, WebM) i `gifski` (GIF).
- Ocena obrazu: `ssimulacra2`.
- Modele próbne: `/danaco-nexus/danaco-programs/zasoby/3d/gltf-sample-assets/Models/*/glTF-Binary/*.glb` oraz
  zbiór Kenney.

## Pliki paczki

- [references/oswietlenie-i-antyaliasing.md](references/oswietlenie-i-antyaliasing.md): sięgnij, gdy
  miniatura wychodzi ciemna lub nieostra albo gdy dobierasz HDRI, tło, kadr i antyaliasing.
- [references/kontrola-techniczna-i-regresja.md](references/kontrola-techniczna-i-regresja.md): sięgnij,
  gdy sprawdzasz geometrię po eksporcie, czytasz statystyki sceny, robisz rzut techniczny albo test
  regresji wyglądu.
- [references/turntable-animacje-tekstury.md](references/turntable-animacje-tekstury.md): sięgnij, gdy
  tworzysz serię klatek obrotu, renderujesz stan animacji albo nakładasz tekstury z plików.
- [scripts/miniatura.sh](scripts/miniatura.sh): miniatura w podwójnej rozdzielczości z pomniejszeniem;
  użyj do każdej miniatury finalnej.
- [scripts/kontrola-modelu.sh](scripts/kontrola-modelu.sh): statystyki sceny i odrzucenie pustego
  modelu; użyj po każdym eksporcie.
- [scripts/turntable.sh](scripts/turntable.sh): klatki obrotu i film MP4; użyj, gdy potrzebny jest obrót.
- [assets/prostopadloscian.obj](assets/prostopadloscian.obj): minimalny model testowy do przepisów
  i prób opcji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `f3d` · danaco-id-0014 · plik `SKILL.md`
