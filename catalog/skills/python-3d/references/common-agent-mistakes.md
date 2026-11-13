---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/common-agent-mistakes.md
temat: "Błędy, które model robi najczęściej w CAD z kodu i przy siatkach: złe zapisy, dobre zapisy, dlaczego"
---

# Błędy typowe agenta przy python-3d

## Kiedy czytać ten plik

Przed napisaniem skryptu CAD i po pierwszym nieudanym przebiegu. Lista powstała z błędów, które trafiły się
przy budowie tej paczki i które model powtarza z przyzwyczajenia.

## 1. Pudełko z pokrywą zamiast części z koncepcją

Złe: `box(80, 50, 25)` z wnęką i pokrywą bez pytania, co jest w środku.
Dobre: wymiary wynikają z płytki (długość, szerokość, otwory), luz 1 mm, miejsce na złącze, słupki pod wkręty
poza obrysem płytki. Wzorzec: `assets/obudowa-parametryczna.py`. Dlaczego: pudełko bez płytki nie pasuje do płytki.

## 2. Bryły styczne bez nakładania

Złe: `podstawa.union(box.translate((15, 0, 10)))`, gdzie nowa bryła dotyka starej samą krawędzią.
Zmierzone: wynik to dwie składowe i `is_watertight False` w STL, mimo że CAD pokazuje poprawną bryłę.
Dobre: `translate((14.5, 0, 9.5))`, czyli zakładka 0,5 mm; `is_watertight True`, jedna składowa.

## 3. Zaokrąglenie po złożeniu bryły

Złe: `.union(...).edges("|Z").fillet(4)` na całości: selektor łapie krawędzie słupków i otworów, a fillet kończy
się `StdFail_NotDone`. Dobre: zaokrąglaj bryłę zewnętrzną na początku (`box(...).edges("|Z").fillet(r)`), potem
wnęka, potem elementy. Promień mniejszy niż połowa najkrótszej sąsiedniej ścianki; wnęka ma promień
zewnętrzny minus grubość ścianki.

## 4. Otwór „na oko” bez luzu druku

Złe: `hole(3.0)` pod wkręt M3 i `hole(8.0)` pod kołek 8 mm. Wydruk: otwór pionowy kurczy się o 0,1–0,3 mm, więc
wkręt się nie wkręca, a kołek nie wchodzi. Dobre: średnice z `assets/otwory-wkretow.tsv` (M3 przelotowy 3,4, M3
w plastiku 2,7), pasowania z `enclosures-and-fits.md`, pewność z próbnika (`assets/probnik-pasowan.py`).

## 5. Gwint modelowany jako spirala

Złe: własna spirala gwintu w CadQuery (wolna, zwykle nieszczelna) albo `bd.IsoThread` (w build123d nie istnieje).
Dobre: gdy ma być prawdziwy gwint, `bd_warehouse.thread.IsoThread` ze skryptem `assets/gwint-sruba-nakretka.py`
(`iso-threads.md`); gdy to obudowa FDM, gwint jako otwór pod wkręt samogwintujący, wkładkę wtapianą albo gniazdo
nakrętki (`enclosures-and-fits.md`). Nie łącz gwintu z rdzeniem o promieniu równym promieniowi dna bruzdy: wynik
jest pustą bryłą (objętość 0) bez błędu.

## 6. Brak pomiaru i oględzin

Złe: eksport i opis „gotowe”. Dobre: `pomiar-bryly.py`, `kontrola-druku.py`, podgląd i Read na PNG. Błąd, który
oględziny wychwytują od razu: pogłębienie wycięte od strony wnętrza zamiast zewnętrznej (przy budowie wspornika
w tej paczce głębokość pogłębienia równa grubości ścianki dała otwór 8,4 mm na wylot), wnęka od złej strony,
otwór w złej osi. Tabela liczb tego nie pokaże.

## 7. Wymiary rozsiane po kodzie

Złe: `rect(76.4, 46.4)` w trzech miejscach. Dobre: słownik `P` na górze, wartości pochodne liczone raz
(`dl_wew = plytka_dl + 2 * luz + 2 * slupek`). Zmiana płytki to zmiana dwóch liczb.

## 8. STL jako źródło prawdy

Złe: boolean na siatkach trimesh dla części z CAD. Wynik jest przybliżony (walec jako wielokąt) i kruchy.
Dobre: operacje w CadQuery lub build123d (dokładny B-rep), eksport siatki na końcu. trimesh jest do tego, co jest
siatką: kontrola, naprawa, wynik skanu.

## 9. Pomijanie orientacji druku

Złe: oddanie STL bez zdania o orientacji. Dobre: `kontrola-druku.py` wypisuje nawisy dla sześciu orientacji;
wybierz tę z najmniejszą powierzchnią nawisów przy dobrym styku ze stołem i podaj ją w odpowiedzi.

## 10. Model ze zdjęcia jako część

Złe: TripoSR dla uchwytu o wymiarach. Dobre: zdjęcie jako odniesienie wizualne, część od nowa w CAD z wymiarów.
Model ze zdjęcia jest szkicem bryły ze zgadniętym tyłem (`model-from-photo.md`).

## 11. Podgląd bez zrozumienia osi

Złe: model z glTF/GLB ładowany do podglądu leży na boku. glTF ma oś Y do góry, STL i CAD oś Z.
Dobre: `podglad-vtk.py model.glb:y`; przyrostek `:y` obraca plik do osi Z.

## 12. `trimesh` ray i boolean bez zależności

Złe: `m.ray.intersects_location(...)` — w środowisku nie ma rtree ani embree. Dobre: promienie przez Open3D
(`RaycastingScene`), jak w `kontrola-druku.py`. Boolean w trimesh liczy tu przez `blender` z PATH (`trimesh.boolean.engines_available` = `blender`;
manifold3d nie jest zainstalowany), więc każde wywołanie uruchamia Blendera; dla brył z CAD używaj B-rep.

## 13. Wymyślone nazwy

Złe: `class SmartEnclosureV2`, plik `obudowa_final_new.py`. Dobre: nazwy z dziedziny (`korpus`, `pokrywa`, `slupki`),
jeden plik zmieniany w miejscu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/common-agent-mistakes.md`
