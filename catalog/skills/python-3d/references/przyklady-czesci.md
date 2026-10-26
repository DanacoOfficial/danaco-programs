---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/przyklady-czesci.md
temat: "Rozpracowane zlecenia: obudowa płytki Raspberry Pi Zero, wspornik z DXF, pasowanie kołka, nieszczelny STL ze styczności"
---

# Przykłady zleceń

## Kiedy czytać ten plik

Gdy chcesz zobaczyć całą pętlę na realnym zleceniu: koncepcja, polecenia, pomiar, oględziny, poprawka. Wszystkie liczby
poniżej zmierzono na tym serwerze podczas budowy paczki.

## Przykład 1. Obudowa płytki Raspberry Pi Zero

**Zlecenie:** „Zrób obudowę do Raspberry Pi Zero, druk 3D.”

**Koncepcja** (zapisana przed kodem): płytka 65 × 30 mm, grubość 1,6 mm, otwory 2,75 mm w odległości 3,5 mm od
krawędzi; druk FDM, PLA, dysza 0,4; wnętrze = płytka + luz 1 mm; elementy do 8 mm nad płytką; złącza po długiej
ściance, wycięcie 10 mm przesunięte o 10 mm od środka; pokrywa na dwa wkręty M3 w słupkach poza obrysem płytki;
wynik: STL korpusu i pokrywy, STEP korpusu.

**Polecenia:**

```bash
python-3d $SKILL_DIR/assets/obudowa-parametryczna.py --plytka-dl 65 --plytka-szer 30 --otwor-plytki-srednica 2.75 \
  --nad-plytka 8 --wyciecie-szer 10 --wyciecie-przesuniecie -10 --wyjscie pz
python-3d $SKILL_DIR/scripts/kontrola-druku.py pz-korpus.stl
python-3d $SKILL_DIR/scripts/pomiar-bryly.py pz-korpus.step --gestosc 1.24
env -u DISPLAY python-3d $SKILL_DIR/scripts/podglad-vtk.py pz-korpus.stl pz-pokrywa.stl -o pz.png --rozmiar 480x360
```

**Pomiar:** obrys 85,8 × 36,8 × 17,0 mm (długość wynika z płytki 65 + 2 × 1 luz + 2 × 7 słupki + 2 × 2,4 ścianki);
korpus 17 114 mm³, masa pełnej bryły 21,2 g (z wypełnieniem 20% wyjdzie ok. 10 g); ścianki: mediana 2,40 mm, 2.
percentyl 2,10 mm; szczelna; nawisy korpusu w orientacji pliku 24 mm² (most nad wycięciem).

**Oględziny** (`Read pz.png`): sprawdź wycięcie na złącze w długiej ściance, dwa słupki przy krótkich ściankach, cztery
podstawki z kołkami pod płytką, pokrywę z zakładką i nacięciami wokół słupków.

**Decyzja z koncepcji, której kod sam nie podpowiada:** wcześniejsza wersja wzorca miała słupki w narożnikach,
w obrysie płytki (płytka ma kwadratowe narożniki), więc kolidowałyby z płytką. Przeniesienie słupków do osi
krótkich ścianek i wydłużenie wnętrza o średnicę słupków to decyzja z koncepcji, której kod bez koncepcji
nie podpowiada.

## Przykład 2. Wspornik kątowy z rzutem DXF

**Zlecenie:** „Wspornik L do przykręcenia do ściany, 50 mm szerokości, dwa otwory M4 w pionowej ściance, dwa owalne
otwory w podstawie do regulacji.”

**Koncepcja:** blacha 4 mm (druk lub cięcie), ścianka pionowa 35 mm, podstawa 45 mm, zagięcie zaokrąglone 5 mm, żebro
3 mm; M4 przelotowe 4,5 mm z pogłębieniem 8,4 mm od zewnątrz; owale 4,5 × 14 mm. Wynik: STEP, STL i DXF rzutu z góry.

```bash
python-3d $SKILL_DIR/assets/wspornik-build123d.py --wyjscie ws
python-3d $SKILL_DIR/scripts/pomiar-bryly.py ws.step --gestosc 2.70
env -u DISPLAY python-3d $SKILL_DIR/scripts/podglad-vtk.py ws.stl -o ws.png
```

**Pomiar:** 50,0 × 45,0 × 35,0 mm, jedna bryła, topologia poprawna, objętość 15 475 mm³ (ok. 41 g w aluminium przy
2,70 g/cm³), szczelny STL, ścianki: mediana 4,0 mm, 2. percentyl 3,0 mm, orientacja druku `-Y` (ścianka pionowa leży na stole).

**Błąd wychwycony oględzinami:** pierwsza wersja miała głębokość pogłębienia równą grubości ścianki (4 mm), więc
widok z przodu pokazywał otwór 8,4 mm na wylot zamiast 4,5 mm z pierścieniem. Liczby (objętość) wyglądały
sensownie; błąd widać dopiero na obrazie. Poprawka: głębokość pogłębienia 2 mm (połowa ścianki).

**DXF:** rzut z góry z `project_to_viewport` zapisany przez `ExportDXF`, 10 encji; otwiera się w programie 2D.

## Przykład 3. Kołek i otwór: ile luzu daje drukarka

**Zlecenie:** „Kołek 8 mm ma wchodzić w otwór w płytce tak, żeby dało się go wyjąć palcami.”

**Koncepcja:** pasowanie przesuwne (`obudowy-i-pasowania.md`: 0,2–0,3 mm luzu na średnicy otworu). Wartość z tabeli
to punkt wyjścia, bo drukarka i filament zmieniają ją o 0,1–0,2 mm.

```bash
python-3d $SKILL_DIR/assets/probnik-pasowan.py --srednica 8 --wyjscie pr
python-3d $SKILL_DIR/scripts/kontrola-druku.py pr-plytka.stl | tail -n 1
```

Wynik: płytka 88 × 18 × 4 mm z otworami 8,00 … 8,50 mm (nacięcia obok otworu liczą luz w dziesiątych milimetra)
i trzy kołki 8 mm, szczelna, „nadaje się do druku”. Po wydruku wybierz otwór, w którym kołek chodzi, jak chcesz,
i wpisz ten luz do parametrów części. W odpowiedzi zaznacz, że luz jest potwierdzony próbnikiem albo że to wartość
tabelaryczna do sprawdzenia.

## Przykład 4. STL nieszczelny, choć CAD pokazuje bryłę poprawną

**Objaw:** `is_watertight False` dla części, w której dwie bryły łączy `union`.

```python
podstawa = cq.Workplane("XY").box(20, 20, 10)
styk     = podstawa.union(cq.Workplane("XY").box(10, 10, 10).translate((15, 0, 10)))     # dotyk krawędzią
nakladka = podstawa.union(cq.Workplane("XY").box(10, 10, 10).translate((14.5, 0, 9.5)))  # zakładka 0,5 mm
```

Zmierzone: `styk` → dwie składowe, nieszczelna, `kontrola-siatki.py` kod 1; `nakladka` → jedna składowa, szczelna, kod 0.
Naprawa w CAD (nakładka) jest właściwa; `--napraw` na siatce byłaby obejściem, które nie usuwa przyczyny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/przyklady-czesci.md`
