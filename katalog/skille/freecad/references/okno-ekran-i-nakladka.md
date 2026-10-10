---
skill: freecad
danaco-id: danaco-id-0015
program: freecad
plik: references/okno-ekran-i-nakladka.md
temat: "Praca w oknie FreeCAD: ekran :99, xvfb-run, nakładka freecad i dołączone gmsh, ccx, python"
---

# Okno FreeCAD, ekran i nakładka `freecad`

## Kiedy czytać ten plik

Czytaj go, gdy zadanie wymaga okna FreeCAD (otwarcie projektu `.FCStd` w interfejsie graficznym),
gdy polecenie `freecad` zawiesza się albo nic nie robi, gdy potrzebny jest solver CalculiX albo
siatka gmsh z paczki FreeCAD, oraz gdy musisz zdecydować, czy użyć `freecad`, czy `freecadcmd`.
Do skryptowania brył, pomiarów i eksportu czytaj `skrypty-part-i-partdesign.md`.

## Czym jest polecenie `freecad`

`/danaco-nexus/danaco-programs/bin/freecad` to nakładka na FreeCAD 1.1.3 w postaci AppImage z interfejsem
Qt. Pierwszy argument nakładki może być plikiem projektu albo nazwą programu dołączonego do
paczki. Z rejestru wynikają trzy zastosowania nakładki:

- praca w oknie FreeCAD na ekranie `:99`;
- otwarcie projektu `.FCStd` w interfejsie graficznym (`freecad projekt.FCStd`);
- uruchomienie programów dołączonych do paczki: `gmsh` (siatki MES), `ccx` (solver CalculiX)
  i `python`, np. `freecad gmsh --version`.

Nakładka uruchamia też `freecadcmd` jako program dołączony (`freecad freecadcmd --version` daje
`FreeCAD 1.1.3 Revision: 20260725`). Programy dołączone nie otwierają okna i nie potrzebują
`xvfb-run`; sprawdzone 10.10.2026: `gmsh` 4.15.0, `ccx` 2.23, `python` 3.11.14.

## Wymagania okna

Okno FreeCAD potrzebuje serwera ekranu. Są dwie drogi:

| Droga | Kiedy | Uwaga |
|---|---|---|
| ekran `:99` z plikiem `/etc/danaco/ekran/ekran.xauth` | praca człowieka przy pulpicie | nakładka musi móc odczytać plik `ekran.xauth`; agent nie ma do ekranu `:99` dostępu |
| `xvfb-run -a freecad ...` | uruchomienie bez prawdziwego pulpitu, np. w skrypcie albo na maszynie bez ekranu | `-a` wybiera wolny numer ekranu; okno istnieje tylko na czas polecenia |

Wniosek praktyczny: agent nie pracuje w oknie interaktywnie, ale może wykonać w nim skrypt
z modułem `FreeCADGui` pod `xvfb-run -a freecad skrypt.py`. Skrypt musi sam zamknąć okno
(`Gui.getMainWindow().close()`), a obraz z widoku zapisuje `activeView().saveImage(...)` po
`Gui.updateGui()`. Wzorzec: `scripts/widok_izometryczny.py`.

## Dlaczego `freecad --version` jest zakazane w skryptach

W trybie okna `freecad --version` pokazuje okno dialogowe i czeka na kliknięcie. W skrypcie
albo w zadaniu w tle oznacza to polecenie, które nigdy się nie kończy. Do odczytu wersji użyj
postaci `xvfb-run -a freecad freecadcmd --version` pod `timeout`, albo samego
`freecadcmd --version`.

## Wybór polecenia według zadania

| Zadanie | Polecenie | Powód |
|---|---|---|
| model produktu z wymiarami do STEP albo STL | `freecadcmd skrypt.py` | bez okna, ułamki sekundy |
| objętość, pole powierzchni, wymiary bryły ze STEP | `freecadcmd skrypt.py` | pomiar na obiekcie `Shape` |
| konwersja STEP do STL | `freecadcmd skrypt.py` | `Part.export` i `Mesh.export` |
| otwarcie projektu do ręcznej edycji | `freecad projekt.FCStd` | tylko z ekranem |
| siatka MES | `freecad gmsh ...` | gmsh z paczki FreeCAD |
| solver CalculiX | `freecad ccx ...` | ccx z paczki FreeCAD |
| proste bryły z kodu bez FreeCAD | `openscad` albo `python-3d` (CadQuery) | lżejsze narzędzia |
| organiczne kształty, rzeźbienie | `blender` | FreeCAD to modeler inżynierski |

## Siatka MES i solver

Paczka FreeCAD niesie gmsh i CalculiX, więc analiza wytrzymałościowa mieści się w jednym
programie: geometria powstaje w FreeCAD (STEP), siatkę tworzy gmsh, obliczenia wykonuje `ccx`.

| Krok | Polecenie |
|---|---|
| siatka objętościowa | `freecad gmsh model.step -3 -clmax 5 -nt 4 -format msh2 -o model.msh` |
| siatka dla CalculiX | `freecad gmsh model.step -3 -clmax 5 -nt 4 -format inp -o model.inp` |
| obliczenia | `freecad ccx zadanie` (czyta `zadanie.inp`, pisze `zadanie.frd` i `zadanie.dat`) |

Plik `.inp` z gmsh zawiera tylko węzły i elementy; materiał (`*MATERIAL`, `*ELASTIC`),
przypisanie (`*SOLID SECTION`), utwierdzenia (`*BOUNDARY`) i krok obciążenia (`*STEP`, `*STATIC`,
`*CLOAD`) dopisujesz sam. Do zadań, w których wystarcza wymiar i objętość, MES jest zbędny:
zacznij od pomiarów (`skrypty-part-i-partdesign.md`).

## Przekazywanie plików między oknem a agentem

1. Agent buduje model skryptem `freecadcmd` i zapisuje `.FCStd` oraz `.step` w katalogu projektu.
2. Człowiek otwiera plik poleceniem `freecad projekt.FCStd` na swoim ekranie, poprawia model.
3. Agent odczytuje poprawiony `.FCStd` skryptem pomiarowym i ponownie eksportuje STEP albo STL.

Dokument `.FCStd` jest wspólnym formatem obu poleceń, więc nic nie wymaga konwersji. Skrypt
modelu zapisuje dokument funkcją `doc.saveAs(...)`; szczegóły szkieletu skryptu w pliku
`skrypty-part-i-partdesign.md`.

## Diagnoza typowych kłopotów

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| polecenie wisi bez końca | okno dialogowe czeka na kliknięcie (np. po `--version`) | przerwij, użyj `freecadcmd` |
| błąd połączenia z ekranem | brak ekranu `:99` albo brak odczytu `ekran.xauth` | uruchom pod `xvfb-run -a` albo użyj `freecadcmd` |
| skrypt w oknie wykonał się, ale polecenie wisi | okno nie zostało zamknięte | `Gui.getMainWindow().close()` na końcu skryptu |
| `__pycache__/` obok skryptu | okno importuje skrypt jak moduł | kopiuj skrypt do katalogu roboczego |
| import `FreeCADGui` kończy się błędem w skrypcie | `freecadcmd` nie ma modułów interfejsu | zostań przy `Part`, `PartDesign`, `Mesh`, `Draft` bez widoku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecad` · danaco-id-0015 · plik `references/okno-ekran-i-nakladka.md`
