---
skill: osmium
danaco-id: danaco-id-0159
program: osmium
plik: references/podpolecenia-osmium.md
temat: "Podpolecenia osmium: fileinfo, tags-filter, extract, export, cat, sort; składnia wyrażeń tagów i pomiary na wycinku Monako"
---

# Podpolecenia osmium

## Kiedy czytać ten plik

Czytaj go, gdy przygotowujesz dane OpenStreetMap pod dalszy krok (kafelki, GeoJSON, analiza), gdy trzeba
dobrać podpolecenie i jego opcje, zapisać wyrażenie filtru tagów albo ocenić, ile danych zostanie po
filtrze i wycinaniu.

## Podpolecenia

| Podpolecenie | Do czego | Kluczowe opcje |
|---|---|---|
| `fileinfo` | statystyki pliku: węzły, drogi, relacje, obwiednia | `-e` (pełne statystyki), `-j` (JSON) |
| `tags-filter` | zostaw obiekty pasujące do wyrażenia tagów | `-i` (odwróć wybór), `-R` (bez obiektów odniesionych) |
| `extract` | wytnij fragment geograficzny | `-b LEWY,DOLNY,PRAWY,GÓRNY`, `-p plik.poly`, `-s complete_ways` |
| `export` | eksport do GeoJSON i innych formatów | `-f geojson`, `-f geojsonseq`, `--geometry-types=` |
| `cat` | konkatenacja i konwersja formatu | `-o plik.pbf`, `-f FORMAT` |
| `sort` | sortowanie obiektów po typie i identyfikatorze | `-o plik` |
| opcje wspólne | `-o` plik wyjściowy, `-O` lub `--overwrite` nadpisanie | bez `-O` osmium odmawia nadpisania |

## Wyrażenia filtru tagów

Wyrażenie ma postać `typ/tag` albo `typ/tag=wartość`, gdzie typ to jedna lub kilka liter obiektów:
`n` węzły, `w` drogi (ścieżki), `r` relacje.

| Wyrażenie | Znaczenie |
|---|---|
| `w/building` | drogi z tagiem `building` (dowolna wartość) |
| `w/highway` | drogi z tagiem `highway` |
| `n/amenity=cafe` | węzły z tagiem `amenity=cafe` |

Domyślnie `tags-filter` dołącza obiekty, do których odwołują się wybrane (węzły dróg, członkowie relacji),
bo bez nich nie da się odtworzyć geometrii. Opcja `-R` pomija te obiekty, ale wtedy geometrii nie da się już
zbudować. Wyrażenie wielu typów (`nwr/...`) wybiera wszystkie typy.

## Wycinanie

- Obwiednia: `-b LEWY,DOLNY,PRAWY,GÓRNY`, współrzędne w stopniach (długość, szerokość, długość, szerokość).
- Wielokąt: `-p plik.poly`.
- Strategia domyślna `complete_ways` jest dwuprzebiegowa: dociąga całe drogi i relacje, jeśli choć jeden
  ich punkt wpada w obwiednię. Obwiednia wyniku jest więc szersza niż żądana.
- Liczba relacji w wyniku bywa duża: relacje administracyjne obejmujące cały obszar trafiają do wyniku w
  całości, gdy jeden ich członek przecina obwiednię. Stosunek powierzchni obwiedni do całości nie przewiduje
  dobrze rozmiaru pliku.

## Eksport

`osmium export -f geojson` zapisuje domyślnie wszystkie typy geometrii (`point,linestring,polygon`),
także otagowane węzły odniesienia (na przykład wejście do budynku). Gdy odbiorca potrzebuje jednego typu,
podaj `--geometry-types=polygon` (albo `linestring`, `point`).

## Pomiary na wycinku Monako

Wycinek Monako z Geofabrik (691 393 B, 41 709 węzłów, 6249 dróg, 348 relacji):

| Operacja | Wynik |
|---|---|
| `tags-filter w/building` | 11 602 węzły, 1594 drogi, 0 relacji; 0,193 s |
| `tags-filter w/highway` | 15 082 węzły, 3655 dróg, 0 relacji |
| `extract -b 7.415,43.729,7.430,43.739` | 16 587 węzłów, 2916 dróg, 230 relacji |
| `export -f geojson` budynków | 3340 obiektów (z punktami), 1 273 271 B |
| `export ... --geometry-types=polygon` | 1594 obiekty typu `MultiPolygon` |
| `fileinfo -e` | dwie obwiednie: z nagłówka i policzona z danych |

Plik raportuje dwie obwiednie: z nagłówka pliku i policzoną z danych. Dla ekstraktów Geofabrik obwiednia z
danych bywa szersza niż granice administracyjne, bo węzły członkowskie relacji granicznych są dociągane spoza
ścisłego obszaru. Żadnej z nich nie traktuj jako dokładnej granicy.

Pamięć szczytowa raportowana przez `osmium` (2,6 do 4,2 GB dla Monako) to w dużej części rezerwacja indeksu
lokalizacji węzłów, a nie faktyczne zużycie. Nie ekstrapoluj tej liczby na duże pliki bez sprawdzenia typu
indeksu (`osmium help index-types`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `osmium` · danaco-id-0159 · plik `references/podpolecenia-osmium.md`
