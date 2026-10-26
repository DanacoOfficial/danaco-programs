---
skill: freecadcmd
danaco-id: danaco-id-0016
program: freecadcmd
plik: references/skrypty-part-i-partdesign.md
temat: "Skrypty Pythona dla freecadcmd: szkielet, moduł Part, PartDesign, pomiary, import STEP"
---

# Skrypty Pythona: Part, PartDesign, pomiary i import

## Spis treści

1. Szkielet skryptu
2. Podstawowe kształty i operacje boolowskie
3. Pomiary na obiekcie Shape
4. PartDesign: Body, szkic, Pad
5. Import pliku CAD
6. Parametryzacja i pętle wariantów
7. Co działa bez okna, a co nie

## Kiedy czytać ten plik

Czytaj go, gdy piszesz albo poprawiasz skrypt modelujący, mierzący albo importujący bryły.
Gotowe skrypty leżą w `$SKILL_DIR/scripts/`; ten plik tłumaczy, co robią i jak je zmieniać.
Eksport do STL i gęstość siatki opisuje `eksport-i-siatki-stl.md`, kontrolę przed drukiem
`kontrola-i-druk-3d.md`, a sposób uruchamiania `uruchamianie-bez-okna.md`.

## 1. Szkielet skryptu

Cała logika modelowania idzie do pliku `.py` przekazanego jako argument pozycyjny:
`freecadcmd skrypt.py`. Flagi wiersza poleceń nie sterują modelem. Ścieżki wejścia i wyjścia
mogą być względne (względem katalogu, z którego uruchomiono polecenie) albo bezwzględne;
w skryptach współdzielonych między zadaniami bezpieczniejsze są bezwzględne.

```python
import FreeCAD as App
import Part

doc = App.newDocument("NazwaProjektu")
# budowa geometrii
doc.recompute()                      # zawsze po zmianach, przed pomiarem i eksportem
doc.saveAs("/sciezka/plik.FCStd")    # natywny format FreeCAD, do dalszej edycji
Part.export([obiekt], "/sciezka/plik.step")
```

`doc.recompute()` jest obowiązkowe: bez niego właściwości typu `Shape.Volume` mogą pokazywać
stan sprzed ostatniej zmiany parametrów. Krótkie fragmenty uruchamia się też przez
`freecadcmd -c "kod"` (przykład z rejestru:
`freecadcmd -c "import Part; Part.makeBox(80,50,20).exportStep('pudelko.step')"`), ale
skrypt dłuższy niż kilka wierszy zapisuj do pliku.

## 2. Podstawowe kształty i operacje boolowskie

| Wywołanie | Znaczenie |
|---|---|
| `doc.addObject("Part::Box", "Nazwa")` | prostopadłościan; właściwości `Length`, `Width`, `Height` |
| `doc.addObject("Part::Cylinder", "Nazwa")` | walec; `Radius`, `Height` |
| `doc.addObject("Part::Sphere", "Nazwa")` | kula; `Radius` |
| `doc.addObject("Part::Cut", "Nazwa")` | odejmowanie; `Base` i `Tool` |
| `doc.addObject("Part::Fuse", "Nazwa")` | suma brył |
| `doc.addObject("Part::Common", "Nazwa")` | część wspólna |
| `obiekt.Placement.Base = App.Vector(x, y, z)` | położenie obiektu |

Wzorzec produktu: korpus plus narzędzie do odjęcia. W `scripts/model_z_otworem.py` korpus
100 x 60 x 30 mm traci walec o promieniu 10 mm, którego oś przechodzi przez środek podstawy;
walec jest wyższy od korpusu i przesunięty o -5 mm w osi Z, żeby przebił go na wylot bez
cienkiej błony na krawędzi. Ta zasada (narzędzie wystaje poza korpus z obu stron) dotyczy
każdego otworu przelotowego.

Szybkie bryły bez dokumentu tworzą funkcje modułu `Part`: `Part.makeBox(dlugosc, szerokosc,
wysokosc, punkt)` i `Part.makeCompound([ksztalt, ...])`. Obiekt dokumentu bez cechy
parametrycznej uzyskasz przez `doc.addObject("Part::Feature", "Nazwa")` i przypisanie
`obiekt.Shape = ksztalt`, jak w `scripts/dwie_kostki.py`.

## 3. Pomiary na obiekcie Shape

| Właściwość | Znaczenie |
|---|---|
| `shape.Volume` | objętość w mm³ |
| `shape.Area` | pole powierzchni w mm² |
| `shape.BoundBox.XLength`, `.YLength`, `.ZLength` | wymiary prostopadłościanu otaczającego |
| `shape.CenterOfMass` | środek masy (wektor) |
| `shape.isValid()` | poprawność geometryczna |

Wartości odniesienia dla modelu z `scripts/model_z_otworem.py`: objętość 170575.22 mm³, pole
powierzchni 22856.64 mm², wymiary 100.00 x 60.00 x 30.00 mm. Zgodność z zadanymi wymiarami
korpusu potwierdza poprawną budowę; rozbieżność zwykle wskazuje złą kolejność operacji
boolowskich albo brak `doc.recompute()`. Pomiary wykonuje `scripts/pomiary.py` na dokumencie
z zmiennej `FCSTD`. Pomiar na dokumencie otwartym z pliku
(`App.openDocument("/sciezka/produkt.FCStd")`) jest wiarygodnym sprawdzianem przed wyceną
materiału.

## 4. PartDesign: Body, szkic, Pad

Przepływ szkic, potem cecha odzwierciedla pracę w klasycznym CAD i nadaje się, gdy model ma
być dalej edytowany parametrycznie w oknie:

```python
bryla = doc.addObject("PartDesign::Body", "Bryla")
szkic = bryla.newObject("Sketcher::SketchObject", "Szkic")
szkic.AttachmentSupport = (doc.getObject("XY_Plane"), [""])
szkic.MapMode = "FlatFace"
szkic.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), promien), False)
wyciagniecie = bryla.newObject("PartDesign::Pad", "Wyciagniecie")
wyciagniecie.Profile = szkic
wyciagniecie.Length = wysokosc
```

Kontrola: `wyciagniecie.isValid()` ma zwrócić `True`, a objętość walca o promieniu 15 mm i
wysokości 50 mm wynosi 35342.92 mm³, czyli π·15²·50 (wynik analityczny około 35343). Pełny
skrypt: `scripts/wyciagniecie_walca.py`. Dla prostych brył z kilku operacji boolowskich przepływ
`Part` jest krótszy; PartDesign wybieraj, gdy człowiek będzie edytował szkic.

## 5. Import pliku CAD

Moduł `Import` wczytuje STEP, IGES i BREP do dokumentu:

```python
import Import
Import.insert("/sciezka/od_klienta.step", doc.Name)
```

Po imporcie przejdź po `doc.Objects` i dla obiektów mających `Shape` odczytaj `Volume` oraz
`BoundBox` (`scripts/import_step.py`). Pierwszy pomiar dostarczonego modelu jest kontrolą przed
dalszą pracą: porównaj wymiary z limitami drukarki albo zamówienia, a objętość z oczekiwaną
masą. Dla plików siatkowych (STL, OBJ, PLY) użyj kontroli z `kontrola-i-druk-3d.md`, bo siatka
nie jest bryłą parametryczną.

## 6. Parametryzacja i pętle wariantów

Wymiary zapisuj jako zmienne na początku skryptu albo czytaj ze zmiennych środowiskowych, jak
`PREFIKS` w `scripts/model_z_otworem.py`. Wariant z innym luzem, grubością ścianki albo
średnicą otworu to wtedy jedna zmienna, a nie ręczne przerysowanie. Cały proces dla modeli
produktowych (kilkanaście operacji boolowskich) trwa ułamki sekund, więc generowanie wielu
wariantów w pętli nie jest wąskim gardłem. Każdy wariant zapisuj pod osobnym prefiksem nazwy
pliku i mierz go skryptem pomiarowym.

## 7. Co działa bez okna, a co nie

Dostępne w `freecadcmd`: `Part`, `PartDesign`, `Mesh`, `MeshPart`, `Import`, `Draft` bez widoku.
Niedostępne: moduły interfejsu (`FreeCADGui`), czyli widoki 3D, zrzuty ekranu i interaktywna
edycja szkiców. Zrzut modelu zrób osobnym programem na wyeksportowanym STL (łańcuchy w
`pulapki-i-lancuchy-narzedzi.md`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecadcmd` · danaco-id-0016 · plik `references/skrypty-part-i-partdesign.md`
