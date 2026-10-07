---
skill: freecad
danaco-id: danaco-id-0015
program: freecad
plik: references/pulapki-i-lancuchy-narzedzi.md
temat: "Pułapki skryptów freecadcmd, wydajność, łańcuchy z innymi programami i weryfikacja wyniku"
---

# Pułapki, łańcuchy narzędzi i weryfikacja

## Kiedy czytać ten plik

Czytaj go, gdy skrypt nie drukuje wyników, gdy wynik wygląda na nieaktualny, gdy łączysz
FreeCAD z innym programem (podgląd, render, publikacja WWW) albo planujesz weryfikację
gotowego modelu.

## Pułapki

| Pułapka | Skutek | Zapobieganie |
|---|---|---|
| brak `doc.recompute()` | `Shape.Volume` i inne właściwości pokazują stan sprzed zmiany | wołaj po każdej zmianie geometrii, przed pomiarem i eksportem |
| `sys.exit()` w skrypcie `freecadcmd` | bufor stdout nie jest opróżniany, nie widać żadnego `print` | przed `sys.exit()` zawsze `sys.stdout.flush()` |
| pasek „(NN %)” bez nowej linii | skleja się z wydrukami skryptu | `tr -s '\t' '\n' | grep -v '%)'` |
| `Compound` z kilku brył | STL nieszczelny, `nonmanifold=True` | `fuse()` i `removeSplitter()` przed eksportem |
| zbyt gruba siatka STL | kanciaste otwory i walce | odchylenia 0.05 / 0.1 do druku |
| `freecad --version` w trybie okna | okno dialogowe czeka na kliknięcie | `freecadcmd --version` albo `xvfb-run -a freecad freecadcmd --version` |
| `FreeCADGui` w skrypcie | moduł niedostępny bez okna | tylko `Part`, `PartDesign`, `Mesh`, `Draft` bez widoku |
| długi skrypt w `-c` | kłopotliwe cytowanie, trudna diagnoza | zapisz do pliku `.py` |

Odczyt pułapki z flush: `freecadcmd` zamyka proces tak, że niezapisany bufor się gubi, więc
brak wydruku nie oznacza błędu modelu. Po wykonaniu skryptu zawsze sprawdź też, że pliki
wynikowe istnieją i nie są puste (`test -s plik`).

## Wydajność

Dla modeli produktowych i mechanicznych typowej złożoności (od jednej do kilkunastu operacji
boolowskich) cały skrypt wraz z zapisem FCStd i eksportem STEP oraz STL trwa 0,2 do 0,3 s. Nie
potrzeba `nice`, `ionice` ani `timeout` dla modeli tej skali. Dla bardzo złożonej geometrii
(setki operacji boolowskich, drobna siatka na dużej bryle) zastosuj ogólną zasadę serwera dla
cięższych zadań: ogranicz priorytet i czas, a siatkę generuj dopiero z końcowej bryły.

## Brak fotorealizmu

FreeCAD nie renderuje fotorealistycznie. Do podglądu użyj osobnego programu na wyeksportowanym
STL, a do prawdziwego renderu produktowego przenieś geometrię do `blender`.

## Łańcuchy z innymi programami

1. `freecadcmd` (model z wymiarów) daje STEP dla dostawcy i STL do podglądu wewnętrznego;
   kontrola wizualna: `f3d --output=podglad.png --resolution=400,300 produkt.stl`. STL z
   FreeCAD to zwykła, nieskompresowana siatka i `f3d` otwiera go poprawnie (w przeciwieństwie
   do plików skompresowanych przez `gltfpack`).
2. STL z FreeCAD do `blender` (materiały, render) daje grafikę produktową.
3. STL dokładny przez `blender` albo `python-3d` do glTF, potem `gltfpack`, publikuje model na
   stronie (`model-viewer` albo three.js).
4. Wybór metody pozyskania modelu: fotogrametria (`colmap` i OpenMVS) dla obiektu, który
   istnieje fizycznie, `freecadcmd` dla obiektu projektowanego od zera z wymiarów.
5. Import STEP od klienta, pomiar, decyzja o dalszym przetwarzaniu (np. czy część mieści się w
   polu roboczym drukarki).

Czego FreeCAD nie robi: rzeźbienia organicznego i postaci (`blender`), samego podglądu
gotowego modelu (`f3d`), kompresji pod WWW (`gltfpack`), rekonstrukcji ze zdjęć (`colmap`),
prostych brył z kodu bez zależności od FreeCAD (`openscad`, `python-3d`).

## Weryfikacja wyniku

| Sprawdzian | Co potwierdza |
|---|---|
| `Shape.Volume`, `.Area`, `.BoundBox` | zgodność z parametrami modelu; rozbieżność to błąd kolejności operacji |
| `isValid()` obiektu PartDesign | wyciągnięcie nie jest samoprzecinającą się bryłą |
| liczba encji w logu STEP | eksport nie jest pusty ani trywialny |
| `CountFacets` siatki | gęstość zgodna z zamierzeniem |
| kontrola z `kontrola-i-druk-3d.md` | szczelność i liczba brył |
| render kontrolny w `f3d` | model wygląda poprawnie, nie tylko liczby się zgadzają |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecad` · danaco-id-0015 · plik `references/pulapki-i-lancuchy-narzedzi.md`
