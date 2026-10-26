---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/mockupy.md
temat: "Mockup identyfikacji w Blenderze: skala, światło, kamera, materiały, grafika na UV, gotowa scena wizytówki"
---

# Mockup identyfikacji w Blenderze: warsztat

**Kiedy czytać ten plik.** Gdy trzeba zbudować fotorealistyczny mockup z grafiką klienta
(wizytówka, papier firmowy, kubek, szyld, ekran, koszulka) albo ocenić, dlaczego mockup wygląda
sztucznie. Opis dotyczy Blendera 5.2.1 z Cycles na CPU; fragmenty kodu sprawdzono 28.09.2026.

Scenę buduj pod brief klienta. Archiwum przykładowych scen (`/danaco/nexus/repozytorium/mockupy-archiwum/`)
nie istnieje na serwerze (sprawdzone 02.10.2026). Gotowa scena biblioteczna to `mockup wizytowka`
(sekcja 8); własne sceny buduj według zasad poniżej i szkieletu z `$SKILL_DIR/scripts/studio-produkt.py`
(światło, kamera z kadrem, render).

## 1. Zasady, które decydują o realizmie

- **Realna skala w metrach.** Wizytówka ma 0,085 × 0,055 × 0,00045 m, A4 0,21 × 0,297 m, kubek
  Ø 0,082 m, szyld kilka metrów. Od skali zależą głębia ostrości, spadek światła i proporcje HDRI.
  Wizytówka 10 razy za duża wygląda jak zabawka.
- **Grubość materiału jest zawsze widoczna.** Arkusz to prostopadłościan albo siatka z
  modyfikatorem Solidify, nie płaszczyzna. Krawędź dostaje własny materiał, np. biały rdzeń
  kartonu albo barwienie krawędzi.
- **Obiekt styka się z podłożem.** Cienie kontaktowe liczy Cycles, więc nie zostawiaj szczeliny
  między obiektem a blatem i nie zatapiaj niczego w blacie.
- **Dwa ujęcia na nośnik.** Całość pokazuje kontekst i kompozycję. Detal to zbliżenie na znak i
  wykończenie (folię, tłoczenie, fakturę) z płytką głębią ostrości.
- **Kompozycja jak na zdjęciu produktowym.** Pokaż 2–3 egzemplarze w różnych ustawieniach (przód
  i tył, zamknięty i otwarty, stosik), dodaj oszczędne rekwizyty dla skali (roślina, kubek) i nie
  zostawiaj pustego białego tła.

## 2. Render: Cycles CPU z rozsądnym czasem

```python
s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
c.device = "CPU"; c.samples = 160; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.012
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
c.max_bounces = 10; c.glossy_bounces = 6; c.transmission_bounces = 10
c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 0.5
s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
s.render.use_persistent_data = True
```

`use_persistent_data` pozwala wyrenderować kilka ujęć tej samej sceny bez ponownego ładowania.

- **Wydajność na 32 wątkach, 1600×1067, 160 próbek:**
  - scena papierowa na wolnym serwerze: 40–50 s na ujęcie,
  - scena papierowa na serwerze współdzielonym: 100–200 s,
  - szkło z płynem albo wnętrze z wieloma światłami: 2–3 razy dłużej.
- **Iteracje:** połowa rozdzielczości i 32 próbki (kilka sekund). Pełny render dopiero po
  zaakceptowaniu kadru.
- **Nazwy looków w AgX mają przedrostek** `"AgX - "`. Enum `bl_rna` zwraca `NONE`, więc
  poprawność nazwy sprawdzisz tylko przypisaniem na scenie.
- **Uruchamianie:** `nice -n 10 blender -b --factory-startup -noaudio --python-exit-code 3
  --python scena.py -- <argumenty>`. Argumenty sceny czytaj z `sys.argv[sys.argv.index("--")+1:]`.

## 3. Światło: HDRI, kluczowe i blenda

```python
w = bpy.data.worlds.new("swiat"); s.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdri)
bg = n["Background"]; bg.inputs["Strength"].default_value = 0.35
l.new(env.outputs["Color"], bg.inputs["Color"])
```

HDRI tylko wypełnia i daje odbicia; światło prowadzi lampa kluczowa.

- **HDRI** bierz z `/danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne/<nazwa>_2k.hdr`
  (997 plików):
  - na blat i studio: `studio_small_08`, `white_studio_02`, `ferndale_studio_08`,
  - na miasto i wieczór: `potsdamer_platz`, `urban_street_01`, `modern_buildings_night`.
- **Siła HDRI:** 0,3–0,6 przy dodatkowym świetle kluczowym.
- **Światło kluczowe** to Area z boku pod kątem 40–50° nad blatem, obrócone o 55–60° od osi
  kamery. Rozmiar około 0,7 × skala sceny; mniejsze światło daje wyraźniejszy cień. Wypełnienie
  z przeciwnej strony ma moc około 6% kluczowego. Moc skaluj z kwadratem odległości: przy
  kluczowym w 0,7 m od wizytówek sprawdziło się około 25 W.
- **Blenda na folię i połysk.** Metal i lakier odbijają tylko to, co leży w kierunku lustrzanym
  od kamery. Bez blendy folia wychodzi czarna, a przy zbyt mocnej przepala się na biało (AgX
  odbarwia światła, więc złoto robi się bladożółte). Blendę ustaw po przeciwnej stronie kamery,
  na tej samej wysokości, widoczną tylko w odbiciach:

```python
o = bpy.data.objects.new("odblask", bpy.data.lights.new("odblask", "AREA")); s.collection.objects.link(o)
o.data.shape = "RECTANGLE"; o.data.size, o.data.size_y = 1.6*sk, 0.8*sk; o.data.energy = 0.07*moc_kluczowego
o.visible_diffuse = False; o.visible_transmission = False
```

- **Cień okna albo liści** to styl lifestyle. Zamiast Area użyj światła Sun (`angle` około 2,5°)
  i postaw między nim a sceną płaszczyznę z maską przezroczystości (szprosy albo szum Voronoi).
  Płaszczyzna ma być niewidoczna dla kamery i odbić: `ob.visible_camera = ob.visible_glossy =
  ob.visible_diffuse = False`. Skaluj ją ze sceną; szpros szerokości około 5 cm na arkuszu A4
  wygląda naturalnie.
- **Sceny architektoniczne** (szyld, recepcja, citylight) wymagają bliskiej geometrii: ścian,
  chodnika, sufitu. HDRI 2k oglądane wprost jest nieostre, więc może być tylko dalekim tłem
  rozmytym głębią ostrości. Żeby kamera nie widziała HDRI, a zostało ono w odbiciach, podmień
  tło na kolor węzłem Light Path („Is Camera Ray”) i Mix Shader.

## 4. Kamera i głębia ostrości

```python
cd = bpy.data.cameras.new("kam"); cd.lens = 55; cd.sensor_width = 36; cd.clip_start = 0.005
cam = bpy.data.objects.new("kam", cd); s.collection.objects.link(cam); cam.location = poz
cam.rotation_euler = (Vector(cel) - Vector(poz)).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0; cd.dof.focus_distance = (Vector(fokus) - Vector(poz)).length
s.camera = cam
```

- **Całość:** 50–55 mm, f/4–5,6, 30–40° od pionu, ostrość na głównym egzemplarzu.
- **Detal:** 85–100 mm z odległości 0,15–0,35 m, f/2,8–4, kąt 35–45°. Przy kącie około 20°
  krawędź karty zasłania kadr, a nieostrość zjada znak.
- **Ostrość zawsze na znaku.** Punkt ostrości licz z położenia znaku na obróconym obiekcie, nie
  ze środka obiektu (błąd z papieru firmowego).

## 5. Materiały (Principled BSDF, Blender 5.x)

Nazwy wejść: `Coat Weight`, `Coat Roughness`, `Coat Normal`, `Sheen Weight`, `Specular IOR Level`,
`Transmission Weight`, `Emission Color`, `Emission Strength`, `Thin Film Thickness`. Do mieszania
kolorów używaj `ShaderNodeMix` z `data_type = "RGBA"`: wejścia A i B to indeksy 6 i 7, wyjście to
indeks 2.

| Materiał | Wartości, które zadziałały |
|---|---|
| papier powlekany | roughness 0,62, specular 0,35; faktura: Noise scale około 900/m (współrzędne Object), bump 0,004 i roughness ×0,85–1,1 |
| papier niepowlekany (offset) | roughness 0,78, specular 0,25 |
| kraft | roughness 0,85; szum nałożony na kolor trybem Overlay 0,25; tekstura `Paper004` (ambientCG) |
| mat, satyna, połysk | roughness ×1,0; ×0,75 i Coat 0,35 (coat roughness 0,18); ×0,5 i Coat 1,0 (coat roughness 0,03) |
| softtouch | roughness ×1,15, Sheen 0,12, specular ×0,6; mocniejszy sheen szarzy ciemny karton |
| folia | osobny Principled: Metallic 1, kolor liniowy (złoto 0,95/0,68/0,30), roughness 0,2 z drobnym szumem (scale 2500), mieszany maską przez Mix Shader |
| folia holo | Metallic 1 i `Thin Film Thickness` 250–900 nm sterowana szumem; w samym materiale bywa szara, pomaga mocniejsza blenda albo tęczowy gradient w kolorze |
| lakier UV (wybiórczy) | `Coat Weight` z maski, coat roughness 0,03, bump maski do `Coat Normal` (0,06 mm) |
| ceramika szkliwiona | baza roughness 0,35 i Coat 1 (coat roughness 0,02, Coat IOR 1,52), Specular 0 (odbija tylko szkliwo); satyna Coat 0,5/0,18; delikatny szum skórki pomarańczy |
| szkło | Transmission 1, IOR 1,5, roughness 0; kolor butelki przez Volume Absorption (kolor ^0,5); płyn osobną bryłą; `transmission_bounces = 12` |
| metal szczotkowany | Metallic 1; rysy: szum rozciągnięty wzdłuż jednej osi (scale 180, detail 10) w roughness i lekkim bump; boki liter roughness 0,3 |
| dzianina | Poly Haven `cotton_jersey` albo `jersey_melange`; nadruk sitodrukiem to ta sama normalna tkaniny i trochę wyższa roughness |
| ekran | Base Color czarny, Emission z obrazu (moc około 1,35), roughness 0,04 (szyba odbija otoczenie) |

**PBR z biblioteki:**

- ambientCG: `/danaco-nexus/danaco-programs/assets/3d/ambientcg/<N>/…_Color|_Roughness|_NormalGL.jpg`,
- Poly Haven: `…/polyhaven/tekstury/<n>/…_diff_|_rough_|_nor_gl_…`,
- mapy koloru ładuj jako sRGB, pozostałe jako `Non-Color`; normalną podawaj przez `NormalMap`,
  siła 0,6–0,8,
- tekstury są w 1k, więc skaluj je do rzeczywistego rozmiaru, np. kafel dębu 0,8 m, betonu 1,2 m,
- przed użyciem sprawdź, czy katalog istnieje: `Marble012` nie ma na serwerze.

**Tłoczenie** robi się węzłem bump z rozmytej maski, a nie przesunięciem geometrii:

```python
bump = n.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.00044
l.new(tex_tloczenia.outputs["Color"], bump.inputs["Height"])
l.new(bump.outputs["Normal"], papier.inputs["Normal"]); l.new(bump.outputs["Normal"], folia.inputs["Normal"])
```

Maskę 0..1 (numpy, wiersz 0 na dole) rozmyj o około szerokość_px/450 px (trzy przejścia box blur)
i zapisz jako obraz `Non-Color` z wartością `0.5 + 0.5 * maska`. Odległość 0,00044 to około 0,2 mm
reliefu. Przy odległości bump 0,7 mm i słabym rozmyciu znak wygląda jak żel albo kleks.
Tłoczenie wklęsłe (deboss) uzyskasz, odwracając znak maski.

## 6. Grafika klienta na UV

- **Płaszczyzny i arkusze.** Siatkę buduj sam z UV 0..1 na całym licu (u wzdłuż X, v wzdłuż Y).
  Na spodzie daj UV odbite, żeby tył czytał się poprawnie. Grafika musi mieć proporcje nośnika
  (85:55, 210:297, 220:110), inaczej się rozciągnie.
- **Cylinder** (kubek, etykieta): u = kąt / 2π, v = wysokość. Szerokość pola nadruku to obwód ×
  wycinek kąta. Nadruk nie może przechodzić pod ucho.
- **Rozdzielczość grafiki:** około 20 px/mm na wizytówce i co najmniej 8 px/mm na A4. Tekst
  8 px/mm w makro jest miękki, więc do detalu daj grafikę gęstszą.
- **Skład z samego logo.** Maski folii, tłoczenia i lakieru powstają z kanału alfa znaku w tym
  samym położeniu:

```python
img = bpy.data.images.load(logo); a = np.empty(w*h*4, np.float32); img.pixels.foreach_get(a)
```

Piksele są w sRGB, wiersz 0 na dole. Płótno to `kolor * (1 - alfa) + logo * alfa`, maska to
`alfa`; nowy obraz powstaje przez `bpy.data.images.new(...)`, `pixels.foreach_set(...)` i
`img.save()`.

- **Obraz** przypisujesz przez `ShaderNodeTexImage` (interpolacja `Cubic`, `extension =
  "EXTEND"`), a wektor bierzesz z `TexCoord.UV`.
- **Znak 3D** (szyld, recepcja):
  - wczytaj SVG przez `bpy.ops.import_curve.svg`; PNG zamień najpierw w SVG przez `potrace -s`
    z maski alfa zapisanej jako PBM,
  - skonwertuj do siatki (`convert(target="MESH")`, potem `join`), usuń zdublowane wierzchołki
    i wyciągnij grubość: `bmesh.ops.extrude_face_region` i `translate` w osi Z,
  - dodaj Bevel,
  - postaw znak obrotem X = 90°: lico patrzy wtedy w −Y, czyli do kamery,
  - `ob.dimensions` jest nieaktualne do czasu `view_layer.update()`.

## 7. Typowe błędy i jak je wychwycić oceną obrazu

Każdy render oglądaj jako obraz: całość i detal obok siebie
(`magick a.png b.png +append -resize 2000x x.png`). Samo „plik powstał” nie wystarcza.

| Objaw na obrazie | Przyczyna | Poprawka |
|---|---|---|
| biały papier bez faktury, całe jasne pola | za mocne kluczowe albo jasny blat | zmniejsz moc 2–3 razy; biel ma być około 90%, nie 100% |
| folia jednolicie biała albo bladożółta | za mocna blenda, AgX odbarwia światła | blenda około 0,07 mocy kluczowego; folia ma pokazywać gradient jasno–ciemno |
| folia czarna | brak źródła w kierunku lustrzanym | dodaj blendę albo zmień kąt kamery |
| tłoczenie jak żel albo kleks | za duża odległość bump, za małe rozmycie | około 0,2 mm, rozmycie około szerokość/450 |
| ciemny karton wychodzi szary | sheen i specular na softtouch | Sheen do 0,12, specular ×0,6; część szarości to prawda fizyczna przy bocznym świetle |
| nasycone kolory marki jaśnieją (Iris robi się lawendowy) | charakter AgX | przyciemnij kolor wejściowy albo użyj looku „Base Contrast” i porównaj z próbką |
| grafika rozciągnięta albo lustrzana | złe UV albo proporcje | UV 0..1, spód odbity, grafika w proporcjach nośnika |
| obiekt „lewituje” albo przenika podłoże | z = 0 policzone dla środka, nie dla spodu | spód na z = 0; sprawdź w detalu pod niskim kątem |
| obiekt po obrocie ląduje w innym miejscu | `transform_apply(location=True)` przeniósł punkt odniesienia do (0, 0, 0) | obracaj siatkę albo ustaw origin przed obrotem |
| ostry blat, nieostry znak | fokus na środku obiektu | fokus na znaku |
| jasna plama na ścianie w scenie wieczornej | pojedyncze jasne źródło w HDRI | obróć HDRI (`Mapping.Rotation`) albo zmień HDRI; sprawdź render z samym HDRI |
| druk za szybą rozmyty | odszumianie zlewa detal za przezroczystą taflą | szyba jako warstwa Coat na plakacie zamiast osobnej bryły |
| biały znak niewidoczny na białym marginesie naklejki | brak kontrastu | margines w kolorze albo folia holo |
| szum w szkle i płynie | mało próbek w transmisji | 12 odbić transmisji, 256 i więcej próbek albo dłuższy czas |

Czas zapisuj przy każdym pełnym renderze. Na serwerze współdzielonym podawaj też obciążenie,
bo czasy rosną nawet 3–4 razy.

## 8. Gotowa scena `mockup wizytowka` (BlenderProc), pomiar 02.10.2026

```bash przepis-bez-uruchomienia
# powód: wymaga programów inkscape i mockup, grafiki wizytówki klienta oraz sceny z zasobów serwera
inkscape wizytowka.svg -w 1700 -h 1100 --export-area-page -o front.png
magick front.png -fuzz 12% -fill white -opaque "#8BC34A" -fill black +opaque white maska.png
nice -n 19 ionice -c3 timeout 900 taskset -c 0-7 mockup wizytowka --front front.png --folia maska.png \
     --kolor-folii zloto --blat Concrete025 --probki 64 -o wiz-mockup.png
```

Proporcje 1700×1100 odpowiadają wizytówce 85:55. Maska folii powstaje z barwy akcentu znaku
(tu 4,3% pola karty). Wynik: 25,9 s przy 8 rdzeniach przez `taskset` (`mockup` nie przyjmuje
`-t`), 1600×1067, 1,6 MB.

**Problem jakości (do decyzji właściciela sceny).** Barwy wyblakłe: tło karty `#1E2A23`
(30, 42, 35) wyszło (93, 110, 101), jasny beton 233/255, złota folia matowa i blada. Przyczyna:
scena `/danaco-nexus/danaco-programs/assets/sceny-mockupow/sceny/wizytowka.py` ma stałe światło Area 900 W i
tło świata 0,35 bez parametru ekspozycji, więc dla ciemnych kart jest zbyt jasno. Do czasu
poprawki sceny dla ciemnych projektów buduj scenę własną według sekcji 1–6 (zasada „biel około
90%, nie 100%”) albo traktuj wynik jako szkic układu, nie jako wierny kolor.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/mockupy.md`
