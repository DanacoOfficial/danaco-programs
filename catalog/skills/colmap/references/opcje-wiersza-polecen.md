---
skill: colmap
danaco-id: danaco-id-0012
program: colmap
plik: references/opcje-wiersza-polecen.md
temat: "Podpolecenia colmap i opcje potwierdzone na serwerze: składnia, znaczenie, nazwy w wersji 3.12.6"
---

# colmap: podpolecenia i opcje

## Kiedy czytać ten plik

Czytaj ten plik, gdy układasz wywołanie `colmap` i potrzebujesz dokładnej nazwy podpolecenia albo opcji, gdy
program odpowiada `Failed to parse options - unrecognised option`, gdy wybierasz między potokiem
automatycznym a ręcznym albo gdy dobierasz dopasowywanie cech do liczby zdjęć. Plik zawiera wyłącznie
opcje, które potwierdzono na serwerze danaco-nexus w wersji 3.12.6 (build bez CUDA). Opcji spoza tej listy
nie zgaduj z pamięci ani z nowszej dokumentacji: nazwy zmieniają się między wydaniami, a stara nazwa kończy
się odmową uruchomienia. Aktualną listę opcji danego podpolecenia pokaże samo `colmap <podpolecenie> -h`.

## Składnia ogólna

Polecenie ma postać `colmap <podpolecenie> [opcje]`. Opcje mają formę `--nazwa wartość`, a opcje
zagnieżdżone używają kropki: `--SiftExtraction.use_gpu 0`, `--ImageReader.single_camera 1`. Wartości
logiczne podaje się jako `0` albo `1`. Wersję i rodzaj builda pokazuje nagłówek `colmap help`: tekst
`COLMAP 3.12.6 ... without CUDA`. Podpolecenie `colmap version` nie istnieje, więc nie używaj go do
sprawdzania wersji. Wszystkie podpolecenia opisane niżej działają w trybie wsadowym, bez okna. Podpolecenia
`gui` nie uruchamiaj: serwer nie ma ekranu, a praca z rekonstrukcją nie wymaga okna.

## Podpolecenia używane w praktyce

| Podpolecenie | Do czego służy | Wejście | Wyjście |
|---|---|---|---|
| `automatic_reconstructor` | cały potok SfM jedną komendą | katalog zdjęć | katalog roboczy z bazą, modelem rzadkim |
| `feature_extractor` | wykrycie cech SIFT na każdym zdjęciu | katalog zdjęć | baza danych SQLite (`--database_path`) |
| `exhaustive_matcher` | dopasowanie cech każdej pary zdjęć | baza z cechami | dopasowania zapisane w tej samej bazie |
| `sequential_matcher` | dopasowanie sąsiednich zdjęć serii | baza z cechami | dopasowania w bazie |
| `vocab_tree_matcher` | dopasowanie przez drzewo słownikowe dla bardzo dużych zbiorów | baza z cechami | dopasowania w bazie |
| `mapper` | właściwa rekonstrukcja: pozycje kamer i rzadkie punkty | baza i katalog zdjęć | katalog modeli `0`, `1`, ... |
| `model_analyzer` | statystyki modelu | katalog modelu | tekst na standardowym wyjściu |
| `model_converter` | zmiana formatu modelu | katalog modelu | plik PLY albo inny format |
| `image_undistorter` | zdjęcia bez dystorsji obiektywu | zdjęcia i model | katalog z obrazami po korekcji |

## automatic_reconstructor

Najkrótsza droga od zdjęć do modelu rzadkiego. Opcje używane na serwerze:

| Opcja | Znaczenie |
|---|---|
| `--workspace_path KATALOG` | katalog roboczy; powstają w nim baza danych i podkatalog z modelem |
| `--image_path KATALOG` | katalog ze zdjęciami wejściowymi |
| `--use_gpu 0` | wymusza CPU; na tym serwerze zawsze `0`, ponieważ build jest bez CUDA |
| `--dense 0` | pomija fazę gęstej rekonstrukcji, która wymaga CUDA |
| `--quality low` / `medium` / `high` / `extreme` | kompromis między dokładnością a czasem |

Praktyczna zasada: pierwsza próba na nowym zestawie idzie z `--quality low`, żeby szybko zobaczyć, czy
zestaw w ogóle się rekonstruuje. Dopiero udany wynik powtarza się z `medium`. Wywołanie bez `--dense 0`
próbuje uruchomić fazę gęstą i na tym serwerze nie ma szans na powodzenie, dlatego `--dense 0` jest
obowiązkowe. Potok automatyczny ukrywa kolejne kroki, więc przy niepowodzeniu trudniej ustalić, na którym
etapie zawiódł. Wtedy przejdź na potok ręczny opisany w pliku `references/potok-krok-po-kroku.md`.

## feature_extractor

Wykrywa cechy SIFT i zapisuje je w bazie danych. Baza powstaje przy pierwszym uruchomieniu.

| Opcja | Znaczenie |
|---|---|
| `--database_path PLIK` | plik bazy SQLite, na przykład `praca/db.db`; katalog nadrzędny musi istnieć |
| `--image_path KATALOG` | katalog ze zdjęciami |
| `--SiftExtraction.use_gpu 0` | ekstrakcja na CPU |
| `--SiftExtraction.num_threads N` | liczba wątków ekstrakcji |
| `--ImageReader.single_camera 1` | wszystkie zdjęcia pochodzą z jednego aparatu i ogniskowej |
| `--ImageReader.camera_model NAZWA` | wymuszony model kamery, na przykład `SIMPLE_RADIAL` albo `PINHOLE` |

`--ImageReader.single_camera 1` przyspiesza i stabilizuje rekonstrukcję, ale tylko wtedy, gdy założenie jest
prawdziwe. Gdy seria powstała z kilku aparatów albo z różnymi ogniskowymi, zostaw domyślne zachowanie, żeby
każde zdjęcie dostało własne parametry. Domyślnie model kamery wynika z danych EXIF. Wymuszaj go, gdy zdjęcia
nie mają EXIF albo gdy odczyt ogniskowej jest błędny. Odczyt modelu aparatu i ogniskowej z EXIF wykonasz
programem `exiftool`.

## Dopasowywanie cech

Wszystkie dopasowywacze przyjmują `--database_path PLIK` i `--SiftMatching.use_gpu 0`; liczbę wątków ustawia
`--SiftMatching.num_threads N`.

- `exhaustive_matcher` porównuje każde zdjęcie z każdym. Czas rośnie z kwadratem liczby zdjęć: przy
  podwojeniu liczby zdjęć pomiar na serwerze dał około 2,3 razy dłuższe działanie całego potoku. Dobry dla
  zestawów do kilkuset zdjęć, a w praktyce na tym serwerze do około 100 do 200.
- `sequential_matcher` zakłada, że sąsiednie zdjęcia w nazwach plików są sąsiadami w przestrzeni. Pasuje
  do serii zrobionych jedno po drugim, na przykład do przejścia przez wnętrze albo obiegu obiektu. Jeżeli
  kolejność nazw nie odpowiada kolejności fotografowania, wynik będzie słaby.
- `vocab_tree_matcher` jest przeznaczony dla bardzo dużych zbiorów bez kolejności; wymaga pliku drzewa
  słownikowego, którego ta paczka nie dostarcza, więc stosuj go tylko wtedy, gdy plik jest dostępny.

## mapper

| Opcja | Znaczenie |
|---|---|
| `--database_path PLIK` | baza z cechami i dopasowaniami |
| `--image_path KATALOG` | katalog zdjęć, ten sam, co przy ekstrakcji |
| `--output_path KATALOG` | katalog na modele; `mapper` zakłada w nim podkatalogi `0`, `1`, ... |
| `--Mapper.num_threads N` | liczba wątków mappera |

Katalog `--output_path` musi istnieć przed uruchomieniem, więc utwórz go poleceniem `mkdir -p`. Każdy
podkatalog to osobny, rozłączny model. Gdy powstaje kilka modeli o podobnej wielkości, zestaw ma słabe
powiązania między grupami zdjęć (patrz `references/jakosc-i-pomiary.md`). Model `0` jest największy, a
kolejne zwykle mniejsze, jednak zawsze sprawdź liczby poleceniem `model_analyzer`, zamiast zakładać.

## model_analyzer

`colmap model_analyzer --path KATALOG_MODELU` drukuje statystyki: `Cameras`, `Registered images`, `Points`,
`Mean track length`, `Mean reprojection error`. Interpretacja liczb i progi akceptacji są w
`references/jakosc-i-pomiary.md`. Skrypt `scripts/ocena-modeli.sh` uruchamia to polecenie dla wszystkich
modeli w katalogu wyników.

## model_converter

`colmap model_converter --input_path KATALOG_MODELU --output_path PLIK --output_type TYP`. Typ `PLY` zapisuje
rzadką chmurę punktów w formacie binarnym z polami `x y z red green blue`; plik otwiera `f3d`, a dalszą
obróbkę można prowadzić w `blender` albo w OpenMVS. Przy typie `TXT` wyjściem jest katalog, w którym leżą
pliki tekstowe kamer, obrazów i punktów, więc `--output_path` wskazuje wtedy katalog, który wcześniej
utworzono. Katalog wyjściowy musi istnieć dla typów tekstowych.

## image_undistorter

`colmap image_undistorter --image_path ZDJĘCIA --input_path KATALOG_MODELU --output_path KATALOG_WYNIKU`.
Usuwa dystorsję obiektywu według modelu kamery wyliczonego przez mapper. Wynik jest wejściem do
`InterfaceCOLMAP` w OpenMVS (opis w `references/lancuch-openmvs.md`). Program przetwarza zdjęcia
zarejestrowane w modelu, więc katalog zdjęć musi zawierać pliki o tych samych nazwach, które widnieją
w bazie.

## Odrzucone nazwy opcji

Nazwy z nowszej dokumentacji, takie jak `--FeatureMatching.use_gpu`, kończą się w wersji 3.12.6 komunikatem
`Failed to parse options - unrecognised option`. W tej wersji poprawne są: `--SiftExtraction.use_gpu`,
`--SiftExtraction.num_threads`, `--SiftMatching.use_gpu`, `--SiftMatching.num_threads` i
`--Mapper.num_threads`. Jeśli program zgłosi nierozpoznaną opcję, nie zamieniaj jej metodą prób: uruchom
`colmap <podpolecenie> -h`, odczytaj nazwę z pomocy i dopiero wtedy ponów wywołanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `references/opcje-wiersza-polecen.md`
