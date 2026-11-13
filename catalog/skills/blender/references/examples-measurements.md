---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/examples-measurements.md
temat: "Zmierzone przebiegi: packshot butelki, tło przezroczyste, turntable, mockup wizytówki"
---

# Przykłady z pomiarami

**Kiedy czytać ten plik.** Gdy potrzebujesz realnych liczb do zaplanowania zadania (czas,
pamięć, rozmiar pliku) albo wzorca, jak ocenić wynik pomiarem zamiast wrażeniem „ładnie
wyszło”. Przebiegi pochodzą z 02.10.2026, serwer danaco-nexus, 8 wątków.

## Packshot butelki z modelu glTF

Zadanie: butelka `WaterBottle.glb` z gltf-sample-assets (w pliku około 0,26 jednostki) jako
zdjęcie katalogowe 1600×1600 na jasnoszarym tle.

```bash
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model $M --wysokosc 0.26
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 1600x1600 --probki 128 -o packshot.png
```

Wynik: podgląd 6,9 s; budżet: narzut 1,4 s, szacunek 79 s; finał 95 s i 2,7 GB RAM. Pomiar
obrazu: jasność średnia 83,1%, przepalone 0,16%, czerń 0,0%, szum tła 0,09%. Log skryptu:
`wymiary 0.109 × 0.109 × 0.260 m`, `kamera 0.91 m od środka, 85 mm, f/8.0`.

Decyzja, która zrobiła jakość: pierwsza wersja przy mocy bazowej 900 W/m² dała tło 240/255 i
36,8% pikseli przepalonych, a złoto wyszło blade. Pomiar trzech mocy (900, 400, 200) na
podglądach 400 px wykazał, że przy 200 tło ma 209/255 (zadane 217), przepalenia 0,16% i butelka
ma pełny gradient złota. Ta wartość jest teraz domyślna. Szacunek budżetu zaniżył czas o 17%,
stąd zapas 25% w skrypcie.

## Tło przezroczyste i obrót 360°

Przezroczyste (sklep, kompozycja na własnym tle):

```bash
S="$SKILL_DIR/scripts"
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --przezroczyste --rozdzielczosc 600x600 --probki 32 -o alfa.png
magick alfa.png -background '#3a4a5a' -alpha remove na-tle.png
```

Wynik: 4,6 s, PNG `srgba`, nieprzezroczysty = False. Cień zostaje w kanale alfa (shadow
catcher), więc na granatowym tle produkt stoi, a nie „wisi”. Do sklepu zamiast koloru podaj
`white`.

Turntable:

```bash
M=/danaco-nexus/danaco-programs/assets/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
ROZ=480x480 PROBKI=16 bash $SKILL_DIR/scripts/turntable.sh $M tt 24 -- --wysokosc 0.26
```

Wynik: `klatki: 24 w 45 s (1.87 s/kl.) | mp4 35105 B | webm 54741 B` oraz `sąsiednie klatki
RMSE 6.06%, szew pętli 5.87% OK – pętla bez skoku`. Finał 72 klatek 960×960 przy 48 próbkach
policz najpierw `budzet-renderu.sh` z liczbą klatek.

## Mockup wizytówki z folią (gotowa scena) i jego ograniczenie

Zadanie: wizytówka na betonowym blacie, liść i deskryptor w złotej folii. Pełny opis sceny i
problemu jakości jest w `references/mockups.md`, sekcja 8; tu zapisano sam pomiar.

- czas: 25,9 s, wynik 1600×1067,
- maska folii: 4,3% pola karty,
- barwa karty: zadane `#1E2A23` (30, 42, 35), w renderze (93, 110, 101),
- blat: 233/255, folia matowa i blada.

Wniosek: kompozycja i perspektywa poprawne, folia odróżnia się od druku, ale barwa karty jest
przekłamana. Dla identyfikacji z ciemnymi barwami mockup z tej sceny nie jest wiernym
kolorem marki; traktuj go jako szkic układu albo zbuduj scenę własną według zasad z
`references/mockups.md`.

## Jak mierzyć zamiast zgadywać

1. Zapisz wynik pomiaru obok decyzji (moc światła, próbki, czas), jak w tabeli packshotu.
2. Porównuj warianty na małych podglądach przy tych samych ustawieniach kamery.
3. Barwę marki porównuj z próbką RGB, a nie na oko.
4. Czas zapisuj przy każdym pełnym renderze razem z obciążeniem serwera; na serwerze
   współdzielonym czasy rosną nawet 3–4 razy.
5. Szew pętli turntable mierz porównaniem klatek (`magick compare -metric RMSE`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/examples-measurements.md`
