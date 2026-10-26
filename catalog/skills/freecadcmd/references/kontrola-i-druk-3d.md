---
skill: freecadcmd
danaco-id: danaco-id-0016
program: freecadcmd
plik: references/kontrola-i-druk-3d.md
temat: "Kontrola modelu przed drukiem, wyceną i wysyłką; zasady projektowania pod druk FDM"
---

# Kontrola modelu i druk 3D

## Kiedy czytać ten plik

Czytaj go przed oddaniem modelu do druku, wyceny albo wysyłki do dostawcy oraz wtedy, gdy
projektujesz część pod druk FDM. Skrypt kontrolny to `$SKILL_DIR/scripts/kontrola_bryly.py`.

## Co sprawdza skrypt kontrolny

Ścieżki modeli podajesz w zmiennej środowiskowej `MODELE`, rozdzielone dwukropkiem, jako ścieżki
bezwzględne. Rozszerzenie decyduje o rodzaju kontroli:

| Typ pliku | Sprawdzane | Co oznacza wynik |
|---|---|---|
| STEP, IGES, FCStd | `valid`, liczba brył (`solids`) i powłok (`shells`), zamknięcie (`closed`) | model niepoprawny albo bez bryły daje kod 1 |
| STL, OBJ, PLY | szczelność `szczelna(solid)`, krawędzie nierozmaitościowe `nonmanifold`, samoprzecięcia | nieszczelna siatka albo `nonmanifold=True` daje kod 1 |
| wszystkie | wymiary, objętość w cm³, masa pełnej bryły | PLA, PETG, ABS, aluminium, stal |

Kod wyjścia 0 oznacza model do oddania, kod 1 model do poprawy. Gdy plik zawiera kilka brył,
skrypt drukuje uwagę, ale nie zmienia kodu wyjścia, jeśli bryła jest poprawna.

Wynik dla modelu z `scripts/model_z_otworem.py` (STEP): 1 bryła, wymiary 100.00 x 60.00 x 30.00 mm,
objętość 170.58 cm³, masa PLA 211.5 g, kod 0. Dla `scripts/dwie_kostki.py`: plik STEP ma
`solids=2` i uwagę; ta sama geometria jako STL ma `nonmanifold=True`, czyli nieszczelną siatkę, i
kod 1.

## Dlaczego Compound daje nieszczelną siatkę

`Compound` z kilku brył to nie jedna bryła. Dwie stykające się kostki dzielą ścianę, więc siatka
ma krawędzie, do których przylegają więcej niż dwa trójkąty (`nonmanifold`), a slicer zgłosi
błąd albo zleje bryły. Naprawa: `a.fuse(b).removeSplitter()` daje jedną bryłę o 6 ścianach.
Scalaj bryły przed eksportem, nie po.

## Masa i wycena

Masa w skrypcie to masa pełnej bryły, liczona z gęstości w g/cm³: PLA 1,24, PETG 1,27, ABS
1,04, aluminium 2,70, stal 7,85. Wydruk FDM z wypełnieniem (infill) waży wyraźnie mniej. Do
wyceny druku bierz objętość ze slicera, a pomiar z FreeCAD traktuj jako górne ograniczenie
zużycia materiału. Objętość siatki z `kontrola_bryly.py` jest zgodna z bryłą w granicach
tysięcznych procenta przy siatce 0.1 / 0.1.

## Zasady projektowania pod druk FDM (dysza 0,4 mm)

To wiedza branżowa, nie pomiar na serwerze; wartości traktuj jako punkt wyjścia i potwierdź
na drukarce odbiorcy.

| Element | Zasada |
|---|---|
| ścianka | co najmniej 1,2 mm (3 obwody); ścianka nośna co najmniej 2 mm; detale poniżej 0,8 mm znikną |
| nawisy | do 45° bez podpór; powyżej projektuj fazki 45° zamiast poziomych półek |
| pasowania | luz 0,2 do 0,3 mm na stronę dla części ruchomych |
| otwory pionowe | drukują się mniejsze o około 0,1 do 0,2 mm; powiększ w modelu albo rozwierć |
| krawędzie pionowe | zaokrąglaj, np. `s.makeFillet(3, krawedzie)`; zmniejsza to naprężenia i pękanie narożników |
| krawędź przy stole | fazka zamiast promienia ogranicza „stopę słonia” |

Sprawdzone zaokrąglenie: 3 mm na pionowych narożnikach bryły z `model_z_otworem.py` daje
`isValid()=True` i objętość 170343 mm³ (mniej niż 170575 mm³ przed zaokrągleniem).

Każdy z tych wymiarów zrób parametrem skryptu: wariant z innym luzem to jedna zmienna. To
główna przewaga FreeCAD sterowanego kodem nad ręcznym modelowaniem.

## Procedura przed oddaniem

1. Zbuduj model skryptem i zapisz STEP (`Part.export`).
2. Wyeksportuj STL z siatką 0.05 / 0.1 (`eksport-i-siatki-stl.md`).
3. Uruchom kontrolę: `MODELE=$PWD/model.step:$PWD/model.stl bash $SKILL_DIR/scripts/uruchom.sh $SKILL_DIR/scripts/kontrola_bryly.py`.
4. Przy kodzie 1 napraw model (scalenie brył, zamknięcie powłoki) i powtórz.
5. Oddaj STEP dostawcy albo STL drukarni zgodnie z tabelą formatów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `freecadcmd` · danaco-id-0016 · plik `references/kontrola-i-druk-3d.md`
