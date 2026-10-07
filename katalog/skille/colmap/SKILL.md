---
name: colmap
description: "colmap: fotogrametria Structure-from-Motion na CPU (wersja 3.12.6, build bez CUDA). Z serii zdjęć tego samego obiektu albo wnętrza liczy położenia kamer i rzadką chmurę punktów 3D. OBOWIĄZKOWO użyj, gdy trzeba zrobić model 3D ze zdjęć (pierwszy etap), ocenić, czy seria zdjęć nadaje się do fotogrametrii, odtworzyć pozycje kamer, wyeksportować chmurę do PLY albo przygotować zdjęcia bez dystorsji pod OpenMVS (image_undistorter). Nie liczy gęstej chmury, siatki ani tekstury: te etapy robi OpenMVS. Nie tworzy geometrii z niczego (do tego Blender), a wynik jest w nieznanej skali."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program colmap: BSD"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0012
  program: colmap
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "3.12.6"
---

# colmap

## Do czego służy

`colmap` to program do Structure-from-Motion (SfM). Z serii zdjęć tej samej sceny zrobionych z różnych
punktów wylicza jednocześnie dwie rzeczy: położenie i orientację każdej kamery w przestrzeni 3D oraz
rzadką chmurę punktów odpowiadającą cechom widocznym na wielu zdjęciach naraz. To pierwszy i kluczowy etap
każdego potoku fotogrametrii: bez poprawnych położeń kamer nie da się policzyć gęstej chmury ani nałożyć
tekstury.

Program działa na zwykłych zdjęciach z dowolnego aparatu albo telefonu i nie wymaga markerów ani
kalibracji, choć ogniskowa z EXIF poprawia dokładność. Ma dwa tryby pracy: potok automatyczny
(`colmap automatic_reconstructor`) i potok ręczny (`feature_extractor`, dopasowywacz, `mapper`) z pełną
kontrolą parametrów. Do oceny i eksportu służą `colmap model_analyzer` i `colmap model_converter`.

Na serwerze danaco-nexus działa wersja 3.12.6 zbudowana bez CUDA. Oznacza to pełną sprawność etapu
rzadkiego na CPU i brak etapu gęstego: gęstą chmurę, siatkę i teksturę liczy dalej OpenMVS
(`InterfaceCOLMAP`, `DensifyPointCloud`, `ReconstructMesh`, `RefineMesh`, `TextureMesh`).

## Kiedy użyć, a kiedy innego programu

Użyj `colmap`, gdy:

- trzeba zrobić model 3D ze zdjęć i potrzebne są położenia kamer (pierwszy etap fotogrametrii),
- trzeba ocenić, czy seria zdjęć nadaje się do fotogrametrii,
- trzeba przygotować dane pod OpenMVS, w tym zdjęcia bez dystorsji (`colmap image_undistorter`),
- trzeba wyeksportować rzadką chmurę punktów do PLY i obejrzeć ją w `f3d`.

Nie używaj `colmap`, gdy:

- potrzebna jest gęsta, teksturowana siatka: po etapie rzadkim przejdź do OpenMVS (patrz
  `references/lancuch-openmvs.md`),
- obiekt nie istnieje fizycznie albo nie da się go sfotografować: modeluj w `blender` albo
  `freecadcmd`; `colmap` tylko rekonstruuje z istniejących zdjęć,
- trzeba wyrównać kilka zdjęć z jednego punktu pod fuzję ekspozycji lub stos ostrości:
  `align_image_stack` jest lżejszy,
- trzeba zmierzyć wymiary rzeczywiste: wynik `colmap` jest w nieznanej skali, więc do pomiarów
  potrzebny jest skaner strukturalny albo markery o znanym rozmiarze w kadrze.

## Instalacja i ścieżki na serwerze

- Polecenie: `colmap` w `/danaco/programy/bin` (jest w PATH); pełna ścieżka `/danaco/programy/bin/colmap`.
- Wersję pokazuje nagłówek `colmap help` (`COLMAP 3.12.6 ... without CUDA`). Podpolecenie
  `colmap version` nie istnieje.
- Nie ma modeli AI ani plików do pobrania; `colmap` pracuje na katalogu zdjęć i katalogu roboczym.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco/programy` jest
  tylko do odczytu.
- Dostępność programu na innych serwerach: serwer MCP `danaco-programy`, narzędzie `uruchom`.

## Zasady uruchamiania na tym serwerze

1. **Zawsze CPU.** Dla `colmap automatic_reconstructor` podawaj `--use_gpu 0` i `--dense 0`; dla
   poszczególnych etapów `--SiftExtraction.use_gpu 0` i `--SiftMatching.use_gpu 0`. Bez nich program
   próbuje użyć GPU albo fazy gęstej, których tu nie ma.
2. **To program ciężki.** SIFT jest wielowątkowy z natury: dopasowanie 13 małych obrazów zajęło 2,4 s czasu
   rzeczywistego i 42,7 s czasu procesora. Uruchamiaj z `nice -n 19 ionice -c3` i `timeout 900`, na
   możliwie niskiej jakości w pierwszej próbie (`--quality low`) i najwyżej jeden proces `colmap` naraz.
3. **Jedno uruchomienie, jeden katalog roboczy.** Nie przenoś zdjęć po założeniu bazy: baza zapamiętuje
   nazwy plików.
4. **Wynik zawsze sprawdzaj** poleceniem `colmap model_analyzer`, a nie samym kodem wyjścia.

## Najważniejsze polecenia

| Polecenie | Do czego |
|---|---|
| `colmap automatic_reconstructor --workspace_path praca --image_path zdjecia --use_gpu 0 --dense 0 --quality low` | cały potok jednym wywołaniem |
| `colmap feature_extractor --database_path praca/db.db --image_path zdjecia --SiftExtraction.use_gpu 0` | cechy SIFT |
| `colmap exhaustive_matcher --database_path praca/db.db --SiftMatching.use_gpu 0` | dopasowanie wszystkich par |
| `colmap sequential_matcher --database_path praca/db.db --SiftMatching.use_gpu 0` | dopasowanie sąsiadów serii |
| `colmap mapper --database_path praca/db.db --image_path zdjecia --output_path praca/sparse` | rekonstrukcja |
| `colmap model_analyzer --path praca/sparse/0` | statystyki modelu |
| `colmap model_converter --input_path praca/sparse/0 --output_path chmura.ply --output_type PLY` | eksport chmury |
| `colmap image_undistorter --image_path zdjecia --input_path praca/sparse/0 --output_path praca/undistorted` | zdjęcia pod OpenMVS |

Pełny opis opcji, w tym wątków, modelu kamery i wyboru dopasowywacza, jest w
`references/opcje-wiersza-polecen.md`. Dla zestawów powyżej około 100 do 200 zdjęć użyj
`colmap sequential_matcher` (seria uporządkowana) zamiast `colmap exhaustive_matcher`, bo czas rośnie
szybciej niż liczba zdjęć.

## Przepisy sprawdzalne

Przepisy uruchamiane korzystają z zestawu dołączonego do paczki (`$SKILL_DIR/assets`) i same tworzą
dane wejściowe w pustym katalogu. Opis zestawu: `assets/zestaw-przykladowy.txt`.

Sprawdzenie, że program jest dostępny i jaka to wersja:

```bash przepis
colmap help 2>&1 | grep -m1 "COLMAP 3.12.6"
# oczekiwane: COLMAP 3.12.6
```

Ekstrakcja cech SIFT z trzech zdjęć przykładowych (test, czy `colmap feature_extractor` tworzy bazę):

```bash przepis
mkdir -p praca zdjecia
cp "$SKILL_DIR"/assets/zdjecia/*.png zdjecia/
colmap feature_extractor --database_path praca/db.db --image_path zdjecia \
  --ImageReader.single_camera 1 --SiftExtraction.use_gpu 0
test -s praca/db.db && echo baza-cech-utworzona
# oczekiwane: baza-cech-utworzona
```

Ekstrakcja i dopasowanie wszystkich par z tych samych zdjęć:

```bash przepis
mkdir -p praca zdjecia
cp "$SKILL_DIR"/assets/zdjecia/*.png zdjecia/
colmap feature_extractor --database_path praca/db.db --image_path zdjecia \
  --ImageReader.single_camera 1 --SiftExtraction.use_gpu 0
colmap exhaustive_matcher --database_path praca/db.db --SiftMatching.use_gpu 0
test -s praca/db.db && echo dopasowanie-zakonczone
# oczekiwane: dopasowanie-zakonczone
```

Cały potok ręczny na trzech zdjęciach i statystyki modelu (skrypt woła kolejno `colmap feature_extractor`,
`colmap exhaustive_matcher` i `colmap mapper`, a `scripts/ocena-modeli.sh` woła `colmap model_analyzer`):

```bash przepis
# limit: 300
mkdir -p zdjecia
cp "$SKILL_DIR"/assets/zdjecia/*.png zdjecia/
bash "$SKILL_DIR/scripts/rekonstrukcja-sparse.sh" zdjecia praca exhaustive
bash "$SKILL_DIR/scripts/ocena-modeli.sh" praca/sparse
# oczekiwane: Registered images
```

Ten sam potok i eksport chmury punktów do PLY z kontrolą nagłówka:

```bash przepis
# limit: 300
mkdir -p zdjecia
cp "$SKILL_DIR"/assets/zdjecia/*.png zdjecia/
bash "$SKILL_DIR/scripts/rekonstrukcja-sparse.sh" zdjecia praca exhaustive
colmap model_converter --input_path praca/sparse/0 --output_path chmura.ply --output_type PLY
head -c 3 chmura.ply
# oczekiwane: ply
```

Ten sam potok i eksport modelu do plików tekstowych (kamery, obrazy, punkty), np. do własnej obróbki:

```bash przepis
# limit: 300
mkdir -p zdjecia model-tekst
cp "$SKILL_DIR"/assets/zdjecia/*.png zdjecia/
bash "$SKILL_DIR/scripts/rekonstrukcja-sparse.sh" zdjecia praca exhaustive
colmap model_converter --input_path praca/sparse/0 --output_path model-tekst --output_type TXT
test -s model-tekst/cameras.txt && echo kamery-tekst-utworzone
# oczekiwane: kamery-tekst-utworzone
```

Potok automatyczny na własnych zdjęciach (pierwsza próba na nowej serii):

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwej serii zdjęć w katalogu zdjecia, a obliczenia są ciężkie
nice -n 19 ionice -c3 timeout 900 colmap automatic_reconstructor \
  --workspace_path praca --image_path zdjecia --use_gpu 0 --dense 0 --quality low
```

Potok ręczny z dopasowaniem sąsiednich zdjęć dla długiej serii (ograniczenia zasobów wbudowane w skrypt):

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwej, uporządkowanej serii zdjęć, a obliczenia są ciężkie
bash "$SKILL_DIR/scripts/rekonstrukcja-sparse.sh" zdjecia praca sequential
bash "$SKILL_DIR/scripts/ocena-modeli.sh" praca/sparse
```

## Jak czytać wynik

`colmap model_analyzer` podaje `Cameras`, `Registered images`, `Points`, `Mean track length` i
`Mean reprojection error`. Model przyjmuj do dalszej pracy, gdy w jednym modelu jest co najmniej 90%
zdjęć wejściowych, średnia długość śladu wynosi co najmniej 4 do 5, a średni błąd reprojekcji jest
poniżej 1 piksela. Liczby czytaj razem: błąd 0,08 px przy dwóch obrazach nic nie znaczy. Kilka
modeli podobnej wielkości w `sparse/` oznacza słabe powiązania między grupami ujęć, więc dołóż zdjęcia
mostkujące zamiast sklejać modele. Pełne progi i tabela pomiarów: `references/jakosc-i-pomiary.md`.

## Najczęstsze pułapki

- **Brak `--use_gpu 0` albo `--dense 0`.** Program próbuje uruchomić GPU albo fazę gęstą.
- **`No good initial image pair found`** dla wszystkich prób to porażka rekonstrukcji, nawet przy kodzie
  wyjścia 0. Zagęść pokrycie kątowe i zadbaj o fakturę.
- **Za mało zdjęć z jednej wysokości.** Potrzebne są co najmniej dwie wysokości aparatu (na przykład 10 i 40
  stopni), krok azymutu 10 do 15 stopni i nakładanie kadrów 60 do 80%.
- **Gładki obiekt bez faktury.** Rekonstrukcja zawodzi; fotografuj z teksturowanym tłem albo oznacz punkty
  odniesienia.
- **Nowsze nazwy opcji** (`--FeatureMatching.use_gpu`) kończą się komunikatem
  `Failed to parse options - unrecognised option`. W tej wersji stosuj nazwy z tabeli w
  `references/opcje-wiersza-polecen.md`.
- **Założenie o skali.** Jednostki chmury nie są milimetrami.
- **Zbyt wiele procesów naraz.** Najwyżej jeden proces `colmap` z `nice`, `ionice` i `timeout`.

Wszystkie pułapki wraz z planem sesji zdjęciowej: `references/sesja-zdjeciowa-i-pulapki.md`.

## Weryfikacja wyniku

1. `colmap model_analyzer --path praca/sparse/0` (albo `scripts/ocena-modeli.sh praca/sparse`):
   porównaj `Registered images` z liczbą zdjęć wejściowych.
2. Sprawdź, że `cameras.bin`, `images.bin` i `points3D.bin` w modelu nie są puste (rozmiar rzędu kilku do
   kilkudziesięciu kilobajtów dla małych scen). Pusty albo brakujący katalog oznacza porażkę.
3. Wyeksportuj PLY poleceniem `colmap model_converter` i obejrzyj chmurę w `f3d`: punkty powinny
   odwzorowywać kształt obiektu.

## Łączenie z innymi programami

`colmap` (etap rzadki) przechodzi do `InterfaceCOLMAP`, `DensifyPointCloud`, `ReconstructMesh`,
`RefineMesh` i `TextureMesh` z OpenMVS, a gotowy model do `f3d` albo `gltfpack`. `exiftool` odczyta
ogniskową i model aparatu z EXIF zdjęć przed doborem `--ImageReader.camera_model`. Szczegóły i kontrole
między etapami: `references/lancuch-openmvs.md`.

## Pliki paczki

- `references/opcje-wiersza-polecen.md`: sięgnij po nią, gdy układasz wywołanie i potrzebujesz dokładnej
  nazwy podpolecenia lub opcji, albo gdy program zgłasza nierozpoznaną opcję.
- `references/potok-krok-po-kroku.md`: sięgnij po nią, gdy potok automatyczny zawiódł, gdy chcesz sterować
  etapami i wątkami albo odczytać komunikaty programu.
- `references/jakosc-i-pomiary.md`: sięgnij po nią po każdej rekonstrukcji, żeby ocenić model według
  progów, albo przed sesją, żeby ustalić liczbę zdjęć.
- `references/sesja-zdjeciowa-i-pulapki.md`: sięgnij po nią przed zrobieniem lub oceną serii zdjęć oraz
  gdy rekonstrukcja się rozpada.
- `references/lancuch-openmvs.md`: sięgnij po nią, gdy potrzebna jest gęsta chmura, siatka lub tekstura
  albo model do publikacji.
- `scripts/rekonstrukcja-sparse.sh`: uruchom go, gdy chcesz wykonać cały potok ręczny z ograniczeniami
  zasobów jednym poleceniem.
- `scripts/ocena-modeli.sh`: uruchom go po mapperze, żeby zobaczyć statystyki wszystkich modeli naraz.
- `assets/zestaw-przykladowy.txt`: przeczytaj, żeby wiedzieć, co zawiera zestaw przykładowy.
- `assets/zdjecia/widok_000.png`: pierwszy z trzech widoków PNG; użyj go w przepisach sprawdzających
  polecenia.
- `assets/zdjecia/widok_030.png`: drugi widok (30 stopni azymutu), potrzebny razem z pozostałymi.
- `assets/zdjecia/widok_060.png`: trzeci widok (60 stopni azymutu), potrzebny razem z pozostałymi.

## Licencja programu

`colmap` jest wydawany na licencji BSD. Użycie komercyjne jest dozwolone. Część bibliotek, na których
program się opiera, ma własne licencje zgodne z BSD, a wariant GPU biblioteki SIFT ma odmienne warunki,
lecz nie jest używany w tej instalacji, bo build jest bez CUDA. Zestaw przykładowy w `assets/` to widoki
wyrenderowane z modelu 3D; służą tylko do sprawdzenia poleceń.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `SKILL.md`
