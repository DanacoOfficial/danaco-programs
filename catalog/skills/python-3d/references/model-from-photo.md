---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/model-from-photo.md
temat: "Model 3D z jednego zdjęcia: wybór między TripoSR, hunyuan3d i sf3d (pomiar na tym samym zdjęciu), przygotowanie zdjęcia, ocena, wady"
---

# Model 3D z jednego zdjęcia

## Kiedy czytać ten plik

Gdy trzeba zrobić model 3D z jednego zdjęcia produktu lub przedmiotu i ocenić, czy wynik nadaje się do dalszej
pracy. Dla serii zdjęć obiektu użyj fotogrametrii (`colmap`, OpenMVS).

## Koncepcja: model ze zdjęcia to szkic, nie pomiar

Sieć zgaduje niewidoczne strony, więc wynik jest szkicem bryły. Nadaje się do wizualizacji, makiety w scenie,
punktu startowego do rzeźbienia; nie nadaje się do części o wymiarach, do druku funkcjonalnego ani do prac
wymagających wiernego tyłu. Gdy potrzebna jest część, zamodeluj ją w CAD z wymiarów (`code-driven-cad.md`), a zdjęcie
potraktuj jako odniesienie wizualne. Powiedz to w opisie wyniku.

## Który program: pomiar na jednym zdjęciu (krzesło 512 × 512)

Obraz porównawczy: `assets/porownanie-krzeslo-triposr-hunyuan3d-sf3d.png` (od lewej TripoSR, hunyuan3d, sf3d).

| Cecha | TripoSR (`python-3d`) | `hunyuan3d` | `sf3d` |
|---|---|---|---|
| czas, 4 wątki CPU | 59 s (siatka 128), 93 s (siatka 256) | 238 s + 26 s wczytania (serwer obciążony) | 91 s + 72 s wczytania |
| siatka | 25 620 trójkątów (128), 109 824 (256) | 140 tys. wierzchołków, po uproszczeniu 15 tys. trójkątów | ok. 10 tys. wierzchołków, 20 028 trójkątów |
| szczelność | nieszczelna, 10–12 części | szczelna (5 części, drobne odłamki) | szczelna po scaleniu szwów UV, 1 część |
| detal | zlana bryła: nogi i oparcie sklejone, guziki rozmyte | wierne nogi, oparcie z guzikami | poprawna sylwetka, nogi lekko zniekształcone |
| kolor | kolor wierzchołków | brak | tekstura 1024 × 1024 i PBR |
| pamięć | niemierzona | ok. 12 GB | ok. 10 GB |
| wartość | szkic w minutę: czy zdjęcie w ogóle się nadaje | najlepsza geometria: druk, rzeźbienie | model gotowy do sceny i konfiguratora |

Zmierzone w tej paczce: TripoSR (czasy, trójkąty, szczelność, podgląd), kontrola siatek hunyuan3d i sf3d z ich
paczek (`kontrola-siatki.py`, podgląd `podglad-vtk.py`). Czasy hunyuan3d i sf3d pochodzą z ich paczek i dotyczą
serwera pod obciążeniem.

Reguła wyboru:

| Zlecenie | Wybór |
|---|---|
| szybka decyzja „czy z tego zdjęcia da się zrobić model” | TripoSR, siatka 128, minuta |
| model do druku, rzeźbienia, bazy do renderu | `hunyuan3d` (czysta geometria), kontrola szczelności, podgląd z tyłu |
| model z kolorem do sceny, mockupu, konfiguratora | `sf3d`, potem `gltf-transform` pod stronę |
| model z kolorem i detalem | `hunyuan3d` dla kształtu, kolor w Blenderze (`blender`) |
| część funkcjonalna | żaden — CAD z wymiarów |

Pętla (wygeneruj kilka wariantów → zmierz → wybierz): szkic TripoSR 128 → podgląd z dwóch kątów → jeśli sylwetka
rozpoznawalna, finał w `hunyuan3d` albo `sf3d` zależnie od zastosowania → `kontrola-siatki.py` → podgląd
(`podglad-vtk.py a.glb:y b.glb:y -o porownanie.png` — rząd wariantów z podpisem: trójkąty, szczelność).

## Przygotowanie zdjęcia (dla wszystkich trzech)

| Wymaganie | Powód |
|---|---|
| jeden przedmiot, wyśrodkowany, 70–85% kadru | model zakłada obiekt w centrum |
| tło jednolite lub wycięte (`rembg`); TripoSR potrzebuje szarego tła 50%, hunyuan3d i sf3d PNG z kanałem alfa | cień i tło zamieniają się w geometrię |
| widok z lekkiej góry, bez silnej perspektywy | skrajny szeroki kąt zniekształca bryłę |
| równe światło, bez ostrych cieni i odblasków | cień czytany jako wgłębienie, odblask zostaje w teksturze sf3d |
| rozdzielczość 512 px lub więcej | niższa gubi zarys |

## Uruchomienie TripoSR

Przepis w `SKILL.md`. Z `--no-remove-bg` katalog `<wyjście>/0` musi istnieć, a wagi podaje się lokalnie.
`--mc-resolution` określa gęstość siatki: 128 daje podgląd w około minutę, 256 gęstszy wynik w niecałe dwie minuty
(4 wątki, `nice`). `--bake-texture` daje atlas tekstury zamiast kolorów wierzchołków. GLB z TripoSR ma oś Z do góry
(podgląd bez `:y`).

## Ocena wyniku

1. Podgląd z dwóch kątów: `podglad-vtk.py mesh.glb -o a.png` i `--azymut 150`; sprawdź tył, spód, cienkie elementy.
2. `kontrola-siatki.py`: liczba części (wyspy po rekonstrukcji — zostaw największą), szczelność.
3. Proporcje: `m.extents` względem rzeczywistych wymiarów przedmiotu (tolerancja 10%); przeskaluj `m.apply_scale(k)`.
4. Zapisz w opisie wyniku: tył zgadnięty, wymiary przybliżone, przeznaczenie.

## Typowe wady i poprawki

| Wada | Przyczyna | Poprawka |
|---|---|---|
| bryła-tło za przedmiotem | tło nie zostało usunięte | wytnij tło (`rembg`), szare tło dla TripoSR, powtórz |
| bryła spłaszczona | zdjęcie z zbyt niskiego lub zbyt wysokiego kąta | zdjęcie z lekkiej góry |
| wiele odłączonych kawałków | rekonstrukcja wysp | największa część, `fill_holes` |
| szorstka powierzchnia | niska rozdzielczość marching cubes | `--mc-resolution 256`, wygładzenie PyMeshLab (`apply_coord_laplacian_smoothing`) |
| zlane cienkie elementy (nogi, anteny) | ograniczenie TripoSR | `hunyuan3d` |
| odblask w teksturze | światło na zdjęciu | miękkie światło, bez błysków |

## Dalszy potok

Siatkę odchudź (`scripts/dekymacja-hausdorff.py`), zapisz GLB i skompresuj `gltfpack` na stronę; do renderu
produktu wczytaj ją w Blenderze (`blender`); dla modelu z UV upraszczaj `gltfpack -si`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/model-from-photo.md`
