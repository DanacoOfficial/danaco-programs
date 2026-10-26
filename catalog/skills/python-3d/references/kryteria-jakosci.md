---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobrą i słabą część, siatkę i model ze zdjęcia: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości

## Kiedy czytać ten plik

Gdy masz wynik i oceniasz, czy go oddać. Progi pochodzą z pomiarów na tym serwerze i z praktyki druku FDM
(dysza 0,4 mm, PLA i PETG); inne technologie mają inne progi, które zapisz w koncepcji.

## Część i obudowa z CAD

| Cecha | Dobrze | Słabo (popraw) |
|---|---|---|
| wymiary zewnętrzne | zgodne z koncepcją co do 0,1 mm (`pomiar-bryly.py`) | rozjazd powyżej 0,5 mm: błąd parametru albo zaokrąglenia |
| topologia B-rep | jedna bryła, `poprawna topologia True` | kilka brył tam, gdzie miała być jedna: `union` bez nakładania |
| szczelność STL | `szczelna True` | nieszczelna: styczność brył, zakładka 0,5 mm |
| ścianka nośna | ≥ 1,2 mm (3 przejścia dyszy 0,4), obudowa 2,0–2,4 mm | cieńsza: pęka albo drukuje się nieciągle |
| ścianka zewnętrzna wsparta słupkiem | ≥ 1,6 mm | cieńsza: słupek wypycha ściankę |
| zaokrąglenia | wszystkie zewnętrzne krawędzie pionowe i stykające się z ręką | ostre krawędzie: koncentracja naprężeń i skaleczenia |
| nawisy | ≤ 45° od pionu albo mostki do 10 mm | większe: podpory, chropowata powierzchnia |
| orientacja na stole | największa płaska ściana na stole, `kontrola-druku.py` podaje orientację z najmniejszą powierzchnią nawisów przy dobrym styku | styk poniżej 30% maksymalnego: część odspoi się |
| pasowania | luz zgodny z tabelą w `obudowy-i-pasowania.md`, potwierdzony próbnikiem | luz „na oko” |
| parametry | wszystkie wymiary w słowniku, jedna zmiana przelicza całość | liczby rozsiane po kodzie |

## Siatka (STL, OBJ, GLB, PLY)

| Cecha | Dobrze | Słabo |
|---|---|---|
| szczelność | `is_watertight True`, `is_winding_consistent True` | otwarte krawędzie, odwrócone normalne |
| części | jedna składowa albo świadomie kilka | wyspy po skanie lub rekonstrukcji |
| objętość | dodatnia, zgodna z oczekiwaną | ujemna: normalne do wnętrza |
| ścianki zdegenerowane | 0 | trójkąty o zerowym polu psują boolean |
| uproszczenie | Hausdorff < 0,5% przekątnej (niewidoczne), < 1% (miniatura), > 2% = widoczna zmiana sylwetki | liczba trójkątów bez pomiaru odległości |
| siatka z teksturą | uproszczona `gltfpack -si` (scalanie wierzchołków niszczy UV) | `dekymacja-hausdorff.py` na modelu z UV |

## Model ze zdjęcia

| Cecha | Dobrze | Słabo |
|---|---|---|
| sylwetka | rozpoznawalna z dwóch kątów (azymut 35° i 150°) | zlana bryła, brak cienkich elementów |
| tył | wiarygodny albo zapisany w opisie jako zgadnięty | wynik oddany jako „wierny” |
| spłaszczenie | proporcje `extents` zgodne z rzeczywistym przedmiotem do 10% | bryła spłaszczona |
| przeznaczenie | zapisane: szkic do renderu, nie część do druku z wymiarami | model ze zdjęcia jako część funkcjonalna |

## Obraz podglądu

Podgląd jest dowodem, nie ozdobą. Dobry podgląd: cztery widoki w jednym PNG, podpis z wymiarami, część wypełnia
60–80% kadru, jasne tło z delikatnym gradientem, światło z trzech stron bez czarnych plam. Zły: jeden widok, ciemna
bryła na ciemnym tle, obcięte narożniki, brak wymiarów. `podglad-vtk.py` daje poprawny obraz bez dodatkowych opcji.

## Lista kontrolna przed oddaniem

1. Koncepcja zapisana (sposób wytwarzania, wymiary sztywne, wynik).
2. Parametry w jednym słowniku; zmiana jednego parametru przelicza całość (sprawdź jedną zmianą i ponownym uruchomieniem).
3. `pomiar-bryly.py`: wymiary, objętość i masa zgodne z założeniem.
4. `kontrola-druku.py` (albo `kontrola-siatki.py`): wynik „nadaje się do druku”, orientacja podana.
5. Podgląd PNG obejrzany (Read), zauważone błędy poprawione i podgląd powtórzony.
6. Formaty wyjściowe istnieją i niepuste (`test -s`), STEP otwiera się (`importStep`), DXF czyta się (`ezdxf.readfile`).
7. Pasowania: luzy wpisane w parametry; w odpowiedzi jedno zdanie o próbniku.
8. Odpowiedź zawiera lokalizację plików, wymiary, masę, orientację druku i ograniczenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/kryteria-jakosci.md`
