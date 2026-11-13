---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/iso-threads.md
temat: "Prawdziwe gwinty ISO M3–M6 w python-3d: śruba i nakrętka z bd_warehouse, szczelność STL, objętość, pasowanie, kompensacja druku, czasy, pułapki booleanów"
---

# Gwinty ISO: śruba i nakrętka M3–M6

## Kiedy czytać ten plik

Gdy zlecenie wymaga gwintu jako bryły: śruba albo nakrętka do wydruku (żywica, SLS, FDM od M5 wzwyż), model do
STEP-u z gwintem, test pasowania gwintu, część z gwintem zewnętrznym albo wewnętrznym. Do obudowy FDM z
wkrętami M2–M3 prawdziwy gwint jest zwykle złym wyborem: wkładka wtapiana albo wkręt samogwintujący
(`enclosures-and-fits.md`).

## Narzędzie

W środowisku jest `bd_warehouse` 0.4.0 (obok build123d 0.12.0). Gwint to klasa `bd_warehouse.thread.IsoThread`;
`bd.IsoThread` nie istnieje. Skrypt `assets/gwint-sruba-nakretka.py` buduje komplet: śrubę z łbem walcowym
(ISO 4762) i nakrętkę sześciokątną (ISO 4032) dla M3, M4, M5 i M6, zapisuje STEP i STL oraz mierzy pasowanie.

```bash
OMP_NUM_THREADS=4 nice -n 10 taskset -c 0-3 python-3d $SKILL_DIR/assets/gwint-sruba-nakretka.py --gwint M5 --dlugosc 16 --luz 0.15 --pasowanie --wyjscie m5
python-3d $SKILL_DIR/scripts/kontrola-siatki.py m5-srubka.stl
```

Opcje: `--luz` (kompensacja promieniowa gwintu nakrętki, domyślnie 0,15 mm), `--luz-sruby` (gwint śruby do wewnątrz),
`--prosty` (walce zamiast gwintu: szybka bryła do podglądu i złożeń), `--pasowanie` (pomiar objętości wspólnej).
Własną część z gwintem zbuduj z tych samych klocków: `IsoThread(średnica, skok, długość, external=True|False,
end_finishes=("fade", "square"), manufacturing_compensation=luz)`; gwint zewnętrzny łącz z rdzeniem, wewnętrzny z korpusem.

## Pułapki gwintu w B-rep (przyczyna zera w objętości)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| śruba: objętość 0,0 mm3, brył 0, bez błędu | rdzeń o promieniu równym `min_radius` gwintu: ściany styczne, boolean nie ma wyniku | rdzeń o `min_radius - 0,05` (skrypt: `NAKLADKA_RDZENIA`) |
| nakrętka z `--luz 0`: `Null TopoDS_Shape object` | otwór korpusu równy podstawie gwintu wewnętrznego | otwór o `d/2 + luz - 0,05` |
| gwint bez rdzenia ma 33 mm3 (M3), śruba wygląda „pusta” | `rdzeń + gwint` po cichu zwrócił sam gwint | zawsze sprawdź `objętość` i `len(solids())`, nie tylko brak wyjątku |
| `intersect` zwraca `None` | brak części wspólnej (to dobry wynik pasowania) | `sum(b.volume for b in wynik) if wynik else 0.0` |

Zasada ogólna: dwie bryły łączone przez `+` muszą nachodzić objętościowo, nie stykać się powierzchnią; ta sama
pułapka co przy `union` w CadQuery (`SKILL.md`, tabela pułapek).

## Wyniki prób (python-3d, 4 wątki, nice 10, 11.10.2026)

Śruba z łbem, długość części gwintowanej 16 mm, `--luz 0,15`, tolerancja STL 0,01 mm. Wszystkie bryły: 1 bryła,
STL szczelny, spójna orientacja, `kontrola-siatki.py` = nadaje się do druku.

| Gwint | Skok | Śruba mm3 | Nakrętka mm3 | Trójkątów śruba / nakrętka | Czas budowy + eksport | Czas całego skryptu z pasowaniem | Objętość wspólna w 8 fazach: najmniejsza / największa, faz bez kolizji |
|---|---|---|---|---|---|---|---|
| M3 | 0,5 | 150,8 | 46,1 | 54 542 / 6 672 | 6,0 s | 18,9 s | 0,00 / 0,61 mm3, 3 z 8 |
| M4 | 0,7 | 293,1 | 98,2 | 39 284 / 6 426 | 4,0 s | 15,1 s | 0,00 / 2,27 mm3, 2 z 8 |
| M5 | 0,8 | 494,7 | 175,1 | 34 320 / 7 486 | 3,7 s | 15,5 s | 0,00 / 5,38 mm3, 1 z 8 |
| M6 | 1,0 | 754,3 | 318,0 | 27 340 / 7 150 | 3,3 s | 15,3 s | 0,00 / 10,18 mm3, 1 z 8 |

Pamięć szczytowa 1,3–2,1 GB (M3 największa: najdrobniejszy skok). Pliki: STEP śruby 1,5–2,9 MB, nakrętki 0,45–0,53 MB;
STL śruby 1,4–2,7 MB. Wniosek: gwint M3–M6 to praca na sekundy, nie minuty; nie ma powodu uciekać w walec zastępczy.

## Jak czytać pomiar pasowania

Gwint jest śrubowy, więc przesunięcie nakrętki o ułamek skoku równa się jej obrotowi. Skrypt przesuwa nakrętkę
w ośmiu fazach w obrębie jednego skoku i liczy `śruba ∩ nakrętka`:

- **najmniejsza = 0,00** — istnieje położenie, w którym gwinty wchodzą w siebie bez zderzenia, czyli nakrętka
  się nakręci. Wynik dodatni we wszystkich fazach oznacza ciasne pasowanie: zwiększ `--luz`.
- **największa** — nakrętka dosunięta w złej fazie (zęby na zębach); to miara luzu: im większy luz, tym mniej
  wchodzi w kolizję. M5, luz 0 / 0,15 / 0,3 mm: 9,66 / 5,38 / 1,98 mm3.
- **liczba faz bez kolizji z 8** — próbkowanie jest grube (8 położeń na skok); M5 przy luzie 0 / 0,15 / 0,3 mm
  ma 1 / 1 / 3 fazy bez kolizji, więc 1 z 8 to wynik poprawny, nie ostrzeżenie. Dokładniejszy test: 16–32 faz, zmień pętlę w skrypcie.
- Luz 0 daje model nominalny, ale w druku zakleszczy się. Dla FDM zacznij od 0,15–0,2 mm na promieniu nakrętki i
  sprawdź wydruk próbny (M3–M4 w FDM nie licz na pracę bez wydruku próbnego).
- Pomiar nie zastępuje wydruku: sprawdza geometrię nominalną z kompensacją, nie rozrzut drukarki.

## Wątki

Boolean OCCT (`intersect`, `+`) sam rozchodzi się na wiele rdzeni: bez `taskset` skrypt zajmował 500–740% CPU mimo
`OMP_NUM_THREADS=4`. Na serwerze z innymi zadaniami uruchamiaj z `taskset -c 0-3` (poleceniem z przepisu).

## Przepływ pracy

1. Koncepcja: sposób wytwarzania (żywica i SLS wytrzymają M3; FDM od M5; M3–M4 w FDM raczej wkładka wtapiana), długość
   gwintu ≥ 1,5 × średnica, luz z próbnika (`assets/probnik-pasowan.py`).
2. Budowa skryptem; `--prosty` do szybkich złożeń.
3. Pomiar: `kontrola-siatki.py` (szczelność), objętość z wyniku, `--pasowanie`.
4. Podgląd: `env -u DISPLAY python-3d scripts/podglad-vtk.py m5-srubka.stl m5-nakretka.stl -o m5.png`, potem Read na PNG:
   sprawdź zbieg gwintu na końcu śruby, fazę na nakrętce, gniazdo imbusowe.
5. Oddanie: STEP do CAD, STL do druku, zdanie o luzie i orientacji (gwint pionowo, oś śruby wzdłuż Z).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/iso-threads.md`
