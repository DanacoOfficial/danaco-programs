---
name: blenderproc
description: "BlenderProc 2.8 (własny Blender 4.2.1 LTS, Cycles CPU, bez okna) buduje i renderuje sceny ze skryptu Pythona (import blenderproc as bproc): sceny produktowe i mockupy, wiele ujęć w jednym przebiegu, mapy głębi, normalnych i segmentacji (dane syntetyczne w HDF5). Sięgaj po ten skill, gdy zadanie to własna scena produktowa z kodu, seria renderów z różnymi grafikami lub kolorami, zestaw danych do uczenia modelu wizji albo kolor marki wierny w renderze. Gotowy mockup wizytówki to program mockup, pojedynczy render pliku .blend to blender -b, materiał spektralny to python-mitsuba."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blenderproc: GPL-3.0; Blender 4.2.1: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-3d, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0011
  program: blenderproc
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "2.8.0"
---

# blenderproc

Skill programu `blenderproc`: sceny i rendery Blendera sterowane ze skryptu Pythona, bez okna
graficznego. Ten plik jest rdzeniem i mapą paczki; szczegóły tematyczne leżą w plikach
`references/` i `scripts/`, wskazanych w sekcji „Pliki paczki”.

## 1. Do czego służy `blenderproc`

`blenderproc` to biblioteka Pythona 2.8.0, która steruje własnym Blenderem 4.2.1 LTS, niezależnym od
głównego Blendera 5.2 zainstalowanego w `bin`. Renderuje silnikiem Cycles na procesorze. Powstała do
generowania danych syntetycznych: wielu ujęć, losowania sceny oraz map głębi, normalnych i
segmentacji zapisywanych w plikach HDF5. Na serwerze jest też silnikiem biblioteki scen mockupów,
programu `mockup`.

Co potrafi `blenderproc`:

- budować scenę z kodu: obiekty, materiały, światła, kamerę i pozy kamery,
- renderować wiele ujęć jednym wywołaniem `render()`,
- zapisywać obraz, głębię, normalne i segmentację do HDF5,
- podglądać i eksportować pliki HDF5 do PNG,
- zapisywać adnotacje w formatach COCO i BOP,
- działać bez okna, więc nadaje się do pracy w tle na serwerze.

Czego `blenderproc` nie robi:

- nie renderuje pojedynczego gotowego pliku `.blend` (do tego służy `blender -b`),
- nie liczy materiałów fizycznie i spektralnie precyzyjnie (do tego `python-mitsuba`),
- nie obsługuje dodatków studyjnych głównego Blendera 5.2 (do tego `blender-produkt`),
- nie ma użytecznego trybu graficznego na serwerze: `blenderproc debug` otwiera okno.

## 2. Kiedy użyć `blenderproc`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| mockup wizytówki z grafiką klienta, folią i tłoczeniem | `mockup wizytowka`, bez pisania kodu |
| własna scena produktowa lub mockup innego nośnika | `blenderproc run` ze skryptem własnej sceny |
| seria renderów: ta sama scena, wiele grafik, kolorów lub ujęć | `blenderproc run`, wszystko w jednym przebiegu |
| obrazy, maski i głębia do uczenia lub oceny modelu wizji | `blenderproc run` z `enable_*_output` i zapisem HDF5 |
| pojedynczy render istniejącego pliku `.blend` | `blender -b` |
| packshot z rigami światła i dodatkami na Blenderze 5.2 | `blender-produkt` |
| materiał spektralny, porównanie BRDF | `python-mitsuba` |

Reguła rozstrzygająca: jeśli zadanie wymaga napisania sceny od zera albo powtórzenia jej z
wariantami, to jest `blenderproc`. Jeśli scena już istnieje w pliku `.blend` albo w bibliotece
`mockup`, wybierz odpowiednio `blender -b` albo `mockup`.

## 3. Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| polecenie | `blenderproc` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/blenderproc` |
| wersja programu | 2.8.0 |
| wbudowany Blender | 4.2.1 LTS, tylko do odczytu |
| silnik renderu | Cycles, procesor |
| dziedzina w rejestrze | 3d |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `mockup`, `blender` |

Gdzie działa:

- na `danaco-nexus` polecenie `blenderproc` uruchamiasz po nazwie w powłoce,
- na innych serwerach przez serwer MCP `danaco-3d` i narzędzie `uruchom`.

Ograniczenia instalacji:

- katalog Blendera używanego przez `blenderproc` jest tylko do odczytu,
- `blenderproc pip install` wolno uruchamiać tylko administratorowi,
- Blender 4.2.1 w `blenderproc` ma inne API niż Blender 5.2 z `bin`; kodu `bpy` pisanego dla
  jednego nie przenoś bez sprawdzenia do drugiego.

## 4. Polecenia programu

Pełna składnia podstawowych poleceń `blenderproc`:

```bash
blenderproc run skrypt.py arg1 --opcja x
blenderproc quickstart
blenderproc vis hdf5 plik.hdf5 --save KATALOG/
blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG
blenderproc --help
# opcja-spoza-pomocy: --opcja — przykładowy argument skryptu użytkownika
# opcja-spoza-pomocy: --save — stary skill blenderproc, polecenie vis hdf5
# opcja-spoza-pomocy: --output_dir — stary skill blenderproc, polecenie extract hdf5
```

Znaczenie każdego z nich:

### `blenderproc run skrypt.py [argumenty]`

Uruchamia skrypt Pythona w Blenderze wbudowanym w `blenderproc`. Argumenty po nazwie skryptu trafiają
do skryptu: w skrypcie `sys.argv` ma postać `['skrypt.py', 'arg1', '--opcja', 'x']`. To jedyny
właściwy sposób uruchamiania skryptów `bproc`; zwykły `python skrypt.py` nie zadziała, bo
`bpy` istnieje tylko wewnątrz Blendera.

W wywołaniu z dodatkowym separatorem, jak w rejestrze (`blenderproc run scena.py -- argumenty`),
argumenty po `--` są przeznaczone dla skryptu.

### `blenderproc quickstart`

Buduje i renderuje scenę testową, wynik zapisuje w `output/0.hdf5`. Trwa około 2,5 s i służy
jako szybki test silnika: jeśli powstał `output/0.hdf5`, Blender wewnątrz `blenderproc` działa.

### `blenderproc vis hdf5 plik.hdf5 --save KATALOG/`

Podgląd pliku HDF5. Opcja `--save` tworzy katalog, a w nim pliki `<idx>_colors.png`. Nie podawaj
nazwy pliku obrazu w `--save`: powstanie katalog o tej nazwie, a komunikat powie, że pliku nie
zapisano.

### `blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG`

Eksportuje wszystkie mapy z pliku HDF5 do PNG. Katalog wyjściowy musi istnieć (`mkdir -p`), inaczej
`FileNotFoundError`. Głębia jest normalizowana do 8 bitów, więc PNG służy tylko do podglądu.

### `blenderproc --help`

Wypisuje pomoc bez uruchamiania Blendera (czas rzędu 0,002 do 0,07 s). Jest też testem działania
programu w rejestrze.

### `blenderproc debug`

Otwiera okno graficzne. Na serwerze bezużyteczne, nie używaj.

## 5. Zasady każdego skryptu `blenderproc`

1. Pierwszą instrukcją skryptu jest `import blenderproc as bproc`. Biblioteka musi być
   załadowana przed innymi importami, które dotykają Blendera.
2. Dalej `bproc.init()`, dopiero potem budowa sceny.
3. Przetwarzanie argumentów (`argparse`) wykonuj przed `bproc.init()`: błędny argument kończy skrypt
   po około 1,4 s zamiast po pełnym starcie silnika.
4. Wszystkie warianty serii buduj w jednym skrypcie i jednym wywołaniu (rozdział 9).
5. Wywołuj z `env -u DISPLAY`, bo współdzielony ekran `:99` bywa zawieszony.
6. Ciężki render uruchamiaj z niskim priorytetem i limitem czasu, po jednym naraz:

```bash
env -u DISPLAY nice -n 19 ionice -c3 timeout 900 blenderproc run skrypt.py
```

7. Cycles bierze wszystkie rdzenie. Gdy serwer ma inną pracę, ogranicz wątki:

```python
bpy.context.scene.render.threads_mode = "FIXED"
bpy.context.scene.render.threads = 8
```

8. Kolor marki wymaga `view_transform = "Standard"` i dobranej ekspozycji (rozdział 10).

## 6. Procedura budowy własnej sceny

Kolejność kroków, która pozwala nie marnować czasu na powtórne starty Blendera:

1. Ustal cel: pojedynczy obraz, seria wariantów czy zbiór danych z mapami.
2. Wybierz wariant skryptu z `scripts/`:
   - seria ujęć jednej sceny: `scena-wiele-ujec.py`,
   - obraz z mapami głębi, normalnych i segmentacji: `dane-syntetyczne.py`,
   - losowanie parametrów sceny w pętli: `losowanie.py`.
3. Skopiuj skrypt do katalogu roboczego i zmień tylko parametry sceny (obiekty, światła, liczba
   ujęć, rozdzielczość). Nie przepisuj szkieletu od zera.
4. Uruchom podgląd: mała rozdzielczość, mało próbek.
5. Zmierz kolor, jeśli liczy się zgodność z marką (rozdział 10).
6. Uruchom render docelowy z `nice`, `ionice` i `timeout`.
7. Sprawdź wynik według rozdziału 13.

Opis elementów szkieletu sceny:

| Element | Wywołanie | Uwaga |
|---|---|---|
| start | `bproc.init()` | zostawia widok Filmic |
| obiekt | `bproc.object.create_primitive("CUBE", location=[0, 0, 1])` | `scale` i `location` jako listy |
| klasa obiektu | `obiekt.set_cp("category_id", 1)` | wymagane dla segmentacji |
| światło | `bproc.types.Light()`, `set_type("AREA")`, `set_location`, `set_energy` | moc w jednostkach Blendera |
| rozdzielczość | `bproc.camera.set_resolution(800, 800)` | szerokość i wysokość w pikselach |
| póza kamery | `bproc.camera.add_camera_pose(macierz)` | każda póza to jedno ujęcie |
| obrót ku punktowi | `bproc.camera.rotation_from_forward_vec(wektor)` | wektor z kamery do celu |
| macierz | `bproc.math.build_transformation_mat(pozycja, obrot)` | pozycja i obrót w jednej macierzy |
| próbki | `bproc.renderer.set_max_amount_of_samples(128)` | górny limit |
| szum | `bproc.renderer.set_noise_threshold(0.01)` | próbkowanie adaptacyjne |
| render | `bproc.renderer.render()` | zwraca słownik, `colors` to lista ujęć |

## 7. Materiały i modele do własnych scen

Materiał tworzysz przez `bproc.material.create(...)` i `set_principled_shader_value("Base Color",
[...])` albo węzłami `bpy` wprost.

Uwaga praktyczna: w próbie `material.make_emissive(...)` na nowym materiale nie dało widocznej
emisji. Płaszczyzny emisyjne zbudowane węzłami `ShaderNodeEmission` działały.

Źródła modeli i tekstur na serwerze:

| Zasób | Ścieżka lub wywołanie | Licencja |
|---|---|---|
| modele glTF | `zasoby/3d/gltf-sample-assets`; import przez `bpy.ops.import_scene.gltf` | zależna od modelu |
| modele Poly Haven | `zasoby/3d/polyhaven` | CC0 |
| modele Kenney | `zasoby/3d/kenney` | zgodnie z zasobem |
| tekstury ambientCG | `zasoby/3d/ambientcg`; `bproc.loader.load_ccmaterials` lub węzły | CC0 |
| pliki OBJ | `bproc.loader.load_obj` | zależna od pliku |
| pliki Blendera | `bproc.loader.load_blend` | zależna od pliku |

Przed użyciem nazwy tekstury sprawdź, że katalog o tej nazwie istnieje w `zasoby/3d/ambientcg`.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: test silnika

```bash przepis
blenderproc quickstart
test -s output/0.hdf5 && echo plik-utworzony
# oczekiwane: plik-utworzony
```

Przepis uruchamia scenę testową. Po wykonaniu `output/0.hdf5` musi być niepusty.

### Przepis 2: przekazanie argumentów do skryptu

```bash przepis
cat > argumenty.py <<'EOF'
import blenderproc as bproc
import sys
print("ARGUMENTY", sys.argv)
EOF
blenderproc run argumenty.py arg1 --opcja x
# oczekiwane: arg1
```

Pokazuje, że argumenty po nazwie skryptu trafiają do `sys.argv`.

### Przepis 3: osiem ujęć jednym renderem

```bash przepis
blenderproc run $SKILL_DIR/scripts/scena-wiele-ujec.py
test -s ujecie_00.png && test -s ujecie_07.png && echo osiem-ujec
# oczekiwane: osiem-ujec
# limit: 300
```

Skrypt `scena-wiele-ujec.py` buduje sześcian na podłodze, światło powierzchniowe i osiem póz kamery
dookoła. Wszystkie ujęcia powstają jednym `render()`, więc koszt jest bliski jednemu startowi
Blendera (około 4,3 s w pomiarze dla prostej sceny z mniejszą liczbą próbek).

### Przepis 4: obraz z głębią, normalnymi i segmentacją

```bash przepis
blenderproc run $SKILL_DIR/scripts/dane-syntetyczne.py
test -s wyjscie/0.hdf5 && echo plik-hdf5
# oczekiwane: plik-hdf5
# limit: 300
```

Wynikiem jest `wyjscie/0.hdf5` z kluczami opisanymi w `references/dane-syntetyczne.md`.

### Przepis 5: podgląd pliku HDF5

```bash przepis
blenderproc run $SKILL_DIR/scripts/dane-syntetyczne.py
blenderproc vis hdf5 wyjscie/0.hdf5 --save podglad/
test -s podglad/0_colors.png && echo podglad-gotowy
# oczekiwane: podglad-gotowy
# limit: 300
```

Opcja `--save` tworzy katalog `podglad/` z plikiem `0_colors.png`.

### Przepis 6: eksport wszystkich map do PNG

```bash przepis
blenderproc run $SKILL_DIR/scripts/dane-syntetyczne.py
mkdir -p png
blenderproc extract hdf5 wyjscie/0.hdf5 --output_dir png
test -n "$(ls png)" && echo katalog-niepusty
# oczekiwane: katalog-niepusty
# limit: 300
```

Katalog `png` tworzysz wcześniej, inaczej `extract hdf5` zgłosi `FileNotFoundError`.

### Przepis 7: losowanie sceny w pętli

```bash przepis
blenderproc run $SKILL_DIR/scripts/losowanie.py
test -s wyjscie/0.hdf5 && echo zbior-utworzony
# oczekiwane: zbior-utworzony
# limit: 300
```

Skrypt `losowanie.py` w każdej iteracji losuje położenie i obrót sześcianu oraz moc światła, czyści
pozy kamery i dopisuje ujęcie do katalogu `wyjscie/`.

### Przepis 8: render ciężki z niskim priorytetem

```bash przepis-bez-uruchomienia
# powód: render 128 próbek w 8 ujęciach może przekroczyć limit czasu testu
env -u DISPLAY nice -n 19 ionice -c3 timeout 900 blenderproc run $SKILL_DIR/scripts/scena-wiele-ujec.py
```

Tak uruchamiaj render docelowy na serwerze z innymi zadaniami.

## 9. Serie wariantów: jeden skrypt, wiele póz

Start Blendera trwa około 3 s i dominuje przy prostych scenach. Z tego wynika zasada: wariant to
kolejna poza kamery albo kolejna iteracja pętli w tym samym skrypcie, a nie kolejne wywołanie
`blenderproc run`.

Porównanie z pomiaru: osiem ujęć jednym `render()` zajęło 4,32 s, osiem osobnych wywołań około 27 s.

Co zmienia się między wariantami i jak to zrobić w jednym przebiegu:

| Wariant | Jak |
|---|---|
| kąt widoku | kolejne `add_camera_pose` przed jednym `render()` |
| kolor lub grafika | pętla zmieniająca materiał, osobny `render()` w każdej iteracji |
| położenie obiektu | pętla z `set_location` i `reset_keyframes()` |
| moc światła | pętla z `set_energy` |

Pełne pomiary i zalecenia dla wątków, próbek i priorytetu: `references/wydajnosc.md`.

## 10. Kolor marki

`bproc.init()` zostawia transformację widoku Filmic, która przesuwa kolory: czerwień różowieje, żółty
traci jasność. Reguła:

- gdy liczy się kolor marki, ustaw `Standard` i dobierz ekspozycję tak, by papier lub inna
  biel w scenie miała około #D0 do #E0,
- gdy liczy się nastrój ujęcia, zostaw Filmic.

```python
bpy.context.scene.view_settings.view_transform = "Standard"
bpy.context.scene.view_settings.exposure = -1.0
```

Wartość ekspozycji dobierz pomiarem bieli, nie zgadnij. Tabele pomiarów, reguły doboru i procedura
pomiaru piksela: `references/kolor-i-widok.md`.

## 11. Dane syntetyczne

Do uczenia lub oceny modelu wizji włącz mapy przed `render()`:

```python
bproc.renderer.enable_depth_output(activate_antialiasing=False)
bproc.renderer.enable_normals_output()
bproc.renderer.enable_segmentation_output(map_by=["category_id"])
bproc.writer.write_hdf5("wyjscie/", bproc.renderer.render())
```

Najważniejsze fakty:

- segmentacja po `category_id` działa tylko dla obiektów z `set_cp("category_id", n)`,
- plik HDF5 powstaje osobny dla każdego ujęcia,
- tło w mapie głębi ma wartość 1e10, więc maskuj je warunkiem `depth < 1e9`,
- do obliczeń czytaj float z HDF5, a PNG z `extract hdf5` traktuj jako podgląd,
- do zbiorów COCO służy `bproc.writer.write_coco_annotations(...)`, do BOP `bproc.writer.write_bop(...)`.

Klucze wyniku, losowanie sceny i lista kontrolna zbioru: `references/dane-syntetyczne.md`.

## 12. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolory marki przesunięte (różowa czerwień, oliwkowy żółty) | domyślny Filmic | `view_transform = "Standard"` i ekspozycja |
| biały papier bez faktury, tekst rozmyty | przepalenie przy Standard | ujemna ekspozycja |
| `vis hdf5 --save x.jpg` mówi, że nie zapisał pliku | `--save` tworzy katalog | szukaj w katalogu pliku `0_colors.png` |
| `extract hdf5` kończy się `FileNotFoundError` | brak katalogu wyjściowego | `mkdir -p` przed poleceniem |
| bardzo długi czas serii | osobne wywołanie na wariant | jeden skrypt, wiele póz |
| czarny podgląd głębi | tło 1e10 | maska `depth < 1e9` |
| klasa obiektu nie pojawia się w segmentacji | brak `set_cp("category_id", n)` | ustaw na każdym obiekcie |
| ujęcia z poprzedniej iteracji w kolejnym renderze | nieczyszczone pozy kamery | `bproc.utility.reset_keyframes()` |
| nowy zbiór dopisał się do starego | numeracja trwa między uruchomieniami | nowy katalog wyjściowy |
| skrypt nie uruchamia się zwykłym Pythonem | `bpy` istnieje tylko w Blenderze | `blenderproc run skrypt.py` |
| kod `bpy` z Blendera 5.2 nie działa | inne API w Blenderze 4.2.1 | sprawdź w wersji z `blenderproc` |
| okno graficzne bez końca | użyto `blenderproc debug` | nie używać na serwerze |
| render zawiesza ekran `:99` | współdzielony ekran | wywołanie z `env -u DISPLAY` |

## 13. Weryfikacja wyniku

Po renderze sprawdź kolejno:

1. Pliki istnieją i są niepuste: `test -s ujecie_00.png`, `test -s wyjscie/0.hdf5`.
2. Liczba ujęć zgadza się z liczbą póz kamery.
3. Kolor: odczytaj piksel koloru marki i bieli,
   `magick wynik.png -format '%[hex:p{X,Y}]' info:`, i porównaj stosunek kanałów ze źródłem.
4. Biel nie ma 255/255/255 na dużej powierzchni, bo tekst na niej się rozmywa.
5. Szum: przy powiększeniu cieni i powierzchni odbijających plamy oznaczają za mało próbek.
6. Dane syntetyczne: odczytaj `depth` z HDF5, zamaskuj tło i sprawdź, że zakres wartości mieści się
   w odległościach sceny; sprawdź, że w `category_id_segmaps` występują wszystkie klasy.
7. Po zmianie sceny powtórz podgląd w małej rozdzielczości przed renderem docelowym.

## 14. Łączenie z innymi programami

- Grafika wizytówki: wyeksportuj PDF z programu składu, zamień go na PNG o 508 ppi poleceniem
  `pdftoppm -r 508 -png`, a maskę folii eksportuj z tej samej warstwy. Mapę normalnych tłoczenia
  uzyskasz programem `deepbump` z maski. Szczegóły: program `mockup`.
- Po renderze: `oxipng` lub `magick` do kompresji, `ssimulacra2` do porównania wariantów.
- Mockupy wizytówek bez pisania kodu: program `mockup`.
- Pojedynczy render istniejącego pliku `.blend`: `blender -b`.
- Packshot z rigami światła na Blenderze 5.2: `blender-produkt`.
- Materiał spektralny: `python-mitsuba`.

## 15. Licencja programu

- `blenderproc` (BlenderProc): GPL-3.0.
- Blender 4.2.1: GPL-2.0-or-later.

Licencje dotyczą kodu programów, nie wyrenderowanych obrazów. Sceny biblioteki `mockup` są własnością
Danaco. Zasoby ambientCG i Poly Haven mają licencję CC0. Grafika klienta pozostaje własnością
klienta; mockup do prezentacji klientowi nie ma ograniczeń.

## 16. Biblioteka scen mockupów na tym samym silniku

Program `mockup` używa tego samego silnika co `blenderproc` (własny Blender 4.2.1, Cycles na procesorze)
i zawiera gotowe sceny z grafiką klienta. Na razie istnieje jedna scena, wizytówka z folią i
tłoczeniem, wywoływana tak:

```bash
mockup wizytowka --front front.png --folia maska.png --normal normal.png -o wynik.png
```

Zasady wyboru między `mockup` a własnym skryptem `blenderproc run`:

1. Nośnikiem jest wizytówka, a masz gotową grafikę: użyj `mockup wizytowka`. Nie piszesz kodu.
2. Nośnik jest inny niż wizytówka: biblioteka nie ma jeszcze takiej sceny, więc napisz własną scenę
   w `blenderproc run` według rozdziałów 6 i 8.
3. Chcesz seryjnie podstawiać różne grafiki w tej samej scenie: napisz skrypt `blenderproc run`
   z pętlą po grafikach (rozdział 9).
4. Potrzebujesz zbioru danych z mapami: `mockup` ich nie daje; użyj rozdziału 11.

Zależności programu `mockup`: `blenderproc` i `deepbump`. Pułapki specyficzne dla wizytówki (wymiary
grafiki z marginesem spadu, cicha literówka w `--blat`) opisuje `references/mockup-wizytowka.md`.

Przy `mockup` obowiązują te same zasady startu, co przy `blenderproc run`:

- `mockup` oraz `mockup wizytowka --help` nie uruchamiają Blendera i trwają ułamek sekundy,
- render sceny wizytówki przy 64 próbkach i 1600x1067 trwa około 7 s,
- wywołuj z `env -u DISPLAY`, a ciężkie rendery z `nice -n 19`.

## 17. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/mockup-wizytowka.md` | gdy zlecenie dotyczy wizytówki klienta z folią i tłoczeniem albo wejść dla sceny `mockup wizytowka` |
| `scripts/wejscia-wizytowki.sh` | gdy potrzebujesz kompletu wejść testowych (front, tył, maska folii) dla sceny wizytówki |
| `references/kolor-i-widok.md` | gdy kolor marki w renderze jest przesunięty albo trzeba dobrać widok i ekspozycję |
| `references/wydajnosc.md` | gdy planujesz serię renderów, render trwa zbyt długo lub trzeba ograniczyć wątki |
| `references/dane-syntetyczne.md` | gdy render ma dać głębię, normalne, segmentację, zapis HDF5 albo losowanie sceny |
| `scripts/scena-wiele-ujec.py` | gdy potrzebujesz szkieletu sceny z wieloma ujęciami (przepis 3 i 8) |
| `scripts/dane-syntetyczne.py` | gdy potrzebujesz szkieletu z mapami głębi, normalnych i segmentacji (przepisy 4 do 6) |
| `scripts/losowanie.py` | gdy potrzebujesz pętli losującej scenę z dopisywaniem ujęć (przepis 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `SKILL.md`
