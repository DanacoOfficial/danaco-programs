---
name: freecad
description: "FreeCAD 1.1.3 z oknem (AppImage, Qt) na serwerze Danaco: parametryczny CAD, szkice, złożenia, rysunki techniczne, otwieranie projektów .FCStd, a przez nakładkę także dołączone gmsh (siatki MES), ccx (solver CalculiX) i python. Użyj, gdy zlecenie dotyczy pracy w oknie FreeCAD na ekranie, otwarcia projektu FCStd w interfejsie graficznym, siatki MES albo obliczeń CalculiX, a także gdy trzeba wybrać między oknem a skryptem. Do pracy agenta, skryptów, brył z wymiarów, pomiarów i eksportu STEP, IGES, STL, DXF użyj freecadcmd, nie freecad. Nie do rzeźbienia organicznego (blender) ani samego podglądu modelu (f3d)."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program freecad: LGPL-2.1-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie (okno wymaga ekranu :99 albo xvfb-run); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0015
  program: freecad
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "1.1.3"
---

# freecad

## Do czego służy

Polecenie `freecad` uruchamia FreeCAD 1.1.3 z oknem: parametryczny modeler CAD ze szkicami,
złożeniami i rysunkami technicznymi. Nakładka `/danaco-nexus/danaco-programs/bin/freecad` pakuje program jako
AppImage z interfejsem Qt i uruchamia także programy dołączone do paczki: `gmsh` (siatki MES),
`ccx` (solver CalculiX) i `python`. FreeCAD pracuje na dokładnych wymiarach i relacjach
parametrycznych (szkic i wyciągnięcie, operacje boolowskie, otwory o zadanym promieniu), czyli tak,
jak projektuje się opakowania, obudowy, uchwyty i proste mechanizmy.

To program okienkowy dla człowieka, nie narzędzie pracy agenta. Wszystko, co agent robi bez
okna, robi poleceniem `freecadcmd` z tego samego FreeCAD 1.1.3; ten skill opisuje oba tryby, bo
dokument `.FCStd` i skrypty Pythona są wspólne.

## Kiedy `freecad`, a kiedy inny program

| Zadanie | Użyj | Uwaga |
|---|---|---|
| praca w oknie FreeCAD, ręczna edycja szkiców i złożeń | `freecad` | wymaga ekranu `:99` |
| otwarcie projektu `.FCStd` w interfejsie graficznym | `freecad projekt.FCStd` | agent nie ma dostępu do `:99` |
| siatka MES, solver CalculiX z paczki FreeCAD | `freecad gmsh ...`, `freecad ccx ...` | opcje czytaj z pomocy programu na maszynie z ekranem |
| bryły z wymiarów, pomiary, eksport STEP, IGES, STL, DXF w skrypcie | `freecadcmd` | bez okna; osobny skill `freecadcmd` |
| proste bryły z kodu | `openscad` albo `python-3d` (CadQuery) | lżejsze |
| rzeźbienie, postacie, sceny artystyczne | `blender` | FreeCAD to precyzja wymiarowa |
| sam podgląd albo render gotowego modelu | `f3d` | szybszy do tego jednego zadania |
| kompresja modelu pod WWW | `gltfpack` | FreeCAD nie eksportuje skompresowanego GLB |
| rekonstrukcja 3D ze zdjęć | `colmap` i OpenMVS | FreeCAD projektuje od zera |

## Instalacja i ścieżki na serwerze

- Polecenie: `freecad` w `/danaco-nexus/danaco-programs/bin` (PATH na danaco-nexus); działa też `freecadcmd`.
- Wersja: FreeCAD 1.1.3 (AppImage, Qt).
- Okno wymaga ekranu `:99` i odczytu pliku `/etc/danaco/ekran/ekran.xauth`. Bez prawdziwego
  pulpitu użyj `xvfb-run -a freecad ...`.
- Wynik rejestru z 2026-10-01: program działa; próba
  `timeout 30 xvfb-run -a freecad freecadcmd --version 2>&1 | grep -q '^FreeCAD'`.
- Skrypty w tej paczce: `$SKILL_DIR/scripts/` (opis w sekcji „Pliki paczki”).

## Najważniejsze wywołania

| Wywołanie | Działanie |
|---|---|
| `freecad projekt.FCStd` | otwiera projekt w oknie |
| `freecad gmsh --version` | uruchamia dołączony gmsh (przykład z rejestru) |
| `freecad freecadcmd --version` | wersja bez okna; używaj pod `xvfb-run -a` i `timeout` |
| `freecadcmd skrypt.py` | wykonuje skrypt Pythona bez okna |
| `freecadcmd -c "kod"` | wykonuje krótki kod Pythona |

Zakaz: `freecad --version` w trybie okna. Pokazuje okno dialogowe i czeka na kliknięcie, więc
polecenie w skrypcie nigdy się nie kończy. Szczegóły, diagnoza i wybór polecenia:
`references/okno-ekran-i-nakladka.md`.

## Szkielet skryptu

```python
import FreeCAD as App
import Part

doc = App.newDocument("Projekt")
# budowa geometrii
doc.recompute()
doc.saveAs("projekt.FCStd")
Part.export([obiekt], "projekt.step")
```

Zawsze `doc.recompute()` przed pomiarem i eksportem. Pełne API (Part, PartDesign, import,
pomiary): `references/skrypty-part-i-partdesign.md`.

## Przepisy

Przepisy uruchamiane wywołują `freecadcmd` i skrypty z `$SKILL_DIR/scripts/`; w pustym katalogu
tworzą własne dane. Wartości oczekiwane pochodzą z pomiarów zapisanych w poprzedniej wersji skilla.

### Wersja FreeCAD bez okna

```bash przepis
timeout 30 xvfb-run -a freecad freecadcmd --version 2>&1 | grep '^FreeCAD'
# oczekiwane: FreeCAD
```

### Model produktu: prostopadłościan z otworem

```bash przepis
freecadcmd $SKILL_DIR/scripts/model_z_otworem.py
test -s produkt.step && test -s produkt.stl && test -s produkt.FCStd && echo pliki-utworzone
# oczekiwane: objetosc 170575.22 mm3
# oczekiwane: pliki-utworzone
```

### Pomiary geometrii z dokumentu FCStd

```bash przepis
freecadcmd $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
freecadcmd $SKILL_DIR/scripts/pomiary.py
# oczekiwane: pole 22856.64 mm2
# oczekiwane: bbox 100.00 x 60.00 x 30.00 mm
```

### Dwie siatki STL: podgląd i druk

```bash przepis
freecadcmd $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
freecadcmd $SKILL_DIR/scripts/siatki_stl.py
test -s podglad.stl && test -s druk.stl && echo siatki-utworzone
# oczekiwane: dokladna: 520 trojkatow
# oczekiwane: siatki-utworzone
```

### Eksport STEP dla dostawcy

```bash przepis
freecadcmd -c "import Part; Part.makeBox(80,50,20).exportStep('pudelko.step')"
test -s pudelko.step && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### Import STEP i pomiar

```bash przepis
freecadcmd $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
freecadcmd $SKILL_DIR/scripts/import_step.py
# oczekiwane: bbox 100.00 x 60.00 x 30.00 mm
```

### PartDesign: Body, szkic, Pad

```bash przepis
freecadcmd $SKILL_DIR/scripts/wyciagniecie_walca.py
# oczekiwane: poprawne True
# oczekiwane: objetosc 35342.92 mm3
```

### Kontrola modelu przed drukiem

```bash przepis
PREFIKS=ok freecadcmd $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
freecadcmd $SKILL_DIR/scripts/dwie_kostki.py
MODELE=$PWD/ok.step:$PWD/dwie.step:$PWD/dwie.stl \
  freecadcmd $SKILL_DIR/scripts/kontrola_bryly.py 2>&1 \
  | tr -s '\t' '\n' | grep -v -e '%)' -e '^\s*$' -e Checking
# oczekiwane: solids=1
# oczekiwane: solids=2
# oczekiwane: nonmanifold=True
```

### Otwarcie projektu w oknie

```bash przepis-bez-uruchomienia
# powód: wymaga ekranu :99 i odczytu /etc/danaco/ekran/ekran.xauth, okno czeka na człowieka
freecad projekt.FCStd
```

### Dołączony gmsh

```bash przepis-bez-uruchomienia
# powód: wynik zależy od ekranu i wersji gmsh w paczce, której źródła nie podają
# opcja-spoza-pomocy: --version — wywołanie freecad gmsh --version podaje rejestr
freecad gmsh --version
```

## Najczęstsze pułapki

- `freecad --version` w trybie okna zawiesza polecenie (okno dialogowe); do wersji `freecadcmd`.
- Brak `doc.recompute()` daje nieaktualne `Shape.Volume`.
- `sys.exit()` w skrypcie gubi wydruki; przed nim `sys.stdout.flush()`.
- `Compound` z kilku brył daje nieszczelny STL (`nonmanifold=True`); scal `fuse()` i `removeSplitter()`.
- `FreeCADGui` jest niedostępny w `freecadcmd`; tylko `Part`, `PartDesign`, `Mesh`, `Draft` bez widoku.
- Zbyt gruba siatka STL daje kanciaste otwory: do druku odchylenia 0.05 / 0.1.

Pełny katalog pułapek i łańcuchów narzędzi: `references/pulapki-i-lancuchy-narzedzi.md`.

## Weryfikacja wyniku

1. Pliki wynikowe istnieją i nie są puste: `test -s plik`.
2. Objętość, pole i wymiary zgadzają się z parametrami modelu (`scripts/pomiary.py`).
3. Dla PartDesign `isValid()` zwraca `True`.
4. Przed drukiem, wyceną i wysyłką: `scripts/kontrola_bryly.py`, kod 0 (`references/kontrola-i-druk-3d.md`).
5. Liczba trójkątów siatki (`CountFacets`) odpowiada zamierzonej gęstości.

## Licencja programu

FreeCAD jest wydawany na licencji GNU LGPL w wersji 2.1 lub nowszej. Użycie komercyjne jest
dozwolone bez ograniczeń, a model wygenerowany albo przetworzony programem pozostaje własnością
projektu. Dołączone gmsh i CalculiX mają własne licencje; sprawdź je przed redystrybucją paczki.

## Pliki paczki

- [references/okno-ekran-i-nakladka.md](references/okno-ekran-i-nakladka.md) — sięgnij, gdy zadanie wymaga okna, ekranu `:99`, `xvfb-run`, gmsh albo `ccx`, albo gdy `freecad` się zawiesza.
- [references/skrypty-part-i-partdesign.md](references/skrypty-part-i-partdesign.md) — sięgnij, gdy piszesz skrypt: kształty, operacje boolowskie, pomiary, PartDesign, import.
- [references/eksport-i-siatki-stl.md](references/eksport-i-siatki-stl.md) — sięgnij, gdy wybierasz format oddania albo gęstość siatki STL.
- [references/kontrola-i-druk-3d.md](references/kontrola-i-druk-3d.md) — sięgnij przed drukiem, wyceną lub wysyłką modelu i przy projektowaniu pod FDM.
- [references/pulapki-i-lancuchy-narzedzi.md](references/pulapki-i-lancuchy-narzedzi.md) — sięgnij, gdy skrypt nie drukuje wyników albo łączysz FreeCAD z innym programem.
- [scripts/model_z_otworem.py](scripts/model_z_otworem.py) — buduje korpus z otworem i zapisuje FCStd, STEP, STL.
- [scripts/pomiary.py](scripts/pomiary.py) — mierzy objętość, pole, wymiary i środek masy dokumentu FCStd.
- [scripts/siatki_stl.py](scripts/siatki_stl.py) — tworzy siatkę grubą i dokładną z jednej bryły.
- [scripts/import_step.py](scripts/import_step.py) — importuje STEP i mierzy obiekty.
- [scripts/wyciagniecie_walca.py](scripts/wyciagniecie_walca.py) — wzorzec PartDesign Body, szkic, Pad.
- [scripts/dwie_kostki.py](scripts/dwie_kostki.py) — tworzy przykład modelu do poprawy (Compound dwóch brył).
- [scripts/kontrola_bryly.py](scripts/kontrola_bryly.py) — kontroluje poprawność, szczelność, wymiary i masę modeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecad` · danaco-id-0015 · plik `SKILL.md`
