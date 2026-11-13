---
skill: gltf-waliduj
danaco-id: danaco-id-0018
program: gltf-waliduj
plik: references/report-and-format.md
temat: "Budowa modelu glTF 2.0 i GLB oraz struktura raportu JSON walidatora: wagi komunikatów, pola statystyk"
---

# Budowa modelu glTF i raport JSON

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy musisz zrozumieć, co walidator sprawdza w modelu, albo gdy piszesz skrypt czytający raport zapisany opcją `--json`. Nie zawiera przepisów potoków (są w `pipelines-and-verification.md`) ani katalogu przyczyn błędów (jest w `error-diagnostics.md`). Opis budowy glTF pochodzi ze specyfikacji Khronos glTF 2.0; opis raportu dotyczy walidatora Khronos, na którym działa polecenie `gltf-waliduj` w wersji 2.0.0-dev.3.10.

## Spis treści

1. Z czego składa się model glTF
2. Kontener GLB
3. Rozszerzenia
4. Wagi komunikatów
5. Raport JSON: pola najwyższego poziomu
6. Raport JSON: sekcja info
7. Tekstowe podsumowanie a raport

## 1. Z czego składa się model glTF

Plik `.gltf` to dokument JSON, który opisuje scenę przez wskazywanie elementów po indeksie w tablicach najwyższego poziomu. Walidator sprawdza zarówno każdy element osobno, jak i spójność odwołań między nimi.

| Tablica | Co opisuje |
|---|---|
| `asset` | obowiązkowy obiekt z polem `version` równym `2.0`; opcjonalnie `generator` i `copyright` |
| `scenes`, `scene` | listy węzłów głównych oraz indeks sceny domyślnej |
| `nodes` | węzły drzewa sceny: przekształcenie (macierz albo przesunięcie, obrót, skala), dzieci, odwołanie do siatki, kamery lub szkieletu |
| `meshes` | siatki złożone z prymitywów; każdy prymityw ma atrybuty (`POSITION`, `NORMAL`, `TEXCOORD_0` i inne), opcjonalne indeksy, materiał i tryb rysowania |
| `accessors` | opis sposobu odczytu danych: typ składowej, liczba elementów, typ (`SCALAR`, `VEC3` i dalsze), minimum i maksimum |
| `bufferViews` | fragmenty bufora: przesunięcie, długość, krok, przeznaczenie |
| `buffers` | surowe bajty: zewnętrzny plik, identyfikator `data:` albo część GLB |
| `materials`, `textures`, `images`, `samplers` | wygląd powierzchni |
| `animations`, `skins` | animacje klatkowe i szkielety |
| `cameras` | kamery perspektywiczne i ortograficzne |

Typy składowych akcesora mają w glTF stałe kody: 5120 bajt ze znakiem, 5121 bajt bez znaku, 5122 krótka liczba ze znakiem, 5123 krótka bez znaku, 5125 liczba całkowita bez znaku, 5126 liczba zmiennoprzecinkowa pojedynczej precyzji. Widoki bufora mogą mieć przeznaczenie 34962 (atrybuty wierzchołków) albo 34963 (indeksy). Takie kody pojawiają się w komunikatach walidatora i w modelu zbudowanym przez `scripts/zbuduj-model.sh`.

Typowy zestaw kontroli: czy każdy indeks wskazuje istniejący element, czy akcesor mieści się w swoim widoku, a widok w buforze, czy deklarowane minimum i maksimum zgadzają się z danymi, czy indeksy nie wychodzą poza liczbę wierzchołków, czy wyrównanie danych (wielokrotność rozmiaru składowej) jest zachowane, czy wektory normalne są jednostkowe, czy w drzewie węzłów nie ma cykli, czy użyte rozszerzenia są zadeklarowane.

## 2. Kontener GLB

Plik `.glb` to jedno binarne opakowanie na dokument JSON i bufor. Struktura jest stała:

- nagłówek 12 bajtów: napis `glTF`, wersja kontenera (liczba 2) i całkowita długość pliku, wszystko jako liczby 32-bitowe little-endian;
- fragment JSON: długość fragmentu, typ `JSON`, dane dopełnione spacjami do wielokrotności czterech bajtów;
- opcjonalny fragment binarny: długość, typ `BIN` zakończony bajtem zerowym, dane dopełnione zerami do wielokrotności czterech bajtów.

Dlatego plik GLB ucięty podczas przesyłania zwykle kończy się błędem kontenera, na przykład niespodziewanym końcem danych fragmentu, a nie błędem sceny. Pierwszy bufor modelu, który nie ma pola `uri`, odnosi się do fragmentu binarnego GLB. Skrypt `scripts/zbuduj-model.sh` składa taki kontener ręcznie, więc pokazuje te pola w kodzie.

## 3. Rozszerzenia

Rozszerzenia dodają możliwości poza podstawową specyfikacją. Model deklaruje je w `extensionsUsed`, a te, bez których nie da się go poprawnie pokazać, także w `extensionsRequired`. Spotkasz między innymi:

- `KHR_draco_mesh_compression` i `EXT_meshopt_compression`: kompresja geometrii; wymagają dekodera po stronie przeglądarki;
- `KHR_texture_basisu`: tekstury w formacie KTX2;
- `EXT_texture_webp` i `EXT_texture_avif`: tekstury w formatach WebP i AVIF;
- `KHR_materials_*`: rozszerzenia materiałów (przezroczystość fizyczna, połysk, warstwa lakieru i podobne);
- `KHR_texture_transform`: przesunięcie, obrót i skala współrzędnych tekstury;
- `KHR_lights_punctual`: światła punktowe, kierunkowe i reflektory.

Walidator wypisuje użyte rozszerzenia w tekstowym podsumowaniu (pole rozszerzenia; myślnik oznacza brak). Rozszerzenie, którego walidator nie zna, jest zgłaszane jako informacja, a nie jako błąd; jeśli takie rozszerzenie jest wymagane, aplikacja docelowa musi je obsługiwać. Kod `EXT_meshopt_compression` i Draco wymagają zdolności dekodowania po stronie `model-viewer-kadr` oraz strony klienta: sprawdź to po każdej kompresji.

## 4. Wagi komunikatów

Każdy komunikat walidatora ma wagę liczbową:

| Waga | Nazwa | Znaczenie | Wpływ na kod wyjścia polecenia |
|---|---|---|---|
| 0 | błąd | model narusza specyfikację | kod 1 |
| 1 | ostrzeżenie | model jest poprawny, ale zawiera rzecz podejrzaną lub zbędną | kod 0 |
| 2 | informacja | uwaga o niestandardowej, lecz dopuszczalnej cesze | kod 0 |
| 3 | podpowiedź | sugestia usprawnienia | kod 0 |

W tekstowym podsumowaniu komunikaty błędów są oznaczone `[BLAD]`, a każdy zaczyna się kodem ze specyfikacji walidatora, na przykład `GLB_UNEXPECTED_END_OF_CHUNK_DATA`. Kod to stały identyfikator: do rozróżniania kategorii problemu w skrypcie używaj kodu, nie treści tekstu, bo treść może się zmienić między wersjami.

## 5. Raport JSON: pola najwyższego poziomu

Raport zapisany opcją `--json raport.json` zawiera obiekty:

| Pole | Zawartość |
|---|---|
| `uri` | nazwa sprawdzanego pliku |
| `mimeType` | typ pliku (model glTF albo GLB) |
| `validatorVersion` | wersja walidatora; zapisuj ją przy porównywaniu raportów z różnych dat |
| `validatedAt` | czas walidacji |
| `issues` | obiekt z licznikami i listą komunikatów |
| `info` | statystyki modelu |

Obiekt `issues` ma pola `numErrors`, `numWarnings`, `numInfos`, `numHints`, listę `messages` oraz znacznik `truncated`, który mówi, że lista komunikatów została skrócona (do limitu ustawionego opcją `--max-bledy`). Pojedynczy komunikat ma pola `code`, `message`, `severity` (waga z tabeli wyżej) i `pointer`, czyli wskaźnik JSON do miejsca w dokumencie, na przykład `/accessors/1`. Wskaźnik pozwala od razu znaleźć element, który walidator uznał za wadliwy.

Liczniki w `issues` obejmują wszystkie komunikaty, także te, które nie zmieściły się na liście po skróceniu, więc decyzje kontrole opieraj na `numErrors`, a nie na długości listy `messages`.

## 6. Raport JSON: sekcja info

Sekcja `info` niesie statystyki, których nie ma w tekstowym skrócie:

| Pole | Co mówi |
|---|---|
| `animationCount`, `materialCount` | liczba animacji i materiałów |
| `hasMorphTargets`, `hasSkins`, `hasTextures`, `hasDefaultScene` | cechy modelu jako wartości logiczne |
| `drawCallCount` | liczba wywołań rysowania potrzebnych do narysowania sceny |
| `totalVertexCount`, `totalTriangleCount` | sumy wierzchołków i trójkątów |
| `maxUVs`, `maxInfluences`, `maxAttributes` | największe liczby zestawów współrzędnych tekstury, wpływów kości na wierzchołek i atrybutów prymitywu |
| `resources` | szczegóły zasobów, w tym wymiary i format każdej osadzonej tekstury |

Zastosowania: odrzucenie modelu ze szkieletem (`hasSkins`), kontrola budżetu geometrii przed publikacją na stronie mobilnej (`totalTriangleCount`, `drawCallCount`), kontrola, czy tekstury nie są większe niż zakłada projekt (`resources`). Skrypt `scripts/czytaj-raport.py` czyta liczniki z `issues` oraz dwa pola z `info`; do własnych reguł dopisz kolejne pola według tej tabeli.

## 7. Tekstowe podsumowanie a raport

Tekstowe podsumowanie ma stały układ: linia z nazwą pliku i licznikami (błędy, ostrzeżenia, informacje, podpowiedzi), a pod nią linia ze statystykami: generator, wersja, siatki, wierzchołki, trójkąty, materiały, rozszerzenia. Zadaje się do szybkiego spojrzenia i do porównania: `bledy 0` w pierwszej linii oznacza brak błędów. Do przetwarzania maszynowego służy raport JSON, bo jego pola mają stałe nazwy, a tekst jest przeznaczony dla człowieka.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-waliduj` · danaco-id-0018 · plik `references/report-and-format.md`
