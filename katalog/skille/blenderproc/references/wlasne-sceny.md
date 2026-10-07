---
skill: blenderproc
danaco-id: danaco-id-0011
program: blenderproc
plik: references/wlasne-sceny.md
temat: "Własna scena produktowa ze skryptu: szkielet, wiele ujęć w jednym przebiegu, materiały, modele i tekstury"
---

# Własna scena produktowa ze skryptu blenderproc

## Kiedy czytać ten plik

Czytaj ten plik, gdy trzeba zbudować scenę od zera — packshot z kodu, serię renderów tej samej sceny z
różnymi grafikami, kolorami albo ujęciami — i gdy gotowa scena z biblioteki `mockup` nie wystarcza.
Dla wizytówki z folią użyj sceny `mockup wizytowka` (plik `references/mockup-wizytowka.md`).
Dla zbioru danych z mapami głębi i segmentacji — plik `references/dane-syntetyczne.md`.

## Spis treści

1. Reguły skryptu
2. Szkielet sceny z wieloma ujęciami
3. Materiały
4. Modele i tekstury z zasobów serwera
5. Seria wariantów
6. Kiedy wybrać inny program

## 1. Reguły skryptu

- Pierwszy wiersz wykonywalny skryptu to `import blenderproc as bproc`. Biblioteka musi zostać zaimportowana
  przed pozostałymi, ponieważ przejmuje uruchomienie Blendera; dopiero po niej importuje się `bpy`,
  `numpy` i inne.
- Skrypt uruchamia się poleceniem `blenderproc run skrypt.py arg1 --opcja x`, nie zwykłym
  `python`. W skrypcie `sys.argv` ma wtedy postać `['skrypt.py', 'arg1', '--opcja', 'x']`.
- Argumenty parsuj (`argparse`) przed `bproc.init()`. Błąd argumentu zgłasza się wtedy po około 1,4 s,
  a nie po pełnym starcie sceny.
- Wywołuj z `env -u DISPLAY`, ponieważ współdzielony ekran `:99` bywa zawieszony.
- Ciężki render uruchamiaj z obniżonym priorytetem: `nice -n 19 ionice -c3 timeout 900 …`, i tylko jeden
  ciężki proces naraz.
- Wątki Cycles ogranicz w skrypcie: `scena.render.threads_mode = "FIXED"` i `scena.render.threads = 8`;
  bez tego Cycles zajmuje wszystkie rdzenie.
- Katalog Blendera używanego przez `blenderproc` jest tylko do odczytu, a `blenderproc pip install`
  wykonuje wyłącznie administrator. Nie dodawaj więc do skryptu zależności spoza tych, które są już w
  środowisku.

## 2. Szkielet sceny z wieloma ujęciami

Skrypt `$SKILL_DIR/scripts/scena-osiem-ujec.py` zawiera sprawdzony szkielet: sześcian na podłodze, jedno
światło powierzchniowe, kamera okrążająca obiekt, wszystkie ujęcia w jednym wywołaniu
`bproc.renderer.render()`. Parametry: liczba ujęć (domyślnie 8) i rozdzielczość kwadratowego kadru
(domyślnie 800). Najważniejsze decyzje w skrypcie:

- `view_transform = "Standard"` — kolor wierny wejściowemu (szczegóły: `references/kolor-i-ekspozycja.md`);
- pozycje kamery wyliczane z kąta na okręgu o promieniu 4 i wysokości 2,5, a kierunek patrzenia z
  `bproc.camera.rotation_from_forward_vec` w stronę punktu `[0, 0, 1]`;
- `set_max_amount_of_samples(128)` razem z `set_noise_threshold(0.01)` — render adaptacyjny kończy wcześniej na
  gładkich płaszczyznach, więc nie płaci się za próbki tam, gdzie obraz jest już czysty;
- zapis ujęć z `dane["colors"]` przez `imageio.imwrite` po przycięciu wartości do zakresu 0–255.

```bash przepis
env -u DISPLAY blenderproc run $SKILL_DIR/scripts/scena-osiem-ujec.py 8 400
ls ujecie_*.png | wc -l
# oczekiwane: 8
```

Przepis wykonuje osiem ujęć kwadratowych o boku 400 px. Całość trwa kilka sekund, z czego większość to
start Blendera.

## 3. Materiały

Materiał tworzy się przez `bproc.material.create(...)` i `set_principled_shader_value("Base Color", [...])`
albo węzłami `bpy` wprost. Uwaga zmierzona w próbie: `material.make_emissive(...)` na nowo utworzonym
materiale nie dał widocznej emisji. Płaszczyzny emisyjne zbudowane węzłami `ShaderNodeEmission`
działały poprawnie, więc dla powierzchni świecących w kolorze marki używaj węzłów.

Przy materiałach z tekstur CC0 (katalog `zasoby/3d/ambientcg`) użyj `bproc.loader.load_ccmaterials` albo
zbuduj węzły tak, jak robi to scena `wizytowka.py`.

## 4. Modele i tekstury z zasobów serwera

| Potrzeba | Źródło | Wczytanie |
|---|---|---|
| gotowe modele do scen | `zasoby/3d/gltf-sample-assets`, `polyhaven`, `kenney` | `bproc.loader.load_obj`, `bproc.loader.load_blend` |
| model w formacie glTF | jak wyżej | `bpy.ops.import_scene.gltf` |
| tekstury PBR (CC0) | `zasoby/3d/ambientcg` | `bproc.loader.load_ccmaterials` albo węzły |

Katalogi zasobów leżą pod `/danaco/programy/zasoby/`. Nazwy plików i katalogów sprawdzaj poleceniem `ls`
przed użyciem, bo błędna nazwa tekstury nie zawsze kończy się błędem.

## 5. Seria wariantów

Wszystkie warianty tej samej sceny — kilka grafik, kolorów albo ujęć — rób w jednym skrypcie i jednym
przebiegu. Pomiar z 02.10.2026: osiem ujęć w jednym `render()` to 4,32 s (render 0,83 s), a osiem
osobnych wywołań to około 27 s. Wariant może być kolejną pozą kamery w liście albo pętlą w skrypcie,
która zmienia materiał między wywołaniami `render()`. Jeśli pętla wywołuje `render()` kilkakrotnie i
każde wywołanie ma mieć własne pozy kamery, wyczyść je między iteracjami przez
`bproc.utility.reset_keyframes()`.

## 6. Kiedy wybrać inny program

- Packshot z rigami światła i dodatkami studyjnymi na głównym Blenderze 5.2 — `blender-produkt`.
- Pojedynczy render istniejącego pliku `.blend` — `blender -b` (inne API niż w Blenderze 4.2.1 używanym
  przez `blenderproc`).
- Materiał liczony spektralnie, porównanie BRDF — `python-mitsuba`.
- Wizytówka z folią — `mockup wizytowka`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blenderproc` · danaco-id-0011 · plik `references/wlasne-sceny.md`
