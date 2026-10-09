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

- Polecenie: `colmap` w `/danaco-nexus/danaco-programs/bin` (jest w PATH); pełna ścieżka `/danaco-nexus/danaco-programs/bin/colmap`.
- Wersję pokazuje nagłówek `colmap help` (`COLMAP 3.12.6 ... without CUDA`). Podpolecenie
  `colmap version` nie istnieje.
- Nie ma modeli AI ani plików do pobrania; `colmap` pracuje na katalogu zdjęć i katalogu roboczym.
- Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`. Katalog `/danaco-nexus/danaco-programs` jest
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

## Słownik pojęć

Te pojęcia pojawiają się w logach, w wynikach `colmap model_analyzer` i w zleceniach.

- **Structure-from-Motion (SfM):** metoda odtwarzania położeń kamer i punktów 3D wyłącznie ze
  zdjęć, bez znajomości położenia aparatu w chwili zdjęcia.
- **Cecha SIFT:** wyróżniający się punkt zdjęcia, który program rozpoznaje na innych zdjęciach.
  Liczbę wykrytych cech wypisuje `colmap feature_extractor` jako `Features: N`.
- **Dopasowanie:** ustalenie, które cechy z jednego zdjęcia odpowiadają cechom z drugiego.
  Wykonują je `colmap exhaustive_matcher` i `colmap sequential_matcher`.
- **Para początkowa:** dwa zdjęcia, od których `colmap mapper` zaczyna rekonstrukcję. Komunikat
  `No good initial image pair found` oznacza, że żadna para nie ma dość mocnych dopasowań.
- **Zarejestrowany obraz:** zdjęcie, któremu program umiał przypisać położenie kamery. Wartość
  `Registered images` porównuj z liczbą zdjęć wejściowych.
- **Rzadka chmura punktów:** zbiór punktów 3D znalezionych w trakcie rekonstrukcji. Nie jest
  powierzchnią i nie ma tekstury.
- **Ślad punktu:** liczba zdjęć, na których widoczny jest dany punkt 3D. `Mean track length` to
  średnia tych liczb; wartość 2,0 jest minimum.
- **Błąd reprojekcji:** odległość w pikselach między miejscem, gdzie punkt 3D wypada po
  odtworzeniu na zdjęciu, a miejscem, gdzie wykryto go naprawdę. Mniej znaczy lepiej.
- **Model kamery:** opis własności optycznych aparatu, np. `SIMPLE_RADIAL` albo `PINHOLE`.
  Domyślnie program rozpoznaje go z EXIF.
- **Dystorsja:** zniekształcenie obrazu przez obiektyw. `colmap image_undistorter` usuwa je według
  modelu kamery wyliczonego w rekonstrukcji.
- **Skala:** relacja jednostek chmury do wymiarów rzeczywistych. W wyniku SfM jest nieznana.
- **Faza rzadka i gęsta:** rzadka daje kamery i rzadkie punkty (to robi `colmap`), gęsta daje
  gęstą chmurę, siatkę i teksturę (to robi OpenMVS).

## Struktura katalogu roboczego

Po potoku ręcznym z przepisów w katalogu roboczym `praca` powstają:

| Ścieżka | Zawartość | Kto tworzy |
|---|---|---|
| `praca/db.db` | baza z cechami i dopasowaniami | `colmap feature_extractor`, uzupełnia matcher |
| `praca/sparse/0/` | pierwszy (zwykle najlepszy) model | `colmap mapper` |
| `praca/sparse/1/` i dalsze | kolejne modele, gdy zdjęcia nie połączyły się w jeden | `colmap mapper` |
| `praca/undistorted/` | zdjęcia bez dystorsji i dane dla OpenMVS | `colmap image_undistorter` |

Wewnątrz modelu `praca/sparse/0/` program 3.12.6 zapisuje pliki:

- `cameras.bin`: parametry kamer,
- `images.bin`: położenia kamer dla zarejestrowanych obrazów,
- `points3D.bin`: punkty 3D wraz ze śladami,
- `frames.bin` i `rigs.bin`: opis układu kamer w modelu,
- `points.ply`: chmura punktów w formacie PLY,
- `project.ini`: ustawienia projektu.

Eksport tekstowy (`--output_type TXT`) tworzy w podanym katalogu pliki czytelne dla człowieka, m.in.
`cameras.txt`. Wygodny, gdy własny skrypt ma odczytać kamery bez bibliotek COLMAP.

Zasady porządku:

1. Katalog roboczy jest jeden na jedną serię zdjęć. Nowa seria dostaje nowy katalog.
2. Baza `db.db` zapamiętuje nazwy plików zdjęć, więc nie zmieniaj ich po ekstrakcji.
3. Zdjęć nie kopiuj do katalogu roboczego. Podawaj ścieżkę do katalogu zdjęć.
4. Katalog roboczy leży w katalogu projektu albo w `$TMPDIR`, nigdy w `/danaco-nexus/danaco-programs`.
5. Wynik, który ma przetrwać, kopiuj do katalogu projektu; pliki w `$TMPDIR` znikają po dwóch
   dniach.

## Scenariusze zleceń

### A. Czy seria zdjęć nadaje się do fotogrametrii

Cel: odpowiedzieć szybko i tanio, zanim ruszy kosztowna rekonstrukcja.

1. Wybierz kilka pierwszych zdjęć serii do osobnego katalogu próbki.
2. Wykonaj na nich samą ekstrakcję cech `colmap feature_extractor` z `--SiftExtraction.use_gpu 0`.
3. Odczytaj z logu `Features: N` dla każdego zdjęcia. Kilkaset cech przy gładkim obiekcie to
   ostrzeżenie, bo pomiar z gładkim modelem (400 do 700 cech na obraz) zakończył się
   niepowodzeniem.
4. Jeżeli cech jest dużo, uruchom pełny potok na całej serii z `--quality low`.
5. Oceń wynik według progów z sekcji „Jak czytać wynik” i zdecyduj: przyjąć, dołożyć ujęcia albo
   odrzucić serię.

Odpowiedź dla zamawiającego zawiera liczbę zdjęć, liczbę zarejestrowanych obrazów, błąd
reprojekcji i zalecenie, co poprawić w sesji.

### B. Rzadki model z serii zdjęć

Cel: położenia kamer i rzadka chmura.

1. Sprawdź listę kontrolną przed uruchomieniem (niżej).
2. Dla serii do kilkudziesięciu zdjęć użyj `colmap automatic_reconstructor` z `--use_gpu 0`,
   `--dense 0`, `--quality low`.
3. Dla dłuższej serii albo gdy potrzebujesz kontroli użyj potoku ręcznego, np.
   `scripts/rekonstrukcja-sparse.sh zdjecia praca exhaustive` albo `sequential`.
4. Oceń wynik `colmap model_analyzer`. Gdy progi są spełnione, powtórz z `--quality medium`, jeśli
   zamawiający potrzebuje wyższej dokładności.
5. Wyeksportuj chmurę do PLY i obejrzyj ją w `f3d`.

### C. Dane pod gęstą rekonstrukcję w OpenMVS

Cel: model i obrazy gotowe do `InterfaceCOLMAP`.

1. Wykonaj scenariusz B i wybierz model z największą liczbą zarejestrowanych obrazów.
2. Uruchom `colmap image_undistorter` z `--input_path` wskazującym ten model.
3. Przekaż katalog wyjściowy do `InterfaceCOLMAP` zgodnie z `references/lancuch-openmvs.md`.

Nie przekazuj dalej modelu, który nie spełnia progów. Gęsta rekonstrukcja nie naprawi złych
położeń kamer, tylko je powiększy.

### D. Eksport do własnej obróbki

Cel: dane kamer i punktów poza formatem binarnym `colmap`.

1. Dla chmury punktów użyj `colmap model_converter ... --output_type PLY`.
2. Dla kamer, obrazów i punktów w plikach tekstowych użyj `--output_type TXT` z katalogiem jako
   ścieżką wyjściową.
3. Inne formaty wyjściowe sprawdź w pomocy programu, zanim je zadeklarujesz.

### E. Powtórna próba po porażce

Cel: nie powtarzać tego samego, tylko zmienić wejście.

1. Odczytaj komunikat końcowy `colmap mapper` i wynik `colmap model_analyzer`.
2. Znajdź objaw w `references/sesja-zdjeciowa-i-pulapki.md`.
3. Zmień wejście (ujęcia, faktura, wysokości aparatu) albo opcje wskazane w objawie.
4. Załóż nowy katalog roboczy; nie nadpisuj bazy poprzedniej próby.
5. Opisz w raporcie, co zmieniono i jaki był efekt.

## Lista kontrolna przed uruchomieniem

- [ ] Katalog zdjęć istnieje i zawiera tylko zdjęcia serii.
- [ ] Zdjęcia pochodzą z jednej sceny lub jednego obiektu.
- [ ] Wiadomo, czy wszystkie zdjęcia pochodzą z jednego aparatu i jednej ogniskowej.
- [ ] Kolejność nazw plików odpowiada kolejności fotografowania, jeśli użyjesz
      `colmap sequential_matcher`.
- [ ] Katalog roboczy jest nowy i leży poza szafką programów.
- [ ] Polecenie ma `--use_gpu 0` albo odpowiedniki dla etapów, a `automatic_reconstructor` ma
      `--dense 0`.
- [ ] Polecenie jest poprzedzone `nice -n 19 ionice -c3` i `timeout 900`.
- [ ] Żaden inny proces `colmap` nie działa.
- [ ] Przy pierwszej próbie wybrano `--quality low`.

## Lista kontrolna po rekonstrukcji

- [ ] `colmap model_analyzer` uruchomiony na modelu `0`, a przy wielu modelach na każdym.
- [ ] Zarejestrowanych obrazów jest co najmniej 90% wejścia w jednym modelu.
- [ ] Średnia długość śladu wynosi co najmniej 4 do 5.
- [ ] Błąd reprojekcji jest poniżej 1 px i został odczytany razem z liczbą obrazów.
- [ ] Pliki `cameras.bin`, `images.bin` i `points3D.bin` nie są puste.
- [ ] Chmura wyeksportowana do PLY została obejrzana i odwzorowuje kształt obiektu.
- [ ] Zapisano, że skala jest nieznana, jeśli nie było obiektu odniesienia ani GPS z EXIF.
- [ ] Wynik skopiowano do katalogu projektu.

## Wzór raportu z rekonstrukcji

Raport dla zamawiającego jest krótki i liczbowy. Pola:

| Pole | Treść |
|---|---|
| Seria | nazwa lub katalog serii zdjęć |
| Zdjęć wejściowych | liczba plików w katalogu zdjęć |
| Opcje | potok (automatyczny lub ręczny), `--quality`, dopasowywacz, model kamery |
| Czas | czas rzeczywisty uruchomienia |
| Modele | liczba katalogów w `sparse/` i ich wielkość |
| Najlepszy model | zarejestrowane obrazy, punkty, średnia długość śladu, błąd reprojekcji |
| Ocena | spełnia progi albo nie, z uzasadnieniem liczbą |
| Skala | umowna albo ustalona z obiektu odniesienia |
| Zalecenie | dołożyć ujęcia, przejść do OpenMVS albo odrzucić serię |

Raport nie zawiera ocen, których nie potwierdza `colmap model_analyzer`. Gdy rekonstrukcja się
nie udała, napisz to wprost i podaj komunikat programu.

## Rozstrzyganie niejasności w zleceniu

- Zlecenie „zrób model 3D ze zdjęć” obejmuje etap rzadki w `colmap`, a gęsty w OpenMVS. Jeśli
  zamawiający oczekuje teksturowanej siatki, plan zawiera oba programy.
- Zlecenie „zmierz obiekt” wymaga obiektu odniesienia w kadrze albo GPS z EXIF. Bez nich zgłoś, że
  wymiary nie są możliwe do podania.
- Zlecenie „popraw rekonstrukcję” zaczyna się od analizy zdjęć wejściowych, nie od zmiany
  parametrów.
- Zlecenie bez zdjęć, tylko z opisem obiektu, nie jest zleceniem dla `colmap`; wskaż `blender` albo
  `freecadcmd`.
- Zlecenie z jednym zdjęciem nie ma zastosowania: SfM potrzebuje wielu ujęć z różnych punktów.

## Szybkie odpowiedzi na typowe pytania

**Ile zdjęć wystarczy?**
Liczba sama nie rozstrzyga. Pomiar: 24 zdjęcia z jednej wysokości dały dwa rozłączne modele po 19 i
23 obrazy, a 48 zdjęć z dwóch wysokości dało jeden model z 47 obrazami. Ważniejsze od liczby są
dwie wysokości aparatu i nakładanie kadrów 60 do 80%.

**Jak długo to potrwa?**
Pomiary na serwerze: 58 s dla 24 zdjęć i 131 s dla 48 zdjęć (800×600). Podwojenie liczby zdjęć
wydłuża całość około 2,3 razy przy `colmap exhaustive_matcher`. Na tej podstawie zaplanuj
`timeout`, a dla dużych serii przełącz się na `colmap sequential_matcher`.

**Czy można liczyć na GPU?**
Nie. Build jest bez CUDA, więc zawsze `--use_gpu 0` i `--dense 0`.

**Dlaczego program zakończył się kodem 0, a modelu nie ma?**
`colmap` nie zawsze zwraca błąd przy pustym lub szczątkowym wyniku. Zawsze uruchom
`colmap model_analyzer` i sprawdź pliki w `sparse/0`.

**Czy wynik ma wymiary rzeczywiste?**
Nie. Bez obiektu odniesienia o znanym rozmiarze albo GPS w EXIF jednostki są umowne.

**Czy mogę dopisać opcję znalezioną w internecie?**
Nie bez sprawdzenia. Nazwy opcji różnią się między wersjami, a `--FeatureMatching.use_gpu` w wersji
3.12.6 jest odrzucane. Sprawdź opcję w pomocy programu albo w
`references/opcje-wiersza-polecen.md`.

**Co zrobić z gładkim obiektem?**
Fotografuj go na teksturowanym tle albo oznacz powierzchnię punktami odniesienia. Parametry
programu nie zastąpią faktury.

**Czym obejrzeć wynik?**
Wyeksportuj PLY poleceniem `colmap model_converter` i otwórz w `f3d` albo `blender`.

**Co dalej, gdy potrzebna jest siatka z teksturą?**
OpenMVS: `InterfaceCOLMAP`, `DensifyPointCloud`, `ReconstructMesh`, `RefineMesh`, `TextureMesh`.
Kolejność i kontrole: `references/lancuch-openmvs.md`.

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
