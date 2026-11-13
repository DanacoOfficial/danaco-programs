---
skill: blender
danaco-id: danaco-id-0006
program: blender
plik: references/errors.md
temat: "Błędy i pułapki Blendera 5.2.1 na serwerze: objaw, przyczyna, naprawa"
---

# Blender: objaw, przyczyna, naprawa

**Kiedy czytać ten plik.** Gdy render nie powstaje, kończy się z kodem 0 mimo błędu, wygląda
źle albo skrypt rzuca wyjątek. Tabele zebrano z przebiegów na serwerze danaco-nexus
(28.09–02.10.2026). Ustal najpierw, w której grupie leży objaw: uruchamianie, API, obraz.

## Uruchamianie i środowisko

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze silnik domyślny | silnik ustaw w skrypcie, wynik sprawdź plikiem |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend` nie zgłasza błędu | sprawdzaj rozszerzenie pliku sceny |
| render zajmuje cały serwer | brak `-t` | `scripts/b8.sh` (8 wątków, nice, timeout) |
| `Permission denied ~/.config/blender` | katalog domowy jest zamknięty do zapisu | `b8.sh` ustawia `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | `b8.sh` dodaje `--python-exit-code 1` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| konflikt bibliotek (TBB) | biblioteki systemowe | polecenie `blender-launcher` |
| render szuka GPU | brak `-- --cycles-device CPU` albo `device = "CPU"` w skrypcie | wskaż CPU |

## API Pythona 5.x

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` albo `CYCLES` |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers`, `strips`, `channelbags`, `fcurves` |
| `export_mesh.stl` nie istnieje | API 2.x i 3.x | `wm.stl_export`, `wm.obj_export` |
| nazwa looku AgX odrzucona | brak przedrostka | `"AgX - Medium High Contrast"`; poprawność nazwy sprawdza tylko przypisanie na scenie |
| `ob.dimensions` zwraca stare wartości | brak aktualizacji sceny | `bpy.context.view_layer.update()` |
| obiekt po obrocie ląduje w innym miejscu | `transform_apply(location=True)` przeniósł punkt odniesienia do (0, 0, 0) | obracaj siatkę albo ustaw origin przed obrotem |
| model z pliku przynosi własne kamery i światła | glTF lub FBX z kamerą | `studio-produkt.py` je usuwa; we własnych skryptach usuń `CAMERA` i `LIGHT` po imporcie |

## Obraz i czas

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| packshot blady, 37% pikseli przepalonych | moc świateł za duża dla skali | `STUDIO_E=200` (domyślne w `studio-produkt.py`) |
| szacunek czasu zaniżony | odszumianie i pamięć rosną z pikselami szybciej niż w małym teście | doliczaj 25% (szacunek 79 s, finał 95 s) |
| mockup wizytówki ma wyblakłe barwy | stałe światło sceny bibliotecznej `mockup` | `references/mockups.md`, sekcja 8 |
| `f3d` nie otwiera GLB | GLB po `gltfpack` (meshopt, kwantyzacja) | podgląd z wersji bez kwantyzacji |
| barwa produktu inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę, przygaś kolor bazowy lub użyj looku „AgX - Base Contrast” |
| szum w szkle i płynie | mało próbek w transmisji | 12 odbić transmisji, 256 i więcej próbek albo dłuższy czas |

## Zasada diagnozy

1. Odtwórz problem najmniejszą sceną z przepisów w `SKILL.md`; jeśli mała scena działa, błąd
   leży w danych albo skrypcie, nie w programie.
2. Uruchom z `--python-exit-code 1`, żeby błąd skryptu nie kończył się kodem 0.
3. Sprawdź plik wynikowy (`test -s`, `magick identify`) zamiast ufać wypisom programu.
4. Przy obrazie porównuj całość i detal obok siebie, a barwy z próbką wzorca.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender` · danaco-id-0006 · plik `references/errors.md`
