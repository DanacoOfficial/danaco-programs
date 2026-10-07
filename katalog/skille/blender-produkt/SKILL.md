---
name: blender-produkt
description: "Blender 5.2 (główny Blender serwera) z 17 rozszerzeniami do renderu produktowego (Light It Up — rigi światła portretowego, Bas Relief — płaskorzeźba z obrazu, Decalit — naklejki/etykiety, AmbientCG Importer, Turntable Camera, Add Camera Rigs, 3D Print Toolbox, formaty papieru, presety renderu i inne). Sięgaj po ten skill do packshotu produktu (światło studyjne, tło bez horyzontu, wierny kolor marki, przezroczyste tło z cieniem), tłoczenia/płaskorzeźby ze zdjęcia, materiałów z ambientCG, kamery obrotowej, kontroli modelu do druku 3D — nie do scen budowanych czysto programistycznie na osobnym Blenderze (`blenderproc`, Blender 4.2.1) i nie do fizycznie precyzyjnego materiału bez sceny (`python-mitsuba`)."
---

# blender-produkt — packshot i render produktowy w Blenderze 5.2

## 1. Co to jest i kiedy po to sięgać

`blender-produkt` = główny Blender serwera (5.2.1 LTS, ten sam plik co skill `blender`) uruchomiony
z repozytorium 17 rozszerzeń (`BLENDER_SYSTEM_EXTENSIONS=/danaco/programy/3d/blender-dodatki/program/extensions`).
Render tylko na CPU (Cycles; w logu `CUEW initialization failed` = brak GPU, to normalne).

| Zadanie | Narzędzie |
|---|---|
| packshot produktu, zdjęcie do sklepu, wizualizacja opakowania | ten skill, `references/scena_produkt.py` |
| setki wariantów sceny/danych syntetycznych z API Pythona | `blenderproc` (osobny Blender 4.2.1) |
| makieta opakowania z grafiką klienta | `mockup` / `blenderproc` |
| spektralnie wierny materiał, porównania BRDF | `python-mitsuba` |
| podgląd GLB bez sceny | `f3d` |
| szybki obrót modelu do WWW | `model-viewer-kadr` (skill `generatory-grafiki-web-marketingowej`) |

## 2. Uruchamianie

```bash
blender-produkt -b --factory-startup --python skrypt.py -- [argumenty skryptu]
blender-produkt -b --factory-startup --addons bl_ext.system.light_it_up,bl_ext.system.turntable_camera --python skrypt.py
```
- Zawsze `-b` (bez okna) i `--factory-startup` (czysty stan, bez ustawień z poprzednich sesji).
- Dodatki: flagą `--addons` albo w skrypcie
  `addon_utils.enable("bl_ext.system.<id>", default_set=True, persistent=False)`.
- **Ścieżka wyjścia musi być bezwzględna.** `sc.render.filepath = "wynik.png"` bez otwartego pliku
  `.blend` kończy się `Render error (No such file or directory) cannot save` (sprawdzone 02.10.2026).
  Używaj `os.path.abspath(...)`.
- Render to ciężki proces: `nice -n 19 ionice -c3 timeout 600 …`, `sc.render.threads_mode='FIXED'`,
  `sc.render.threads=8`, jeden render naraz na serwerze współdzielonym.
- Agent zapisuje tylko w katalogu roboczym; katalog rozszerzeń jest tylko do odczytu.

## 3. Dodatki — stan po naprawie 02.10.2026

Wszystkie 17 włącza się (test: pętla `addon_utils.enable` po katalogu `extensions/system` → `OK 17`).
Do 01.10 dwa (`print3d_toolbox`, `BAM`) padały na `PermissionError`, bo przy imporcie zapisywały plik
do własnego katalogu (tylko do odczytu). Poprawione 02.10.2026: zapis owinięty w `try/except OSError`
(kopie oryginałów: `weryfikacja-2026-10-01/kopie-programow/blender-dodatki-*.przed`). BAM trzyma
presety użytkownika w `~/.config/blender/5.2/config/BAM/presets`.

| Dodatek (`bl_ext.system.<id>`) | Do czego | Wywołanie (sprawdzone) |
|---|---|---|
| `light_it_up` | rigi światła portretowego | `bpy.ops.light_it_up.split_light()` — 2 światła, < 0,01 s |
| `Quick_Studio_Light`, `rolllux` | szybkie zestawy świateł | operatory `lighting_gadgets.*`, `wm.rolllux_generate` (nie testowane głębiej) |
| `add_camera_rigs` | rig kamery (dolly/crane) | `bpy.ops.object.build_camera_rig()` |
| `camera_aspect_ratio_guides` | prowadnice kadru | `bpy.ops.camera_guides.add_guide()` — wymaga aktywnej kamery |
| `turntable_camera` | kamera obrotowa | panele UI na `OBJECT_PG_turntable`; programowo prościej animować obrót (przepis 5) |
| `ambientcg_material_importer` | materiał PBR z ambientcg.com (CC0, sieć) | właściwości **sceny** + `bpy.ops.material.fetch_and_create()` (przepis 4) |
| `bas_relief` | płaskorzeźba z obrazu | `basrelief.create_depth_map` → `basrelief.run_bas_relief` |
| `BAM_Decalit` | naklejki/etykiety na siatce | `bam_decalit.create_decal_collection` → `bam_decalit.add_decal` |
| `BAM` | AutoMat — materiał z kompletu tekstur | operatory `bam.*` |
| `print3d_toolbox` | kontrola siatki do druku 3D | `bpy.ops.mesh.print3d_check_all()` + raport (przepis 6) |
| `add_std_paper_size`, `printing_helper` | formaty papieru, presety wydruku | `bpy.ops.mesh.add_paper_mesh()`; `render.set_preset` wymaga argumentu `preset` |
| `k_tools_render_preset_manager` | presety renderu | `render_preset.load_default()` — na czystym starcie 0 presetów |
| `amaranth` | narzędzia pomocnicze | np. `bpy.ops.mesh.make_symmetric()` (bez argumentów; `direction=` → `TypeError`) |
| `export_render_as_dng` | DNG z renderu | **nie działa w `-b`** (czyta `context.space_data` edytora obrazu) — zapisuj EXR/PNG |
| `BL_FastStart` | `moov` na początek MP4 po renderze | preferencje dodatku, nie operator |

Zasada dla operatorów dodatków: **nie zgaduj nazw parametrów** — wywołaj bez argumentów, a gdy coś nie
działa, szukaj w źródle (`/usr/bin/grep -n "context.scene\.\|bpy.props" …/extensions/system/<id>/*.py`).
Dodatki pisane najpierw jako panel UI często czytają konfigurację z właściwości sceny, nie z operatora.

## 4. Wiedza o packshocie — co odróżnia dobry render produktowy

### Światło
- **Trzy światła powierzchniowe**: klucz (45° w bok i w górę), wypełnienie (z drugiej strony, 1/4 mocy
  klucza = proporcja 4:1, ok. 2 EV — produkt ma bryłę, ale cienie nie są czarne), kontra (zza produktu,
  odcina krawędź od tła). Rig `light_it_up.split_light` to światło portretowe 1:∞ (bez wypełnienia) —
  dramatyczne, rzadko dobre do sklepu.
- **Wielkość źródła = miękkość cienia.** Światło powierzchniowe większe niż produkt (np. 1,5–2,5 m przy
  produkcie 1,4 m) daje miękkie przejścia; małe źródło = ostre cienie i punktowe odblaski.
- **Produkty błyszczące** (szkło, lakier, metal) pokazują w sobie źródła światła: odblaski powinny być
  długimi, czystymi pasami (światło prostokątne, wydłużone wzdłuż produktu), nie przypadkowymi plamami.
  X

### Tło i kadr
- **Tło bez horyzontu** (podłoga przechodząca łukiem w ścianę). Płaska podłoga + ściana daje widoczną
  linię załamania; płaszczyzna podłogi kończąca się w kadrze daje ciemny pas (oba widoczne na próbie
  01.10). W skrypcie: dwie ściany + modyfikator Bevel (szerokość 2 m, 24 segmenty).
- **Ogniskowa 70–105 mm** (ekwiwalent pełnej klatki) — produkt bez zniekształceń perspektywy.
  Szerokie obiektywy (< 50 mm) powiększają bliższą część opakowania.
- **Wypełnienie kadru**: sklepy internetowe oczekują produktu na ~85% wysokości kadru, wyśrodkowanego,
  kadr kwadratowy ≥ 1600–2000 px. Wypełnienie ≈ odwrotnie proporcjonalne do odległości kamery
  (zmierzone: 57% przy 6,0 m → 96% przy 3,6 m dla ogniskowej 85 mm; nowa odległość ≈ stara × obecne / docelowe).

### Kolor marki — transformacja widoku (zmierzone 02.10.2026)

Płaszczyzny emisyjne w 5 kolorach, render, ΔE2000 między kolorem wejściowym a pikselem PNG:

| Widok | #E30613 czerwień | #0057B8 niebieski | #FFD100 żółty | #00A651 zieleń | #808080 szary |
|---|---|---|---|---|---|
| Standard | 0,2 | 0,1 | 0,3 | 0,3 | 0,4 |
| Khronos PBR Neutral | 0,4 | 0,4 | 3,1 | 0,3 | 4,7 |
| AgX (domyślny w 5.x) | 4,2 | 4,8 | **13,8** | 4,1 | 0,4 |
| Filmic | 6,7 | 4,0 | 9,4 | 2,0 | 2,9 |

Wniosek:
- **Kolor marki / zgodność z katalogiem → `Standard`** (albo `Khronos PBR Neutral`, gdy potrzebny łagodny
  zjazd świateł, a w palecie nie ma żółci). AgX odbarwia nasycone kolory (żółty #FFD100 wychodzi jako
  #CBAD59 — oliwkowy) — klient od razu to zobaczy.
- **AgX** — ujęcia wizerunkowe, mocne światło, gdzie ważniejsze są miękkie światła niż wierność koloru.
- `Standard` nie ma miękkiego zjazdu świateł: przy tym samym oświetleniu co AgX 97% pikseli produktu
  miało kanał = 255 (płaska, przepalona czerwień). Przy `Standard` **zmniejsz moc świateł lub
  `--ekspozycja`** i mierz przepalenia (sekcja 6).

### Próbki i odszumianie (zmierzone 02.10.2026, 512×512, 8 wątków, odniesienie 2048 próbek bez odszumiania)

| Próbki | Odszumianie | Czas | PSNR [dB] | SSIMULACRA2 |
|---|---|---|---|---|
| 16 | nie | 0,8 s | 34,1 | 57,2 |
| 16 | tak | 1,1 s | 50,6 | 85,8 (plamy na gładkich powierzchniach) |
| 64 | nie | 3,0 s | 41,2 | 78,0 |
| 64 | tak | 3,3 s | 52,5 | **89,8** |
| 256 | tak | 12,0 s | 53,8 | 91,3 |
| 1024 | tak | 52,8 s | 54,5 | 91,6 |
| 2048 | nie | 101 s | — | — |

- **Podgląd: 16–32 próbki + odszumianie**; **wynik: 128–256 + odszumianie**; powyżej 256 zysk znikomy.
  Czas rośnie liniowo z próbkami i z liczbą pikseli (2048×2048 = 16× dłużej niż 512×512).
- PSNR myli: odszumione 16 próbek ma wysoki PSNR, a w obrazie widać „akwarelowe” plamy na gładkim
  plastiku. Oceniaj SSIMULACRA2 (≥ 88 dla wyniku) i oglądaj powiększenie gładkich płaszczyzn.

## 5. Przepisy

**1. Packshot jednym poleceniem (`references/scena_produkt.py`, sprawdzone 02.10.2026)**
```bash
S=/danaco/programy/katalog/skille/blender-produkt/references/scena_produkt.py
# podgląd z butelką-wzorcem (3,2 s przy 512 px)
nice -n 19 timeout 300 blender-produkt -b --factory-startup --python $S -- podglad.png --rozdz 512 --probki 32
# model klienta, wynik do sklepu
nice -n 19 timeout 900 blender-produkt -b --factory-startup --python $S -- packshot.png \
  --model produkt.glb --rozdz 2000 --probki 192 --widok Standard --ekspozycja -1 --odleglosc 4.0
```
Skrypt: import GLB/OBJ/STL, skala do 1,4 m i posadzenie na podłodze, tło z łukiem (`--tlo luk`) albo
przezroczyste z łapaczem cieni (`--tlo przezroczyste`), trzy światła 4:1 z kontrą, kamera 85 mm.
Sprawdzone na `zasoby/3d/gltf-sample-assets/Models/WaterBottle` (512 px, 64 próbki: 5,2 s).

**2. Przezroczyste tło z cieniem (do sklepu, na stronę)**
```bash
… --python $S -- produkt_alfa.png --model produkt.glb --tlo przezroczyste --widok Standard
magick produkt_alfa.png -background white -flatten -alpha off produkt_biale.jpg   # białe tło #FFFFFF
```
Łapacz cieni (`is_shadow_catcher`) + `film_transparent`: cień zapisuje się jako półprzezroczysta czerń
w kanale alfa (próba: średnia alfa 0,17 przy produkcie na ~45% kadru). Na białym tle tło jest dokładnie
#FFFFFF — wymóg wielu sklepów — czego nie da się łatwo osiągnąć szarym tłem z łukiem.

**3. Rig światła z dodatku zamiast własnego**
```python
import bpy, addon_utils
addon_utils.enable("bl_ext.system.light_it_up", default_set=True, persistent=False)
bpy.context.view_layer.objects.active = produkt     # preset celuje w aktywny obiekt
bpy.ops.light_it_up.split_light()                   # Info: Split: 2 lights
```

**4. Materiał z ambientCG (sieć, CC0)**
```python
sc = bpy.context.scene
sc.ambientcg_material_name = "Concrete025"; sc.ambientcg_resolution = "1K"; sc.ambientcg_format = "JPG"
bpy.ops.material.fetch_and_create()    # operator NIE przyjmuje argumentów — czyta właściwości sceny
assert "Concrete025" in bpy.data.materials
```
1,7 s z pobraniem. Do blatu pod produkt wystarczy 1K; 2K/4K tylko przy zbliżeniach. Offline: lokalna
kopia `zasoby/3d/ambientcg`.

**5. Obrót produktu (turntable) do wideo — obracaj produkt, nie kamerę**
```python
pr = bpy.data.objects["produkt"]          # pusty obiekt-rodzic modelu (tworzy go scena_produkt.py)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"   # stała prędkość
sc.frame_start, sc.frame_end = 1, 120                                     # 4 s przy 30 kl/s
pr.rotation_euler.z = 0;        pr.keyframe_insert("rotation_euler", index=2, frame=1)
pr.rotation_euler.z = 6.283185; pr.keyframe_insert("rotation_euler", index=2, frame=121)
sc.render.filepath = os.path.abspath("klatki/k_"); bpy.ops.render.render(animation=True)
```
Sprawdzone 02.10.2026 (WaterBottle, 4 klatki 256 px, 1,2 s). Obrót **kamery** wokół produktu
(kamera jako dziecko obracanego pustego obiektu) dał w próbie klatki z tyłu tła z łukiem — ciemna
ściana i odwrócone światło; obrót produktu zostawia tło i światło w miejscu. Klatka 121 (= 360°) nie
jest renderowana, więc pętla nie dubluje klatki. W Blenderze 5 `action.fcurves` nie istnieje
(akcje warstwowe) — interpolację ustawiaj preferencją przed wstawieniem kluczy, jak wyżej.
Dalej: `ffmpeg9 -framerate 30 -i klatki/k_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 obrot.mp4`.
Koszt: 120 × czas klatki — najpierw podgląd przy 8–16 próbkach.

**6. Kontrola modelu do druku 3D (`print3d_toolbox`, działa od 02.10.2026)**
```python
import importlib
bpy.context.view_layer.objects.active = obj
bpy.ops.mesh.print3d_check_all()
rap = importlib.import_module("bl_ext.system.print3d_toolbox.report")
for poz in rap.get(): print(poz.name, poz.value)
```
Wynik dla małpki Suzanne: `Non-manifold Edges 42`, `Intersect Faces 52`, `Shells 3`, `Thin Faces 17`,
`Overhang Faces 58` — model nie jest szczelny, do druku wymaga naprawy (`print3d_clean_non_manifold`,
dalej skill `python-3d`/`freecad`). Do druku wymagane: 0 krawędzi nierozmaitościowych, 0 przecięć.

**7. Płaskorzeźba z logo (Bas Relief)** — `basrelief.create_depth_map` → `basrelief.run_bas_relief`;
oświetlenie tłoczenia: jedno źródło pod kątem 10–20° nad płaszczyzną (światło grabiące), inaczej relief
jest niewidoczny. Ścieżka sprawdzona tylko na poziomie włączenia dodatku.

## 6. Kontrola jakości wyniku

```bash
magick identify packshot.png                                     # wymiary, kanał alfa
# przepalenia na produkcie (wycinek z produktem): odsetek pikseli z kanałem ≥ 254
magick packshot.png -crop 600x1400+700+300 -alpha off -separate -evaluate-sequence max \
  -threshold 99.6% -format "przepalone=%[fx:mean*100]%%\n" info:
# tło: dokładnie biały narożnik (sklep) albo równy szary (bez winiety > 3%)
magick packshot.png -format "%[hex:p{10,10}] %[hex:p{1990,1990}]\n" info:
# wypełnienie kadru (render z --tlo przezroczyste)
magick produkt_alfa.png -alpha extract -threshold 50% -trim -format "%[fx:h/page.height*100]%%\n" info:
# szum: porównanie z renderem 4× więcej próbek na wycinku
ssimulacra2 ref_wycinek.png wynik_wycinek.png                  # ≥ 88 = czysto
```
Progi: przepalone ≤ 2% powierzchni produktu (poza odblaskami), wypełnienie 80–90%, ΔE koloru marki
≤ 2 (widok `Standard`, porównanie pipetą z próbką płaskiej, oświetlonej frontalnie ścianki), brak
widocznej linii horyzontu, cień kontaktowy pod produktem (bez niego produkt „lewituje”).

**Typowe błędy w wyniku**

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki wyblakły/przesunięty | widok AgX/Filmic | `view_transform='Standard'` |
| płaska, jednolita plama koloru | przepalenie w `Standard` | mniejsza moc świateł, `exposure` −1…−2 |
| linia na tle, ciemny pas u dołu | tło bez łuku / za mała podłoga | tło z łukiem, podłoga poza kadrem |
| „akwarelowe” plamy | za mało próbek przy odszumianiu | ≥ 128 próbek |
| czarny metal | brak otoczenia do odbicia | HDRI świata albo duże jasne płaszczyzny |
| produkt „lewituje” | brak cienia kontaktowego | łapacz cieni / podłoga, światło klucza z góry |
| render nie zapisał się | ścieżka względna | `os.path.abspath` |

## 7. Łączenie z innymi programami

- Model: `zasoby/3d/gltf-sample-assets`, `polyhaven`, `kenney`. Do renderu dawaj model
  nieskompresowany (oryginał, nie wersję po `gltf-transform optimize`) — kompresja siatki i tekstur
  służy przesyłowi w WWW, w renderze tylko obniża jakość.
- Materiały: `zasoby/3d/ambientcg` (lokalnie), dodatek ambientCG (sieć); HDRI: `zasoby/media/blender/polyhaven-hdri-pelne` (studyjne: `*photostudio*`).
- Po renderze: `oxipng`/`magick` (kompresja, białe tło, kadr), `ssimulacra2` i skill
  `jakosc-obrazu-metryki` (ocena), `ffmpeg9` (turntable do MP4/WebM).
- Kolor marki: wartości z `tokeny-projektowe`/brand.yml, konwersja sRGB→liniowy jak w `scena_produkt.py`
  (`c/12.92` dla c ≤ 0,04045, inaczej `((c+0,055)/1,055)^2,4`).
- Druk 3D: `print3d_toolbox` (przepis 6) → `python-3d`, `freecad`, `openscad`.

## 8. Licencje

17 rozszerzeń: GPL-3.0-or-later; Blender: GPL-2.0-or-later — dotyczy kodu, nie renderów (obrazy są
wolne od zobowiązań GPL). ambientCG i Poly Haven: CC0. Modele z `gltf-sample-assets` mają licencje
per model (CC-BY 4.0 wymaga podpisu autora) — sprawdź `README`/`LICENSE` modelu przed użyciem
w materiale klienta. Modele i logo klienta pozostają jego własnością.
