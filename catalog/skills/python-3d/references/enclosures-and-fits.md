---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/enclosures-and-fits.md
temat: "Obudowy i pasowania pod druk 3D: luzy, otwory pod wkręty i wkładki wtapiane, gniazda nakrętek, gwint jako otwór, zatrzaski, pokrywy"
---

# Obudowy i pasowania pod druk 3D

## Kiedy czytać ten plik

Gdy część ma się złożyć z inną: wsunąć, wcisnąć, przykręcić, zatrzasnąć. Wartości to punkt wyjścia dla drukarki
FDM z dyszą 0,4 mm i PLA albo PETG; każdą drukarkę i filament potwierdź próbnikiem (`assets/probnik-pasowan.py`),
bo różnice sięgają 0,1–0,2 mm.

## Luz na średnicy: dlaczego druk nie trafia w wymiar

Wydruk FDM jest nieco większy na zewnątrz (nadmiar materiału na krawędzi) i mniejszy w otworach (otwór pionowy
kurczy się o 0,1–0,3 mm, mały otwór poziomy bardziej, bo most się zapada). Dlatego otwór o średnicy nominalnej
kołka nie przyjmie kołka. Luz dodajesz do **średnicy otworu**, kołek zostaje nominalny.

| Pasowanie | Luz na średnicy otworu (wartość początkowa) | Zastosowanie |
|---|---|---|
| wciskane (ciasne) | 0,0–0,1 mm | kołek ustalający wbijany, wkładka w otworze |
| ciasno przesuwne | 0,15–0,2 mm | zawias, oś obracana bez luzu |
| przesuwne | 0,2–0,3 mm | pokrywa wsuwana, szuflada |
| luźne | 0,4–0,5 mm | części wymagające swobody, wydruk o gorszej dokładności |

Dla pokrywy wpuszczanej w korpus: luz **na stronę** 0,2–0,4 mm (wzorzec: 0,3). Dla dużych elementów
(powyżej 100 mm) dodaj 0,1 mm, bo kurczenie materiału rośnie z wymiarem.

Próbnik (`assets/probnik-pasowan.py`): płytka z sześcioma otworami (luz 0,0 … 0,5 mm, liczba nacięć = luz w
dziesiątych milimetra) i trzy kołki. Wydrukuj, wybierz otwór, w którym kołek wchodzi tak, jak chcesz, i wpisz
ten luz do parametrów części. Pół godziny wydruku oszczędza kilka nieudanych wydruków obudowy.

## Otwory pod wkręty: gwint jako otwór

Gwint śrubowy M3 w FDM nie wydrukuje się z dokładnością potrzebną do pracy; prawdziwy gwint (śruba i nakrętka
M3–M6, także do żywicy i SLS) opisuje `iso-threads.md`. Do obudowy FDM wybierz jedno z rozwiązań w kolejności od
najtrwalszego:

| Rozwiązanie | Kiedy | Uwaga |
|---|---|---|
| wkładka wtapiana mosiężna | części rozbieralne, wielokrotne skręcanie | otwór ze średnicą wkładki; wkładka wtapiana lutownicą; głębokość = długość wkładki + 1 mm na wypływkę |
| gniazdo nakrętki sześciokątnej | połączenie przelotowe | gniazdo wchodzi z boku lub od spodu; szerokość klucza + 0,4 mm |
| wkręt samogwintujący w plastiku | pokrywa, jednorazowy montaż | otwór o średnicy rdzenia; ścianka wokół min. 2 × średnica wkrętu |
| otwór przelotowy z pogłębieniem | część dociskana wkrętem do innej | pogłębienie pod łeb; głębokość ≤ grubość − 2 mm |

Tabela średnic (`assets/otwory-wkretow.tsv`; kolumny: gwint, typ otworu, średnica, głębokość, uwagi):

| Gwint | W plastiku (samogwint) | Przelotowy | Pogłębienie pod łeb | Gniazdo nakrętki (klucz + 0,4) | Wkładka wtapiana |
|---|---|---|---|---|---|
| M2 | 1,7 | 2,4 | 4,2 | — | 3,2 |
| M2,5 | 2,1 | 2,9 | — | — | 3,6 |
| M3 | 2,7 (2,5 w twardym PLA, 2,8 w PETG) | 3,4 | 6,2 | 5,9 | 4,2 |
| M4 | 3,4 | 4,5 | 8,4 | 7,4 | 5,6 |
| M5 | — | 5,5 | 10,4 | 8,4 | — |
| M6 | — | 6,6 | 12,4 | 10,4 | — |

Słupek pod wkręt M3 ma średnicę zewnętrzną ≥ 7 mm (ścianka wokół otworu ≥ 2 mm) i rośnie ze ścianki
z nakładką 0,5 mm. Otwór w słupku zaczyna się od góry i ma głębokość większą niż długość wkrętu w części
gwintowanej. W pokrywie otwór przelotowy 3,4 mm z pogłębieniem 6,2 mm, od strony zewnętrznej.

## Ścianki i żebra

| Element | Minimum | Uwaga |
|---|---|---|
| ścianka obudowy | 2,0–2,4 mm | 1,2 mm to granica druku (3 przejścia dyszy 0,4) |
| dno, pokrywa | 2,0–2,4 mm | cieńsze wygina się |
| żebro usztywniające | 60% grubości ścianki | grubsze daje zapadnięcia na powierzchni |
| słupek | średnica ≥ 7 mm dla M3 | wokół otworu min. 2 mm materiału |
| most (nawis poziomy) | do 10 mm bez podpór | dłuższe: podpora albo żebro pośrednie |

## Pokrywa

Wzorzec w paczce: pokrywa leży płytą na stole, zakładka do góry (nie wymaga podpór), po montażu płyta jest stroną
zewnętrzną. Zakładka wchodzi do wnęki z luzem 0,3 mm na stronę; wokół słupków zakładka ma wycięcia o średnicy
słupka + 2 × luz. Alternatywy:

| Rodzaj | Zaleta | Wada |
|---|---|---|
| pokrywa na wkręty (wzorzec) | pewna, rozbieralna, tania | wymaga słupków i wkrętów |
| zatrzask sprężysty | bez wkrętów | ramię zatrzasku jest krótkie i pęka w PLA; drukuj PETG, ramię wzdłuż warstw |
| zawias żywy | jedna część | działa tylko w PETG/TPU, drukuj cienki (0,4–0,6 mm) pasek wzdłuż warstw |
| pokrywa przesuwna w rowkach | bez wkrętów | rowek z luzem 0,3, kierunek druku wzdłuż rowka |

## Kierunek druku a wytrzymałość

Warstwy są słabe na rozciąganie w osi Z. Zatrzask, ramię i żebro obciążone zginaniem układaj tak, aby warstwy biegły
**wzdłuż** ramienia (obciążenie ścina warstwy, nie rozwarstwia). Otwory pod wkręty poziome w ściance
drukowanej na stole mają kształt „kropli” albo kwadratu mostowego; dla otworów M3 poziomych dodaj 0,2 mm do średnicy.

## Obudowa płytki: kolejność decyzji

1. Wymiary płytki: długość, szerokość, grubość (1,6 mm), położenie i średnica otworów, wysokość najwyższych elementów.
2. Wnętrze: płytka + luz 1 mm z każdej strony; wysokość: podstawki + płytka + wysokość elementów + luz.
3. Podstawki z kołkami (średnica kołka = otwór płytki − 0,4 mm) albo słupki z wkrętami M2,5 przez płytkę.
4. Złącza: wycięcie o 0,5 mm większe od złącza z każdej strony, wysokość od górnej powierzchni płytki.
5. Słupki pod wkręty pokrywy poza obrysem płytki (płytka ma kwadratowe narożniki i koliduje ze słupkiem w rogu).
6. Wentylacja: szczeliny 1,6 mm w pokrywie (nie wąskie szczeliny 0,8 mm, które zarastają).
7. Pokrywa, kontrola druku, podgląd.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/enclosures-and-fits.md`
