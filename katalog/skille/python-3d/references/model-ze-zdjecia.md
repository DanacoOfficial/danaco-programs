---
skill: python-3d
danaco-id: danaco-id-0027
program: python-3d
plik: references/model-ze-zdjecia.md
temat: "TripoSR: przygotowanie zdjęcia, uruchomienie na CPU, ocena modelu, naprawa wyniku i dalszy potok"
---

# Model 3D z jednego zdjęcia (TripoSR)

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba zrobić model 3D z jednego zdjęcia produktu lub przedmiotu i ocenić,
czy wynik nadaje się do dalszej pracy. Dla serii zdjęć obiektu użyj fotogrametrii (`colmap`, OpenMVS).

## Koncepcja

TripoSR zgaduje niewidoczne strony, więc wynik jest szkicem bryły, nie pomiarem. Nadaje się do wizualizacji,
makiety w scenie, punktu startowego do rzeźbienia; nie nadaje się do części o wymiarach, do druku funkcjonalnego
ani do prac wymagających wiernego tyłu przedmiotu. Powiedz to w opisie wyniku.

## Przygotowanie zdjęcia

| Wymaganie | Powód |
|---|---|
| jeden przedmiot, wyśrodkowany, zajmuje 70–85% kadru | model zakłada obiekt w centrum |
| tło jednolite lub wycięte (`rembg`), potem szare tło 50% | cień i tło zamieniają się w geometrię |
| widok z lekkiej góry, bez silnej perspektywy | skrajny szeroki kąt zniekształca bryłę |
| równe światło, bez ostrych cieni | cień jest czytany jako wgłębienie |
| rozdzielczość 512 px lub więcej | niższa gubi zarys |

## Uruchomienie

Wywołanie i opcje są w `SKILL.md` (przepis TripoSR). Z `--no-remove-bg` katalog `<wyjście>/0` musi istnieć,
a wagi podaje się lokalnie. Parametr `--mc-resolution` określa gęstość siatki: 128 daje podgląd w ok. 30 s,
256 (domyślny) gęstszy wynik w ok. 80 s przy ośmiu wątkach.

## Ocena wyniku

1. Wynik w `<wyjście>/0/mesh.glb` obejrzyj: `python-3d $SKILL_DIR/scripts/podglad-vtk.py mesh.glb widok.png`
   z dwóch kątów (`--azymut 30` i `--azymut 150`); sprawdź tył, spód i cienkie elementy.
2. Policz części: `kontrola-siatki.py` (wyspy po rekonstrukcji to częsta usterka, zostaw największą część).
3. Porównaj proporcje bryły (`extents`) z rzeczywistymi wymiarami przedmiotu i przeskaluj siatkę
   (`m.apply_scale(wspolczynnik)`).

## Typowe wady i poprawki

| Wada | Przyczyna | Poprawka |
|---|---|---|
| bryła-tło za przedmiotem | tło nie zostało usunięte | wytnij tło, nałóż szare tło, powtórz |
| bryła spłaszczona | zdjęcie z zbyt niskiego lub zbyt wysokiego kąta | zdjęcie z lekkiej góry |
| wiele odłączonych kawałków | rekonstrukcja wysp | największa część, `fill_holes` |
| szorstka powierzchnia | niska rozdzielczość marching cubes | `--mc-resolution 256`, wygładzenie PyMeshLab (`apply_coord_laplacian_smoothing`) |
| kolory wierzchołków zamiast tekstury | zachowanie domyślne | `--bake-texture` daje atlas tekstury |

## Dalszy potok

Siatkę odchudź (`scripts/dekymacja-hausdorff.py`), zapisz GLB i skompresuj `gltfpack` na stronę; do renderu
produktu wczytaj ją w Blenderze. Gdy potrzebna dokładna część, zamodeluj ją od nowa w CadQuery z wymiarów
(`references/cad-z-kodu.md`), a wynik TripoSR potraktuj jako odniesienie wizualne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-3d` · danaco-id-0027 · plik `references/model-ze-zdjecia.md`
