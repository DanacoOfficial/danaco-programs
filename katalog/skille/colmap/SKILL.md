---
name: colmap
description: "COLMAP — fotogrametria Structure-from-Motion na CPU (bez CUDA na tym serwerze): z serii zdjęć tego samego obiektu/wnętrza z różnych kątów liczy pozycje kamer i rzadką (sparse) chmurę punktów 3D. Wersja 3.12.6 na serwerze Danaco. Użyj, gdy trzeba zrekonstruować przybliżoną geometrię 3D i pozycje kamer z serii rzeczywistych zdjęć (skan produktu, wnętrza, obiektu), sprawdzić czy zestaw zdjęć nadaje się do fotogrametrii, albo przygotować dane wejściowe (pozycje kamer) pod dalszą gęstą rekonstrukcję w OpenMVS. Nie do gęstej, w pełni teksturowanej siatki 3D (ta faza w standardowym COLMAP wymaga CUDA, niedostępnej na tym serwerze — po sparse rekonstrukcji przejdź do OpenMVS: DensifyPointCloud/ReconstructMesh/TextureMesh, też na CPU), nie do renderowania/generowania obrazu 3D od zera (od tego Blender) — COLMAP tylko REKONSTRUUJE z istniejących zdjęć, nie tworzy geometrii z niczego."
---

# colmap — fotogrametria Structure-from-Motion na CPU

## 1. Do czego służy i mocne strony

COLMAP to standardowe narzędzie badawcze/produkcyjne do **Structure-from-Motion (SfM)**: z serii nieskalibrowanych
zdjęć tej samej sceny/obiektu z różnych punktów widzenia wylicza jednocześnie (a) dokładne pozycje i
orientacje kamer w przestrzeni 3D oraz (b) rzadką chmurę punktów 3D odpowiadającą wspólnym cechom
widocznym na wielu zdjęciach naraz. To pierwszy, kluczowy etap każdego potoku fotogrametrycznego — bez
poprawnie zrekonstruowanych pozycji kamer żadna dalsza gęsta rekonstrukcja (OpenMVS) ani teksturowanie nie
jest możliwe.

**Mocne strony:**

- **Działa na zwykłych zdjęciach z dowolnego aparatu/telefonu** — nie wymaga kalibracji, markerów ani
  specjalnego sprzętu (choć znajomość ogniskowej z EXIF pomaga w dokładności).
- **W pełni automatyczny potok** (`automatic_reconstructor`) albo pełna kontrola krok po kroku
  (`feature_extractor` → `exhaustive_matcher`/`sequential_matcher` → `mapper`) dla precyzyjnego strojenia
  parametrów.
- **Analiza i eksport wyników**: `model_analyzer` (statystyki: liczba zarejestrowanych obrazów, punktów,
  błąd reprojekcji), `model_converter` (eksport do PLY/formatu tekstowego/NVM i innych, do dalszej pracy w
  innych narzędziach).
- **Ta instalacja działa bez GPU** (`Commit ... without CUDA` w banerze programu) — w pełni funkcjonalna do
  fazy sparse (rzadkiej) na CPU; faza dense (gęsta chmura/siatka) standardowego COLMAP wymaga CUDA i na tym
  serwerze trzeba ją zastąpić OpenMVS (`DensifyPointCloud` i dalsze narzędzia, też CPU).

### Kiedy NIE używać i czym zastąpić

- **Gęsta, teksturowana siatka 3D gotowa do publikacji** — po sparse rekonstrukcji COLMAP przejdź do
  OpenMVS: `InterfaceCOLMAP` (import wyniku COLMAP) → `DensifyPointCloud` → `ReconstructMesh` →
  `RefineMesh` → `TextureMesh` (wszystkie na CPU, patrz łańcuch w rozdz. 6).
- **Modelowanie geometrii, której nie da się sfotografować** (obiekt nieistniejący fizycznie, projekt
  koncepcyjny) — `blender`/`freecadcmd`, nie COLMAP (COLMAP tylko rekonstruuje z rzeczywistych zdjęć).
- **Wyrównanie kilku zdjęć pod fuzję ekspozycji/stos ostrości (ten sam punkt kamery, mała rotacja)** —
  `align_image_stack` jest lżejszy i szybszy do tego węższego zadania; COLMAP jest przeznaczony do
  pełnej rekonstrukcji 3D z ruchomej kamery wokół obiektu, nie do drobnej korekty drgań ręki.
- **Skanowanie z gwarantowaną dokładnością metryczną (pomiar rzeczywisty)** — SfM daje geometrię z
  dokładnością do skali (bez punktu odniesienia metrycznego wynik jest „w jakiejś skali", nie w
  rzeczywistych milimetrach) — do pomiarów precyzyjnych potrzebny skaner strukturalny albo markery
  kalibracyjne o znanym rozmiarze w kadrze.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `colmap <podpolecenie> [opcje]` w `/danaco/programy/bin` (PATH).
- Wersja: **3.12.6**, build **bez CUDA** (`colmap -h` pokazuje w nagłówku „without CUDA") — **zawsze dodawaj
  `--use_gpu 0`** (dla `automatic_reconstructor`) albo `--SiftExtraction.use_gpu 0`/
  `--SiftMatching.use_gpu 0` (dla poszczególnych kroków) — bez tego program próbuje użyć GPU, którego nie
  ma, i może zwrócić błąd albo (w niektórych wersjach) po cichu przełączyć się na CPU z ostrzeżeniem;
  jawne ustawienie `0` jest bezpieczniejsze i jednoznaczne.
- Brak modeli AI, brak mapy starych/nowych ścieżek — czysty program obliczeniowy operujący na plikach
  zadania (katalog ze zdjęciami wejściowymi + katalog roboczy `workspace_path`).
- **To jest program „ciężki" w rozumieniu zlecenia serwera** — SIFT (ekstrakcja i dopasowywanie cech) jest
  intensywne obliczeniowo i **wielowątkowe z natury** (w testach `exhaustive_matcher` na 13 małych obrazach
  zajął 2,4 s czasu rzeczywistego, ale **42,7 s łącznego czasu CPU** — pełne wykorzystanie wielu rdzeni).
  **Zawsze uruchamiaj z `nice -n 19 ionice -c3` i `timeout 900`**, na możliwie niskim ustawieniu jakości
  (`--quality low` w `automatic_reconstructor`) i najwyżej jeden proces COLMAP naraz na tym serwerze
  produkcyjnym.
- Praca bez okna (wszystkie użyte tu podpolecenia to tryb wsadowy, nie `colmap gui`), CPU.

## 3. Przegląd podpoleceń istotnych w praktyce

**Potok automatyczny (najprostszy start):**

```bash
colmap automatic_reconstructor --workspace_path PRACA --image_path ZDJĘCIA \
  --use_gpu 0 --dense 0 --quality low
```

`--dense 0` pomija fazę gęstej rekonstrukcji (wymagałaby CUDA); `--quality low|medium|high|extreme`
kontroluje kompromis dokładność/czas.

**Potok ręczny krok po kroku (pełna kontrola):**

| Podpolecenie | Znaczenie |
|---|---|
| `feature_extractor --database_path DB --image_path ZDJĘCIA --SiftExtraction.use_gpu 0` | wykryj cechy SIFT na każdym zdjęciu |
| `exhaustive_matcher --database_path DB --SiftMatching.use_gpu 0` | dopasuj cechy między wszystkimi parami zdjęć (dobre dla <~500 zdjęć; dla większych zbiorów `sequential_matcher` jest szybszy, jeśli zdjęcia są w kolejności) |
| `mapper --database_path DB --image_path ZDJĘCIA --output_path MODEL` | właściwa rekonstrukcja SfM: pozycje kamer + rzadka chmura punktów |
| `model_analyzer --path MODEL/0` | statystyki wyniku: liczba zarejestrowanych obrazów, punktów, błąd reprojekcji |
| `model_converter --input_path MODEL/0 --output_path wynik.ply --output_type PLY` | eksport chmury punktów do formatu przenośnego |
| `image_undistorter --image_path ZDJĘCIA --input_path MODEL/0 --output_path UNDIST` | przygotowanie obrazów bez dystorsji obiektywu pod dalszy etap gęsty (OpenMVS) |

**Ważne opcje `feature_extractor`/`ImageReader`:**

| Opcja | Znaczenie |
|---|---|
| `--ImageReader.single_camera 1` | wszystkie zdjęcia z tego samego aparatu (ten sam model kamery/ogniskowa) — przyspiesza i stabilizuje rekonstrukcję, gdy prawdziwe |
| `--ImageReader.camera_model` | wymuszony model kamery (np. `SIMPLE_RADIAL`, `PINHOLE`) zamiast automatycznej detekcji z EXIF |

## 4. Przepisy krok po kroku

Przepisy niżej pochodzą z etapu przed przeprowadzką serwera (ścieżki i przykłady zaktualizowane 28.09.2026); w tej weryfikacji nie powtórzono ich (program ciężki — pełna rekonstrukcja fotogrametryczna przekracza budżet szybkiej próby). **Zestaw testowy**:
ponieważ na serwerze nie ma gotowej serii prawdziwych zdjęć obiektu, wygenerowano syntetyczny zestaw
wielowidokowy renderując model 3D (`Fox.glb` z biblioteki `zasoby-3d`) przez `f3d` pod wieloma kątami
azymutu — praktyczna technika do testowania samego potoku bez aparatu fotograficznego pod ręką.

### Przepis 1 — przygotowanie syntetycznego zestawu wielowidokowego do testu potoku (bez prawdziwego aparatu)

```bash
for a in 0 5 10 15 20 25 30 35 40 45 50 55 60; do
  f3d --output="zdjecia/widok_$(printf %03d $a).png" --resolution=640,480 \
    --camera-azimuth-angle=$a --camera-elevation-angle=20 -g model.glb
done
```

Użyteczne do weryfikacji, że sam potok COLMAP działa na serwerze, ZANIM dostanie się prawdziwe zdjęcia od
klienta — ale patrz pułapka niżej: rendery syntetyczne o ubogiej teksturze dają dużo mniej punktów
charakterystycznych niż prawdziwe fotografie.

### Przepis 2 — pełny potok automatyczny (pierwsza próba na nowym zestawie zdjęć)

```bash
nice -n 19 ionice -c3 timeout 900 colmap automatic_reconstructor \
  --workspace_path praca --image_path zdjecia --use_gpu 0 --dense 0 --quality low
```

**Wynik próby (zestaw 24 zdjęć, pełny obrót 360° co 15°)**: rekonstrukcja **nie powiodła się** —
`=> No good initial image pair found` dla wszystkich prób, mimo 18 dopasowanych par z 24 obrazów. **Wniosek
praktyczny**: przy tak rzadkim krokiem kątowym (15° na obrót) i ubogiej teksturze modelu testowego
(gładkie powierzchnie, mało unikalnych cech SIFT), COLMAP nie znalazł wystarczająco silnej pary
inicjalizującej. Patrz przepis 3 i rozdz. 5 — ciaśniejszy krok kątowy (więcej nakładania się sąsiednich
ujęć) jest kluczowy.

### Przepis 3 — krok po kroku z ciaśniejszym pokryciem kątowym (ratunek po niepowodzeniu przepisu 2)

```bash
colmap feature_extractor --database_path praca/db.db --image_path zdjecia \
  --ImageReader.single_camera 1 --SiftExtraction.use_gpu 0
colmap exhaustive_matcher --database_path praca/db.db --SiftMatching.use_gpu 0
colmap mapper --database_path praca/db.db --image_path zdjecia --output_path praca/sparse
```

**Wynik próby** (13 zdjęć, łuk 60° co 5° zamiast pełnego obrotu co 15°): `feature_extractor` — 0,42 s,
400–700 cech SIFT na obraz; `exhaustive_matcher` — 2,42 s (42,7 s CPU łącznie); `mapper` zdołał
zarejestrować (po wielu próbach różnych par inicjujących) rekonstrukcję z **2 zarejestrowanymi obrazami i
44 punktami 3D**, średni błąd reprojekcji **0,81 px** (potwierdzone przez `model_analyzer`). To wciąż
skromny wynik (tylko 2 z 13 obrazów), ale demonstruje działający, poprawny potok — na prawdziwych zdjęciach
z bogatszą teksturą rejestracja obejmuje zwykle znaczną większość/wszystkie zdjęcia serii.

### Przepis 4 — statystyki jakości rekonstrukcji (kontrola przed dalszym przetwarzaniem)

```bash
colmap model_analyzer --path praca/sparse/0
```

**Wynik próby**: `Cameras: 1`, `Registered images: 2`, `Points: 44`, `Mean track length: 2.0`,
`Mean reprojection error: 0.813198px`. **Interpretacja**: błąd reprojekcji poniżej ~1 px to dobra jakość
kalibracji; `Mean track length` (średnia liczba obrazów, na których widoczny jest dany punkt) rosnąca wraz z
dodawaniem kolejnych, dobrze pokrywających się zdjęć — niska wartość (blisko 2, minimum możliwe) sygnalizuje
słabe pokrycie/za mało zarejestrowanych obrazów, dokładnie jak w tym teście.

### Przepis 5 — eksport chmury punktów do formatu przenośnego (PLY)

```bash
colmap model_converter --input_path praca/sparse/0 --output_path chmura.ply --output_type PLY
```

**Wynik próby**: 836 B plik binarny PLY, poprawny nagłówek (`ply`, `format binary_little_endian 1.0`,
`element vertex 44`, właściwości `x y z red green blue`) — gotowy do otwarcia w dowolnym narzędziu
obsługującym PLY (np. podgląd przez `f3d`, dalsza obróbka w `blender`/OpenMVS).

### Przepis 6 — przygotowanie obrazów bez dystorsji pod dalszą gęstą rekonstrukcję (OpenMVS)

```bash
colmap image_undistorter --image_path zdjecia --input_path praca/sparse/0 --output_path praca/undistorted
```

Krok pośredni przed przekazaniem wyniku do OpenMVS (`InterfaceCOLMAP`) — usuwa dystorsję obiektywu z
obrazów zgodnie z modelem kamery wyliczonym przez COLMAP, tak by dalsze dopasowywanie gęste (patch-based)
w OpenMVS pracowało na geometrycznie poprawnych obrazach.

### Przepis 7 — kontrola jakości zestawu zdjęć PRZED pełną rekonstrukcją (szybki test na próbce)

```bash
colmap feature_extractor --database_path test/db.db --image_path zdjecia_probka --SiftExtraction.use_gpu 0
```

Uruchomienie samej ekstrakcji cech (szybkie, bez pełnego `mapper`) na kilku pierwszych zdjęciach serii —
liczba wykrytych cech w logu (`Features: N`) daje szybki sygnał, czy zdjęcia mają wystarczającą teksturę do
udanej rekonstrukcji, zanim zleci się kosztowną pełną rekonstrukcję na całej serii (dziesiątki/setki zdjęć).

## 4b. Ile zdjęć i z jakich kątów — pomiar na teksturowanym obiekcie (01.10.2026)

Przepisy 1–3 pokazują porażki na obiekcie bez faktury. Ten sam potok na obiekcie z bogatą teksturą
(`DamagedHelmet.glb`, widoki z `f3d` 800×600, azymut co 15°, COLMAP 3.12.6 bez CUDA,
`--SiftExtraction.num_threads 8`, `nice -n 19 ionice -c3`):

| Zestaw | Czas (ekstrakcja + dopasowanie + mapper) | Modele w `sparse/` | Najlepszy model: obrazy / punkty / śr. długość śladu / błąd reprojekcji |
|---|---|---|---|
| 24 zdjęcia, 1 elewacja (10°) | 58 s | **2 rozłączne** (19 i 23 obrazy) | 23/24, 1727 pkt, 3,76, 0,32 px |
| 48 zdjęć, 2 elewacje (10° i 40°) | 131 s | 1 główny + odrzut 2 obrazów | **47/48**, 3564 pkt, **5,58**, 0,36 px |

Jak czytać wynik `model_analyzer` (progi praktyczne):
- **Zarejestrowane obrazy ≥ 90% wejścia w jednym modelu.** Kilka podobnej wielkości modeli w `sparse/`
  (tu 19 i 23 przy 24 zdjęciach) oznacza słabe powiązania między grupami ujęć — dołóż zdjęcia „mostkujące”,
  a nie próbuj sklejać modeli.
- **Średnia długość śladu ≥ 4–5** — punkt widoczny na wielu zdjęciach jest pewnie zlokalizowany; 2,0 to
  minimum (punkt z jednej pary zdjęć) i oznacza model niestabilny. Druga elewacja podniosła ją z 3,76 do 5,58.
- **Błąd reprojekcji < 1 px** (syntetyczne widoki: 0,3–0,4 px; dobre zdjęcia z aparatu: 0,5–1 px). Wartość
  bardzo niska przy 2 obrazach (tu odrzut: 0,08 px) nic nie znaczy — zawsze czytaj ją razem z liczbą obrazów.
- Liczba punktów rośnie z pokryciem; do gęstej rekonstrukcji w OpenMVS (skill `openmvs`) bierz model
  z największą liczbą obrazów.

Wnioski do planu sesji zdjęciowej: **co najmniej dwie wysokości aparatu** (np. 10° i 40°; do pełnego
modelu także widok z góry), krok azymutu 10–15°, sąsiednie kadry z nakładaniem 60–80%, stała ogniskowa,
bez rozmycia ruchu. Czas obliczeń rośnie z liczbą par (`exhaustive_matcher` porównuje każdą z każdą:
2× więcej zdjęć ≈ 2,3× dłużej) — powyżej ok. 100–200 zdjęć użyj `sequential_matcher` (seria) albo
`vocab_tree_matcher`.

Nazwy opcji w tej wersji: `--SiftExtraction.use_gpu 0`, `--SiftExtraction.num_threads N`,
`--SiftMatching.use_gpu 0`, `--SiftMatching.num_threads N`, `--Mapper.num_threads N`. Warianty z nowszej
dokumentacji (`--FeatureMatching.use_gpu`) kończą się `Failed to parse options - unrecognised option`.
Wersję pokazuje `colmap help` (`COLMAP 3.12.6 … without CUDA`) — `colmap version` nie istnieje.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Kluczowy warunek udanej rekonstrukcji: gęste pokrycie kątowe (duże nakładanie się sąsiednich ujęć) I
  bogata tekstura sceny.** Potwierdzone w testach: pełny obrót co 15° na obiekcie o ubogiej teksturze
  zawiódł całkowicie (przepis 2); zawężenie do łuku co 5° dało częściowy sukces, ale wciąż zarejestrowało
  tylko 2 z 13 obrazów. **Dla prawdziwych zdjęć produktowych/wnętrz zalecenie praktyczne**: sąsiednie
  ujęcia powinny nakładać się w co najmniej 60–80% kadru, obiekt/scena powinny mieć widoczną fakturę
  (unikaj gładkich, jednolitych powierzchni bez detali — jeśli obiekt jest taki z natury, rozważ tymczasowe
  posypanie/oznaczenie punktami referencyjnymi albo fotografowanie w otoczeniu z teksturowanym tłem).
- **`--dense 0` jest obowiązkowe na tym serwerze** — pełny `automatic_reconstructor` bez tej flagi
  próbowałby uruchomić fazę dense wymagającą CUDA, która tu nie zadziała; sparse (rzadka) rekonstrukcja +
  OpenMVS to jedyna działająca ścieżka do gęstego wyniku na CPU.
- **Program jest ciężki obliczeniowo (wielowątkowy SIFT)** — zawsze `nice`/`ionice`/`timeout`, patrz
  rozdz. 2; nawet mały zestaw testowy (13 obrazów 640×480) zużył kilkadziesiąt sekund łącznego czasu CPU.
- **Wynik jest „w nieznanej skali"** bez dodatkowej kalibracji metrycznej (obiekt referencyjny o znanym
  rozmiarze w kadrze, albo dane GPS z EXIF) — nie zakładaj automatycznie, że jednostki chmury punktów
  odpowiadają rzeczywistym milimetrom/metrom bez weryfikacji.
- **`model_analyzer`/liczba zarejestrowanych obrazów to pierwszy sygnał jakości** — jeśli zarejestrowana
  liczba jest znacząco mniejsza niż liczba zdjęć wejściowych (jak w tym teście: 2 z 13), rekonstrukcja jest
  niekompletna — nie traktuj samego „program się nie wywalił" jako dowodu sukcesu, zawsze sprawdź
  `model_analyzer`.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `colmap` (sparse SfM: pozycje kamer + rzadkie punkty) → `InterfaceCOLMAP` (OpenMVS, import wyniku) →
   `DensifyPointCloud` → `ReconstructMesh` → `RefineMesh` → `TextureMesh` (OpenMVS, pełny potok gęstej,
   teksturowanej siatki na CPU) → `f3d`/`gltfpack` (podgląd i kompresja finalnego modelu).
2. `f3d` (renderowanie syntetycznego zestawu wielowidokowego z gotowego modelu 3D) → `colmap` (test
   potoku bez prawdziwego aparatu, przepis 1) — przydatne do walidacji środowiska przed pracą z realnymi
   zdjęciami klienta.
3. `colmap model_converter` (eksport PLY) → `f3d`/`blender` (podgląd wizualny chmury punktów) → decyzja o
   dalszym przetwarzaniu.
4. `exiftool` (odczyt ogniskowej/modelu aparatu z EXIF zdjęć wejściowych) → dobór
   `--ImageReader.camera_model`/`--ImageReader.single_camera` pod konkretny sprzęt fotograficzny klienta.

**Weryfikacja wyniku:**

- **`model_analyzer`** (przepis 4) — zawsze pierwszy krok kontroli: liczba zarejestrowanych obrazów
  (powinna być bliska liczbie zdjęć wejściowych), liczba punktów 3D, średni błąd reprojekcji (poniżej ~1 px
  = dobra jakość, powyżej 2 px = podejrzana kalibracja).
- **Kod wyjścia i logi `mapper`** — komunikaty `No good initial image pair found`/`Discarding
  reconstruction` powtarzające się dla wszystkich prób = rekonstrukcja się nie udała, nawet jeśli proces
  zakończył się kodem 0 (COLMAP nie zawsze zwraca błąd przy pustym/słabym wyniku — zawsze sprawdzaj
  `model_analyzer`, nie tylko kod wyjścia).
- **Rozmiar/zawartość `sparse/0/`** — katalog z niepustymi plikami `cameras.bin`/`images.bin`/
  `points3D.bin` (rozmiar rzędu kilku–kilkudziesięciu KB dla małych scen, więcej dla dużych) potwierdza, że
  cokolwiek zostało zrekonstruowane; pusty/brakujący katalog = całkowite niepowodzenie.
- **Podgląd wizualny chmury punktów** — eksport PLY (przepis 5) i otwarcie przez `f3d` albo wizualna
  kontrola w innym narzędziu — czy punkty faktycznie odwzorowują kształt obiektu, nie są chaotycznym szumem.

## 7. Licencja

COLMAP jest wydawany na licencji **BSD** (z częściami na licencjach zgodnych, np. Ceres Solver — BSD,
SIFT-GPU — różne warunki dla wariantu GPU, nieużywanego w tej instalacji bez CUDA) — pełne użycie
komercyjne dozwolone. Model testowy 3D (Fox z glTF Sample Assets) użyty wyłącznie do wygenerowania
syntetycznego zestawu testowego ma własną licencję otwartą (zwykle CC0/CC-BY) w bibliotece
`/danaco/programy/zasoby/3d/`.
