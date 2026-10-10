---
name: freecad
description: "FreeCAD 1.1.3 z oknem (AppImage, Qt) na danaco-nexus: interfejs graficzny parametrycznego CAD uruchamiany bez pulpitu pod xvfb-run, skrypty z FreeCADGui (widok izometryczny modelu do PNG, otwarcie projektu FCStd, STEP, STL w widoku 3D), a przez nakładkę także dołączone gmsh 4.15 (siatki MES), ccx 2.23 (solver CalculiX), python 3.11 i freecadcmd. Użyj, gdy zlecenie wymaga obrazu modelu z widoku FreeCAD, czegokolwiek z FreeCADGui, siatki MES z pliku STEP, obliczeń CalculiX albo otwarcia projektu w oknie, a także gdy trzeba wybrać między oknem a skryptem. Bryły z wymiarów, pomiary i eksport STEP, IGES, STL bez okna to freecadcmd, proste bryły z kodu openscad, podgląd modelu f3d."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; okno tylko pod xvfb-run -a (ekran :99 wymaga grupy ekran); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0015
  program: freecad
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "1.1.3"
---

# freecad

Polecenie `freecad` uruchamia FreeCAD 1.1.3 z interfejsem graficznym (AppImage z Qt). Na serwerze
bez pulpitu okno żyje pod `xvfb-run -a` tylko na czas polecenia, więc agent używa go do rzeczy,
których nie da konsolowy `freecadcmd`: modułu `FreeCADGui` (widok 3D, zapis obrazu z widoku)
i programów dołączonych do paczki. Dokument `.FCStd` i skrypty Pythona są wspólne z `freecadcmd`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| nakładka | `/danaco-nexus/danaco-programs/bin/freecad` (skrypt AppRun: `PYTHONHOME`, `QT_QPA_PLATFORM=xcb`) |
| programy dołączone | pierwszy argument będący nazwą pliku z `usr/bin` paczki: `gmsh` 4.15.0, `ccx` 2.23, `python` 3.11.14, `freecadcmd` 1.1.3 |
| ekran | `xvfb-run -a freecad …`; ekran `:99` wymaga odczytu `/etc/danaco/ekran/ekran.xauth` (grupa `ekran`) |
| czas startu okna | około 6 s pod `nice -n 10` |

Programy dołączone (`freecad gmsh`, `freecad ccx`, `freecad python`, `freecad freecadcmd`) nie
otwierają okna i działają bez `xvfb-run`.

## Kiedy `freecad`, a kiedy inny program

| Zadanie | Użyj |
|---|---|
| obraz modelu z widoku FreeCAD, skrypt z `FreeCADGui` | `xvfb-run -a freecad skrypt.py` |
| siatka MES z pliku STEP | `freecad gmsh plik.step -3 …` |
| obliczenia wytrzymałościowe CalculiX | `freecad ccx zadanie` |
| bryła z wymiarów, pomiary, eksport STEP, IGES, STL, DXF | `freecadcmd` (szybciej, bez ekranu) |
| proste bryły z kodu | `openscad`, `python-3d` (CadQuery) |
| render produktu, rzeźba, sceny | `blender`, `blender-produkt` |
| szybki podgląd albo render gotowego modelu | `f3d` |
| kompresja modelu pod WWW | `gltfpack`, `gltf-transform` |

## Model mentalny

1. Okno to tylko środek do `FreeCADGui`: skrypt podany jako argument wykonuje się po starcie
   interfejsu i musi sam zamknąć okno (`Gui.getMainWindow().close()`), inaczej polecenie wisi do
   `timeout`.
2. `freecad --version` i `freecad --help` otwierają okno dialogowe i czekają na kliknięcie —
   wersję daje `freecad freecadcmd --version`.
3. Skrypt podany oknu jest importowany jak moduł i zostawia `__pycache__/` obok siebie — kopiuj
   skrypty paczki do katalogu roboczego, zamiast uruchamiać je z `$SKILL_DIR`.
4. Widok trzeba odświeżyć (`Gui.updateGui()`) przed i po zmianie kamery, inaczej `saveImage`
   zapisuje domyślny widok z góry.

## Przepisy

Każdy przepis kopiuje potrzebne skrypty do pustego katalogu i tam je uruchamia.

### Wersja i programy dołączone bez okna

```bash przepis
freecad freecadcmd --version > wersja.txt 2>&1
# opcja-spoza-pomocy: --version — wywołanie z rejestru, sprawdzone 10.10.2026 (4.15.0)
freecad gmsh --version > gmsh.txt 2>&1
freecad ccx -v > ccx.txt 2>&1 || echo "ccx -v: kod $?"
freecad python -c 'import sys; print("python", sys.version.split()[0])' > py.txt 2>&1
grep -m1 FreeCAD wersja.txt; cat gmsh.txt; grep Version ccx.txt; tail -1 py.txt
# oczekiwane: FreeCAD 1.1.3
# oczekiwane: 4.15.0
# oczekiwane: This is Version 2.23
# oczekiwane: ccx -v: kod 201
# oczekiwane: python 3.11.14
```

### Widok izometryczny modelu z okna FreeCAD

```bash przepis
cp "$SKILL_DIR/scripts/widok_izometryczny.py" .
SZEROKOSC=640 WYSOKOSC=480 timeout 120 xvfb-run -a freecad widok_izometryczny.py > log.txt 2>&1
grep zapisano log.txt
python3 -c 'import struct; d = open("widok.png", "rb").read(24); print("png", *struct.unpack(">II", d[16:24]))'
# oczekiwane: zapisano widok.png 640x480, obiektow: 1
# oczekiwane: png 640 480
```

Bez `PLIK` skrypt buduje próbny korpus 100×60×30 mm z otworem. Obejrzyj obraz przed oddaniem:
pusta biała klatka oznacza model poza kadrem albo brak `fitAll()`.

### Projekt FCStd ze skryptu konsolowego w widoku okna

```bash przepis
cp "$SKILL_DIR/scripts/model_z_otworem.py" "$SKILL_DIR/scripts/widok_izometryczny.py" .
PREFIKS=obudowa DLUGOSC=120 freecad freecadcmd model_z_otworem.py > model.txt 2>&1
PLIK=obudowa.FCStd WYNIK=obudowa.png TLO=Transparent timeout 120 xvfb-run -a freecad widok_izometryczny.py > log.txt 2>&1
grep objetosc model.txt; grep zapisano log.txt
# oczekiwane: objetosc 206575.22 mm3
# oczekiwane: zapisano obudowa.png 800x600, obiektow: 3
```

`PLIK` przyjmuje też STEP, IGES i STL. `TLO=Transparent` daje PNG z kanałem alfa do składu.

### Siatka MES z pliku STEP (gmsh z paczki)

```bash przepis
freecad freecadcmd -c "import Part; Part.makeBox(80,50,20).exportStep('$PWD/pudelko.step')" > /dev/null 2>&1
freecad gmsh pudelko.step -3 -clmax 10 -nt 4 -format msh2 -o pudelko.msh > gmsh.log 2>&1
grep -A1 '^\$Elements' pudelko.msh | tail -1 > elementy.txt
test "$(cat elementy.txt)" -gt 100 && echo siatka-utworzona
# oczekiwane: siatka-utworzona
```

`ccx -v` kończy się kodem 201 mimo poprawnego wydruku wersji — w skryptach z `set -e` łap go
`|| true`. `-clmax` to największy bok elementu w milimetrach, `-nt` liczba wątków (na serwerze 4–8).
Format `-format inp` daje wejście dla `ccx`; materiał, utwierdzenia i obciążenia dopisujesz
w pliku `.inp` (opis w `references/okno-ekran-i-nakladka.md`).

### Kontrola modelu przed drukiem

```bash przepis
cp "$SKILL_DIR"/scripts/model_z_otworem.py "$SKILL_DIR"/scripts/dwie_kostki.py "$SKILL_DIR"/scripts/kontrola_bryly.py .
PREFIKS=ok freecad freecadcmd model_z_otworem.py > /dev/null 2>&1
freecad freecadcmd dwie_kostki.py > /dev/null 2>&1
MODELE=$PWD/ok.step:$PWD/dwie.step freecad freecadcmd kontrola_bryly.py > kontrola.log 2>&1 || echo "kod=$?"
tr -s '\t' '\n' < kontrola.log | grep -o 'solids=[0-9]*'
# oczekiwane: solids=1
# oczekiwane: solids=2
```

### Pomiary dokumentu FCStd

```bash przepis
cp "$SKILL_DIR/scripts/model_z_otworem.py" "$SKILL_DIR/scripts/pomiary.py" .
freecad freecadcmd model_z_otworem.py > /dev/null 2>&1
freecad freecadcmd pomiary.py > pomiary.txt 2>&1
grep -e '^pole' -e '^bbox' pomiary.txt
# oczekiwane: pole 22856.64 mm2
# oczekiwane: bbox 100.00 x 60.00 x 30.00 mm
```

### Otwarcie projektu na ekranie człowieka

```bash przepis-bez-uruchomienia
# powód: wymaga ekranu :99 z odczytem /etc/danaco/ekran/ekran.xauth, a okno czeka na człowieka
DISPLAY=:99 XAUTHORITY=/etc/danaco/ekran/ekran.xauth freecad projekt.FCStd
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi do `timeout` | `--version`, `--help` albo skrypt bez zamknięcia okna | `freecad freecadcmd --version`; na końcu skryptu `Gui.getMainWindow().close()` |
| `could not connect to display` | brak ekranu | `xvfb-run -a freecad …` |
| obraz z widokiem z góry mimo `viewIsometric()` | widok nieodświeżony | `Gui.updateGui()` przed i po zmianie kamery |
| `__pycache__/` w katalogu skryptów | skrypt importowany jak moduł | kopiuj skrypt do katalogu roboczego |
| brak wydruków skryptu | bufor stdout przy zamknięciu | `sys.stdout.flush()` przed zamknięciem |
| `ModuleNotFoundError: FreeCADGui` | skrypt uruchomiony w `freecadcmd` | uruchom pod `xvfb-run -a freecad` |
| nieaktualna objętość | brak `doc.recompute()` | przelicz dokument przed pomiarem i zapisem |

Pełny katalog pułapek i łańcuchów narzędzi: `references/pulapki-i-lancuchy-narzedzi.md`.

## Weryfikacja wyniku

1. Obraz z widoku: wymiary PNG zgodne z `SZEROKOSC`×`WYSOKOSC`, obraz obejrzany (model w kadrze).
2. Siatka MES: liczba elementów w sekcji `$Elements` rozsądna dla `-clmax`.
3. Modele: `test -s`, pomiary zgodne z parametrami, `kontrola_bryly.py` z jedną bryłą.
4. Po pracy żadnego `__pycache__/` w `$SKILL_DIR` ani w katalogu projektu.

## Pliki paczki

- [references/okno-ekran-i-nakladka.md](references/okno-ekran-i-nakladka.md) — sięgnij, gdy zadanie wymaga okna, ekranu, `xvfb-run`, gmsh albo `ccx`, albo gdy `freecad` się zawiesza.
- [references/skrypty-part-i-partdesign.md](references/skrypty-part-i-partdesign.md) — sięgnij, gdy piszesz skrypt: kształty, operacje boolowskie, pomiary, PartDesign, import.
- [references/eksport-i-siatki-stl.md](references/eksport-i-siatki-stl.md) — sięgnij, gdy wybierasz format oddania albo gęstość siatki STL.
- [references/kontrola-i-druk-3d.md](references/kontrola-i-druk-3d.md) — sięgnij przed drukiem, wyceną lub wysyłką modelu i przy projektowaniu pod FDM.
- [references/pulapki-i-lancuchy-narzedzi.md](references/pulapki-i-lancuchy-narzedzi.md) — sięgnij, gdy skrypt nie drukuje wyników albo łączysz FreeCAD z innym programem.
- [scripts/widok_izometryczny.py](scripts/widok_izometryczny.py) — skrypt okna: otwiera FCStd, STEP, IGES, STL albo buduje próbkę i zapisuje widok izometryczny do PNG.
- [scripts/model_z_otworem.py](scripts/model_z_otworem.py) — buduje korpus z otworem z wymiarów w zmiennych i zapisuje FCStd, STEP, STL.
- [scripts/pomiary.py](scripts/pomiary.py) — mierzy objętość, pole, wymiary i środek masy dokumentu FCStd.
- [scripts/siatki_stl.py](scripts/siatki_stl.py) — tworzy siatkę grubą i dokładną z jednej bryły.
- [scripts/import_step.py](scripts/import_step.py) — importuje STEP i mierzy obiekty.
- [scripts/wyciagniecie_walca.py](scripts/wyciagniecie_walca.py) — wzorzec PartDesign Body, szkic, Pad.
- [scripts/dwie_kostki.py](scripts/dwie_kostki.py) — tworzy przykład modelu do poprawy (Compound dwóch brył).
- [scripts/kontrola_bryly.py](scripts/kontrola_bryly.py) — kontroluje poprawność, szczelność, wymiary i masę modeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecad` · danaco-id-0015 · plik `SKILL.md`
