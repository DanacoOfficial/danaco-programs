---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/przeplyw-pracy.md
temat: "Od zlecenia na część do pliku: koncepcja (sposób wytwarzania, wymiary sztywne), model, pomiar, podgląd, poprawka, oddanie"
---

# Przepływ pracy: od zlecenia do pliku

## Kiedy czytać ten plik

Na początku każdego zlecenia „zaprojektuj”, „zrób obudowę”, „model do druku”, „przygotuj STL”. Ten plik mówi,
co ustalić przed pierwszą linią kodu i co zrobić po niej. Model Claude zwykle zaczyna od `box(...)` i kończy na
eksporcie; różnicę między częścią, która się składa, a bryłą, która tylko wygląda, robią kroki 1, 3 i 4.

## Krok 1. Koncepcja części (kilka zdań, nie kod)

Odpowiedz na pięć pytań i zapisz odpowiedzi w komentarzu na górze skryptu (dlaczego, nie co):

| Pytanie | Dlaczego od niego zależy wynik |
|---|---|
| Co część robi i z czym się styka? | od tego zależą luzy: część wsuwana, wciskana, przykręcana, ślizgowa |
| Jak będzie wytworzona: FDM, żywica, frezowanie, cięcie laserowe? | druk FDM wymaga ścianek ≥ 1,2 mm, nawisów ≤ 45°, luzów 0,2–0,4 mm; frezowanie wymaga promieni wewnętrznych ≥ promień freza; laser wymaga DXF |
| Które wymiary są sztywne? | rozstaw otworów płytki, średnica łożyska, grubość blachy — wchodzą do słownika parametrów jako dane, nie jako liczby w geometrii |
| Które wymiary są swobodne? | grubość ścianki, promienie zaokrągleń, wysokość — można je zmienić bez rozbijania części |
| Jaki jest wynik końcowy? | STEP dla dalszej obróbki w CAD, STL dla druku, DXF dla cięcia i rysunku, GLB dla strony |

Przykład (obudowa płytki): „Płytka 65 × 30 mm, cztery otwory M2,5 w odległości 3,5 mm od krawędzi, złącze micro-USB od
krótkiej strony. Druk FDM, PLA, dysza 0,4. Wnętrze: płytka plus luz 1 mm z każdej strony. Pokrywa na dwa wkręty M3
w słupkach poza obrysem płytki. Wynik: STL korpusu i pokrywy, STEP korpusu.” Taki akapit wymusza decyzje
(słupki poza obrysem płytki), które zmieniają geometrię; bez niego powstaje pudełko z pokrywą.

Gdy zlecenie jest nieostre (brak wymiarów płytki, brak informacji o druku), przyjmij rozsądne wartości domyślne
z tabel w `obudowy-i-pasowania.md`, zapisz je w parametrach i wymień w odpowiedzi — nie zatrzymuj pracy pytaniem.

## Krok 2. Model: kolejność, która nie psuje geometrii

1. Słownik parametrów na górze: nazwy opisowe po polsku, jednostka mm, wartości sztywne oddzielone od swobodnych.
2. Bryła zewnętrzna → zaokrąglenia krawędzi pionowych → wnęka → elementy wewnętrzne (słupki, żebra) → otwory
   → wycięcia. Zaokrąglaj, gdy krawędzie są jeszcze proste do wskazania.
3. Bryły łączone przez `union` nakładaj na 0,5 mm (styczność daje nieszczelny STL, `bledy-typowe-agenta.md`).
4. Eksport: STEP z B-rep, STL z tolerancją `tolerance=0.02, angularTolerance=0.1` dla gładkich walców.
5. Jeden skrypt, który odtwarza wynik od zera po zmianie parametru. Zmiana szerokości w jednym miejscu.

Wzorce: `assets/obudowa-parametryczna.py` (CadQuery), `assets/wspornik-build123d.py` (build123d).

## Krok 3. Pomiar (zawsze, zanim pokażesz wynik)

```bash
python-3d $SKILL_DIR/scripts/pomiar-bryly.py czesc.step --gestosc 1.24
python-3d $SKILL_DIR/scripts/kontrola-druku.py czesc.stl
```

Porównaj liczby z koncepcją: wymiary zewnętrzne zgodne z założeniem co do 0,1 mm? Objętość mniej więcej taka,
jak wynika z grubości ścianek (obudowa 85 × 37 × 17 mm przy ściance 2,4 mm ma ok. 17 cm³, a nie 53 cm³ pełnego
bloku)? Masa wiarygodna? Błąd rzędu wielkości w objętości oznacza wnękę, której nie ma, albo bryłę pełną zamiast
wydrążonej — widać to w liczbach wcześniej niż na obrazie.

## Krok 4. Podgląd i oględziny

```bash
env -u DISPLAY python-3d $SKILL_DIR/scripts/podglad-vtk.py czesc.stl -o czesc.png
```

Następnie **Read na czesc.png**. Cztery widoki (izometria, front, bok, góra) mają jedno zadanie: pokazać
błędy, których liczby nie widzą. Sprawdź kolejno:

- wnęka otwarta od właściwej strony (od góry dla korpusu, od spodu dla pokrywy leżącej płytą na stole),
- otwory w osiach, w których miały być (widok z przodu i z góry),
- słupki, żebra i podstawki wewnątrz obrysu, nie wystające poza ściankę,
- zaokrąglenia i fazowania na właściwych krawędziach,
- symetria tam, gdzie miała być (otwory równo od krawędzi).

Dwa podglądy to minimum: model i model po poprawce. Wariant `--krawedzie` pokazuje siatkę trójkątów (przydatny
przy dekymacji i modelach ze zdjęcia).

## Krok 5. Poprawka

Nazwij to, co zobaczyłeś źle, jednym zdaniem („pokrywa ma pogłębienie od strony wnętrza, a powinno od zewnątrz”),
popraw jedną rzecz i wróć do kroku 3. Nie poprawiaj kilku rzeczy naraz: po trzech zmianach nie wiadomo, która
pomogła. Na zlecenie z wieloma częściami przejdź pętlę dla każdej części osobno, potem sprawdź złożenie
(wymiary pasujące: wnęka korpusu minus luz równa się wymiarowi zakładki pokrywy).

## Krok 6. Oddanie

Podaj: lokalizację plików (STEP, STL, DXF), wymiary i masę z pomiaru, kierunek druku i orientację na stole z
`kontrola-druku.py`, luz pasowania i to, że wartości luzów to punkt wyjścia do sprawdzenia próbnikiem
(`assets/probnik-pasowan.py`). Dołącz obejrzany podgląd PNG. Nie pisz „działa”, dopóki pomiar i oględziny
nie zostały wykonane.

## Decyzja: CadQuery czy build123d

| Zadanie | Wybór | Powód |
|---|---|---|
| łańcuch operacji na ścianach (otwór w górnej ścianie, fillet krawędzi pionowych) | CadQuery | selektory `>Z`, `\|Z` są zwięzłe |
| składanie wielu brył z pozycjonowaniem, profile ze szkiców | build123d | operatory `+`, `-`, `Locations`, szkic i wyciągnięcie |
| obudowa z pokrywą, płyty z otworami | CadQuery | typowy wzorzec |
| profile L, żebra, części wyciągane ze szkicu | build123d | `BuildSketch` i `extrude` |

Obie biblioteki działają w jednym procesie i dają bryły B-rep; STEP jest wspólny. Nie mieszaj ich w jednej
części bez powodu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/przeplyw-pracy.md`
