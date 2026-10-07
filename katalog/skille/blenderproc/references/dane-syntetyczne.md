---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/dane-syntetyczne.md
temat: "Dane syntetyczne: mapy głębi, normalnych i segmentacji, zapis HDF5, losowanie warunków, podgląd i eksport"
---

# Dane syntetyczne w blenderproc

## Kiedy czytać ten plik

Czytaj ten plik, gdy render ma dostarczyć nie tylko obraz, lecz także dane pomocnicze do uczenia lub
oceny modelu wizji: mapę głębi, mapę normalnych, segmentację obiektów, zapis w HDF5, adnotacje COCO
albo BOP. Plik opisuje też losowanie warunków sceny i sposób podglądu wyników.

## Spis treści

1. Zestaw map i zapis
2. Klucze pliku HDF5
3. Głębia i tło
4. Losowanie warunków
5. Podgląd i eksport do PNG
6. Formaty zbiorów

## 1. Zestaw map i zapis

Mapy włącza się przed wywołaniem `render()`:

- `bproc.renderer.enable_depth_output(activate_antialiasing=False)` — głębia w metrach, `float32`;
- `bproc.renderer.enable_normals_output()` — mapa normalnych;
- `bproc.renderer.enable_segmentation_output(map_by=["category_id"])` — segmentacja według
  `category_id`; wymaga wcześniejszego nadania wartości przez `obiekt.set_cp("category_id", n)` na każdym
  obiekcie sceny.

Wynik `bproc.renderer.render()` zapisuje się przez `bproc.writer.write_hdf5(katalog, dane)`, co daje
jeden plik HDF5 na ujęcie (`0.hdf5`, `1.hdf5`, …). Skrypt `$SKILL_DIR/scripts/dane-syntetyczne.py`
buduje scenę z dwoma ujęciami, włącza wszystkie trzy mapy, zapisuje HDF5 i na końcu otwiera pierwszy plik,
wypisując klucze i zakres głębi obiektu.

```bash przepis
env -u DISPLAY blenderproc run $SKILL_DIR/scripts/dane-syntetyczne.py wyjscie
ls wyjscie/*.hdf5 | wc -l
# oczekiwane: 2
```

Przepis sprawdza liczbę plików. Wypisane przez skrypt klucze należy porównać z listą w następnej sekcji.

## 2. Klucze pliku HDF5

Sprawdzone klucze w pliku wynikowym:

| Klucz | Zawartość |
|---|---|
| `colors` | obraz kolorowy, kształt (H, W, 3), `uint8` |
| `depth` | głębia, kształt (H, W), `float32`, w metrach |
| `normals` | normalne, kształt (H, W, 3), `float32` |
| `category_id_segmaps` | mapa segmentacji według `category_id` |
| `instance_attribute_maps` | atrybuty instancji dla segmentacji |

Odczyt w skrypcie uruchamianym przez `blenderproc run` działa przez `h5py`, tak jak w
`scripts/dane-syntetyczne.py`: `h5py.File(ścieżka, "r")`, a następnie `np.array(plik["depth"])`.

## 3. Głębia i tło

Tło w mapie głębi ma wartość **1e10** (nieskończoność). Przed normalizacją, rysowaniem albo liczeniem
statystyk zamaskuj je warunkiem `depth < 1e9`. Pominięcie maski jest najczęstszą przyczyną czarnego
podglądu głębi: największa wartość w obrazie (tło) wyznacza skalę, a cała reszta zlewa się w czerń.

Eksport PNG poleceniem `extract hdf5` normalizuje głębię do 8 bitów. Pliki PNG służą więc wyłącznie
do podglądu. Do obliczeń czytaj HDF5 w typie zmiennoprzecinkowym.

## 4. Losowanie warunków

Losowanie warunków sceny (domain randomization) realizuje pętla, w której każda iteracja zmienia stan
sceny i zapisuje jedno lub więcej ujęć. Skrypt `$SKILL_DIR/scripts/losowanie-sceny.py` losuje położenie
obiektu w prostopadłościanie `[-0.5, -0.5, 0.5]`–`[0.5, 0.5, 1.5]`, jego obrót wokół osi pionowej oraz
moc światła z przedziału 150–600. Przed każdą iteracją wywołuje `bproc.utility.reset_keyframes()`, które
czyści pozy kamery z poprzedniej iteracji; bez tego pozy się kumulują i każdy render obejmuje coraz więcej
ujęć.

```bash przepis
env -u DISPLAY blenderproc run $SKILL_DIR/scripts/losowanie-sceny.py 2 losowe
ls losowe/*.hdf5 | wc -l
# oczekiwane: 2
```

Zapis z `append_to_existing_output=True` numeruje pliki dalej także między kolejnymi uruchomieniami
skryptu: drugi przebieg do tego samego katalogu dopisał `2.hdf5` i `3.hdf5` po pierwszym przebiegu,
który wytworzył `0.hdf5` i `1.hdf5`. Dlatego nowy zbiór danych zawsze umieszczaj w nowym katalogu,
a stary zbiór przed ponownym uruchomieniem przenieś lub zastąp poleceniem `rm` (trafia do kosza).

Zakres losowania dobieraj do realnych warunków użycia modelu: kąt widzenia, odległość, natężenie
światła. Zbyt szerokie losowanie daje dane, na których model uczy się przypadków nierealnych, i wcale nie
poprawia uogólniania.

## 5. Podgląd i eksport do PNG

Dla jednego pliku HDF5 dostępne są dwa polecenia:

- `blenderproc vis hdf5 plik.hdf5 --save KATALOG/` zapisuje podgląd w katalogu `KATALOG`; obraz
  kolorowy ma nazwę `<indeks>_colors.png`. Opcja `--save` tworzy **katalog**, nie plik, więc
  `--save wynik.jpg` nie zostawi pliku o tej nazwie;
- `blenderproc extract hdf5 plik.hdf5 --output_dir KATALOG` zapisuje wszystkie mapy jako PNG; katalog
  wyjściowy musi istnieć (`mkdir -p` przed wywołaniem), inaczej polecenie kończy się
  `FileNotFoundError`.

```bash przepis
env -u DISPLAY blenderproc quickstart
mkdir -p mapy
env -u DISPLAY blenderproc extract hdf5 output/0.hdf5 --output_dir mapy
test -n "$(ls -A mapy)" && echo mapy-wyodrebnione
# oczekiwane: mapy-wyodrebnione
```

Naprawa z 02.10.2026: `extract hdf5` kończyło się błędem na `np.string_`, bo środowisko `srodowisko/`
ma NumPy 2. W pliku `blenderproc/scripts/saveAsImg.py` zamieniono `np.string_` na `np.bytes_` i polecenie
działa. Jeśli po aktualizacji środowiska błąd powróci, objaw jest ten sam, a przyczyną jest właśnie ta
różnica wersji NumPy.

## 6. Formaty zbiorów

Do zbiorów w formacie COCO służy `bproc.writer.write_coco_annotations(...)`, do formatu BOP —
`bproc.writer.write_bop(...)`. Oba wymagają segmentacji z nadanym `category_id`. Zapis HDF5 pozostaje
formatem pośrednim, z którego można czytać mapy w pełnej precyzji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/dane-syntetyczne.md`
