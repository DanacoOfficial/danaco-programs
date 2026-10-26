---
skill: blender-launcher
danaco-id: danaco-id-0007
program: blender-launcher
plik: references/pulapki-i-bledy.md
temat: "Błędy i pułapki uruchamiania Blendera przez blender-launcher: objaw, przyczyna, naprawa"
---

# Pułapki i błędy

**Kiedy czytać ten plik.** Gdy `blender-launcher` kończy się z kodem 0 mimo błędu, render nie
powstaje, skrypt rzuca wyjątek albo obraz wygląda źle. Tabele pochodzą z przebiegów na serwerze
danaco-nexus (28.09–02.10.2026).

## Uruchamianie i środowisko

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| konflikt biblioteki (TBB) przy starcie `blender` | biblioteki systemowe kolidują z dostarczonymi | uruchom `blender-launcher`, który dopisuje `lib` paczki i ładuje nowszą systemową TBB |
| `blender-launcher` niczego nie zmienia | problem nie dotyczy bibliotek | użyj `blender`; launcher nie dodaje funkcji |
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze silnik domyślny | silnik ustaw w skrypcie, wynik sprawdź plikiem |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend` nie zgłasza błędu | sprawdzaj rozszerzenie pliku sceny |
| render zajmuje cały serwer | brak `-t` | `scripts/ograniczony-start.sh` (8 wątków, nice, timeout) |
| `Permission denied ~/.config/blender` | katalog domowy jest zamknięty do zapisu | `ograniczony-start.sh` ustawia `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | dodaj `--python-exit-code 1` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| render szuka GPU | brak `-- --cycles-device CPU` albo `device = "CPU"` w skrypcie | wskaż CPU |

## API Pythona 5.x

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` albo `CYCLES` |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers`, `strips`, `channelbags`, `fcurves` |
| `export_mesh.stl` nie istnieje | API 2.x i 3.x | `wm.stl_export`, `wm.obj_export` |
| nazwa looku AgX odrzucona | brak przedrostka | `"AgX - Medium High Contrast"` |
| `ob.dimensions` zwraca stare wartości | brak aktualizacji sceny | `bpy.context.view_layer.update()` |
| model z pliku przynosi własne kamery i światła | glTF lub FBX z kamerą | po imporcie usuń obiekty typu `CAMERA` i `LIGHT` |
| obiekt po obrocie ląduje w innym miejscu | `transform_apply(location=True)` przeniósł punkt odniesienia do (0, 0, 0) | obracaj siatkę albo ustaw origin przed obrotem |

## Obraz i czas

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| obraz blady, wiele pikseli przepalonych | moc świateł za duża dla skali sceny | zmniejsz moc; przepalone mają być poniżej 0,5% pikseli |
| szacunek czasu zaniżony | odszumianie i pamięć rosną z pikselami szybciej niż w małym teście | doliczaj 25% (szacunek 79 s, finał 95 s) |
| `f3d` nie otwiera GLB | GLB po `gltfpack` (meshopt, kwantyzacja) | podgląd z wersji bez kwantyzacji |
| barwa inna niż wzór | AgX odbarwia jasne, nasycone barwy | porównaj próbkę, przygaś kolor lub użyj looku „AgX - Base Contrast” |
| szum w szkle i płynie | mało próbek w transmisji | 12 odbić transmisji, 256 i więcej próbek albo dłuższy czas |
| pusta klatka przy „sukcesie” | brak kamery w scenie albo zła scena | sprawdź `scena.camera` i obejrzyj obraz |

## Zasada diagnozy

1. Odtwórz problem najmniejszą sceną z przepisów w `SKILL.md`. Jeśli mała scena działa, błąd
   leży w danych albo skrypcie, nie w programie.
2. Porównaj zachowanie `blender` i `blender-launcher` na tej samej małej scenie; różnica
   oznacza problem z bibliotekami, brak różnicy wyklucza launcher jako przyczynę.
3. Uruchamiaj z `--python-exit-code 1`, żeby błąd skryptu nie kończył się kodem 0.
4. Sprawdzaj plik wynikowy (`test -s`, `magick identify`) zamiast ufać wypisom programu.
5. Odchylenie standardowe jasności nie odróżnia pustej klatki od jednolitej sceny, więc obraz
   trzeba obejrzeć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-launcher` · danaco-id-0007 · plik `references/pulapki-i-bledy.md`
