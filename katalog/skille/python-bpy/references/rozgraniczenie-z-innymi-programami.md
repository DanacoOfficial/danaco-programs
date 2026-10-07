---
skill: python-bpy
danaco-id: danaco-id-0028
program: python-bpy
plik: references/rozgraniczenie-z-innymi-programami.md
temat: "Wybór między python-bpy a blender, blender-produkt, blenderproc, trimesh, f3d, pbrt i narzędziami glTF"
---

# python-bpy a pozostałe programy 3D na serwerze

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy sceny 3D, modelu albo renderu i nie jest oczywiste,
czy użyć `python-bpy`, czy innego programu z działu 3d. Krótka tabela decyzji jest w `SKILL.md`;
tu są kryteria, które rozstrzygają przypadki graniczne.

## Spis treści

1. Pytania rozstrzygające
2. `python-bpy` a `blender` i `blender-produkt`
3. `python-bpy` a `blenderproc`
4. `python-bpy` a biblioteki geometrii w Pythonie
5. Podgląd zamiast renderu: `f3d`
6. Render referencyjny: `pbrt` i `python-mitsuba`
7. Optymalizacja i walidacja glTF
8. Postprodukcja renderu
9. Przykłady zleceń i wybór programu

## 1. Pytania rozstrzygające

Zadaj je w tej kolejności; pierwsza odpowiedź „tak” wskazuje program.

1. Czy to jednorazowy render gotowego pliku `.blend`, bez zmian w scenie? Użyj `blender`
   (`blender -b plik.blend -f 1`). Pisanie skryptu `python-bpy` nie daje tu nic.
2. Czy skrypt musi działać jako osobny proces Blendera, z dodatkami produktowymi? Użyj
   `blender` albo `blender-produkt` z `--background --python skrypt.py`.
3. Czy chodzi o sceny syntetyczne dla uczenia maszynowego? Użyj `blenderproc`.
4. Czy zadanie to geometria bez renderu (naprawa siatki, analiza, operacje logiczne)? Użyj
   `python` z `trimesh`, `PyMeshLab`, `Open3D` albo `CadQuery`.
5. Czy wystarczy zobaczyć geometrię? Użyj `f3d`.
6. Czy potrzebny jest render fizycznie referencyjny, spektralny? Użyj `pbrt` albo
   `python-mitsuba`.
7. Czy `bpy` ma być biblioteką w twoim własnym programie Pythona, albo w jednym skrypcie
   potrzebujesz importu, materiałów i renderu Cycles? Użyj `python-bpy`.

## 2. `python-bpy` a `blender` i `blender-produkt`

Oba programy dają to samo API `bpy` i ten sam silnik. Różni je sposób uruchomienia:

| Cecha | `python-bpy` | `blender`, `blender-produkt` |
|---|---|---|
| Proces | zwykły Python, który importuje `bpy` | aplikacja Blendera, skrypt przez `--background --python` |
| Sterowanie programem | pełne, bo to twój program Pythona | skrypt jest gościem w procesie Blendera |
| Inne biblioteki Pythona obok `bpy` | tylko te zainstalowane w środowisku `python-bpy` | zależnie od Pythona dołączonego do aplikacji |
| Gotowy plik `.blend` do jednego kadru | zbędna komplikacja | `blender -b plik.blend -f 1` |
| Dodatki produktowe | brak | w `blender-produkt` |
| Wersja Blendera | 5.2.1 LTS | zgodnie z opisem programu |

Dobry znak, że potrzebujesz `python-bpy`: skrypt pobiera dane z innych bibliotek Pythona (na
przykład siatkę z `trimesh`), przetwarza je i dopiero wynik podaje do `bpy`. Dobry znak, że
wystarczy `blender`: wejściem jest plik `.blend`, a wyjściem obraz.

## 3. `python-bpy` a `blenderproc`

`blenderproc` to framework do generowania scen syntetycznych oparty na Blenderze 4.2, więc pod
maską działa inny silnik niż w `python-bpy` (5.2.1). Nie mieszaj ich w jednym potoku bez
potrzeby: skrypty pisane pod API jednej wersji mogą wymagać poprawek w drugiej, a nazwy operatorów
importu i eksportu zmieniały się między wersjami.

## 4. `python-bpy` a biblioteki geometrii w Pythonie

Operacje na samej siatce są lżejsze i bardziej celowane w `trimesh`, `PyMeshLab`, `Open3D` albo
`CadQuery`. Przykłady: naprawa dziur, analiza objętości, operacje logiczne na bryłach.

`python-bpy` wybierz, gdy w tym samym skrypcie potrzebny jest także render Cycles albo pełne
API materiałów Blendera. Typowy potok: siatka przygotowana w `trimesh`, zapisana jako GLB,
zaimportowana w `python-bpy` (`konwersje-3d.py render`) i wyrenderowana.

## 5. Podgląd zamiast renderu: `f3d`

`f3d` pokazuje geometrię szybko, bez fotorealizmu. Użyj go do sprawdzenia, że plik klienta wczytuje
się i wygląda sensownie, zanim poświęcisz czas na Cycles. Do kontroli liczbowej (liczba obiektów
i wierzchołków) wystarczy podpolecenie `kontrola` ze skryptu `konwersje-3d.py`.

## 6. Render referencyjny: `pbrt` i `python-mitsuba`

Cycles jest bardzo dobry produkcyjnie i fotorealistyczny, ale nie jest rendererem referencyjnym
spektralnym. Gdy liczą się kaustyki albo dokładne dane optyczne metali, wyrenderuj tę samą scenę
(po konwersji geometrii) programem `pbrt` albo `python-mitsuba` i porównaj różnice w materiałach.

## 7. Optymalizacja i walidacja glTF

Środowisko `bpy` na serwerze nie ma bibliotek kompresji Draco i MeshOptimizer, więc GLB z
eksportu jest większy niż mógłby być. Kompresję i optymalizację wykonaj na gotowym pliku:

- `gltf-transform` i `gltfpack` kompresują i optymalizują GLB pod web;
- `gltf-waliduj` sprawdza plik glTF przed przekazaniem dalej.

## 8. Postprodukcja renderu

- `NatronRenderer` komponuje EXR i PNG, koryguje kolory, dodaje tło lub efekty po renderze
  Cycles. Do tego potoku renderuj do `OPEN_EXR`, bo 8-bitowy PNG traci informację w
  prześwietleniach i cieniach.
- `magick` i `vips` robią proste operacje rastrowe na gotowym PNG; `magick identify` podaje
  wymiary pliku.
- `ocena-estetyki` daje liczbową ocenę jakości wygenerowanego renderu, jeśli taka ocena jest
  wymagana w zleceniu.

## 9. Przykłady zleceń i wybór programu

| Zlecenie | Program | Uzasadnienie |
|---|---|---|
| „Wyrenderuj 40 kolorów tego produktu z modelu GLB” | `python-bpy` | jedna scena, pętla w jednym procesie |
| „Wyrenderuj klatkę 1 z pliku scena.blend” | `blender` | gotowy plik, jedno polecenie |
| „Zamień katalog plików STL na GLB” | `python-bpy` | `konwersje-3d.py konwersja` w pętli |
| „Napraw dziury w siatce i policz objętość” | `python` z `trimesh` | geometria bez renderu |
| „Pokaż mi, jak wygląda ten model” | `f3d` | podgląd bez Cycles |
| „Zmniejsz GLB na stronę” | `gltf-transform`, `gltfpack` | kompresja gotowego pliku |
| „Materiał marki do wymiany z Mayą” | `python-bpy` z MaterialX | plik `.mtlx` |
| „Wygeneruj tysiąc scen z etykietami do uczenia modelu” | `blenderproc` | framework scen syntetycznych |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-bpy` · danaco-id-0028 · plik `references/rozgraniczenie-z-innymi-programami.md`
