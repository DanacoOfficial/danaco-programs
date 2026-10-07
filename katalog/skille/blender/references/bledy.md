# Blender – objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Couldn't create directory for file …` | `//` w `-o` bez `.blend` | ścieżka bezwzględna |
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` / `CYCLES` |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze domyślny | silnik w skrypcie |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend` – bez błędu | sprawdzaj rozszerzenie |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers → strips → channelbags → fcurves` |
| render zajmuje cały serwer | brak `-t` | `scripts/b8.sh` (8 wątków, nice, timeout) |
| `Permission denied ~/.config/blender` | katalog domowy zamknięty do zapisu | `b8.sh` ustawia `XDG_CACHE_HOME`, `BLENDER_USER_RESOURCES` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | `b8.sh` dodaje `--python-exit-code 1` |
| packshot blady, 37% pikseli przepalonych | moc świateł za duża dla skali | `STUDIO_E=200` (domyślne w `studio-produkt.py`) |
| model z pliku przynosi własne kamery/światła | glTF/FBX z kamerą | `studio-produkt.py` je usuwa; we własnych skryptach usuń `CAMERA`/`LIGHT` po imporcie |
| `export_mesh.stl` nie istnieje | API 2.x/3.x | `wm.stl_export`, `wm.obj_export` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| szacunek czasu zaniżony | odszumianie/pamięć rosną z pikselami | `budzet-renderu.sh` – doliczaj 25% (79 s → 95 s) |
| mockup wizytówki ma wyblakłe barwy | stałe światło sceny `mockup` | `references/mockupy.md` §8 |
| f3d nie otwiera GLB | GLB po `gltfpack` (meshopt/kwantyzacja) | podgląd z wersji `-noq` |
| konflikt bibliotek (TBB) | biblioteki systemowe | `blender-launcher` |
