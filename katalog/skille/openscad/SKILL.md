---
name: openscad
description: "OpenSCAD — modelowanie 3D produktu z kodu (parametryczny CAD tekstowy) na serwerze Danaco Nexus, eksport do STL/3MF/OFF pod druk 3D, DXF/SVG dla profili 2D do cięcia laserowego, PNG do podglądu. Sięgaj po ten skill, gdy trzeba wygenerować precyzyjny model geometryczny z wymiarów i parametrów (obudowa, gadżet firmowy, plakietka z logo, makieta opakowania) programowo i powtarzalnie — nie do modelowania organicznego/rzeźbiarskiego (do tego Blender) ani do prostego podglądu gotowego pliku 3D (do tego f3d)."
---

# OpenSCAD — parametryczny model 3D z kodu

## 1. Do czego służy i kiedy sięgać

OpenSCAD to **CAD programistyczny**: model 3D opisuje się kodem (bryły podstawowe, operacje boolowskie, transformacje, pętle, moduły z parametrami) zamiast rysować myszką. Wynik jest **w pełni deterministyczny i powtarzalny** — ten sam plik `.scad` z tymi samymi parametrami zawsze da identyczną geometrię, co czyni go naturalnym narzędziem dla agenta generującego modele programowo (obudowy, plakietki, makiety opakowań, elementy do druku 3D lub wycinania laserowego).

**Mocne strony**: parametryzacja przez zmienne i `-D` z wiersza poleceń (generowanie rodziny wariantów tego samego modelu bez edycji pliku), precyzyjne operacje boolowskie (`union`/`difference`/`intersection`, `hull`), eksport bezpośrednio do formatów produkcyjnych (STL, 3MF, DXF, SVG) bez GUI, deterministyczny wynik ułatwiający automatyczne testy regresji geometrii (porównanie bounding boksu/liczby trójkątów między wersjami).

**Kiedy NIE używać i czym zastąpić**:
- **Modelowanie organiczne, rzeźbiarskie, z siatką swobodną** (postacie, tkaniny, natura) → `blender` — OpenSCAD operuje na bryłach parametrycznych, nie na dowolnej siatce.
- **Model 3D ze zdjęć (fotogrametria)** → `colmap` + `openmvs` (`DensifyPointCloud`/`ReconstructMesh`/`TextureMesh`) — OpenSCAD nie rekonstruuje geometrii z obrazu.
- **Model 3D produktu z kodu w Pythonie z pełną kontrolą programową i integracją z bibliotekami naukowymi** → `python-3d` (build123d, CadQuery) — podobna filozofia „CAD z kodu”, ale z pełnią Pythona zamiast własnego języka OpenSCAD; wybierz Pythona, gdy potrzeba złożonej logiki, importu danych zewnętrznych czy integracji z resztą pipeline'u w Pythonie.
- **Pełny CAD inżynierski** (złożenia, tolerancje, dokumentacja techniczna, format STEP natywnie) → `freecadcmd` — OpenSCAD nie ma pojęcia złożeń/asemblacji ani natywnego STEP (choć umie STL/3MF/OFF).
- **Tylko podgląd/render gotowego pliku 3D** (bez modyfikacji) → `f3d` — szybszy do samego oglądania, nie modeluje.
- **Prosty szybki render do miniatury katalogu produktowego** z gotowego modelu → `f3d`/`blender`, nie OpenSCAD (OpenSCAD renderuje PNG, ale to renderer techniczny CAD, nie fotorealistyczny — do materiałów marketingowych z realistycznym oświetleniem lepiej Blender).

## 2. Uruchamianie na serwerze Nexusa

Polecenie `openscad` jest w `PATH` przez `/danaco-nexus/danaco-programs/bin/openscad` (uruchamiacz AppImage, plik faktyczny `/danaco-nexus/danaco-programs/3d/openscad/program/app/AppRun`). Wersja: **2026.09.23** (rozwojowa/nightly numeracja data-oparta; `openscad --version`). Licencja: OpenSCAD to projekt **GPL v2 lub nowsza** — wolne oprogramowanie, generowane modele (wynik działania programu) nie dziedziczą licencji programu, można je swobodnie wykorzystywać komercyjnie.

Praca w pełni bezokienna przez `-o plik.rozszerzenie` (bez tego uruchamia się GUI, którego na serwerze nie chcesz) — **rozszerzenie pliku wyjściowego decyduje o formacie** (`stl`, `off`, `wrl`, `3mf`, `csg`, `dxf`, `svg`, `pdf`, `png`, `echo`, `ast`, `term`, `nef3`, `param`, `pov`), `--export-format` je nadpisuje niezależnie od rozszerzenia. Tylko CPU, brak sieci, brak modeli AI. Renderowanie prostych brył trwa dziesiątki–setki milisekund na tym serwerze (sekcja 4) — `nice`/`timeout` nie są potrzebne dla typowych modeli produktowych; dopiero bardzo złożona geometria (tysiące operacji boolowskich, wysokie `$fn` na dużej scenie) może wymagać dłuższego czasu — wtedy stosuj `timeout` jako zabezpieczenie.

## 3. Przegląd opcji istotnych w praktyce

**Eksport**: `-o plik.EXT` (wielokrotne dla różnych formatów w jednym wywołaniu), `--export-format arg` (np. `binstl` dla binarnego STL — **domyślny STL to ASCII, do produkcji zawsze jawnie wybieraj `binstl`, bo jest znacznie mniejszy i szybszy do wczytania w slicerze**).

**Parametryzacja**: `-D 'zmienna=wartość'` — nadpisuje zmienną globalną zdefiniowaną w pliku `.scad` **jeśli zmienna nie jest ponownie przypisywana bezwarunkowo dalej w kodzie** (normalna semantyka „ostatnie przypisanie wygrywa” w OpenSCAD dotyczy też wartości z `-D` — jeśli plik ma tylko jedno przypisanie tej zmiennej na górze, `-D` skutecznie je nadpisuje; potwierdzone w przepisie 4). Wielokrotne `-D` dla wielu zmiennych. `-p plik.json -P zestaw` — do korzystania z „customizera” (predefiniowanych zestawów parametrów w formacie JSON, ta sama koncepcja co w GUI OpenSCAD).

**Render PNG**: `--imgsize=SZER,WYS`, `--camera=tx,ty,tz,rx,ry,rz,odl` (translacja + rotacja + dystans) albo wariant `eye_x,y,z,center_x,y,z`, `--autocenter` (wycentruj na obiekcie), `--viewall` (dopasuj kadr do całego obiektu), `--colorscheme "Nazwa Ze Spacją"` (16 gotowych schematów, w tym ciemne: `Nord Dark`, `DeepOcean`, `Starnight` — **do zrzutów w stylu marki Nexus dark-first używaj ciemnego schematu**), `--view axes,edges,crosshairs,scales` (elementy pomocnicze widoku), `--projection=o|p` (ortho/perspektywa), `--render=true` (**pełne przeliczenie geometrii CGAL/Manifold przed renderem PNG — patrz krytyczna pułapka w sekcji 5, ta flaga wymaga jawnej wartości**).

**Diagnostyka i kontrola jakości**: `--summary all --summary-file plik.json` (albo `-` dla stdout) — zwraca pełny JSON z wymiarami bryły (`geometry.bounding_box`), liczbą wierzchołków/ścian, czasem renderu, stanem kamery — **to najlepszy sposób automatycznej weryfikacji wygenerowanego modelu bez otwierania go wizualnie** (patrz krytyczna pułapka o weryfikacji w sekcji 5). `--hardwarnings` — przerywa na pierwszym ostrzeżeniu (dobre jako bramka jakości w CI, żeby nie przepuścić modelu z cichym problemem geometrii). `--check-parameter-ranges=true/false` — kontrola zakresów parametrów wbudowanych modułów.

**Animacja**: `--animate N` — eksportuje N klatek do plików `nazwa00000.png`…`nazwaNNNNN.png`, w kodzie `.scad` dostępna jest specjalna zmienna `$t` (0–1, pozycja w cyklu animacji) — przydatne do generowania sekwencji obrotu produktu do prezentacji.

**Backend renderujący**: `--backend Manifold` (domyślny, szybszy) vs `CGAL` (starszy, wolniejszy) — zwykle nie ma potrzeby zmiany domyślnego.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Model testowy: proste pudełko z zaokrąglonymi krawędziami (`hull()` czterech walców) z otworem na wieczku — realistyczny szkielet dla obudowy/opakowania produktowego.

**1. Eksport STL binarny pod druk 3D**
```
openscad -o pudelko.stl --export-format binstl pudelko.scad
```
Wynik: 86 ms, 23 084 B, log potwierdza `Status: NoError`, `Genus: 0` (bryła bez dziur topologicznych — kluczowa kontrola przed drukiem: `Genus` różny od oczekiwanego albo `Status` inny niż `NoError` oznacza niedrukowalną geometrię), 232 wierzchołki, 460 ścian.

**2. Eksport 3MF (nowoczesny format druku 3D z metadanymi)**
```
openscad -o pudelko.3mf pudelko.scad
```
Wynik: 125 ms, 7 336 B — mniejszy niż STL przy tej samej geometrii (3MF kompresuje), zachowuje więcej metadanych (kolor, jednostki) niż goły STL — preferuj 3MF, gdy docelowy slicer go wspiera.

**3. Podgląd PNG w ciemnym schemacie kolorów marki, z kamerą i osiami**
```
openscad -o podglad.png --imgsize=1024,768 --view axes,edges --colorscheme "Nord Dark" --camera 0,0,0,55,0,25,150 --autocenter --viewall --render=true pudelko.scad
```
Wynik: 199 ms, PNG 1024×768, 221 495 B. **Kluczowa pułapka z próby**: `--render` bez jawnej wartości (`--render` samo w sobie) **łamie parser opcji** i program wypisuje help zamiast renderować (kod wyjścia błędu) — zawsze pisz `--render=true`. Nazwy schematów kolorów ze spacją (`"Nord Dark"`) wymagają cudzysłowu w powłoce.

**4. Wariant parametryczny modelu przez `-D` (bez edycji pliku źródłowego)**
```
openscad -o wariant-xl.stl --export-format binstl -D 'szerokosc=80' -D 'wysokosc=30' pudelko.scad
```
Zweryfikowane przez `--summary all --summary-file` (patrz przepis 8): bounding box zmienił się z `[40, 25, 15]` na `[80, 25, 30]` — `-D` poprawnie nadpisało zmienne globalne. **Pułapka weryfikacji**: rozmiar pliku binarnego STL **nie jest dowodem zmiany wymiarów** — format binarny ma stały rozmiar rekordu na trójkąt (50 B), więc plik o innych wymiarach fizycznych, ale tej samej topologii (tej samej liczbie trójkątów, bo `$fn` się nie zmieniło) będzie miał **identyczny rozmiar w bajtach**. Do faktycznej weryfikacji wymiarów zawsze używaj `--summary`, nie `ls -la`.

**5. Profil 2D do cięcia laserowego/frezowania (DXF)**
```
openscad -o profil.dxf plaski.scad
```
Model 2D: `difference() { square([50,30], center=true); circle(r=8); }`. Wynik: 25 ms, 2 314 B, log `Top level object is a 2D object: Contours: 2` — kontrola liczby konturów to szybka bramka „czy kształt ma sensowną topologię” (2 kontury = zewnętrzny prostokąt + wewnętrzny otwór, zgodnie z oczekiwaniem).

**6. Ten sam profil jako SVG (do dalszej obróbki wektorowej)**
```
openscad -o profil.svg plaski.scad
```
26 ms, 1 567 B — do dalszego łączenia z materiałami graficznymi przez `resvg`/`inkscape`, gdy profil techniczny ma trafić do dokumentu marketingowego.

**7. Plakietka z wytłoczonym logo/tekstem (z polskimi znakami)**
```
openscad -o plakietka.stl --export-format binstl tekst3d.scad
```
Kod: `linear_extrude(height=4) text("Nexus", size=12, font="Inter:style=Bold", halign="center", valign="center");`. Wynik: 58 ms, `Triangles: 776`, bez ostrzeżeń o foncie. Zweryfikowano też pełne polskie znaki: `text("Żółć ąęćłńóśź", ...)` wyrenderował się poprawnie (2108 trójkątów, bez błędu) — **tak jak w resvg, font musi być podany z realną, potwierdzoną w `fc-list` nazwą (tu: `Inter:style=Bold`), generyczne `font="sans-serif"` ryzykuje ten sam problem znikającego tekstu co w resvg** — testuj nowy font zawsze na krótkim tekście przed użyciem w produkcji.

**8. Bramka jakości: wymiary i statystyki modelu bez otwierania pliku**
```
openscad -o smiec.stl --export-format binstl --summary all --summary-file wymiary.json pudelko.scad
```
Zwraca JSON: `geometry.bounding_box.size` (rzeczywiste wymiary w mm), `geometry.vertices`/`facets`, `geometry.simple` (czy geometria jest prosta/bez samoprzecięć — **`false` tu oznacza potencjalny problem do druku**), `time.total` (czas renderu w ms) — jedna komenda jako automatyczna bramka „czy wygenerowany model ma oczekiwane wymiary i jest poprawny topologicznie”, zamiast wizualnej inspekcji.

**9. Animacja obrotu (sekwencja klatek do prezentacji produktu)**
```
openscad -o klatka.png --animate 3 --imgsize=200,200 --autocenter --viewall --render=true animowany.scad
```
Kod używa `$t` (0–1): `rotate([0,0,360*$t]) cube([20,10,5], center=true);`. Wynik: 113 ms łącznie na 3 klatki, pliki `klatka00000.png`…`klatka00002.png` — do finalnego wideo połącz klatki przez `ffmpeg9 -framerate N -i klatka%05d.png -c:v libx264 obrot.mp4`.

**10. Bramka CI: przerwij na pierwszym ostrzeżeniu**
```
openscad -o wynik.echo --export-format echo --hardwarnings model.scad
```
Kod wyjścia niezerowy przy pierwszym `WARNING` w logu (np. nieużywany parametr modułu, nakładające się bez sensu operacje) — dobra bramka przed automatycznym dopuszczeniem wygenerowanego modelu do dalszego procesu (eksport STL, wysyłka do druku).

**11. Format OFF/CSG do dalszej obróbki programowej w Pythonie**
```
openscad -o model.off pudelko.scad
```
OFF to prosty format tekstowy siatki (wierzchołki + ściany) łatwy do wczytania przez `trimesh`/`PyMeshLab` w środowisku `python-3d` do dalszej analizy (objętość, środek masy, sprawdzenie manifoldowości niezależnym narzędziem — patrz sekcja 6).

**12. Wiele formatów eksportu w jednym wywołaniu**
```
openscad -o finalny.stl --export-format binstl -o finalny.3mf -o podglad.png --imgsize=512,512 --autocenter --viewall --render=true pudelko.scad
```
Flaga `-o` może wystąpić wielokrotnie dla różnych formatów — jedno przeliczenie geometrii, wiele plików wyjściowych, oszczędza czas przy generowaniu kompletu materiałów (plik produkcyjny + podgląd) dla jednego modelu.

## 4b. Rozdzielczość krzywych i wybór backendu (pomiar 01.10.2026)

**`$fn` vs `$fa`/`$fs`.** `$fn` daje stałą liczbę segmentów niezależnie od rozmiaru — mały otwór dostaje
tyle samo trójkątów co duży walec, a duży walec dalej jest kanciasty. `$fa` (największy kąt segmentu)
i `$fs` (najkrótszy segment w mm) skalują się z rozmiarem. Walec `h=5`, segmenty na obwodzie:

| Ustawienie | r = 2 mm | r = 10 mm | r = 40 mm |
|---|---|---|---|
| domyślne (`$fa=12`, `$fs=2`) | 7 | 30 | 30 |
| `$fn=12` | 12 | 12 | 12 |
| `$fn=48` | 48 | 48 | 48 |
| `$fn=96` | 96 | 96 | 96 |
| `$fa=1; $fs=0.4` | 32 | 158 | 360 |

Domyślne ustawienia dają widocznie kanciaste duże łuki (r = 40 mm: 30 segmentów, cięciwa 8,4 mm).
Reguła: **na początku pliku `$fa = 1; $fs = 0.4;`** dla druku FDM (segment ≈ szerokość ścieżki dyszy 0,4 mm,
dokładniej drukarka i tak nie odwzoruje), `$fs = 0.2` dla żywicy, a podczas prototypowania
`$fa = 6; $fs = 1;` (kilkukrotnie mniej trójkątów i szybciej). `$fn` zostaw dla celowej wielokątności
(sześciokąt nakrętki: `cylinder(r=…, $fn=6)`). Z wiersza poleceń: `-D '$fa=1' -D '$fs=0.4'`.

**Backend**: płyta 80×50×10 mm z 135 otworami (`difference` + pętla `for`): `--backend Manifold` 0,50 s,
`--backend CGAL` 1,04 s — Manifold jest domyślny i wystarcza; CGAL tylko do porównania, gdy wynik
Manifold wygląda podejrzanie (inna topologia, `Genus`).

**Kontrola wyniku przed oddaniem**: `--summary all --summary-file s.json` (wymiary z `bounding_box`),
`Status: NoError` w logu, a STL dodatkowo przez `freecadcmd` (skill `freecad`, przepis 8 — szczelność,
objętość, masa) albo `trimesh` (`python-3d`).

## 5. Jakość studyjna, wydajność, limity, pułapki

- **KRYTYCZNA PUŁAPKA weryfikacji**: rozmiar pliku (bajty) **nie jest wiarygodnym dowodem** poprawności ani zmiany wymiarów wygenerowanego modelu — binarny STL ma stały rozmiar rekordu na trójkąt niezależnie od skali, więc identyczny rozmiar pliku przy różnych parametrach wejściowych jest **normalny**, jeśli topologia (liczba trójkątów, zależna od `$fn` i struktury operacji boolowskich) się nie zmieniła. **Zawsze weryfikuj przez `--summary all --summary-file` i pole `geometry.bounding_box`**, nie przez `ls -la`/`stat`.
- **Pułapka `--render` bez wartości**: patrz przepis 3 — zawsze `--render=true`, nigdy goły `--render` przed pozycyjnym plikiem `.scad`.
- **Pułapka fontów w `text()`**: identyczna jak w resvg — generyczne nazwy CSS (`sans-serif`) mogą się nie zmapować na fontconfig tego serwera; zawsze podawaj realną nazwę (`"Inter:style=Bold"`, sprawdzoną w `fc-list`), zwłaszcza przy tekście z polskimi znakami w plakietkach/logo.
- **`$fn` a wydajność i jakość** (pomiary w sekcji 4b — domyślnie `$fa=12`, `$fs=2`, czyli 7–30 segmentów): domyślne ustawienia dają wyraźnie kanciaste krzywe — do materiałów na poziomie marki Nexus ustawiaj `$fn = 48` lub wyżej dla widocznych krzywizn (walce, zaokrąglenia), ale pamiętaj, że czas renderu i liczba trójkątów rosną z kwadratem/sześcianem `$fn` przy operacjach boolowskich na wielu bryłach naraz — dla prototypowania trzymaj `$fn` niżej (12–24), podnoś dopiero do finalnego eksportu produkcyjnego.
- **`Genus` i `Status` jako bramka drukowalności**: `Genus: 0` i `Status: NoError` w logu renderu to szybki sygnał, że bryła jest zamkniętym manifoldem (drukowalna); `Genus > 0` może oznaczać niezamierzone „dziury” topologiczne (otwory przelotowe są OK i liczą się w Genus — ale nieoczekiwana wysoka wartość dla prostego kształtu to sygnał do przejrzenia operacji boolowskich).
- **Wydajność**: wszystkie testowane modele (proste bryły, tekst, profile 2D) renderowały się w 14–200 ms — dla typowych elementów produktowych/plakietek to praktycznie natychmiastowe; złożone sceny z tysiącami operacji `hull`/`minkowski` na wysokim `$fn` mogą rosnąć do sekund-minut — zabezpieczaj długie renderowania `timeout`.
- **Limit**: brak natywnego STEP (format inżynierski wymiany CAD) — do STEP przejdź przez `freecadcmd` (import STL→konwersja, z utratą precyzji parametrycznej) albo modeluj od razu w FreeCAD/`python-3d`, jeśli STEP jest wymaganym formatem końcowym.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch „model produktu → materiał marketingowy”**: `openscad -D 'parametr=wartość' -o model.stl --export-format binstl` (produkcyjny STL) → `openscad -o podglad.png --colorscheme "Nord Dark" --render=true` (szybki podgląd techniczny) → `blender`/render fotorealistyczny do materiału marketingowego (import STL do Blendera, oświetlenie, materiały, finalny render) — OpenSCAD generuje geometrię, Blender generuje obraz „sprzedażowy”.

**Łańcuch „druk 3D”**: `openscad -o model.3mf` → kontrola w `python-3d` (`trimesh.load('model.3mf'); mesh.is_watertight` — niezależna weryfikacja manifoldowości drugim silnikiem) → przekazanie do slicera (poza zakresem tego serwera, zwykle po stronie klienta).

**Łańcuch „profil 2D → materiał drukowany”**: `openscad -o profil.dxf` (wymiary techniczne) → `resvg`/`inkscape` na eksportowanym SVG (przepis 6) do połączenia z elementami graficznymi marki → finalny PDF przez `scribus`/`weasyprint`.

**Weryfikacja wyniku bez GUI**:
- `openscad --summary all --summary-file wynik.json` — bounding box, liczba wierzchołków/ścian, `geometry.simple` (brak samoprzecięć).
- Log renderu: `Status: NoError` + `Genus: 0` (dla bryły bez zamierzonych otworów) jako bramka drukowalności.
- Niezależna kontrola drugim narzędziem: `f3d model.stl --output kontrola.png` (inny silnik, szybka wizualna kontrola krzyżowa) albo `python-3d` (`trimesh`) do sprawdzenia objętości/środka masy/watertightness.
- Dla profili 2D: liczba `Contours` w logu jako szybka kontrola topologii przed eksportem DXF/SVG.

## 7. Licencja

OpenSCAD: **GNU GPL v2 lub nowsza** — wolne oprogramowanie. Modele wygenerowane przez program (pliki STL/3MF/DXF/SVG/PNG) **nie są objęte licencją programu** — to własny wytwór użytkownika, można go wykorzystywać komercyjnie bez ograniczeń wynikających z licencji OpenSCAD. Fonty użyte w `text()` (np. z `/danaco-nexus/danaco-programs/zasoby/kroje`) mają własne, osobne licencje — sprawdź `manifest.json` katalogu krojów przed użyciem w materiale komercyjnym.
