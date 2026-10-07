---
name: freecad
description: "FreeCAD (`freecadcmd`) — parametryczny modeler CAD sterowany skryptami Pythona, bez okna, do tworzenia brył (Part/PartDesign), pomiarów (objętość, masa, pole powierzchni, bounding box), eksportu do STEP/IGES/STL/DXF oraz importu i przetwarzania istniejących plików CAD. Wersja 1.1.3 na serwerze Danaco. Użyj, gdy trzeba wygenerować model produktu z wymiarów (np. opakowanie, obudowa, prosty mechanizm) programowo z parametrów, policzyć objętość/masę/powierzchnię bryły, przygotować siatkę STL o kontrolowanej gęstości do druku 3D albo podglądu WWW, wyeksportować/skonwertować plik CAD do innego formatu, albo zweryfikować wymiary dostarczonego przez klienta pliku STEP/IGES. Nie do rzeźbienia organicznych kształtów (od tego Blender), nie do samego podglądu/renderu gotowego modelu (od tego `f3d`) — FreeCAD to precyzyjny, parametryczny modeler inżynierski z dokładnością wymiarową, nie narzędzie artystyczne."
---

# freecadcmd — parametryczny CAD sterowany skryptami Pythona

## 1. Do czego służy i mocne strony

`freecadcmd` to bezokienna (konsolowa) wersja FreeCAD — pełnego, parametrycznego systemu CAD — sterowana
wyłącznie skryptami Pythona przekazanymi jako argument. W przeciwieństwie do modelowania organicznego
(Blender), FreeCAD operuje na **dokładnych wymiarach i relacjach parametrycznych** (szkic + wyciągnięcie,
operacje boolowskie, otwory o zadanym promieniu) — dokładnie tak, jak projektuje się rzeczywiste produkty,
opakowania, obudowy, uchwyty czy proste mechanizmy.

**Mocne strony:**

- **Modelowanie programowe brył** przez moduł `Part` (podstawowe kształty: `Part::Box`, `Part::Cylinder`,
  `Part::Sphere`, operacje boolowskie `Cut`/`Fuse`/`Common`) oraz `PartDesign` (pełny przepływ
  szkic→wyciągnięcie, bliższy pracy w prawdziwym CAD-zie — patrz przepis 6).
- **Dokładne pomiary geometrii**: objętość, pole powierzchni, bounding box wprost z obiektu `Shape` — bez
  eksportu i liczenia przez zewnętrzne narzędzie.
- **Eksport do formatów wymiany CAD**: STEP i IGES (pełna, dokładna geometria bryłowa — standard wymiany
  między systemami CAD/z drukarnią/dostawcą), oraz STL (siatka trójkątów do druku 3D/podglądu WWW) z pełną
  kontrolą gęstości siatki (`LinearDeflection`/`AngularDeflection` — patrz przepis 3).
- **Import istniejących plików CAD** (STEP/IGES/BREP i inne) do dalszych pomiarów/modyfikacji/konwersji.
- Bardzo szybki dla typowych modeli — testy poniżej to ułamki sekund nawet z pełnym eksportem STEP+STL.

### Kiedy NIE używać i czym zastąpić

- **Modelowanie organiczne, rzeźbienie, postacie, sceny artystyczne** — `blender`, nie FreeCAD (FreeCAD
  jest zorientowany na precyzję wymiarową, nie na swobodną formę).
- **Sam podgląd/render gotowego modelu 3D do obrazu** — `f3d` (osobny skill), szybszy do tego jednego
  zadania; FreeCAD można użyć do wygenerowania miniatury, ale to nie jego mocna strona.
- **Kompresja modelu pod WWW** — `gltfpack` (FreeCAD nie eksportuje bezpośrednio do skompresowanego GLB —
  eksportuj STL/STEP z FreeCAD, potem ewentualnie konwertuj do glTF przez `blender` jako krok pośredni,
  dopiero potem `gltfpack`).
- **Fotogrametria / rekonstrukcja 3D ze zdjęć** — `colmap` + OpenMVS, nie FreeCAD (FreeCAD projektuje od
  zera z parametrów, nie rekonstruuje z obrazu).
- **Renderowanie fotorealistyczne** — FreeCAD ma podstawowy podgląd, ale do prawdziwego renderu
  produktowego eksportuj geometrię i renderuj w `blender`.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `freecadcmd` w `/danaco/programy/bin` (PATH) — wersja konsolowa bez GUI/Qt, w przeciwieństwie
  do `krita`/`darktable` NIE wymaga `xvfb-run` (potwierdzone: wszystkie testy w rozdz. 4 działały
  bezpośrednio, bez żadnego serwera X).
- Wersja: **FreeCAD 1.1.3** (Revision 20260725) — `freecadcmd --version`.
- Wywołanie: `freecadcmd skrypt.py` — cała logika modelowania idzie w skrypcie Pythona, nie we flagach
  wiersza poleceń (w przeciwieństwie do `blender -P skrypt.py`, tu wystarczy sama nazwa skryptu jako
  argument pozycyjny).
- Brak modeli AI, brak danych domenowych na dysku — czysty silnik geometrii, bez mapy starych/nowych
  ścieżek poza plikami zadania. **Ścieżki wejścia/wyjścia w skrypcie mogą być względne lub bezwzględne
  względem katalogu, z którego wywołano `freecadcmd`** (w przeciwieństwie do `fontforge` — potwierdzone w
  testach, że `freecadcmd skrypt.py` z odwołaniami do plików w tym samym katalogu roboczym działa bez
  potrzeby wymuszania ścieżek bezwzględnych, choć bezwzględne ścieżki i tak są bezpieczniejsze w
  skryptach współdzielonych między zadaniami).
- Praca bez okna, CPU, bardzo szybka dla typowych modeli produktowych/mechanicznych (testy poniżej:
  0,2–0,3 s nawet z eksportem STEP i STL) — nie wymaga `nice`/`ionice`/`timeout` dla modeli tej skali.
  Dla bardzo złożonej geometrii (setki operacji boolowskich, drobna siatka na dużej bryle) rozważ ogólną
  zasadę serwera dla cięższych zadań.

## 3. Przegląd API i wzorców istotnych w praktyce

**Podstawowy szkielet skryptu:**

```python
import FreeCAD as App
import Part

doc = App.newDocument("NazwaProjektu")
# ... budowa geometrii ...
doc.recompute()               # ZAWSZE po zmianach, przed pomiarem/eksportem
doc.saveAs("/sciezka/plik.FCStd")   # natywny format FreeCAD (do dalszej edycji)
Part.export([obiekt], "/sciezka/plik.step")  # eksport bryły dokładnej
```

**Podstawowe kształty (`Part`):**

| Wywołanie | Znaczenie |
|---|---|
| `doc.addObject("Part::Box", "Nazwa")` | prostopadłościan; `.Length`/`.Width`/`.Height` |
| `doc.addObject("Part::Cylinder", "Nazwa")` | walec; `.Radius`/`.Height` |
| `doc.addObject("Part::Sphere", "Nazwa")` | kula; `.Radius` |
| `doc.addObject("Part::Cut", "Nazwa")` | odejmowanie boolowskie; `.Base`/`.Tool` |
| `doc.addObject("Part::Fuse", "Nazwa")` | suma boolowska (sklejenie brył) |
| `doc.addObject("Part::Common", "Nazwa")` | część wspólna brył |
| `obiekt.Placement.Base = App.Vector(x,y,z)` | pozycja obiektu w przestrzeni |

**Pomiary (na obiekcie `.Shape`):**

| Właściwość | Znaczenie |
|---|---|
| `shape.Volume` | objętość w mm³ |
| `shape.Area` | pole powierzchni w mm² |
| `shape.BoundBox.XLength/.YLength/.ZLength` | wymiary prostopadłościanu otaczającego |
| `shape.CenterOfMass` | środek masy (wektor) |

**Eksport:**

| Wywołanie | Format |
|---|---|
| `Part.export([obj, ...], "plik.step")` | STEP — dokładna geometria bryłowa, standard wymiany CAD |
| `Part.export([obj, ...], "plik.iges")` | IGES — alternatywny standard wymiany |
| `MeshPart.meshFromShape(Shape=obj.Shape, LinearDeflection=X, AngularDeflection=Y)` + `Mesh.export([mesh_obj], "plik.stl")` | STL — siatka trójkątów, gęstość kontrolowana przez odchylenia (przepis 3) |

**PartDesign (przepływ szkic→cecha, bliższy pracy w prawdziwym CAD):**

```python
body = doc.addObject("PartDesign::Body", "Bryla")
sketch = body.newObject("Sketcher::SketchObject", "Szkic")
sketch.AttachmentSupport = (doc.getObject("XY_Plane"), [""])
sketch.MapMode = "FlatFace"
sketch.addGeometry(Part.Circle(App.Vector(0,0,0), App.Vector(0,0,1), promien), False)
pad = body.newObject("PartDesign::Pad", "Wyciagniecie")
pad.Profile = sketch
pad.Length = wysokosc
```

## 4. Przepisy krok po kroku

Przepisy 1–7 pochodzą z prób 28.09.2026; geometrię przepisu 1 (bryła, objętość 170 575 mm³, STEP, STL) i przepis 8
sprawdzono ponownie 01.10.2026.

### Przepis 1 — prosty model produktu: prostopadłościan z otworem (operacja boolowska)

```python
import FreeCAD as App
import Part

doc = App.newDocument("Produkt")
box = doc.addObject("Part::Box", "Korpus")
box.Length, box.Width, box.Height = 100, 60, 30

cyl = doc.addObject("Part::Cylinder", "Otwor")
cyl.Radius, cyl.Height = 10, 40
cyl.Placement.Base = App.Vector(50, 30, -5)

wynik = doc.addObject("Part::Cut", "Wynik")
wynik.Base, wynik.Tool = box, cyl
doc.recompute()

doc.saveAs("/sciezka/produkt.FCStd")
Part.export([wynik], "/sciezka/produkt.step")
Part.export([wynik], "/sciezka/produkt.stl")
```

**Wynik próby**: 0,302 s dla całego skryptu (tworzenie geometrii + zapis FCStd + eksport STEP + STL), plik
`.step` 8,3 KB (209 encji STEP w logu), `.stl` 236 KB, `.FCStd` 4,9 KB. Log potwierdza poprawny zapis:
„Step File Name : ... Write Done".

### Przepis 2 — pomiary geometrii wygenerowanego/zaimportowanego modelu

```python
import FreeCAD as App
doc = App.openDocument("/sciezka/produkt.FCStd")
wynik = doc.getObject("Wynik")
ksztalt = wynik.Shape
print("Objętość (mm³):", ksztalt.Volume)
print("Pole powierzchni (mm²):", ksztalt.Area)
bbox = ksztalt.BoundBox
print("Wymiary bbox (mm):", bbox.XLength, bbox.YLength, bbox.ZLength)
```

**Wynik próby**: 0,202 s, `Objętość: 170575.22 mm³`, `Pole powierzchni: 22856.64 mm²`, `Wymiary bbox: 100.0
× 60.0 × 30.0 mm` — dokładnie zgodne z zadanymi wymiarami korpusu (potwierdzenie poprawności modelu).
Przydatne do automatycznej kontroli, czy dostarczony przez klienta plik STEP ma oczekiwane wymiary/objętość
przed dalszym przetwarzaniem (np. wyceną materiału do druku 3D na podstawie objętości).

### Przepis 3 — eksport STL z kontrolą gęstości siatki (druk 3D vs. podgląd WWW)

```python
import FreeCAD as App
import Mesh
import MeshPart
doc = App.openDocument("/sciezka/produkt.FCStd")
wynik = doc.getObject("Wynik")
mesh_obj = doc.addObject("Mesh::Feature", "Siatka")

# gruba siatka - szybki podglad/miniatura WWW
mesh_obj.Mesh = MeshPart.meshFromShape(Shape=wynik.Shape, LinearDeflection=0.5, AngularDeflection=0.5)
Mesh.export([mesh_obj], "/sciezka/produkt_podglad.stl")

# dokladna siatka - druk 3D, wymaga wiernosci wymiarowej
siatka_dokladna = MeshPart.meshFromShape(Shape=wynik.Shape, LinearDeflection=0.05, AngularDeflection=0.1)
mesh_obj.Mesh = siatka_dokladna
Mesh.export([mesh_obj], "/sciezka/produkt_druk.stl")
```

**Wynik próby**: siatka „gruba" (odchylenie 0.5) → 6,1 KB, siatka „dokładna" (odchylenie 0.05) → 26,1 KB,
520 trójkątów w wersji dokładnej. **`LinearDeflection` niższe = więcej trójkątów = wierniejsze odwzorowanie
krzywizn** (istotne dla walców/otworów — zbyt gruba siatka da widocznie „gonionkowaty" ślad okrągłego
otworu). Zasada: do druku 3D zawsze niższe odchylenie (0.05–0.1 mm), do szybkich podglądów WWW/miniatur
wyższe (0.3–0.5) dla mniejszego pliku.

### Przepis 4 — eksport do STEP dla dostawcy/drukarni (format wymiany precyzyjnej)

```python
Part.export([wynik], "/sciezka/produkt_dla_dostawcy.step")
```

STEP (w przeciwieństwie do STL) zachowuje **dokładną geometrię matematyczną** (krzywe, powierzchnie
analityczne), nie aproksymację trójkątami — właściwy format do przekazania dostawcy/drukarni CNC albo do
dalszej edycji w innym systemie CAD (SolidWorks, Fusion 360 itd.), gdzie ważna jest pełna precyzja
wymiarowa, nie tylko wizualne podobieństwo.

### Przepis 5 — import istniejącego pliku STEP i pomiar (kontrola dostarczonego modelu klienta)

```python
import FreeCAD as App
doc = App.newDocument("Import")
App.Part.importer... # dla STEP: uzyj Import (modul standardowy FreeCAD)
import Import
Import.insert("/sciezka/od_klienta.step", doc.Name)
for obj in doc.Objects:
    if hasattr(obj, "Shape"):
        print(obj.Name, "objetosc:", obj.Shape.Volume, "bbox:", obj.Shape.BoundBox)
```

Pierwszy krok przy pracy z modelem dostarczonym przez klienta — potwierdzenie wymiarów/objętości przed
dalszym przetwarzaniem (np. przeliczeniem kosztu materiału druku 3D na podstawie objętości).

### Przepis 6 — PartDesign: przepływ szkic→wyciągnięcie (bliższy realnej pracy inżynierskiej)

```python
import FreeCAD as App
import Part

doc = App.newDocument("Uchwyt")
body = doc.addObject("PartDesign::Body", "Bryla")
sketch = body.newObject("Sketcher::SketchObject", "Szkic")
sketch.AttachmentSupport = (doc.getObject("XY_Plane"), [""])
sketch.MapMode = "FlatFace"
sketch.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 15), False)

pad = body.newObject("PartDesign::Pad", "Wyciagniecie")
pad.Profile = sketch
pad.Length = 50
doc.recompute()

print("Wyciągnięcie poprawne?", pad.isValid())
print("Objętość:", pad.Shape.Volume)
Part.export([pad], "/sciezka/uchwyt.step")
```

**Wynik próby**: 0,202 s, `pad.isValid() → True`, objętość walca o promieniu 15 mm i wysokości 50 mm =
**35342,92 mm³** (zgodne z obliczeniem analitycznym π×15²×50 ≈ 35343 — potwierdzenie poprawności silnika
geometrii). Ten wzorzec (Body → Sketch → Pad) odzwierciedla typowy przepływ pracy w realnym projektowaniu
CAD, przydatny gdy model docelowo ma być dalej edytowany parametrycznie (np. przez klienta w GUI FreeCAD).

### Przepis 7 — weryfikacja wizualna wygenerowanego modelu przez f3d (łańcuch narzędzi)

```bash
freecadcmd model.py    # generuje produkt.stl
f3d --output=podglad.png --resolution=400,300 produkt.stl
```

**Wynik próby**: render zakończony sukcesem, PNG 400×300, 15,8 KB — potwierdzone, że plik STL wygenerowany
przez FreeCAD otwiera się poprawnie w `f3d` (w przeciwieństwie do plików skompresowanych `gltfpack`, które
f3d odrzuca — STL z FreeCAD nie ma tego problemu, to zwykła, nieskompresowana siatka trójkątów).

### Przepis 8 — kontrola modelu przed drukiem, wyceną albo wysyłką (gotowy skrypt)

```bash
MODELE=$PWD/ok.step:$PWD/ok.stl:$PWD/dwie.step:$PWD/dwie.stl \
  freecadcmd /danaco/programy/katalog/skille/freecad/references/kontrola_bryly.py 2>&1 \
  | tr -s '\t' '\n' | grep -v -e '%)' -e '^\s*$' -e Checking
```
Dla STEP/IGES/FCStd: `isValid`, liczba brył i powłok, zamknięcie; dla STL/OBJ/PLY: szczelność (`isSolid`),
krawędzie nie-rozmaitościowe, samoprzecięcia; dla wszystkich: wymiary, objętość i masa pełnej bryły dla
PLA/PETG/ABS/aluminium/stali. Kod 1 = model do poprawy. Sprawdzone 01.10.2026:
`ok.step` — 1 bryła, 100×60×30 mm, 170,58 cm³, PLA 211,5 g, kod 0; `dwie.step` (dwie stykające się kostki
jako `Compound`) — `solids=2` i uwaga; `dwie.stl` z tego samego — `szczelna=False, nonmanifold=True`,
kod 1. Naprawa: `a.fuse(b).removeSplitter()` daje 1 bryłę o 6 ścianach.
Masa to masa pełnej bryły — wydruk FDM z wypełnieniem (infill) waży wyraźnie mniej; do wyceny druku
bierz objętość ze slicera.

## 4b. Decyzje projektowe i kryteria jakości modelu

**Gęstość siatki STL — decyduje `AngularDeflection`, nie tylko `LinearDeflection`.** Pomiar 01.10.2026,
walec r = 10 mm, liczba segmentów na obwodzie i odchyłka cięciwy od łuku:

| `LinearDeflection` / `AngularDeflection` | Segmentów | Odchyłka | Trójkątów |
|---|---|---|---|
| 0,5 / 0,5 | 26 | 0,073 mm | 100 |
| 0,1 / 0,5 | 32 | 0,048 mm | 124 |
| 0,1 / 0,1 | 126 | 0,003 mm | 500 |
| 0,01 / 0,05 | 252 | 0,001 mm | 1004 |

Odchyłka poniżej rozdzielczości druku FDM (ok. 0,1 mm) nic nie wnosi; poniżej 0,05 mm jest bezpieczna
nawet dla żywicy (SLA). Dla druku: `LinearDeflection=0.05, AngularDeflection=0.1`; dla podglądu WWW:
`0.5/0.5`. Objętość siatki różni się od bryły o +0,054% (0,5/0,5) i +0,002% (0,1/0,1) — wyceny
z objętości siatki są więc wiarygodne.

**Zasady projektowania pod druk FDM (dysza 0,4 mm; wiedza branżowa, nie pomiar na serwerze):**
- ścianka ≥ 1,2 mm (3 obwody), ścianka nośna ≥ 2 mm; detale < 0,8 mm znikną;
- nawisy do 45° bez podpór — powyżej projektuj fazki 45° zamiast poziomych półek;
- pasowania: luz 0,2–0,3 mm na stronę dla części ruchomych; otwory pionowe drukują się mniejsze o
  ok. 0,1–0,2 mm — powiększ je w modelu albo rozwierć;
- zaokrąglenia ostrych krawędzi pionowych (`s.makeFillet(3, krawedzie)` — sprawdzone 01.10.2026: zaokrąglenie 3 mm pionowych narożników bryły z przepisu 1 daje `isValid()=True`, objętość 170 343 mm³) zmniejszają naprężenia
  i pękanie narożników; fazka na krawędzi stykającej się ze stołem (zamiast promienia) ogranicza
  „stopę słonia”.
Do każdego z tych wymiarów zrób parametr w skrypcie — to główna przewaga FreeCAD sterowanego kodem nad
ręcznym modelowaniem: wariant z innym luzem to jedna zmienna.

**Format oddania** (decyzja): dostawca/CNC/inżynier → STEP (dokładna geometria); drukarnia 3D → STL
albo 3MF z siatką 0,05/0,1 i kontrolą szczelności (przepis 8); WWW → glTF przez `blender`/`python-3d`
i kompresja `gltfpack`; dokumentacja 2D → DXF przekroju (skill `python-3d`, przepis 12).

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Zawsze `doc.recompute()` po zmianach geometrii, przed pomiarem/eksportem** — bez tego właściwości typu
  `.Shape.Volume` mogą odzwierciedlać stan sprzed ostatniej zmiany parametrów.
- **`LinearDeflection`/`AngularDeflection` to najważniejsza decyzja jakościowa przy eksporcie STL** — zbyt
  wysokie wartości dają widocznie „kanciaste" krzywizny (fatalne dla obiektów z okrągłymi otworami/
  krawędziami), zbyt niskie niepotrzebnie zwiększają rozmiar pliku dla prostych podglądów. Testuj na
  konkretnym modelu, docelowe zastosowanie (druk 3D vs. miniatura WWW) decyduje o właściwym kompromisie.
- **STEP zachowuje precyzję, STL aproksymuje** — zawsze eksportuj STEP jako „źródło prawdy" dokumentacji/
  przekazania dostawcy, STL generuj z niego dopiero na potrzeby konkretnego odbiorcy (drukarka/podgląd).
- **`freecadcmd` nie wymaga `xvfb-run`** (w przeciwieństwie do `krita`) — to czysto konsolowa wersja bez
  zależności od Qt/wyświetlacza, upraszcza integrację w skryptach serwera.
- **Brak wbudowanego renderu fotorealistycznego** — do podglądu użyj `f3d` (przepis 7) po eksporcie do
  STL/glTF, nie oczekuj ładnego obrazu bezpośrednio z FreeCAD.
- **`sys.exit()` w skrypcie `freecadcmd` gubi wydruki** — bufor stdout nie jest opróżniany i nie widać
  żadnego `print` (sprawdzone 01.10.2026). Przed `sys.exit()` zawsze `sys.stdout.flush()`.
- **Pasek postępu „(NN %)” bez znaków nowej linii** skleja się z wydrukami skryptu przy eksporcie siatki i
  `Checking topology` — filtruj `| tr -s '\t' '\n' | grep -v '%)'` (przepis 8).
- **`Compound` z kilku brył to nie jedna bryła** — STL z niego jest nieszczelny (`nonmanifold=True`); scal
  `fuse()` + `removeSplitter()` przed eksportem.
- **Wydajność**: dla modeli produktowych/mechanicznych typowej złożoności (pojedyncze/kilkanaście operacji
  boolowskich) cały proces to ułamki sekund — nie stanowi wąskiego gardła nawet przy generowaniu wielu
  wariantów parametrycznych w pętli.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `freecadcmd` (model parametryczny z wymiarów) → STEP (dostawa do drukarni/CNC) + STL (podgląd/druk 3D
   wewnętrzny) → `f3d` (kontrola wizualna, przepis 7).
2. `freecadcmd` (eksport STL) → `blender` (import STL, materiały, render fotorealistyczny) → finalna
   grafika produktowa.
3. `freecadcmd` (eksport STL dokładny) → `gltfpack`/`blender` (konwersja do skompresowanego glTF) →
   publikacja modelu 3D na stronie WWW (`model-viewer`/three.js).
4. `colmap` + OpenMVS (skan fotogrametryczny istniejącego obiektu) vs. `freecadcmd` (modelowanie
   parametryczne od zera z wymiarów) — wybór zależy od tego, czy obiekt istnieje fizycznie do zeskanowania
   czy jest projektowany od podstaw z danych/rysunku technicznego.
5. `freecadcmd` (import pliku STEP od klienta, przepis 5) → pomiar → decyzja agenta o dalszym
   przetwarzaniu (np. czy wymiary mieszczą się w limitach drukarki 3D) → dalszy krok łańcucha.

**Weryfikacja wyniku:**

- **`shape.Volume`/`.Area`/`.BoundBox`** (przepis 2) — porównanie z oczekiwanymi wartościami zadanymi w
  parametrach modelu; rozbieżność sygnalizuje błąd w logice budowy geometrii (np. zła kolejność operacji
  boolowskich).
- **`pad.isValid()`/analogiczne sprawdzenia na obiektach PartDesign** — potwierdzenie, że operacja (np.
  wyciągnięcie) zakończyła się geometrycznie poprawnym wynikiem, nie samoprzecinającą się bryłą.
- **Liczba encji w logu eksportu STEP** (`Step File Name : ... (N ents) Write Done`) — orientacyjna miara
  złożoności wyeksportowanego modelu, przydatna do wykrycia nieoczekiwanie pustego/trywialnego eksportu.
- **Liczba trójkątów w siatce STL** (`len(mesh.Facets)`) — kontrola, że gęstość siatki odpowiada
  zamierzonemu poziomowi szczegółowości (przepis 3).
- **Render kontrolny przez `f3d`** (przepis 7) — ostateczna wizualna weryfikacja, że model wygląda
  poprawnie, nie tylko że liczby się zgadzają.

## 7. Licencja

FreeCAD jest wydawany na licencji **GNU LGPL v2.1 lub nowszej** — wolne oprogramowanie, pełne użycie
komercyjne dozwolone bez ograniczeń (LGPL pozwala na użycie jako biblioteka/narzędzie w projektach
komercyjnych bez obowiązku publikacji własnego kodu, w przeciwieństwie do GPL). Modele wygenerowane/
przetworzone przez FreeCAD pozostają wyłączną własnością klienta/projektu.
