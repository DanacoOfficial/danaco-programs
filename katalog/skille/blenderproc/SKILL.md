---
name: blenderproc
description: "BlenderProc 2.8 (własny Blender 4.2.1 LTS, Cycles CPU, bez GUI) — sceny i rendery produktowe sterowane z Pythona (import blenderproc as bproc): wiele ujęć w jednym przebiegu, mapy głębi, normalnych i segmentacji (dane syntetyczne), plus gotowa biblioteka scen mockupów `mockup` zbudowana na tym samym silniku (na razie wizytówka z folią i tłoczeniem). Sięgaj po ten skill do własnej sceny produktowej z kodu (packshot, seria renderów z różną grafiką, zestaw danych do uczenia), albo do gotowego mockupu z biblioteki — nie do renderu fizycznie/spektralnie precyzyjnego materiału bez sceny 3D (`python-mitsuba`) i nie do złożonych scen z dodatkami studyjnymi na głównym Blenderze (`blender-produkt`)."
---

# blenderproc — sceny z kodu, dane syntetyczne i mockupy (BlenderProc, Cycles CPU)

## 1. Co to jest i kiedy po to sięgać

BlenderProc to biblioteka Pythona sterująca **własnym Blenderem 4.2.1 LTS** (niezależnym od głównego
Blendera 5.2 w `3d/blender`). Powstała do generowania **danych syntetycznych** (wiele ujęć, losowanie
sceny, mapy głębi/normalnych/segmentacji w HDF5), a na serwerze służy też jako silnik biblioteki
mockupów `mockup`.

| Zadanie | Wybór |
|---|---|
| mockup wizytówki z grafiką klienta, folią, tłoczeniem | `mockup wizytowka` (bez pisania kodu) |
| seria renderów: ta sama scena, wiele grafik/kolorów/ujęć | `blenderproc run` — wszystko w jednym przebiegu |
| obrazy + maski + głębia do uczenia/ewaluacji modelu wizji | `blenderproc run` + `enable_*_output` + HDF5 |
| packshot z rigami światła, dodatkami, Blender 5.2 | `blender-produkt` |
| materiał spektralnie, porównanie BRDF | `python-mitsuba` |

## 2. Uruchamianie

```bash
blenderproc run skrypt.py arg1 --opcja x     # w skrypcie sys.argv = ['skrypt.py', 'arg1', '--opcja', 'x']
blenderproc quickstart                       # scena testowa → output/0.hdf5 (2,5 s; test silnika)
blenderproc vis hdf5 plik.hdf5 --save KATALOG/   # podgląd: KATALOG/<idx>_colors.png
blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG   # wszystkie mapy do PNG (katalog musi istnieć)
mockup                                       # lista scen (bez Blendera)
mockup wizytowka --help                      # opcje sceny (bez Blendera)
mockup wizytowka --front front.png -o wynik.png
```
- Pierwszy wiersz skryptu **musi** być `import blenderproc as bproc`.
- Wywołuj z `env -u DISPLAY` (współdzielony ekran `:99` bywa zawieszony).
- Render: `nice -n 19 ionice -c3 timeout 900 …`, jeden ciężki proces naraz. Cycles bierze wszystkie
  rdzenie; ogranicz: `bpy.context.scene.render.threads_mode='FIXED'; …threads=8`.
- Katalog Blendera BlenderProc jest tylko do odczytu — `blenderproc pip install` tylko administrator.
- `blenderproc debug` otwiera GUI — na serwerze bezużyteczne.

Naprawa 02.10.2026: `blenderproc extract hdf5` padał na `np.string_` (NumPy 2 w środowisku
`srodowisko/`); w `blenderproc/scripts/saveAsImg.py` zamienione na `np.bytes_` (kopia `.przed`
w `weryfikacja-2026-10-01/kopie-programow/`). Teraz działa; katalog `--output_dir` utwórz wcześniej
(`mkdir -p`), inaczej `FileNotFoundError`.

## 3. Koszt czasu — jak go nie marnować (zmierzone 02.10.2026)

| Przypadek | Czas całkowity |
|---|---|
| `blenderproc --help`, `mockup`, `mockup X --help` | 0,002–0,07 s (bez Blendera) |
| błąd argumentu w scenie (`argparse` przed `bproc.init()`) | ~1,4 s |
| prosta scena, 1 ujęcie | 3,35 s (render 0,13 s — reszta to start Blendera) |
| ta sama scena, **8 ujęć w jednym `render()`** | 4,32 s (render 0,83 s) |
| `mockup wizytowka`, 64 próbki, 1600×1067 | ~6,2–7 s renderu + ~1,5 s startu |
| `mockup wizytowka --probki 24 --szer 800 --wys 533` | ~1 s renderu |

Wniosek: **start Blendera (~3 s) dominuje** przy prostych scenach. Osiem wariantów w jednym przebiegu
(lista póz kamery albo pętla w skrypcie) to 4,3 s; osiem osobnych wywołań — ok. 27 s. Serię wariantów
zawsze rób w jednym skrypcie.

## 4. Kolor: transformacja widoku (zmierzone 02.10.2026)

`bproc.init()` zostawia **Filmic** (Blender 4.2). Płaszczyzny emisyjne w kolorach marki:

| Kolor wejściowy | Filmic (domyślny) | Standard |
|---|---|---|
| #E30613 | #C40814 | #E30613 |
| #0057B8 | #0061AF | #0057B8 |
| #FFD100 | #CDBC00 | #FED100 |

W mockupie wizytówki (czerwony blok #E30613 na białej karcie, `--blat jasny`, 64 próbki):

| Ustawienie | Czerwień na karcie | Papier | Ocena |
|---|---|---|---|
| Filmic, ekspozycja 0 (domyślnie) | #F15561 | #F2F2F2 | kolor marki różowieje |
| Filmic, −1 EV | #E13A44 | #E3E3E3 | nadal przesunięty ku różowi |
| Standard, 0 EV | #FF4C57 | #FFFFFF | przepalony papier, tekst się rozmywa |
| Standard, −2,5 EV | #D21E24 | #D8D8D9 | **odcień marki zachowany**, papier jasnoszary jak w realnym świetle |
| Standard, −3 EV | #B4181D | #B9B9BA | za ciemno |

Reguła: **gdy liczy się kolor marki — `Standard` i ekspozycja dobrana tak, by papier miał ok.
#D0–#E0** (w scenie wizytówki −2,5 EV). Filmic zostaw dla ujęć nastrojowych, gdzie miękkie światła są
ważniejsze od zgodności z księgą znaku. W skryptach własnych:
```python
bpy.context.scene.view_settings.view_transform = "Standard"
bpy.context.scene.view_settings.exposure = -1.0      # dobierz pomiarem bieli
```

## 5. mockup wizytowka

Scena: `/danaco/programy/zasoby/sceny-mockupow/sceny/wizytowka.py` (przykładowe wejścia w
`przyklady/wizytowka/`: `front.png`, `tyl.png`, `folia.png`, `normal.png`).

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--front` (wymagane) | grafika przodu, proporcje 85:55 (1700×1100 px = 508 ppi) | — |
| `--tyl` | druga karta w kadrze (tył) | brak |
| `--folia` | maska folii: biel = folia, czerń = papier, ten sam rozmiar co front | brak |
| `--normal` | mapa normalnych tłoczenia (np. `deepbump`) — działa tylko pod folią, gdy jest maska | brak |
| `--blat` | katalog z `zasoby/3d/ambientcg` albo `jasny`; **literówka = cichy płaski blat** | `Concrete025` |
| `--kolor-folii` | `zloto`/`srebro`/`miedz`/`#RRGGBB` | `zloto` |
| `--kat` | nachylenie kamery od pionu [°] | 35 |
| `--szer`/`--wys` | rozdzielczość | 1600×1067 |
| `--probki` | maks. próbek (adaptacyjnie, próg szumu 0,02) | 96 |
| `--widok` | `Filmic`/`Standard`/`AgX` (dodane 02.10.2026) | Filmic |
| `--ekspozycja` | korekta EV (dodane 02.10.2026) | 0 |

Kopia sceny sprzed zmiany: `weryfikacja-2026-10-01/kopie-programow/sceny-mockupow-wizytowka.py.przed`.

### Przygotowanie wejść — od tego zależy jakość
- **Grafika przodu**: dokładnie 85:55, bez spadów i znaczników cięcia (to obraz po cięciu). PDF z drukarni
  → `pdftoppm -r 508 -png` i przycięcie spadów (3 mm = 60 px przy 508 ppi z każdej strony).
- **Rozdzielczość**: karta zajmuje w kadrze 1600 px ok. 980 px szerokości, więc 1700 px źródła daje
  zapas ~1,7× (ostry tekst). Przy `--szer 3200` dawaj front 3400×2200.
- **Maska folii**: czysta biel/czerń, ostre krawędzie, dokładnie spasowana z grafiką (eksport z tej
  samej warstwy wektorowej). Szarości dają „półfolię” (mieszanie shaderów) — prawie zawsze niechciane.
- **Tłoczenie**: `deepbump maska.png normal.png color_to_normals` z maski (nie z kolorowej grafiki —
  wtedy tłoczy się każda zmiana koloru). Siła w scenie: 1,2.
- **Folia na ciemnym tle karty** wygląda najlepiej; złota folia na białym papierze ma mały kontrast —
  pokaż ją pod kątem (`--kat 45–55`), wtedy łapie odblask.

### Przepisy
```bash
P=/danaco/programy/zasoby/sceny-mockupow/przyklady/wizytowka
# 1. szybki podgląd kompozycji (~1 s renderu)
env -u DISPLAY mockup wizytowka --front front.png --probki 24 --szer 800 --wys 533 -o podglad.png
# 2. wierny kolor marki
env -u DISPLAY nice -n 19 mockup wizytowka --front front.png --widok Standard --ekspozycja -2.5 -o wierny.png
# 3. pełny: tył, folia HEX, tłoczenie, blat drewniany
env -u DISPLAY nice -n 19 mockup wizytowka --front $P/front.png --tyl $P/tyl.png --folia $P/folia.png \
  --normal $P/normal.png --kolor-folii "#C9A227" --blat Wood049 -o pelny.png
ls /danaco/programy/zasoby/3d/ambientcg | /usr/bin/grep -i wood    # sprawdź nazwę blatu przed użyciem
```

### Kontrola wyniku
- **Kolor**: pipeta na płaskim fragmencie bloku koloru i na papierze
  (`magick wynik.png -format '%[hex:p{X,Y}]' info:`); stosunek kanałów koloru do papieru ≈ jak w źródle.
- **Biel**: papier nie może mieć 255/255/255 na dużej powierzchni (przepalenie) — tekst na nim się rozmywa.
- **Ostrość**: najmniejszy tekst z grafiki czytelny w 100% powiększenia; jeśli nie — większy front lub
  większa rozdzielczość renderu.
- **Blat**: płaski, jednolity blat zamiast tekstury = literówka w `--blat`.
- **Szum**: oglądaj cienie i folię w powiększeniu; plamy → więcej `--probki`.

## 6. Własna scena — przepisy

**1. Szkielet z wieloma ujęciami i kolorem wiernym marce** (sprawdzone 02.10.2026)
```python
import blenderproc as bproc
import bpy, numpy as np, math, sys, imageio
bproc.init()
sc = bpy.context.scene
sc.view_settings.view_transform = "Standard"
sc.render.threads_mode = "FIXED"; sc.render.threads = 8
obj = bproc.object.create_primitive("CUBE", location=[0, 0, 1]); obj.set_cp("category_id", 1)
podloga = bproc.object.create_primitive("PLANE", scale=[5, 5, 1]); podloga.set_cp("category_id", 0)
sw = bproc.types.Light(); sw.set_type("AREA"); sw.set_location([-2, -2, 3]); sw.set_energy(300)
bproc.camera.set_resolution(800, 800)
for k in range(8):                                   # 8 ujęć dookoła — jeden render()
    a = 2 * math.pi * k / 8
    poz = np.array([4 * math.cos(a), 4 * math.sin(a), 2.5])
    rot = bproc.camera.rotation_from_forward_vec(np.array([0, 0, 1]) - poz)
    bproc.camera.add_camera_pose(bproc.math.build_transformation_mat(poz, rot))
bproc.renderer.set_max_amount_of_samples(128)
bproc.renderer.set_noise_threshold(0.01)             # adaptacyjnie: kończy wcześniej na gładkich płaszczyznach
dane = bproc.renderer.render()
for i, kl in enumerate(dane["colors"]):
    imageio.imwrite(f"ujecie_{i:02d}.png", np.clip(kl, 0, 255).astype(np.uint8))
```
Materiał: `bproc.material.create(...)` + `set_principled_shader_value("Base Color", [...])` albo węzły
`bpy` wprost. Uwaga: w próbie `material.make_emissive(...)` na nowym materiale nie dał widocznej emisji —
płaszczyzny emisyjne zbudowane węzłami `ShaderNodeEmission` działały.

**2. Dane syntetyczne: kolor + głębia + normalne + segmentacja**
```python
bproc.renderer.enable_depth_output(activate_antialiasing=False)   # metry, float32
bproc.renderer.enable_normals_output()
bproc.renderer.enable_segmentation_output(map_by=["category_id"])  # wymaga set_cp("category_id", n) na obiektach
dane = bproc.renderer.render()
bproc.writer.write_hdf5("wyjscie/", dane)                           # 1 plik HDF5 na ujęcie
```
Sprawdzone: klucze `colors (H,W,3) uint8`, `depth (H,W) float32`, `normals (H,W,3) float32`,
`category_id_segmaps`, `instance_attribute_maps`. **Tło w mapie głębi = 1e10** (nieskończoność) —
maskuj przed normalizacją, inaczej podgląd jest czarny. `extract hdf5` do PNG normalizuje głębię do
8 bitów — do obliczeń czytaj HDF5 (float), PNG tylko do podglądu.
Do zbiorów COCO: `bproc.writer.write_coco_annotations(...)`; do BOP: `bproc.writer.write_bop(...)`.

**3. Losowanie (domain randomization) — schemat**
```python
for i in range(N):
    bproc.utility.reset_keyframes()                       # czyści pozy kamery z poprzedniej iteracji
    obj.set_location(np.random.uniform([-0.5, -0.5, 0.5], [0.5, 0.5, 1.5]))
    obj.set_rotation_euler(np.random.uniform([0, 0, 0], [0, 0, 2 * np.pi]))
    sw.set_energy(np.random.uniform(150, 600))
    # … pozy kamery …
    bproc.writer.write_hdf5("wyjscie/", bproc.renderer.render(), append_to_existing_output=True)
```
Sprawdzone 02.10.2026 (2 iteracje, 4 s). `append_to_existing_output=True` numeruje dalej także między
kolejnymi uruchomieniami skryptu (drugi przebieg dopisał `2.hdf5`, `3.hdf5`) — nowy zbiór = nowy katalog.
Losuj w granicach realnych warunków użycia (kąt, odległość, światło); zbyt szerokie losowanie daje
dane, na których model uczy się nierealnych przypadków.

## 7. Typowe błędy i pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolory marki przesunięte (różowa czerwień, oliwkowy żółty) | domyślny Filmic | `view_transform="Standard"` + ekspozycja |
| biały papier bez faktury, tekst „rozmyty” | przepalenie przy Standard | ujemna `--ekspozycja` |
| płaski jasny blat zamiast drewna | literówka w `--blat` (bez błędu) | `ls zasoby/3d/ambientcg` |
| `vis hdf5 --save x.jpg` „nie zapisał pliku” | `--save` tworzy **katalog**, w nim `0_colors.png` | szukaj w katalogu |
| `extract hdf5` → `FileNotFoundError` | brak katalogu wyjściowego | `mkdir -p` przed |
| bardzo długi czas serii | osobne wywołanie na wariant | jeden skrypt, wiele póz |
| tłoczenie widoczne w całej karcie | mapa normalnych z kolorowej grafiki | normalne z maski |
| czarny podgląd głębi | tło 1e10 | maska `depth < 1e9` |

## 8. Łączenie z innymi programami

- Grafika wizytówki: `scribus`/`python-druk` (PDF) → `pdftoppm -r 508` → front PNG; maska folii z tej
  samej warstwy → `deepbump` (skill `narzedzia-koloru-i-tekstur`) → `--normal`.
- Po renderze: `oxipng`/`magick` (kompresja), `ssimulacra2` (porównanie wariantów), skill
  `jakosc-obrazu-metryki`.
- Modele do własnych scen: `zasoby/3d/gltf-sample-assets`, `polyhaven`, `kenney` (`bproc.loader.load_obj`,
  `bproc.loader.load_blend`; glTF przez `bpy.ops.import_scene.gltf`).
- Tekstury: `zasoby/3d/ambientcg` (CC0) — `bproc.loader.load_ccmaterials` lub węzły jak w `wizytowka.py`.

## 9. Licencje

BlenderProc: GPL-3.0; Blender 4.2.1: GPL-2.0-or-later — dotyczy kodu, nie renderów. Sceny `mockup`:
własność Danaco. ambientCG, Poly Haven: CC0. Grafika klienta pozostaje jego własnością; mockup do
prezentacji klientowi — bez ograniczeń.
