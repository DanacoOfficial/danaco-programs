---
skill: freecadcmd
danaco-id: danaco-id-0016
program: freecadcmd
plik: references/eksport-i-siatki-stl.md
temat: "Eksport STEP, IGES, STL, DXF i gęstość siatki: LinearDeflection, AngularDeflection, format oddania"
---

# Eksport i siatki STL

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz format oddania modelu (dostawca, drukarnia, podgląd WWW, dokumentacja
2D) albo ustawiasz gęstość siatki STL. Budowa samej bryły jest w `skrypty-part-i-partdesign.md`,
kontrola szczelności w `kontrola-i-druk-3d.md`.

## STEP i IGES: dokładna geometria

`Part.export([obiekt, ...], "plik.step")` zapisuje STEP, a `"plik.iges"` IGES. Oba formaty
niosą dokładną geometrię matematyczną (krzywe i powierzchnie analityczne), nie przybliżenie
trójkątami. To standard wymiany między systemami CAD, z drukarnią CNC i dostawcą. W logu
eksportu wiersz `Step File Name : ... (N ents) Write Done` potwierdza zapis; liczba encji N
pozwala wykryć pusty albo trywialny eksport (model z otworem z `scripts/model_z_otworem.py`
daje kilkaset encji i plik rzędu 8 KB).

Zasada: STEP jest źródłem prawdy dokumentacji i przekazania; STL generuj z niego dopiero pod
konkretnego odbiorcę (drukarka, podgląd). Odwrotna droga (STL do bryły) gubi parametry i
dokładność.

## STL: siatka trójkątów

Eksport STL przez `Part.export([obiekt], "plik.stl")` używa domyślnej gęstości. Gdy gęstość
ma znaczenie, siatkę generuje się jawnie:

```python
siatka = MeshPart.meshFromShape(Shape=obiekt.Shape, LinearDeflection=0.05, AngularDeflection=0.1)
obiekt_siatki = doc.addObject("Mesh::Feature", "Siatka")
obiekt_siatki.Mesh = siatka
Mesh.export([obiekt_siatki], "druk.stl")
```

Liczbę trójkątów odczytasz z `siatka.CountFacets`. Skrypt `scripts/siatki_stl.py` tworzy dwie
siatki z jednej bryły: `podglad.stl` (odchylenia 0.5 / 0.5) i `druk.stl` (0.05 / 0.1). Dla modelu
z otworem: siatka gruba to około 6,1 KB, dokładna około 26,1 KB i 520 trójkątów.

## Jak dobrać gęstość

Decyduje `AngularDeflection`, nie tylko `LinearDeflection`. Pomiar na walcu o promieniu 10 mm:

| LinearDeflection / AngularDeflection | Segmentów na obwodzie | Odchyłka cięciwy od łuku | Trójkątów |
|---|---|---|---|
| 0,5 / 0,5 | 26 | 0,073 mm | 100 |
| 0,1 / 0,5 | 32 | 0,048 mm | 124 |
| 0,1 / 0,1 | 126 | 0,003 mm | 500 |
| 0,01 / 0,05 | 252 | 0,001 mm | 1004 |

Odczyt tabeli: obniżenie samego `LinearDeflection` z 0,5 do 0,1 dodaje tylko 6 segmentów, bo
kąt nadal ogranicza gęstość; dopiero zmniejszenie `AngularDeflection` do 0,1 daje 126
segmentów. Odchyłka poniżej rozdzielczości druku FDM (około 0,1 mm) nic nie wnosi; poniżej
0,05 mm jest bezpieczna nawet dla żywicy (SLA).

| Zastosowanie | LinearDeflection | AngularDeflection |
|---|---|---|
| druk 3D | 0.05 | 0.1 |
| szybki podgląd WWW, miniatura | 0.5 | 0.5 |
| pośrednie, np. podgląd dokładny | 0.1 | 0.1 |

Objętość siatki różni się od objętości bryły o +0,054% przy 0,5 / 0,5 i o +0,002% przy 0,1 / 0,1,
więc wycena z objętości siatki jest wiarygodna. Zbyt gruba siatka daje widocznie kanciasty
ślad okrągłych otworów; zbyt gęsta niepotrzebnie powiększa plik.

## Format oddania

| Odbiorca | Format | Uwagi |
|---|---|---|
| dostawca, CNC, inżynier | STEP | dokładna geometria |
| drukarnia 3D | STL albo 3MF | siatka 0.05 / 0.1 i kontrola szczelności |
| strona WWW | glTF | przez `blender` albo `python-3d`, potem kompresja `gltfpack` |
| dokumentacja 2D | DXF przekroju | wykonuje go skill `python-3d` |
| dalsza edycja w FreeCAD | FCStd | `doc.saveAs(...)` |

FreeCAD nie eksportuje bezpośrednio do skompresowanego GLB. Droga na stronę WWW: eksport STL
albo STEP z FreeCAD, konwersja do glTF krokiem pośrednim, na końcu `gltfpack`.

## Pasek postępu w logu

Eksport siatki i kontrola topologii drukują pasek „(NN %)” bez znaków nowej linii, który
skleja się z wydrukami skryptu. Odfiltruj go: `| tr -s '\t' '\n' | grep -v '%)'`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecadcmd` · danaco-id-0016 · plik `references/eksport-i-siatki-stl.md`
