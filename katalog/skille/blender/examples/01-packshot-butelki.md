# Przykład 1: packshot produktu z modelu glTF (od podglądu do finału)

**Zadanie.** Butelka (model `WaterBottle.glb` z gltf-sample-assets, w pliku ~0,26 jednostki) jako
zdjęcie katalogowe 1600×1600 na jasnoszarym tle.

**Kroki.**
```bash
S=/danaco/programy/katalog/skille/blender/scripts
M=/danaco/programy/zasoby/3d/gltf-sample-assets/Models/WaterBottle/glTF-Binary/WaterBottle.glb
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 800x800 --probki 32 -o podglad.png
bash $S/budzet-renderu.sh $S/studio-produkt.py 1600x1600 128 -- --model $M --wysokosc 0.26
bash $S/b8.sh -P $S/studio-produkt.py -- --model $M --wysokosc 0.26 --rozdzielczosc 1600x1600 --probki 128 -o packshot.png
bash /danaco/programy/katalog/skille/logo3d/scripts/kontrola-renderu.sh packshot.png
```
**Wynik (02.10.2026, 8 wątków).** Podgląd 6,9 s. Budżet: narzut 1,4 s, szacunek 79 s. Finał 95 s,
2,7 GB RAM. Kontrola: jasność średnia 83,1%, prześwietlone 0,16%, czerń 0,0%, szum tła 0,09%.
Log: `wymiary 0.109 × 0.109 × 0.260 m`, `kamera 0.91 m od środka, 85 mm, f/8.0`.
Miniatura: `packshot-butelka.jpg`.

**Decyzja, która zrobiła jakość.** Pierwsza wersja (moc 900 W/m²) – tło 240/255 i **36,8% pikseli
przepalonych**; złoto blade. Pomiar trzech mocy (900/400/200) na podglądach 400 px: przy 200 tło
209/255 (zadane 217), 0,16% przepaleń, butelka z pełnym gradientem złota (`moc-swiatla-400-vs-200.jpg`).
Ta wartość jest teraz domyślna. Szacunek budżetu zaniżył czas o 17% – stąd zapas +25% w skrypcie.
