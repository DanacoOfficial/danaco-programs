---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/dane-syntetyczne.md
temat: "Dane syntetyczne: mapy głębi, normalnych i segmentacji, zapis HDF5, losowanie sceny"
---

# Dane syntetyczne w BlenderProc

## Kiedy czytać ten plik

Czytaj go, gdy render ma dostarczyć nie tylko obraz, ale i mapy pomocnicze (głębia, normalne,
segmentacja) do uczenia lub oceny modelu wizji, gdy generujesz wiele ujęć z losowaną sceną albo
gdy musisz odczytać albo wyeksportować pliki HDF5.

## Mapy wyjściowe

Przed `bproc.renderer.render()` włącz potrzebne wyjścia:

```python
bproc.renderer.enable_depth_output(activate_antialiasing=False)   # metry, float32
bproc.renderer.enable_normals_output()
bproc.renderer.enable_segmentation_output(map_by=["category_id"])
```

Segmentacja po `category_id` wymaga ustawienia tej właściwości na każdym obiekcie sceny:
`obiekt.set_cp("category_id", n)`. Obiekt bez niej nie dostanie klasy.

## Klucze wyniku

Sprawdzone w wyniku `render()` i w pliku HDF5:

| Klucz | Zawartość |
|---|---|
| `colors` | (H, W, 3), uint8 |
| `depth` | (H, W), float32, metry |
| `normals` | (H, W, 3), float32 |
| `category_id_segmaps` | mapa klas |
| `instance_attribute_maps` | atrybuty instancji |

## Zapis

```python
bproc.writer.write_hdf5("wyjscie/", dane)
```

Zapis tworzy jeden plik HDF5 na ujęcie (`0.hdf5`, `1.hdf5` i dalej). Do zbiorów w formacie COCO służy
`bproc.writer.write_coco_annotations(...)`, do formatu BOP `bproc.writer.write_bop(...)`.

## Tło w mapie głębi

Tło ma w mapie głębi wartość 1e10 (nieskończoność). Przed normalizacją lub podglądem zamaskuj je
warunkiem `depth < 1e9`; w przeciwnym razie podgląd jest czarny, bo cały zakres jasności zjada
wartość tła.

## Podgląd i eksport

```bash
blenderproc vis hdf5 plik.hdf5 --save KATALOG/        # KATALOG/<idx>_colors.png
mkdir -p KATALOG
blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG
```

- `--save` w poleceniu `vis hdf5` tworzy katalog, a w nim pliki `<idx>_colors.png`. Podanie nazwy
  pliku (`x.jpg`) kończy się komunikatem, że pliku nie zapisano, bo powstał katalog o tej nazwie.
- `extract hdf5` zapisuje wszystkie mapy do PNG, ale wymaga istniejącego katalogu wyjściowego
  (inaczej `FileNotFoundError`), dlatego wcześniej `mkdir -p`.
- `extract hdf5` normalizuje głębię do 8 bitów. PNG służy wyłącznie do podglądu; do obliczeń
  odczytuj float z pliku HDF5.

## Naprawa polecenia extract (02.10.2026)

Polecenie `extract hdf5` padało na `np.string_` po przejściu środowiska na NumPy 2. W pliku
`blenderproc/scripts/saveAsImg.py` zamieniono `np.string_` na `np.bytes_`. Po naprawie polecenie
działa. Ten stan jest w instalacji; nie trzeba go powtarzać.

## Losowanie sceny w pętli

```python
for i in range(N):
    bproc.utility.reset_keyframes()
    obiekt.set_location(np.random.uniform([-0.5, -0.5, 0.5], [0.5, 0.5, 1.5]))
    obiekt.set_rotation_euler(np.random.uniform([0, 0, 0], [0, 0, 2 * np.pi]))
    swiatlo.set_energy(np.random.uniform(150, 600))
    bproc.writer.write_hdf5("wyjscie/", bproc.renderer.render(), append_to_existing_output=True)
```

Znaczenie elementów:

- `bproc.utility.reset_keyframes()` czyści pozy kamery z poprzedniej iteracji, żeby kolejny
  `render()` nie liczył ujęć z wcześniejszych póz.
- `append_to_existing_output=True` dopisuje kolejne pliki. Numeracja trwa także między kolejnymi
  uruchomieniami skryptu: drugi przebieg dopisał `2.hdf5` i `3.hdf5`. Nowy zbiór danych wymaga
  nowego katalogu wyjściowego, inaczej pliki trafią do starego.
- Losuj w granicach realnych warunków użycia (kąt, odległość, światło). Zbyt szerokie losowanie
  daje dane, na których model uczy się nierealnych przypadków.

## Lista kontrolna zbioru

1. Każdy obiekt, który ma mieć klasę, ma `set_cp("category_id", n)`.
2. Wyjścia (głębia, normalne, segmentacja) włączono przed `render()`.
3. Katalog wyjściowy jest nowy dla nowego zbioru.
4. Podgląd kilku plików: `vis hdf5` albo `extract hdf5` na wybranych plikach.
5. Głębia czytana z HDF5, nie z PNG, z maską tła `depth < 1e9`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/dane-syntetyczne.md`
