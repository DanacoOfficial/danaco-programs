---
skill: colmap
danaco-id: danaco-id-0012
program: colmap
plik: references/lancuch-openmvs.md
temat: "Przekazanie wyniku colmap do OpenMVS i innych programów: gęsta chmura, siatka, tekstura, podgląd"
---

# colmap: łańcuch dalszej obróbki

## Kiedy czytać ten plik

Czytaj ten plik, gdy zadanie wymaga czegoś więcej niż rzadkiej chmury punktów i położeń kamer: gęstej
chmury, siatki trójkątów, tekstury albo modelu do publikacji. Standardowy `colmap` liczy fazę gęstą
tylko z CUDA, a ten serwer jej nie ma, więc po etapie rzadkim praca przechodzi do OpenMVS, który działa
na CPU. Plik opisuje kolejność programów, to, co każdy z nich przejmuje, i kontrole między etapami.
Opcji programów OpenMVS tu nie podajemy: ich opis wraz z przepisami leży w skillu `openmvs`.

## Kolejność programów

1. `colmap` (etap rzadki): położenia kamer i rzadkie punkty 3D. Wynik: katalog modelu `sparse/0`.
2. `colmap image_undistorter`: zdjęcia bez dystorsji obiektywu, przygotowane pod dalszy etap gęsty.
3. `InterfaceCOLMAP` (OpenMVS): import wyniku colmap do formatu OpenMVS.
4. `DensifyPointCloud` (OpenMVS): gęsta chmura punktów.
5. `ReconstructMesh` (OpenMVS): siatka trójkątów z gęstej chmury.
6. `RefineMesh` (OpenMVS): wygładzenie i dopracowanie siatki.
7. `TextureMesh` (OpenMVS): nałożenie tekstury ze zdjęć na siatkę.
8. `f3d` albo `gltfpack`: podgląd modelu i kompresja gotowego pliku do publikacji.

Każdy kolejny krok zależy od jakości poprzedniego. Błąd w położeniach kamer, którego nie wychwycono po
etapie rzadkim, ujawnia się dopiero jako zniekształcona siatka albo rozmyta tekstura, a wtedy naprawa
oznacza powtórzenie wszystkich kroków od początku. Dlatego kontrola modelu rzadkiego jest najtańszym
miejscem wykrycia problemu.

## Co przekazać do OpenMVS

Do `InterfaceCOLMAP` trafia model rzadki wraz ze zdjęciami po korekcji dystorsji, więc przed
przekazaniem wykonaj dwie czynności. Pierwsza: wybierz do dalszej pracy model z największą liczbą
zarejestrowanych obrazów (progi w `references/jakosc-i-pomiary.md`), a nie model o najniższym błędzie
reprojekcji. Druga: uruchom `image_undistorter` na tym modelu.

```bash przepis-bez-uruchomienia
# powód: wymaga prawdziwej serii zdjęć i modelu z mappera, a obliczenia są ciężkie
colmap image_undistorter --image_path zdjecia --input_path praca/sparse/0 --output_path praca/undistorted
```

Po tym kroku katalog `praca/undistorted` jest wejściem do `InterfaceCOLMAP`. Zdjęcia po korekcji
pozwalają dopasowaniu gęstemu pracować na geometrycznie poprawnych obrazach. Zdjęć oryginalnych
nie podstawiaj w miejsce zdjęć po korekcji: model kamery wyliczony przez mapper dotyczy obrazów
zdeformowanych obiektywem, a nie obrazów po korekcji.

## Alternatywy dla dalszej obróbki

- **Podgląd chmury**: `colmap model_converter` z typem `PLY` daje plik, który otwiera `f3d`; służy do
  szybkiej oceny, czy punkty odwzorowują kształt obiektu.
- **Obróbka ręczna**: ten sam PLY można wczytać do `blender`, gdy rzadka chmura ma być tylko
  odniesieniem pod ręczne modelowanie.
- **Dane aparatu**: `exiftool` odczytuje model aparatu i ogniskową z EXIF zdjęć wejściowych; na tej
  podstawie dobierasz `--ImageReader.camera_model` i decydujesz o `--ImageReader.single_camera`.
- **Walidacja środowiska**: zestaw wielowidokowy wyrenderowany przez `f3d` pozwala sprawdzić potok
  `colmap` przed pracą na zdjęciach klienta (opis w `references/sesja-zdjeciowa-i-pulapki.md`).

## Kontrola między etapami

Po `image_undistorter` sprawdź, że katalog wynikowy zawiera obrazy i że ich liczba odpowiada liczbie
zarejestrowanych obrazów modelu, a nie liczbie zdjęć wejściowych: program przetwarza tylko zdjęcia
zarejestrowane. Po `DensifyPointCloud` porównaj liczbę punktów gęstych z rzadkimi i obejrzyj chmurę
w `f3d`. Po `ReconstructMesh` i `RefineMesh` obejrzyj siatkę przed nakładaniem tekstury, bo tekstura
ukrywa błędy geometrii. Dopiero po tych kontrolach uruchamiaj `TextureMesh`, a wynik kompresuj
`gltfpack`.

## Ograniczenie skali

Cały łańcuch dziedziczy skalę modelu rzadkiego: jednostki są umowne. Jeśli wynik ma mieć wymiary
rzeczywiste, w kadrze musi być obiekt o znanym rozmiarze, a przeskalowanie wykonuje się po
rekonstrukcji, w programie obróbki modelu. Bez tego nie podawaj wymiarów odbiorcy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `colmap` · danaco-id-0012 · plik `references/lancuch-openmvs.md`
