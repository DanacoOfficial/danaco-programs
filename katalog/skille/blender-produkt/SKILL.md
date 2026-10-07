---
name: blender-produkt
description: "Blender 5.2 z 17 rozszerzeniami do renderu produktowego: rigi światła studyjnego (Light It Up), płaskorzeźba i tłoczenie z obrazu (Bas Relief), naklejki i etykiety (Decalit), materiały z ambientCG, kamera obrotowa, rigi kamer, kontrola modelu do druku 3D, formaty papieru i presety renderu. Sięgaj po ten skill zawsze, gdy zlecenie dotyczy packshotu produktu, zdjęcia do sklepu internetowego, wizualizacji opakowania, tła bez horyzontu, wiernego koloru marki, przezroczystego tła z cieniem, tłoczenia znaku, obrotowej prezentacji produktu albo sprawdzenia siatki przed drukiem 3D. Nie do logo lub napisu 3D w gotowej scenie (logo3d), nie do zwykłej sceny bez dodatków (blender), nie do makiety opakowania z grafiką klienta (mockup)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Blender: GPL-2.0-or-later; 17 rozszerzeń: GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie blender-produkt; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0008
  program: blender-produkt
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# blender-produkt — packshot i render produktowy w Blenderze 5.2

## 1. Do czego służy i kiedy go użyć

Polecenie `blender-produkt` uruchamia główny Blender serwera (5.2.1 LTS, ten sam plik, który obsługuje
skill `blender`) razem z repozytorium 17 rozszerzeń. Rozszerzenia leżą w katalogu wskazanym zmienną
`BLENDER_SYSTEM_EXTENSIONS` i są dostępne pod nazwą `bl_ext.system.<identyfikator>`. Render idzie wyłącznie
na CPU (silnik Cycles). Komunikat `CUEW initialization failed` w logu oznacza brak GPU i jest normalny.

Po `blender-produkt` sięgaj, gdy trzeba:

- zrobić packshot produktu: światło studyjne, tło bez horyzontu, wierny kolor marki;
- zapisać obraz z przezroczystym tłem i cieniem kontaktowym (do sklepu, na stronę);
- wytłoczyć znak lub zdjęcie jako płaskorzeźbę;
- zbudować obrotową prezentację produktu (turntable) do wideo;
- nałożyć naklejki i etykiety na siatkę, wczytać materiał PBR z ambientCG;
- sprawdzić, czy siatka nadaje się do druku 3D.

Wybór narzędzia w pokrewnych zadaniach:

| Zadanie | Narzędzie |
|---|---|
| packshot produktu, zdjęcie do sklepu, wizualizacja opakowania | `blender-produkt` i `scripts/scena-produkt.py` |
| logo lub napis 3D w gotowej scenie | `logo3d` |
| zwykła scena bez dodatków | `blender` |
| setki wariantów sceny lub dane syntetyczne z API Pythona | `blenderproc` (osobny Blender 4.2.1) |
| makieta opakowania z grafiką klienta | `mockup` albo `blenderproc` |
| spektralnie wierny materiał, porównania BRDF | `python-mitsuba` |
| podgląd GLB bez budowania sceny | `f3d` |
| szybki obrót modelu do WWW | `model-viewer-kadr` (skill `generatory-grafiki-web-marketingowej`) |

## 2. Uruchamianie i ścieżki

```bash
blender-produkt -b --factory-startup --python skrypt.py -- argumenty skryptu
blender-produkt -b --factory-startup --addons bl_ext.system.light_it_up,bl_ext.system.turntable_camera --python skrypt.py
```

- Zawsze `-b` (bez okna) i `--factory-startup` (czysty stan, bez ustawień z poprzednich sesji).
  Bez `--factory-startup` wyniki zależą od tego, co zostało po poprzednim uruchomieniu.
- Dodatki włączasz flagą `--addons bl_ext.system.<identyfikator>` albo w skrypcie wywołaniem
  `addon_utils.enable("bl_ext.system.<identyfikator>", default_set=True, persistent=False)`. Bez włączenia
  operatory dodatków nie istnieją.
- Ścieżka wyjścia musi być bezwzględna. Przy `sc.render.filepath = "wynik.png"` i braku otwartego pliku
  `.blend` render kończy się błędem `Render error (No such file or directory) cannot save`. Używaj
  `os.path.abspath(...)`; skrypt `scripts/scena-produkt.py` robi to sam.
- Skrypt pomocniczy paczki leży w `$SKILL_DIR/scripts/scena-produkt.py`; wywołujesz go przez
  `blender-produkt ... --python $SKILL_DIR/scripts/scena-produkt.py -- wynik.png opcje`.
- Render to ciężki proces. Na serwerze współdzielonym: `nice -n 19 ionice -c3 timeout 600`, w skrypcie
  `sc.render.threads_mode='FIXED'` i `sc.render.threads=8`, jeden render naraz.
- Agent zapisuje wyłącznie w katalogu roboczym; katalog rozszerzeń jest tylko do odczytu.

## 3. Skrypt scena-produkt.py — najważniejsze opcje

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| pierwszy argument | — | ścieżka pliku wynikowego PNG (zamieniana na bezwzględną) |
| `--model plik` | butelka-wzorzec | model klienta w formacie GLB, GLTF, OBJ albo STL |
| `--probki N` | 64 | liczba próbek Cycles |
| `--odszum 0/1` | 1 | odszumianie obrazu |
| `--widok` | Standard | transformacja widoku: `Standard`, `AgX`, `"Khronos PBR Neutral"` |
| `--ekspozycja EV` | −1 | ekspozycja widoku; przy `Standard` ujemna, żeby nie przepalać kolorów |
| `--tlo` | luk | `luk` — podłoga przechodząca łukiem w ścianę; `przezroczyste` — łapacz cieni i kanał alfa |
| `--rozdz px` | 1024 | bok kwadratowego kadru |
| `--ogniskowa mm` | 85 | ogniskowa kamery |
| `--odleglosc m` | 6.0 | odległość kamery od produktu |
| `--watki N` | 8 | liczba wątków renderu |
| `--klatki N` | 0 | przy N większym od 0 renderuje N klatek obrotu produktu o 360° do plików `WYJSCIE-0001.png`, `WYJSCIE-0002.png` itd. |

Skrypt wczytuje model (albo buduje butelkę w kolorze #E30613 z metalową nakrętką), skaluje go do 1,4 m
wysokości i sadza na podłodze, buduje tło, ustawia trzy światła powierzchniowe w proporcji 4:1 z kontrą,
kamerę 85 mm i renderuje. Na końcu drukuje wiersz `RENDER_S <sekundy> <ścieżka>`. Obiekt pusty o nazwie
`produkt` jest rodzicem modelu; skrypt obraca właśnie jego przy `--klatki`. Model w nieobsługiwanym formacie
albo plik bez siatki kończy skrypt komunikatem o błędzie (dozwolone: `.glb`, `.gltf`, `.obj`, `.stl`).

## 4. Przepisy

Przepisy uruchamiane tworzą dane same, w pustym katalogu. Przepisy z oznaczeniem „bez uruchomienia” wymagają
sieci, pliku klienta albo opierają się na ścieżce sprawdzonej tylko częściowo.

**Przepis 1. Packshot podglądowy (butelka-wzorzec, 512 px, 32 próbki)**

```bash przepis
blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena-produkt.py -- podglad.png --rozdz 512 --probki 32
test -s podglad.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Wersja dla modelu klienta i wyniku do sklepu (bez uruchomienia, bo wymaga pliku klienta):

```bash przepis-bez-uruchomienia
# powód: wymaga modelu produkt.glb dostarczonego przez klienta
nice -n 19 timeout 900 blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena-produkt.py -- packshot.png --model produkt.glb --rozdz 2000 --probki 192 --widok Standard --ekspozycja -1 --odleglosc 4.0
```

**Przepis 2. Przezroczyste tło z cieniem i białe tło do sklepu**

```bash przepis
blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena-produkt.py -- produkt_alfa.png --rozdz 512 --probki 32 --tlo przezroczyste --widok Standard
magick produkt_alfa.png -background white -flatten -alpha off produkt_biale.jpg
test -s produkt_biale.jpg && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Łapacz cieni (`is_shadow_catcher`) razem z `film_transparent` zapisuje cień jako półprzezroczystą czerń
w kanale alfa. Po spłaszczeniu na białym tle tło ma dokładnie #FFFFFF, czego wymaga wiele sklepów.

**Przepis 3. Rig światła z dodatku Light It Up zamiast własnego**

```bash przepis
cat > rig.py <<'KONIEC'
import bpy, addon_utils
addon_utils.enable("bl_ext.system.light_it_up", default_set=True, persistent=False)
przed = sum(1 for o in bpy.data.objects if o.type == 'LIGHT')
bpy.ops.mesh.primitive_cube_add()
bpy.context.view_layer.objects.active = bpy.context.object
bpy.ops.light_it_up.split_light()
po = sum(1 for o in bpy.data.objects if o.type == 'LIGHT')
print("dodane", po - przed)
KONIEC
blender-produkt -b --factory-startup --python rig.py
# oczekiwane: dodane 2
```

Operator `split_light` dodaje dwa światła portretowe i celuje w aktywny obiekt, dlatego obiekt musi być
aktywny przed wywołaniem.

**Przepis 4. Kontrola modelu do druku 3D (Print 3D Toolbox)**

```bash przepis
cat > druk.py <<'KONIEC'
import bpy, importlib, addon_utils
addon_utils.enable("bl_ext.system.print3d_toolbox", default_set=True, persistent=False)
bpy.ops.mesh.primitive_monkey_add()
bpy.context.view_layer.objects.active = bpy.context.object
bpy.ops.mesh.print3d_check_all()
rap = importlib.import_module("bl_ext.system.print3d_toolbox.report")
for poz in rap.get():
    print(poz.name, poz.value)
KONIEC
blender-produkt -b --factory-startup --python druk.py
# oczekiwane: Non-manifold Edges
```

Dla małpki Suzanne raport wskazał 42 krawędzie nierozmaitościowe, 52 przecięcia ścian i 3 powłoki, więc
model nie jest szczelny. Interpretacja wyniku: `references/scenariusze-pracy.md`.

**Przepis 5. Kontrola wymiarów wyniku**

```bash przepis
blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena-produkt.py -- kontrola.png --rozdz 512 --probki 16
magick identify -format "%wx%h\n" kontrola.png
# oczekiwane: 512x512
```

**Przepis 6. Materiał z ambientCG (CC0, wymaga sieci)**

```bash przepis-bez-uruchomienia
# powód: pobiera materiał z ambientcg.com, wymaga dostępu do sieci
cat > material.py <<'KONIEC'
import bpy, addon_utils
addon_utils.enable("bl_ext.system.ambientcg_material_importer", default_set=True, persistent=False)
sc = bpy.context.scene
sc.ambientcg_material_name = "Concrete025"
sc.ambientcg_resolution = "1K"
sc.ambientcg_format = "JPG"
bpy.ops.material.fetch_and_create()
assert "Concrete025" in bpy.data.materials
KONIEC
blender-produkt -b --factory-startup --python material.py
```

Operator `fetch_and_create` nie przyjmuje argumentów; czyta właściwości sceny. Wersja bez sieci:
lokalna kopia `zasoby/3d/ambientcg`.

**Przepis 7. Obrót produktu (turntable) do wideo**

```bash przepis
blender-produkt -b --factory-startup --python $SKILL_DIR/scripts/scena-produkt.py -- obrot.png --klatki 4 --rozdz 256 --probki 16
test -s obrot-0001.png && test -s obrot-0004.png && echo klatki-utworzone
# oczekiwane: klatki-utworzone
```

Skrypt ustawia obrót `produkt` o `360 × numer / N` stopni dla każdej klatki, więc cztery klatki to 0°, 90°,
180° i 270°, a klatka 360° nie jest dublowana. Dlaczego obraca się produkt, a nie kamerę, i jak złożyć klatki
w MP4: `references/scenariusze-pracy.md`.

**Przepis 8. Płaskorzeźba z logo (Bas Relief)**

```bash przepis-bez-uruchomienia
# powód: ścieżka sprawdzona tylko do poziomu włączenia dodatku; wymaga obrazu wejściowego klienta
blender-produkt -b --factory-startup --addons bl_ext.system.bas_relief --python relief.py
```

Kolejność operatorów: `basrelief.create_depth_map`, potem `basrelief.run_bas_relief`. Oświetlenie tłoczenia:
`references/scenariusze-pracy.md`.

## 5. Najważniejsze zasady jakości

- Kolor marki i zgodność z katalogiem: transformacja widoku `Standard`. AgX odbarwia nasycone kolory
  (żółty #FFD100 wychodzi jako #CBAD59). Pełne pomiary: `references/kolor-i-probki.md`.
- Podgląd: 16–32 próbki z odszumianiem. Wynik: 128–256 próbek z odszumianiem. Powyżej 256 zysk jest znikomy.
- Światło: klucz, wypełnienie (1/4 mocy klucza) i kontra. Źródła większe niż produkt dają miękkie cienie.
  Szczegóły: `references/swiatlo-tlo-kadr.md`.
- Tło bez horyzontu, ogniskowa 70–105 mm, produkt na około 85% wysokości kadru.
- Rig `light_it_up.split_light` to światło portretowe bez wypełnienia: dramatyczne, rzadko dobre do sklepu.

## 6. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| operatory dodatku nie istnieją | dodatek nie włączony | `--addons bl_ext.system.<id>` albo `addon_utils.enable` |
| render się nie zapisał | ścieżka względna | `os.path.abspath` |
| kolor marki wyblakły | widok AgX lub Filmic | `view_transform='Standard'` |
| płaska, jednolita plama koloru | przepalenie w `Standard` | mniejsza moc świateł, ekspozycja od −1 do −2 |
| linia na tle, ciemny pas u dołu | tło bez łuku, za mała podłoga | `--tlo luk`, podłoga poza kadrem |
| `export_render_as_dng` nie działa | czyta `context.space_data` edytora obrazu | w trybie `-b` zapisuj EXR lub PNG |
| `TypeError` przy operatorze | zgadnięta nazwa parametru | wywołaj bez argumentów, szukaj w źródle dodatku |
| `render.set_preset` odmawia | brak argumentu | podaj argument `preset` |

Pełna tabela objawów wyniku i sposób sprawdzania liczbami: `references/kontrola-jakosci.md`.
Opis każdego z 17 dodatków i ich wywołań: `references/dodatki.md`.

## 7. Weryfikacja wyniku

Po renderze sprawdź wymiary (`magick identify`), obecność kanału alfa przy tle przezroczystym, odsetek
przepaleń na produkcie, kolor narożników tła, wypełnienie kadru i szum. Gotowe polecenia i progi
akceptacji są w `references/kontrola-jakosci.md`. Bez nich nie uznawaj packshotu za gotowy: wyblakły kolor
marki i przepalona płaszczyzna nie są widoczne w miniaturze, a klient zauważa je od razu.

## 8. Łączenie z innymi programami

- Modele: `zasoby/3d/gltf-sample-assets`, `polyhaven`, `kenney`. Do renderu podawaj model nieskompresowany
  (oryginał, nie wersję po `gltf-transform optimize`): kompresja siatki i tekstur służy przesyłowi w WWW,
  w renderze obniża jakość.
- Materiały: `zasoby/3d/ambientcg` lokalnie albo dodatek ambientCG przez sieć. HDRI: katalog
  `zasoby/media/blender/polyhaven-hdri-pelne`, studyjne pliki `*photostudio*`.
- Po renderze: `oxipng` i `magick` (kompresja, białe tło, kadr), `ssimulacra2` i skill `jakosc-obrazu-metryki`
  (ocena), `ffmpeg9` (turntable do MP4 lub WebM).
- Kolor marki: wartości z `tokeny-projektowe` albo brand.yml; konwersja sRGB do liniowego opisana w
  `references/kolor-i-probki.md`.
- Druk 3D: `blender-produkt` (kontrola siatki) a dalej `python-3d`, `freecad`, `openscad`.

## 9. Licencja programu

17 rozszerzeń: GPL-3.0-or-later. Blender: GPL-2.0-or-later. Licencje dotyczą kodu, nie renderów: obrazy
wyrenderowane przez `blender-produkt` są wolne od zobowiązań GPL. ambientCG i Poly Haven: CC0. Modele z
`gltf-sample-assets` mają licencje per model; CC-BY 4.0 wymaga podpisu autora, więc przed użyciem w
materiale klienta sprawdź plik `README` lub `LICENSE` modelu. Modele i logo klienta pozostają jego własnością.

## 10. Pliki paczki

- `scripts/scena-produkt.py` — skrypt sceny packshotu; użyj go do każdego renderu produktu zamiast pisać scenę od zera.
- `references/swiatlo-tlo-kadr.md` — sięgnij, gdy ustawiasz światło, tło, ogniskową i wypełnienie kadru albo oceniasz odblaski.
- `references/kolor-i-probki.md` — sięgnij, gdy wybierasz widok kolorów, strojenie ekspozycji, liczbę próbek i odszumianie.
- `references/dodatki.md` — sięgnij, gdy potrzebujesz operatora konkretnego z 17 dodatków albo diagnozujesz błąd dodatku.
- `references/scenariusze-pracy.md` — sięgnij przy obrocie produktu, płaskorzeźbie, materiałach ambientCG i kontroli do druku 3D.
- `references/kontrola-jakosci.md` — sięgnij po renderze: polecenia pomiarowe, progi akceptacji i tabela typowych błędów wyniku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `SKILL.md`
