---
name: blender-produkt
description: "Blender 5.2 z 17 rozszerzeniami do renderu produktowego, uruchamiany poleceniem blender-produkt: packshot produktu na tle bez horyzontu (trzy światła powierzchniowe, kamera 85 mm), przezroczyste tło z cieniem, wierny kolor marki, obrót produktu (turntable), płaskorzeźba i tłoczenie znaku, naklejki i etykiety, materiały z ambientCG, rigi światła i kamery, kontrola modelu do druku 3D. Obowiązkowo sięgnij po ten skill przy zleceniu zdjęcia produktowego, wizualizacji opakowania, packshotu do sklepu, tłoczenia logo ze zdjęcia lub renderu z dodatkami Blendera. Do loga lub napisu 3D w gotowej scenie służy logo3d, do zwykłej sceny bez dodatków blender."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blender-produkt: Blender GPL-2.0-or-later, 17 rozszerzeń GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie blender-produkt; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0008
  program: blender-produkt
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "Blender 5.2 + 17 dodatków"
---

# blender-produkt — packshot i render produktowy w Blenderze 5.2

## 1. Do czego służy

`blender-produkt` to główny Blender serwera (5.2.1 LTS, ten sam plik co program `blender`) uruchomiony
z repozytorium 17 rozszerzeń. Rozszerzenia ładuje zmienna
`BLENDER_SYSTEM_EXTENSIONS=/danaco-nexus/danaco-programs/3d/blender-dodatki/program/extensions`, więc polecenie
`blender-produkt` widzi je od razu, a zwykłe polecenie `blender` zostaje czystą instalacją.

Typowe zlecenia dla `blender-produkt`:

- packshot produktu do sklepu, katalogu albo strony: światło studyjne, tło bez horyzontu;
- wizualizacja opakowania i zdjęcie butelki, puszki, pudełka z kolorem marki wiernym do tokenów klienta;
- przezroczyste tło z cieniem kontaktowym, gotowe do położenia na białym tle sklepu;
- obrót produktu o 360° (turntable) do wideo lub animacji WWW;
- tłoczenie znaku i płaskorzeźba ze zdjęcia lub logo (dodatek Bas Relief);
- naklejki i etykiety na siatce (Decalit), materiały PBR z ambientCG;
- kontrola szczelności modelu do druku 3D (3D Print Toolbox).

Render idzie wyłącznie na CPU (silnik Cycles). Komunikat `CUEW initialization failed` w logu oznacza brak
GPU i jest normalny.

## 2. Kiedy ten program, a kiedy inny

| Zadanie | Narzędzie |
|---|---|
| packshot produktu, zdjęcie do sklepu, wizualizacja opakowania | ten skill, `scripts/scena_produkt.py` |
| zwykła scena Blendera bez dodatków | `blender` |
| logo lub napis 3D w gotowej scenie | `logo3d` |
| setki wariantów sceny i dane syntetyczne z API Pythona | `blenderproc` (osobny Blender 4.2.1) |
| makieta opakowania z grafiką klienta | `mockup` lub `blenderproc` |
| spektralnie wierny materiał, porównania BRDF | `python-mitsuba` |
| podgląd pliku GLB bez budowania sceny | `f3d` |
| szybki obrót modelu do strony WWW | `model-viewer-kadr` (skill `generatory-grafiki-web-marketingowej`) |
| kontrola jakości obrazu po renderze | `ssimulacra2`, skill `jakosc-obrazu-metryki` |
| składanie klatek obrotu w wideo | `ffmpeg9` |

Zasada wyboru: gdy zadanie wymaga któregokolwiek z 17 rozszerzeń (rig światła, naklejki, płaskorzeźba,
ambientCG, kamera obrotowa, kontrola do druku), użyj `blender-produkt`. Gdy wystarcza sam Blender, użyj
`blender`, bo ładowanie dodatków niczego wtedy nie daje.

## 3. Ścieżki i zmienne

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/blender-produkt` |
| katalog paczki skilla | `/danaco-nexus/danaco-programs/katalog/skille/blender-produkt` |
| skrypt packshotu | `$SKILL_DIR/scripts/scena_produkt.py` |
| skrypt obrotu | `$SKILL_DIR/scripts/obrot_produktu.py` |
| rozszerzenia | `/danaco-nexus/danaco-programs/3d/blender-dodatki/program/extensions/system/<id>` |
| identyfikator dodatku w Pythonie | `bl_ext.system.<id>` |
| konfiguracja dodatku BAM | `~/.config/blender/5.2/config/BAM/presets` |

Poza testem paczki ustaw zmienną jednym poleceniem:

```bash
SKILL_DIR=/danaco-nexus/danaco-programs/katalog/skille/blender-produkt
```

Wersja programu według rejestru: Blender 5.2 + 17 dodatków. Agent zapisuje wyłącznie w katalogu roboczym
lub projekcie, bo katalog rozszerzeń i katalog programu są tylko do odczytu.

## 4. Uruchamianie

Podstawowa forma:

```bash
blender-produkt -b --factory-startup --python skrypt.py -- [argumenty skryptu]
blender-produkt -b --factory-startup --addons bl_ext.system.light_it_up,bl_ext.system.turntable_camera --python skrypt.py
```

Znaczenie opcji:

| Opcja | Znaczenie |
|---|---|
| `-b` | tryb bez okna; zawsze go podawaj |
| `--factory-startup` | czysty stan, bez ustawień z poprzednich sesji; wynik jest powtarzalny |
| `--python skrypt.py` | wykonuje skrypt po załadowaniu Blendera |
| `--addons lista` | włącza dodatki z listy, rozdzielone przecinkami, każdy w postaci `bl_ext.system.<id>` |
| `--` | koniec opcji Blendera; wszystko za nim trafia do skryptu w `sys.argv` |

Dodatki włączysz też w skrypcie:

```python
addon_utils.enable("bl_ext.system.<id>", default_set=True, persistent=False)
```

Cztery reguły, które oszczędzają prób:

1. **Ścieżka wyjścia musi być bezwzględna.** `scene.render.filepath = "wynik.png"` bez otwartego pliku
   `.blend` kończy się błędem `Render error (No such file or directory) cannot save` (sprawdzone
   2 października 2026). Używaj `os.path.abspath(...)`.
2. **Render to ciężki proces.** Uruchamiaj go przez `nice -n 19 ionice -c3 timeout 600 …`, ustaw
   `scene.render.threads_mode = 'FIXED'` i `scene.render.threads = 8`. Na serwerze współdzielonym
   renderuj jeden obraz naraz.
3. **Nie zgaduj parametrów operatorów dodatków.** Wywołaj operator bez argumentów, a przy błędzie
   szukaj w źródle dodatku (opis w `references/dodatki-operatory.md`).
4. **Zawsze `--factory-startup`.** Bez niego do sceny mogą trafić ustawienia i dodatki z poprzedniej
   sesji, a wynik przestaje być powtarzalny.

## 5. Skrypt packshotu: scripts/scena_produkt.py

Skrypt buduje całą scenę i renderuje obraz. Wywołanie:

```bash
blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena_produkt.py -- WYJSCIE.png [opcje]
```

Pierwszy argument za `--` to ścieżka wyjściowego PNG (względna zostanie zamieniona na bezwzględną).
Pozostałe opcje:

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `--model plik` | butelka-wzorzec | model klienta: `.glb`, `.gltf`, `.obj` albo `.stl` |
| `--probki N` | 64 | liczba próbek Cycles |
| `--odszum 0 lub 1` | 1 | odszumianie włączone albo wyłączone |
| `--widok nazwa` | `Standard` | transformacja widoku: `Standard`, `AgX`, `"Khronos PBR Neutral"` |
| `--ekspozycja EV` | 0.0 | ekspozycja widoku w EV; ujemna zmniejsza przepalenia |
| `--tlo luk lub przezroczyste` | `luk` | tło z łukiem albo przezroczyste z łapaczem cieni |
| `--rozdz px` | 1024 | bok kwadratowego kadru w pikselach |
| `--ogniskowa mm` | 85 | ogniskowa kamery |
| `--odleglosc m` | 6.0 | odległość kamery od produktu w metrach |
| `--watki N` | 8 | liczba wątków CPU |

Co skrypt robi, po kolei:

1. Usuwa wszystkie obiekty ze sceny startowej.
2. Gdy podano `--model`: importuje plik, zbiera siatki, wiąże je z pustym obiektem `produkt`, skaluje
   całość do wysokości 1,4 m i stawia na podłodze.
3. Gdy nie podano `--model`: buduje butelkę-wzorzec, czyli walec w kolorze #E30613 z chropowatością
   0,25 i metalową nakrętkę z chropowatością 0,3. Obie części są dziećmi obiektu `produkt`.
4. Buduje tło: łuk (`--tlo luk`) albo łapacz cieni z przezroczystą folią (`--tlo przezroczyste`).
5. Dodaje trzy światła powierzchniowe (klucz 400 W, wypełnienie 100 W, kontra 300 W) wycelowane w punkt
   na wysokości 0,7 m.
6. Dodaje kamerę o zadanej ogniskowej i odległości, śledzącą ten sam punkt.
7. Ustawia Cycles na CPU, próbki, odszumianie, wątki, rozdzielczość, widok i ekspozycję.
8. Renderuje do pliku i drukuje wiersz `RENDER_S <sekundy> <ścieżka>`.

Szczegóły geometrii i mocy świateł: `references/swiatlo-tlo-kadr.md`.

Skala 1,4 m dotyczy modelu klienta. Pusty obiekt `produkt` jest rodzicem wszystkich siatek, więc jego
obrót, przesunięcie i skala działają na cały produkt naraz. Dlatego obrót do wideo animuje właśnie
`produkt`.

## 6. Dodatki — wybór według zadania

Pełna tabela operatorów i sprawdzonych wywołań: `references/dodatki-operatory.md`. Tutaj wybór według celu.

| Cel | Dodatek |
|---|---|
| światło portretowe, szybko | `light_it_up` |
| zestawy świateł studyjnych | `Quick_Studio_Light`, `rolllux` |
| kamera na wózku lub żurawiu | `add_camera_rigs` |
| prowadnice proporcji kadru | `camera_aspect_ratio_guides` |
| kamera obrotowa przez panel | `turntable_camera` |
| materiał PBR z internetu (CC0) | `ambientcg_material_importer` |
| płaskorzeźba z obrazu | `bas_relief` |
| naklejki i etykiety na siatce | `BAM_Decalit` |
| materiał z kompletu tekstur | `BAM` |
| kontrola do druku 3D | `print3d_toolbox` |
| papier i presety wydruku | `add_std_paper_size`, `printing_helper` |
| presety renderu | `k_tools_render_preset_manager` |
| symetryzacja siatki i drobne narzędzia | `amaranth` |
| DNG z renderu | `export_render_as_dng` (nie działa w trybie `-b`) |
| MP4 z `moov` na początku | `BL_FastStart` (preferencja, nie operator) |

Stan po naprawie z 2 października 2026: wszystkie 17 włącza się bez błędu.

## 7. Scenariusze pracy

### 7.1. Packshot do sklepu

1. Przygotuj model klienta bez kompresji (oryginał, nie wersja po `gltf-transform optimize`).
2. Zrób podgląd: 512 px, 32 próbki, widok `Standard` (przepis 1).
3. Sprawdź wypełnienie kadru, przepalenia i kolor tła według `references/kontrola-jakosci.md`.
4. Popraw odległość kamery wzorem ze `references/swiatlo-tlo-kadr.md`, a ekspozycję według przepaleń.
5. Wyrenderuj wynik: 2000 px, 128–256 próbek, odszumianie włączone (przepis 2).
6. Oceń szum miarą SSIMULACRA2 na gładkim wycinku.

### 7.2. Packshot na białym tle

1. Wyrenderuj z `--tlo przezroczyste` i widokiem `Standard`.
2. Połóż obraz na białym tle poleceniem `magick … -background white -flatten -alpha off`.
3. Sprawdź, że narożnik ma dokładnie `FFFFFF` (przepis 3).

Białe tło `#FFFFFF` jest wymogiem wielu sklepów. Szare tło z łukiem po konwersji nie daje takiej białej
wartości, więc nie zastępuje tej metody.

### 7.3. Kolor marki

1. Wartości sRGB marki weź z tokenów projektowych klienta.
2. Do materiałów wpisz je w przestrzeni liniowej (wzór w `references/kolor-marki-i-probki.md`).
3. Użyj widoku `Standard`, nie `AgX`.
4. Zmniejsz moc świateł albo ustaw `--ekspozycja -1`, gdy piksele się przepalają.

### 7.4. Obrót produktu do wideo

1. Zbuduj scenę skryptem `scena_produkt.py` i animuj obrót obiektu `produkt` (przepis 5).
2. Najpierw podgląd przy 8–16 próbkach, bo koszt to liczba klatek razy czas jednej klatki.
3. Złóż klatki w wideo poleceniem `ffmpeg9` (wywołanie w `references/kontrola-jakosci.md`).

### 7.5. Tłoczenie znaku

1. Włącz `bas_relief`, wywołaj `basrelief.create_depth_map`, potem `basrelief.run_bas_relief`.
2. Oświetl relief jednym źródłem nisko nad powierzchnią, pod kątem 10–20°.
3. Wynik oceń na zbliżeniu; przy świetle frontalnym relief jest niewidoczny.

### 7.6. Kontrola modelu do druku 3D

1. Włącz `print3d_toolbox`, ustaw aktywny obiekt i wywołaj `print3d_check_all` (przepis 7).
2. Odczytaj raport przez moduł `bl_ext.system.print3d_toolbox.report`.
3. Do druku wymagane jest 0 krawędzi nierozmaitościowych i 0 przecięć.

## 8. Przepisy

Wszystkie przepisy uruchamiane działają w pustym katalogu i same tworzą dane wejściowe. Zmienna
`SKILL_DIR` wskazuje katalog paczki.

### Przepis 1. Podgląd packshotu z butelką-wzorcem

Sprawdzone 2 października 2026: 3,2 s przy 512 px.

```bash przepis
nice -n 19 timeout 300 blender-produkt -b --factory-startup \
  --python "$SKILL_DIR/scripts/scena_produkt.py" -- podglad.png --rozdz 512 --probki 32
test -s podglad.png && echo plik-utworzony
magick identify podglad.png
# opcja-spoza-pomocy: --rozdz — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --probki — opcja skryptu scena_produkt.py
# oczekiwane: plik-utworzony
# oczekiwane: 512x512
# limit: 300
```

### Przepis 2. Packshot z modelu klienta do sklepu

Skrypt przyjmuje model w formacie `.glb`, `.gltf`, `.obj` albo `.stl`. Przykładowy model testowy
(WaterBottle) leży w zasobach serwera, w zbiorze `gltf-sample-assets`.

```bash przepis-bez-uruchomienia
# powód: wymaga modelu klienta produkt.glb, którego paczka nie zawiera
# opcja-spoza-pomocy: --rozdz — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --probki — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --widok — opcja skryptu scena_produkt.py
nice -n 19 timeout 900 blender-produkt -b --factory-startup \
  --python "$SKILL_DIR/scripts/scena_produkt.py" -- packshot.png \
  --model produkt.glb --rozdz 2000 --probki 192 --widok Standard --ekspozycja -1 --odleglosc 4.0
```

Wartość `--odleglosc 4.0` wynika ze wzoru na wypełnienie kadru (`references/swiatlo-tlo-kadr.md`), a
`--ekspozycja -1` kompensuje brak miękkiego zjazdu świateł w widoku `Standard`.

### Przepis 3. Przezroczyste tło z cieniem i białe tło sklepu

Łapacz cieni (`is_shadow_catcher`) z włączonym `film_transparent` zapisuje cień jako półprzezroczystą
czerń w kanale alfa. Na białym tle narożnik ma dokładnie `FFFFFF`.

```bash przepis
blender-produkt -b --factory-startup --python "$SKILL_DIR/scripts/scena_produkt.py" -- \
  produkt_alfa.png --tlo przezroczyste --widok Standard --rozdz 512 --probki 32
magick produkt_alfa.png -background white -flatten -alpha off produkt_biale.png
magick produkt_biale.png -format "%[hex:p{10,10}]\n" info:
magick produkt_alfa.png -alpha extract -threshold 50% -trim -format "wypelnienie=%[fx:h/page.height*100]%%\n" info:
# opcja-spoza-pomocy: --tlo — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --widok — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --rozdz — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --probki — opcja skryptu scena_produkt.py
# oczekiwane: FFFFFF
# oczekiwane: wypelnienie=
# limit: 300
```

### Przepis 4. Rig światła z dodatku zamiast własnego

Ten przepis włącza dodatek flagą `--addons`, tak jak w przykładzie wywołania z rejestru, i buduje rig
`split_light` na aktywnym obiekcie.

```bash przepis
cat > rig.py <<'PYEOF'
import bpy
for obiekt in list(bpy.data.objects):
    bpy.data.objects.remove(obiekt)
bpy.ops.mesh.primitive_cube_add()
bpy.context.view_layer.objects.active = bpy.context.object
bpy.ops.light_it_up.split_light()
swiatla = [o for o in bpy.data.objects if o.type == 'LIGHT']
print("SWIATEL", len(swiatla))
PYEOF
blender-produkt -b --factory-startup --addons bl_ext.system.light_it_up --python rig.py
# oczekiwane: SWIATEL 2
```

### Przepis 5. Obrót produktu o 360° (klatki)

Skrypt `obrot_produktu.py` obraca obiekt `produkt`, a nie kamerę. Interpolacja liniowa daje stałą
prędkość. Klatka 360° nie jest renderowana, więc pętla nie dubluje pierwszej klatki. Test renderuje
cztery klatki w rozdzielczości 256 px (sprawdzone 2 października 2026: 1,2 s).

```bash przepis
export SKILL_DIR
OBROT_KLATKI=4 blender-produkt -b --factory-startup \
  --python "$SKILL_DIR/scripts/obrot_produktu.py" -- scena.png --rozdz 256 --probki 8
find klatki -name 'k_*.png' | wc -l
# opcja-spoza-pomocy: --rozdz — opcja skryptu scena_produkt.py
# opcja-spoza-pomocy: --probki — opcja skryptu scena_produkt.py
# oczekiwane: 4
# limit: 300
```

Pełny obrót do wideo: `OBROT_KLATKI=120` daje 4 s przy 30 klatkach na sekundę. Składanie klatek:

```bash
ffmpeg9 -framerate 30 -i klatki/k_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 obrot.mp4
```

### Przepis 6. Materiał z ambientCG

```bash przepis-bez-uruchomienia
# powód: wymaga sieci (pobranie z ambientcg.com)
cat > materialy.py <<'PYEOF'
import bpy, addon_utils
addon_utils.enable("bl_ext.system.ambientcg_material_importer", default_set=True, persistent=False)
sc = bpy.context.scene
sc.ambientcg_material_name = "Concrete025"
sc.ambientcg_resolution = "1K"
sc.ambientcg_format = "JPG"
bpy.ops.material.fetch_and_create()
assert "Concrete025" in bpy.data.materials
PYEOF
blender-produkt -b --factory-startup --python materialy.py
```

Operator nie przyjmuje argumentów i czyta trzy właściwości sceny. Pobranie trwało 1,7 s.

### Przepis 7. Kontrola modelu do druku 3D

Małpka Suzanne nie jest szczelna, więc raport pokazuje krawędzie nierozmaitościowe.

```bash przepis
cat > druk.py <<'PYEOF'
import bpy, addon_utils, importlib
addon_utils.enable("bl_ext.system.print3d_toolbox", default_set=True, persistent=False)
bpy.ops.mesh.primitive_monkey_add()
obiekt = bpy.context.object
bpy.context.view_layer.objects.active = obiekt
bpy.ops.mesh.print3d_check_all()
raport = importlib.import_module("bl_ext.system.print3d_toolbox.report")
for pozycja in raport.get():
    print(pozycja.name, pozycja.value)
PYEOF
blender-produkt -b --factory-startup --python druk.py
# oczekiwane: Non-manifold Edges 42
```

### Przepis 8. Składnia skryptów paczki

Przepis nie uruchamia Blendera. Sprawdza, że oba skrypty paczki są poprawnym kodem Pythona.

```bash przepis
python3 -c "import ast,sys
for sciezka in sys.argv[1:]:
    ast.parse(open(sciezka, encoding='utf-8').read())
print('skladnia-ok')" "$SKILL_DIR/scripts/scena_produkt.py" "$SKILL_DIR/scripts/obrot_produktu.py"
# oczekiwane: skladnia-ok
```

### Przepis 9. Polecenie jest zainstalowane

```bash przepis
test -x /danaco-nexus/danaco-programs/bin/blender-produkt && echo polecenie-jest
# oczekiwane: polecenie-jest
```

## 9. Jakość wyniku — skrót

Pełne polecenia pomiaru, progi i tabela błędów: `references/kontrola-jakosci.md`. Najważniejsze progi:

- przepalone piksele na produkcie, poza odblaskami: do 2% powierzchni;
- wypełnienie kadru: 80–90% wysokości, produkt wyśrodkowany;
- ΔE koloru marki w widoku `Standard`: do 2;
- brak widocznej linii horyzontu i obecny cień kontaktowy;
- SSIMULACRA2 po odszumianiu: co najmniej 88.

## 10. Najczęstsze pułapki

1. **Kolor marki wyblakły.** Domyślny widok w Blenderze 5.x to AgX, który odbarwia nasycone kolory
   (żółty #FFD100 wychodzi oliwkowy). Dla koloru marki ustaw widok `Standard`.
2. **Płaska, przepalona plama po zmianie na `Standard`.** Ten widok nie ma miękkiego zjazdu świateł.
   Zmniejsz moc świateł albo ustaw ekspozycję −1.
3. **Render się nie zapisuje.** Ścieżka względna bez pliku `.blend`; użyj `os.path.abspath`.
4. **Ciemny pas albo linia na tle.** Brak łuku między podłogą a ścianą; użyj `--tlo luk`.
5. **Akwarelowe plamy na plastiku.** Odszumianie przy zbyt małej liczbie próbek; ustaw co najmniej 128.
6. **PSNR wygląda dobrze, a obraz jest plamisty.** Oceniaj SSIMULACRA2, nie PSNR.
7. **Operator dodatku zwraca `TypeError`.** Nie podawaj argumentów, których nie ma w źródle dodatku.
8. **Dodatek „nie istnieje” w skrypcie.** Nie włączono go flagą `--addons` ani `addon_utils.enable`.
9. **`export_render_as_dng` w trybie `-b`.** Dodatek czyta edytor obrazu, którego nie ma; zapisuj EXR lub PNG.
10. **W Blenderze 5 nie istnieje `action.fcurves`.** Akcje są warstwowe. Interpolację ustaw preferencją
    `keyframe_new_interpolation_type = "LINEAR"` przed wstawieniem kluczy, jak w `obrot_produktu.py`.
11. **Obrót kamery zamiast produktu.** Kamera jako dziecko obracanego obiektu dała w próbie klatki z tyłu
    tła z łukiem: ciemną ścianę i odwrócone światło. Obracaj `produkt`.
12. **Model po kompresji.** Kompresja siatki i tekstur służy przesyłowi w WWW; w renderze obniża jakość.
13. **Czarny metal.** Brak otoczenia do odbicia; dodaj HDRI świata albo duże jasne płaszczyzny.
14. **Zbyt wolny render.** Czas rośnie liniowo z próbkami i z liczbą pikseli; podgląd rób przy 16–32
    próbkach i 512 px.
15. **Pełne rozdzielczości dla podglądu.** Render 2048 × 2048 trwa 16 razy dłużej niż 512 × 512.

## 11. Weryfikacja wyniku

Po każdym renderze wykonaj w tej kolejności:

1. `magick identify wynik.png` — wymiary i obecność kanału alfa zgodne ze zleceniem.
2. Pomiar przepaleń na wycinku z produktem.
3. Pomiar kolorów narożników tła: biały `FFFFFF` dla sklepu albo równy szary bez winiety.
4. Pomiar wypełnienia kadru na renderze z tłem przezroczystym.
5. Porównanie szumu `ssimulacra2` z renderem o czterokrotnie większej liczbie próbek, na gładkim wycinku.
6. Oględziny: cień kontaktowy, brak linii horyzontu, odblaski jako długie czyste pasy.

Przed oddaniem skryptu klientowi uruchom przepis 8, który sprawdza składnię skryptów paczki.

## 12. Łączenie z innymi programami serwera

- Modele: zbiory `gltf-sample-assets`, `polyhaven` i `kenney` w zasobach serwera.
- Materiały: `ambientcg` lokalnie albo dodatek ambientCG przez sieć.
- HDRI: studyjne pliki `*photostudio*` w zbiorze Poly Haven.
- Po renderze: `oxipng` i `magick` (kompresja, białe tło, kadr), `ssimulacra2` (szum), `ffmpeg9` (wideo).
- Druk 3D: po kontroli `print3d_toolbox` modele naprawiaj w `python-3d`, `freecad` albo `openscad`.

## 13. Licencja programu

- Blender: GPL-2.0-or-later.
- 17 rozszerzeń: GPL-3.0-or-later.
- Licencja GPL dotyczy kodu, nie renderów: obrazy wynikowe są wolne od zobowiązań GPL.
- ambientCG i Poly Haven: CC0.
- Modele z `gltf-sample-assets` mają licencje per model. Licencja CC-BY 4.0 wymaga podpisu autora, więc
  przed użyciem w materiale klienta przeczytaj `README` albo `LICENSE` modelu.
- Modele i logo klienta pozostają własnością klienta.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/swiatlo-tlo-kadr.md](references/swiatlo-tlo-kadr.md) | gdy budujesz własną scenę albo trzeba dobrać światło, tło, ogniskowę i wypełnienie kadru |
| [references/kolor-marki-i-probki.md](references/kolor-marki-i-probki.md) | gdy kolor marki odbiega od wzorca albo trzeba dobrać liczbę próbek i odszumianie |
| [references/dodatki-operatory.md](references/dodatki-operatory.md) | gdy zadanie wymaga konkretnego dodatku albo jego operator zwraca błąd |
| [references/kontrola-jakosci.md](references/kontrola-jakosci.md) | po renderze: pomiary, progi akceptacji i tabela typowych błędów |
| [scripts/scena_produkt.py](scripts/scena_produkt.py) | do wyrenderowania packshotu z modelu klienta lub butelki-wzorca |
| [scripts/obrot_produktu.py](scripts/obrot_produktu.py) | do wyrenderowania klatek obrotu produktu o 360° |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `SKILL.md`
