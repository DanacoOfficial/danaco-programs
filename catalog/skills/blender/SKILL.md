---
name: blender
description: "Blender 5.2.1 LTS bez okna na serwerze: sceny i rendery na poziomie studyjnym z Pythona bpy. Wizualizacja produktu i opakowania (puszka, butelka, pudełko, model glb), mockup identyfikacji, logo 3D z SVG, światło trójpunktowe, twarde i okno z HDRI, materiały PBR z tekstur ambientCG, kamera z ogniskową i głębią ostrości, Cycles na CPU z odszumianiem OIDN i budżetem próbek mierzonym czasem i błędem, obrót produktu 360° do MP4 i WebM, konwersja i eksport glTF, GLB, STL, OBJ. Pętla pracy: koncepcja ujęcia, kilka wariantów w małej rozdzielczości, obejrzenie każdego renderu i pomiar, wybór, finał. Sięgaj po ten skill zawsze, gdy zlecenie dotyczy renderu 3D, zdjęcia produktu z modelu, mockupu, turntable, sceny budowanej kodem albo pytania, ile potrwa render, nawet bez słowa Blender. Model ze zdjęcia to hunyuan3d i sf3d, sam bpy to python-bpy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0006
  program: blender
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# Blender

## Do czego służy i kiedy go użyć

Polecenie `blender` na serwerze danaco-nexus to Blender 5.2.1 LTS uruchamiany bez okna (`-b`).
Jest silnikiem powtarzalnego renderu sterowanego z kodu: sceny, materiały, światła i animacje
powstają z pliku `.blend` albo ze skryptu Pythona (`-P`), a wynik trafia do PNG, wideo lub pliku
modelu (glTF, GLB, STL, OBJ). Nadaje się do:

- zdjęć produktów z modelu 3D bez sesji fotograficznej (packshot, tło przezroczyste z cieniem),
- obrotu 360° produktu do MP4 i WebM,
- mockupów identyfikacji wizualnej (wizytówka, papier firmowy, kubek, szyld),
- scen parametrycznych budowanych kodem i animacji klatka po klatce,
- konwersji i eksportu modeli: import glTF, OBJ, STL, PLY, FBX, eksport glTF, GLB, STL, OBJ.

Kiedy sięgnąć po inny program serwera:

- szybki podgląd modelu bez sceny i świateł: `f3d`,
- fotorealistyczne szkło i metale referencyjnie: `python-mitsuba` lub `pbrt`,
- logo jako bryła 3D z dopracowanym studiem pod metal: `logo3d` (proste logo z SVG w scenie z ideą robi
  `scripts/ujecie.py --bryla logo`),
- model 3D ze zdjęcia lub opisu, zanim trafi do sceny: `hunyuan3d`, `sf3d`; skrypty siatek w czystym Pythonie: `python-3d`,
- odchudzenie i kompresja glTF dla strony: `gltf-transform`, `gltfpack`,
- sam moduł `bpy` w zwykłym Pythonie: `python-bpy`,
- dodatki do renderu produktów: `blender-produkt`, sceny biblioteczne mockupów: `blenderproc`,
- grafika 2D, arkusze porównawcze i kadrowanie renderu: `magick`, `inkscape`; wideo z klatek PNG: `ffmpeg`.

Polecenia `blender-launcher`, `blender-system-info.sh` i `blender-thumbnailer` w `bin/` pochodzą
z paczki Blendera i nie są potrzebne do pracy bez okna; render i skrypty idą przez `blender`.

## Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender` | `/danaco-nexus/danaco-programs/bin/blender` |
| program | `/danaco-nexus/danaco-programs/3d/blender/program/blender` |
| Python Blendera | `/danaco-nexus/danaco-programs/3d/blender/program/5.2/python/bin/python3.13` |
| HDRI do odbić (997 plików 2k) | `/danaco-nexus/danaco-programs/assets/media/blender/polyhaven-hdri-pelne/<nazwa>_2k.hdr` |
| modele przykładowe | `/danaco-nexus/danaco-programs/assets/3d/` (gltf-sample-assets, Kenney) |
| tekstury PBR | `/danaco-nexus/danaco-programs/assets/3d/ambientcg/`, katalog `polyhaven/tekstury/` |

Program nie zapisuje niczego w katalogu programów. Katalog domowy konta jest zamknięty do zapisu,
dlatego pliki konfiguracyjne i pamięć podręczną Blendera przenosi na pamięć konta skrypt
`$SKILL_DIR/scripts/b8.sh` (zmienne `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES`).

## Najważniejsze opcje wiersza poleceń

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny, bez niego scena domyślna |
| `-P skrypt.py`, `--python-expr "…"` | Python po wczytaniu sceny; argumenty skryptu po `--` |
| `-E CYCLES`, `-E BLENDER_EEVEE`, `-E BLENDER_WORKBENCH` | silnik renderu |
| `-o WZÓR` (`####` = numer klatki), `-F PNG`, `-f N`, `-a`, `-s`, `-e` | wyjście, format, pojedyncza klatka, animacja, zakres |
| `-t N` | liczba wątków; bez niej Cycles bierze wszystkie wątki serwera |
| `--factory-startup`, `-noaudio` | powtarzalność, bez urządzenia dźwiękowego |
| `--python-exit-code 1` | błąd w skrypcie kończy `blender` kodem różnym od zera |
| `-- --cycles-device CPU` | wskazanie CPU dla Cycles; bez tego render szuka GPU |

Pełna tabela opcji, sprawdzone fakty o silnikach i operatorach API 5.x:
`references/cli-and-api-basics.md`.

## Model mentalny

1. **Skala rzeczywista w metrach.** Od niej zależą głębia ostrości, miękkość cieni i odbicia.
2. **Światło opisuje kształt, HDRI daje odbicia, tło nie konkuruje.** Klucz z boku i z góry,
   wypełnienie około 25% klucza, kontra z tyłu; metal i szkło potrzebują otoczenia do odbić.
3. **Ekspozycja na produkt.** Przepalone mają być poniżej 0,5% pikseli; za jasna scena robi z
   wszystkiego bladą plamę (zmierzone: 37% przepaleń przy mocy 4,5 razy za dużej).
4. **Tanio iteruj, drogo finalizuj.** Podgląd w połowie rozdzielczości i 16–32 próbkach trwa
   sekundy; potem akceptacja kadru, szacunek czasu (`$SKILL_DIR/scripts/budzet-renderu.sh`), finał.
   Jeden ciężki render naraz.
5. **Weryfikuj obraz, nie log.** `blender` potrafi po cichu wziąć zły silnik lub złą scenę i
   zakończyć się kodem 0 mimo błędu skryptu; sprawdzaj plik wynikowy i oglądaj obraz.

## Pętla pracy: koncepcja, szkice, ocena, finał

Render poprawny technicznie, ale bez idei, jest typowym błędem agenta: domyślne światło, szare tło, produkt
na środku. Kolejność jest stała i każdy krok ma plik z wiedzą:

1. **Koncepcja ujęcia** (10 minut, bez renderu): rdzeń w zdaniu, cztery idee różne co do światła, tła albo
   kompozycji, test banału, karta ujęcia (`assets/karta-ujecia.yaml`) → `references/shot-concept.md`.
2. **Szkice**: jeden wiersz `kierunki.tsv` na ideę, seria w 480 x 600 przy 32 próbkach, 3-5 s na wariant →
   `scripts/warianty-ujec.sh` (wzór wiersza: `assets/kierunki-wzor.tsv`), budżet: `references/sample-budget.md`.
3. **Oglądanie każdego renderu** narzędziem Read na PNG i pomiar techniczny (`scripts/pomiar-ujecia.py` przez
   `python-ocena`): przepalenia, zaczernienia, rozstęp jasności, szum tła, dotyk brzegu →
   `references/evaluation-and-selection.md`. Pomiar mówi, czego oko nie policzy; ideę ocenia oko.
4. **Wybór i poprawa jednej wady**, ponowny szkic; trzecia iteracja bez poprawy to powrót do koncepcji.
5. **Finał** w docelowej rozdzielczości po policzeniu czasu, ponowne oglądanie w 100% i w detalu.

Co zmierzono i zobaczono na serii puszki (10.10.2026): światło trzypunktowe na neutralnym tle dało obraz
poprawny, ale płaski (rozstęp jasności 0,42-0,44, poniżej progu 0,45); twarde światło na tle w barwie etykiety
dało rozstęp 0,61 i mocny cień, czyli ideę plakatu; światło okna na deskach dało naturalną scenę, ale
produkt zmalał do połowy kadru. Różnice wynikają z koncepcji, nie z liczby próbek. Pełny parametryczny
generator ujęcia (`scripts/ujecie.py`): bryła (puszka, butelka, pudełko, model, logo z SVG), tło w barwie
marki albo powierzchnia PBR, trzy rodziny światła, kamera z ogniskową i przysłoną, obrót, zapis `.blend`.

## Uruchamianie na serwerze współdzielonym

`bash $SKILL_DIR/scripts/b8.sh [plik.blend] [argumenty]` wywołuje `blender -b --factory-startup
-noaudio -t 8 --python-exit-code 1` pod `nice 19`, `ionice` w klasie idle i `timeout` (zmienna
`LIMIT`, domyślnie 1800 s). Liczbę wątków zmienia zmienna `WATKI`. Bez `-t` Cycles zajmuje cały
serwer, więc do każdego ciężkiego renderu używaj `b8.sh` albo przynajmniej `-t`.

## Przepisy sprawdzalne

### Render Workbench do PNG

```bash przepis
blender -b --factory-startup -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Scena od zera i render Cycles na CPU

```bash przepis
blender -b --factory-startup -noaudio --python-exit-code 1 -t 4 -P "$SKILL_DIR/scripts/scena-kula.py" -- "$PWD/kula.png"
test -s kula.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Skrypt `scena-kula.py` buduje kulę z materiałem Principled, światło Area i kamerę, a potem
renderuje 480×360 przy 16 próbkach z odszumianiem. Wzorzec parametryczny sceny opisuje
`references/cli-and-api-basics.md`.

### Eksport siatki do STL

```bash przepis
cat > eksport.py <<'PY'
import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.wm.stl_export(filepath=sys.argv[sys.argv.index("--") + 1])
PY
blender -b --factory-startup --python-exit-code 1 -P eksport.py -- "$PWD/malpa.stl"
test -s malpa.stl && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Operatory 5.x to `wm.stl_export`, `wm.obj_export` i `export_scene.gltf`; stare `export_mesh.stl`
nie istnieje.

### Eksport GLB i ponowny import

```bash przepis
cat > glb.py <<'PY'
import bpy, sys
sciezka = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_monkey_add()
bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sciezka)
print("siatki:", len([o for o in bpy.data.objects if o.type == "MESH"]))
PY
blender -b --factory-startup --python-exit-code 1 -P glb.py -- "$PWD/malpa.glb"
test -s malpa.glb && echo plik-utworzony
# oczekiwane: siatki: 1
# oczekiwane: plik-utworzony
```

### Animacja kluczami i sekwencja klatek

```bash przepis
blender -b --factory-startup --python-exit-code 1 -P "$SKILL_DIR/scripts/klatki-animacji.py" -- "$PWD/k_"
ls k_*.png | wc -l
# oczekiwane: 3
```

Skrypt `klatki-animacji.py` wstawia klucze położenia sześcianu w klatkach 1 i 3, ustawia
Workbench 64×64 i renderuje klatki 1–3 do `k_0001.png` i kolejnych.

### Nazwy silników renderu

```bash przepis
blender -b --factory-startup --python-expr "
import bpy
s = bpy.context.scene
try:
    s.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError as e:
    print('odrzucono:', e)
s.render.engine = 'CYCLES'
print('silnik:', s.render.engine)" > silniki.txt 2>&1
grep -E 'odrzucono|silnik:' silniki.txt
# oczekiwane: ('BLENDER_EEVEE', 'BLENDER_WORKBENCH', 'CYCLES')
# oczekiwane: silnik: CYCLES
```

Nazwa `BLENDER_EEVEE_NEXT` z Blendera 4.2 w wersji 5.2.1 nie istnieje: w Pythonie daje
`TypeError` z listą poprawnych nazw, a w opcji `-E` render po cichu idzie domyślnym silnikiem.
Lista `RenderSettings.bl_rna.properties['engine'].enum_items` pokazuje tylko silniki wbudowane
(bez `CYCLES`, który rejestruje się jako dodatek) — nie sprawdzaj nią dostępności Cycles.

### Ujęcie puszki z nadrukiem, pomiar techniczny

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla puszka --etykieta $S/assets/etykieta-puszka.png --swiatlo twarde --tlo "#e9572b" --ogniskowa 100 --hdri-energia 0.15 --rozdzielczosc 320x400 --probki 16 -o "$PWD/puszka.png" > ujecie.log 2>&1
magick identify -format '%wx%h\n' puszka.png
python-ocena $S/scripts/pomiar-ujecia.py puszka.png | awk -F'\t' 'NR == 2 { print "miar:", NF }'
# oczekiwane: 320x400
# oczekiwane: miar: 7
```

Nadruk ma proporcję obwodu do wysokości, ok. 1,7:1, a nazwa leży w środkowych 30% szerokości, bo kamera widzi
jedną trzecią obwodu (`references/pbr-materials.md`).

### Pudełko z nadrukiem frontu

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla pudelko --etykieta $S/assets/etykieta-pudelko.png --material karton --tlo "#cfc6b8" --rozdzielczosc 240x300 --probki 16 -o "$PWD/pudelko.png" > pudelko.log 2>&1
magick identify -format '%wx%h\n' pudelko.png
# oczekiwane: 240x300
```

Etykieta frontu `assets/etykieta-pudelko.png` ma 620 x 1000 px, czyli proporcję ścianki 0,62:1 przy domyślnych
wymiarach pudełka (szerokość 0,62 wysokości, głębokość 0,28). Skrypt liczy UV frontu z położenia wierzchołków, więc
cały nadruk leży na froncie w poprawnym kierunku; pozostałe ścianki mają materiał `karton` (kraft). Etykieta o innych
proporcjach zostanie rozciągnięta na ściankę. Render trwa kilka sekund.

### Butelka z etykietą

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla butelka --etykieta $S/assets/etykieta-puszka.png --material szklo --tlo "#d8d2c4" --rozdzielczosc 320x400 --probki 16 -o "$PWD/butelka.png" > butelka.log 2>&1
magick identify -format '%wx%h\n' butelka.png
# oczekiwane: 320x400
```

Butelka ma własną siatkę obrotową bez UV; z `--etykieta` skrypt dodaje do niej współrzędne walcowe i pas etykiety
pośrodku części walcowej (pełny obwód, wysokość z proporcji obrazu, najwyżej 95% części walcowej). Reszta butelki
dostaje materiał z `--material`. Bez `--etykieta` butelka jest gładka.

### Seria wariantów z planszą

```bash przepis
# limit: 300
S="$SKILL_DIR"
WSPOLNE="--bryla puszka --etykieta $S/assets/etykieta-puszka.png" bash $S/scripts/warianty-ujec.sh $S/assets/kierunki-wzor.tsv seria 320x400 16 > seria.log 2>&1
cut -f1 seria/czasy.tsv | paste -sd' '
test -s seria/plansza.jpg && echo plansza-gotowa
# oczekiwane: a-studio-apteczne b-plakat c-poranek
# oczekiwane: plansza-gotowa
```

Potem `Read` na `seria/plansza.jpg` i na każdy PNG osobno, wybór wariantu według `references/evaluation-and-selection.md`.

### Logo z SVG jako złota bryła

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla logo --logo $S/assets/znak-luk.svg --material zloto --tlo "#1d3b34" --swiatlo twarde --rozdzielczosc 320x320 --probki 16 -o "$PWD/logo.png" > logo.log 2>&1
magick identify -format '%wx%h\n' logo.png
# oczekiwane: 320x320
```

Głębokość wyciągnięcia liczy skrypt z rozmiaru znaku (9% boku), bo skala importu SVG zależy od pliku.

### Budżet próbek: czas i błąd na poziom

```bash przepis
# limit: 300
S="$SKILL_DIR"
WATKI=4 bash $S/scripts/b8.sh -P $S/scripts/ujecie.py -- --bryla puszka --etykieta $S/assets/etykieta-puszka.png --rozdzielczosc 240x300 --blend "$PWD/scena.blend" --tylko-scena > scena.log 2>&1
mkdir -p probki
WATKI=4 bash $S/scripts/b8.sh "$PWD/scena.blend" -P $S/scripts/poziomy-probek.py -- "$PWD/probki" 4,8,16 > poziomy.log 2>&1
python-ocena $S/scripts/porownaj-probki.py probki | awk -F'\t' 'NR > 1 && $2 == "odszum"' | wc -l
# oczekiwane: 3
```

Zmierzone liczby (czas i błąd względem wzorca 128 próbek) są w `references/sample-budget.md`; odszumianie
OIDN przy 8 próbkach daje mniejszy błąd niż obraz surowy przy 32.

### Packshot produktu z modelu glb

```bash przepis-bez-uruchomienia
# powód: wymaga modelu glb i HDRI z katalogu zasobów serwera, spoza katalogu przepisu
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model $M --wysokosc 0.26
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 1600x1600 --probki 128 -o packshot.png
```

Kolejność jest stała: podgląd, szacunek czasu, finał. Decyzje o tle, HDRI, kadrze i ekspozycji,
wymagania sklepów oraz pomiary: `references/packshot.md`. Obrót 360° i wideo:
`references/animation-and-video.md`. Mockupy: `references/mockups.md`.

## Najczęstsze pułapki

- Zawsze `-b`; bez `--cycles-device CPU` po `--` render szuka GPU.
- Ścieżki wyjścia z `//` są względne wobec pliku `.blend`; bez pliku `.blend` daje to błąd
  `Couldn't create directory`, więc używaj ścieżek bezwzględnych.
- `-b plik.png` zamiast `.blend` nie zgłasza błędu, a skrypt działa na scenie domyślnej.
- `Action.fcurves` w 5.2 nie istnieje (akcje warstwowe); krzywe leżą w `layers → strips →
  channelbags → fcurves`.
- Komunikat `EGL Error 0x3009` przy EEVEE przez llvmpipe jest nieszkodliwy.
- Szacunek czasu z małych renderów zaniża finał; dolicz 25%.

Pełny katalog objaw, przyczyna, naprawa: `references/errors.md`.

## Weryfikacja wyniku

Brak błędu nie dowodzi, że wynik jest dobry. Po każdym renderze:

1. Sprawdź, że plik istnieje i nie jest pusty (`test -s`), oraz jego wymiary (`magick identify`).
2. Obejrzyj obraz w pełnym rozmiarze i w detalu; odchylenie standardowe jasności nie odróżnia
   pustej klatki od jednolitej sceny.
3. Dla packshotu sprawdź przepalenia (poniżej 0,5% pikseli), szum tła (poniżej 1,5%) i barwę
   produktu względem wzoru (różnica powyżej 15 jednostek RGB wymaga korekty).
4. Dla wideo sprawdź `ffprobe` (kodek h264, `yuv420p`, liczba klatek) oraz szew pętli.
5. Zachowaj plik `.blend` sceny w projekcie, a próby z `$TMPDIR` usuń przez `rm`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `references/cli-and-api-basics.md` | pełna tabela opcji, fakty o silnikach i operatorach 5.x, szkielet sceny od zera, import i eksport modeli |
| `references/packshot.md` | zdjęcie produktu: światło, tło, HDRI, kadry, wymagania sklepów, pomiary ekspozycji |
| `references/animation-and-video.md` | obrót 360°, klucze i interpolacja w API 5.x, render sekwencji, wideo z klatek |
| `references/mockups.md` | mockup identyfikacji: skala, światło, kamera, materiały, grafika na UV, gotowa scena wizytówki |
| `references/shot-concept.md` | przed pierwszym renderem: rdzeń, cztery idee, test banału, karta ujęcia, banały branży |
| `references/lighting-and-camera.md` | dobór światła (trzypunktowe, twarde, okno), HDRI, ogniskowa, kadr, głębia ostrości z liczbami |
| `references/pbr-materials.md` | tekstury ambientCG, skala w metrach, nadruk na walcu, metal, szkło, fazowanie |
| `references/sample-budget.md` | ile próbek i jaka rozdzielczość na etapie, czas i błąd OIDN, szacunek finału |
| `references/evaluation-and-selection.md` | po serii szkiców: oglądanie, pomiar, python-ocena, wybór, finał |
| `references/errors.md` | coś nie działa: objaw, przyczyna, naprawa |
| `references/examples-measurements.md` | liczby z przebiegów: packshot butelki, tło przezroczyste, turntable, mockup wizytówki |
| `scripts/ujecie.py` | parametryczne ujęcie: puszka, butelka, pudełko, model, logo z SVG; światło, tło, kamera, obrót |
| `scripts/warianty-ujec.sh` | seria wariantów z `kierunki.tsv`: PNG, czasy, plansza, pomiary |
| `scripts/pomiar-ujecia.py` | miary techniczne renderu (przez `python-ocena`) z werdyktem |
| `scripts/poziomy-probek.py`, `scripts/porownaj-probki.py` | pomiar czasu i błędu poziomów próbek jednej sceny |
| `assets/karta-ujecia.yaml`, `assets/kierunki-wzor.tsv` | wzór karty ujęcia i wiersze serii |
| `assets/etykieta-puszka.png`, `assets/znak-luk.svg` | nadruk i znak do prób |
| `scripts/b8.sh` | każde uruchomienie `blender` na serwerze współdzielonym (wątki, nice, timeout) |
| `scripts/studio-produkt.py` | packshot, tło przezroczyste i obrót 360° z modelu 3D |
| `scripts/turntable.sh` | obrót 360° do MP4 i WebM z kontrolą szwu pętli |
| `scripts/budzet-renderu.sh` | szacunek czasu finału Cycles przed zajęciem serwera |
| `scripts/scena-kula.py` | wzorzec sceny budowanej kodem, używany w przepisie renderu Cycles |
| `scripts/klatki-animacji.py` | wzorzec animacji kluczami i renderu sekwencji klatek, używany w przepisie animacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `SKILL.md`
