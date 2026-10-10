---
name: freecadcmd
description: "FreeCAD 1.1.3 bez okna (freecadcmd): skrypty Pythona z modułami Part, PartDesign i Mesh, czyli bryły parametryczne z wymiarów, pomiary (objętość, masa, pole powierzchni, wymiary), import i eksport STEP, IGES, STL, DXF, siatki STL o kontrolowanej gęstości i kontrola modelu przed drukiem. Użyj, gdy trzeba wygenerować model produktu (opakowanie, obudowa, uchwyt) z parametrów, policzyć objętość albo pole bryły ze STEP, skonwertować STEP do STL, sprawdzić wymiary pliku od klienta albo zrobić CAD skryptem bez okna. Nie do pracy w oknie (freecad), prostych brył z kodu (openscad, python-3d), rzeźbienia organicznego (blender) ani samego podglądu (f3d)."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez ekranu; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0016
  program: freecadcmd
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "1.1.3"
---

# freecadcmd

## Do czego służy

Polecenie `freecadcmd` to bezokienna, konsolowa wersja FreeCAD 1.1.3: pełny parametryczny system
CAD sterowany skryptami Pythona. Operuje na dokładnych wymiarach i relacjach parametrycznych
(szkic i wyciągnięcie, operacje boolowskie, otwory o zadanym promieniu), czyli tak, jak projektuje
się opakowania, obudowy, uchwyty i proste mechanizmy. Mocne strony:

- modelowanie programowe brył: `Part` (kształty podstawowe, `Cut`, `Fuse`, `Common`) i `PartDesign`
  (szkic, potem cecha);
- dokładne pomiary: objętość, pole powierzchni, wymiary, środek masy wprost z obiektu `Shape`;
- eksport do STEP i IGES (dokładna geometria) oraz STL (siatka o kontrolowanej gęstości);
- import istniejących plików CAD do pomiaru, modyfikacji i konwersji;
- bardzo szybki przebieg: 0,2 do 0,3 s dla typowego modelu z pełnym eksportem.

FreeCAD z oknem nie jest programem katalogu (serwer nie ma ekranu); dokument `.FCStd` z `freecadcmd` otworzy FreeCAD na stacji roboczej.

## Kiedy `freecadcmd`, a kiedy inny program

| Zadanie | Użyj | Uwaga |
|---|---|---|
| model produktu z wymiarami do STEP albo STL | `freecadcmd` | skrypt Pythona |
| objętość albo pole powierzchni bryły z pliku STEP | `freecadcmd` | `scripts/import_step.py`, `scripts/pomiary.py` |
| konwersja STEP do STL w skrypcie | `freecadcmd` | `references/eksport-i-siatki-stl.md` |
| kontrola dostarczonego modelu przed drukiem | `freecadcmd` | `scripts/kontrola_bryly.py` |
| praca w oknie, ręczna edycja szkiców | FreeCAD na stacji roboczej | serwer nie ma ekranu |
| proste bryły z kodu | `openscad` albo `python-3d` (CadQuery) | lżejsze |
| rzeźbienie, postacie, sceny artystyczne | `blender` | FreeCAD to precyzja wymiarowa |
| sam podgląd albo render gotowego modelu | `f3d` | szybszy do tego jednego zadania |
| kompresja modelu pod WWW | `gltfpack` | FreeCAD nie eksportuje skompresowanego GLB |
| rekonstrukcja 3D ze zdjęć | `colmap` i OpenMVS | FreeCAD projektuje od zera |

## Instalacja i ścieżki na serwerze

- Polecenie: `freecadcmd` w `/danaco-nexus/danaco-programs/bin` (PATH na danaco-nexus).
- Wersja: FreeCAD 1.1.3; wersję podaje `freecadcmd --version`.
- Nie wymaga ekranu ani `xvfb-run`.
- Wynik rejestru z 2026-10-01: program działa; próba `freecadcmd --version >/dev/null 2>&1`.
- Skrypty paczki: `$SKILL_DIR/scripts/` (opis w sekcji „Pliki paczki”).

## Najważniejsze wywołania

| Wywołanie | Działanie |
|---|---|
| `freecadcmd skrypt.py` | wykonuje skrypt Pythona (zostawia `__pycache__/` obok skryptu) |
| `bash $SKILL_DIR/scripts/uruchom.sh skrypt.py` | to samo przez `runpy`, bez `__pycache__/` |
| `freecadcmd -c "kod"` | wykonuje krótki kod Pythona |
| `freecadcmd --version` | wypisuje wersję |
| `ZMIENNA=wartosc freecadcmd skrypt.py` | przekazuje dane skryptowi przez środowisko |

Przykład z rejestru:
`freecadcmd -c "import Part; Part.makeBox(80,50,20).exportStep('pudelko.step')"`. Długie skrypty
zapisuj do pliku zamiast `-c`. Szczegóły uruchamiania, ścieżek i kodów zakończenia:
`references/uruchamianie-bez-okna.md`.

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

Przepisy uruchamiane używają skryptów z `$SKILL_DIR/scripts/` i w pustym katalogu tworzą własne
dane. Wartości oczekiwane pochodzą z pomiarów zapisanych w poprzedniej wersji skilla.

### Wersja FreeCAD

```bash przepis
freecadcmd --version 2>&1 | grep '^FreeCAD'
# oczekiwane: FreeCAD
```

### Model produktu: prostopadłościan z otworem

```bash przepis
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py
test -s produkt.step && test -s produkt.stl && test -s produkt.FCStd && echo pliki-utworzone
# oczekiwane: objetosc 170575.22 mm3
# oczekiwane: pliki-utworzone
```

### Pomiary geometrii z dokumentu FCStd

```bash przepis
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/pomiary.py
# oczekiwane: pole 22856.64 mm2
# oczekiwane: bbox 100.00 x 60.00 x 30.00 mm
```

### Dwie siatki STL: podgląd i druk

```bash przepis
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/siatki_stl.py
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
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/import_step.py
# oczekiwane: bbox 100.00 x 60.00 x 30.00 mm
```

### PartDesign: Body, szkic, Pad

```bash przepis
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/wyciagniecie_walca.py
# oczekiwane: poprawne True
# oczekiwane: objetosc 35342.92 mm3
```

### Kontrola modelu przed drukiem

```bash przepis
PREFIKS=ok bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py > /dev/null
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/dwie_kostki.py
MODELE=$PWD/ok.step:$PWD/dwie.step:$PWD/dwie.stl \
  bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/kontrola_bryly.py > kontrola.log 2>&1 || echo "kod=$?"
tr -s '\t' '\n' < kontrola.log | grep -v -e '%)' -e '^\s*$' -e Checking
# oczekiwane: solids=1
# oczekiwane: solids=2
# oczekiwane: nonmanifold=True
# oczekiwane: kod=1
```

### Wariant parametryczny przez zmienne

```bash przepis
PREFIKS=wariant DLUGOSC=120 SZEROKOSC=80 bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py
test -s wariant.step && echo wariant-utworzony
# oczekiwane: wariant-utworzony
```

### Kontrola wizualna w f3d

```bash przepis-bez-uruchomienia
# powód: wymaga programu f3d poza zakresem tego skilla; wynik zależy od jego renderera
bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/model_z_otworem.py
f3d --output=podglad.png --resolution=400,300 produkt.stl
```

## Najczęstsze pułapki

- Brak `doc.recompute()` daje nieaktualne `Shape.Volume`.
- `sys.exit()` w skrypcie gubi wydruki; przed nim `sys.stdout.flush()`.
- Wynik `Part::Cut` po ponownym otwarciu dokumentu to `Compound` bez `CenterOfMass` (FreeCAD 1.1.3); środek masy licz z `Shape.Solids`.
- `kontrola_bryly.py` kończy się kodem 1, gdy znajdzie problem — w potoku z `pipefail` zapisz wynik do pliku.
- `freecadcmd plik.py` importuje skrypt jak moduł i zapisuje `__pycache__/` obok niego (także w cudzym katalogu); `scripts/uruchom.sh` uruchamia przez `runpy` bez tego śladu.
- `Compound` z kilku brył daje nieszczelny STL (`nonmanifold=True`); scal `fuse()` i `removeSplitter()`.
- `FreeCADGui` jest niedostępny; tylko `Part`, `PartDesign`, `Mesh`, `Draft` bez widoku.
- Zbyt gruba siatka STL daje kanciaste otwory: do druku odchylenia 0.05 / 0.1.
- Pasek „(NN %)” skleja się z wydrukami: filtruj `tr -s '\t' '\n'` i `grep -v '%)'`.

Pełny katalog pułapek i łańcuchów narzędzi: `references/pulapki-i-lancuchy-narzedzi.md`.

## Weryfikacja wyniku

1. Pliki wynikowe istnieją i nie są puste: `test -s plik`.
2. Objętość, pole i wymiary zgadzają się z parametrami modelu (`scripts/pomiary.py`).
3. Dla PartDesign `isValid()` zwraca `True`.
4. Przed drukiem, wyceną i wysyłką: `scripts/kontrola_bryly.py`, kod 0 (`references/kontrola-i-druk-3d.md`).
5. Liczba trójkątów siatki (`CountFacets`) odpowiada zamierzonej gęstości.

## Pliki paczki

- [references/uruchamianie-bez-okna.md](references/uruchamianie-bez-okna.md) — sięgnij, gdy uruchamiasz `freecadcmd`, przekazujesz dane zmiennymi, diagnozujesz brak wydruku albo wybierasz między `freecadcmd` a `freecad`.
- [references/skrypty-part-i-partdesign.md](references/skrypty-part-i-partdesign.md) — sięgnij, gdy piszesz skrypt: kształty, operacje boolowskie, pomiary, PartDesign, import.
- [references/eksport-i-siatki-stl.md](references/eksport-i-siatki-stl.md) — sięgnij, gdy wybierasz format oddania albo gęstość siatki STL.
- [references/kontrola-i-druk-3d.md](references/kontrola-i-druk-3d.md) — sięgnij przed drukiem, wyceną lub wysyłką modelu i przy projektowaniu pod FDM.
- [references/pulapki-i-lancuchy-narzedzi.md](references/pulapki-i-lancuchy-narzedzi.md) — sięgnij, gdy wynik jest nieaktualny albo łączysz FreeCAD z innym programem.
- [scripts/uruchom.sh](scripts/uruchom.sh) — uruchamia każdy skrypt `.py` w freecadcmd bez zostawiania `__pycache__` w katalogu skryptu; używaj go zamiast `freecadcmd skrypt.py`.
- [scripts/model_z_otworem.py](scripts/model_z_otworem.py) — buduje korpus z otworem i zapisuje FCStd, STEP, STL.
- [scripts/pomiary.py](scripts/pomiary.py) — mierzy objętość, pole, wymiary i środek masy dokumentu FCStd.
- [scripts/siatki_stl.py](scripts/siatki_stl.py) — tworzy siatkę grubą i dokładną z jednej bryły.
- [scripts/import_step.py](scripts/import_step.py) — importuje STEP i mierzy obiekty.
- [scripts/wyciagniecie_walca.py](scripts/wyciagniecie_walca.py) — wzorzec PartDesign Body, szkic, Pad.
- [scripts/dwie_kostki.py](scripts/dwie_kostki.py) — tworzy przykład modelu do poprawy (Compound dwóch brył).
- [scripts/kontrola_bryly.py](scripts/kontrola_bryly.py) — kontroluje poprawność, szczelność, wymiary i masę modeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecadcmd` · danaco-id-0016 · plik `SKILL.md`
