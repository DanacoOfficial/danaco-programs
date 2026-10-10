---
skill: blender-system-info-sh
danaco-id: danaco-id-0009
program: blender-system-info.sh
plik: references/znane-pulapki.md
temat: "Znane pułapki Blendera 5.2.1 do wykluczenia przed zgłoszeniem błędu: objaw, przyczyna, naprawa"
---

# Znane pułapki przed zgłoszeniem błędu

**Kiedy czytać ten plik.** Zanim zgłosisz błąd do twórców. Większość objawów, które wyglądają
na usterkę Blendera 5.2.1, to udokumentowane zachowania wersji albo środowiska serwera.
Tabele pochodzą z przebiegów na serwerze danaco-nexus (28.09–02.10.2026). Jeśli objaw jest tu
opisany, to nie jest usterka, tylko znana pułapka z podaną naprawą.

## Uruchamianie i środowisko

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `-E BLENDER_EEVEE_NEXT` dał render bez błędu | `-E` z błędną nazwą po cichu bierze silnik domyślny | silnik ustaw w skrypcie, wynik sprawdź plikiem |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend` nie zgłasza błędu | sprawdzaj rozszerzenie pliku sceny |
| render zajmuje cały serwer | brak `-t` | `-t 8` oraz `nice` i `timeout` |
| `Permission denied ~/.config/blender` | katalog domowy konta jest zamknięty do zapisu | przenieś konfigurację: `XDG_CACHE_HOME`, `BLENDER_USER_RESOURCES` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | dodaj `--python-exit-code 1` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe |
| konflikt biblioteki (TBB) przy starcie | biblioteki systemowe kolidują z dostarczonymi | polecenie `blender-launcher` |
| render szuka GPU | brak `-- --cycles-device CPU` albo `device = "CPU"` w skrypcie | wskaż CPU |
| `blender-system-info.sh` wypisuje tylko „Collecting system information...” | adres trafia do przeglądarki, której serwer nie ma | `BROWSER=echo blender-system-info.sh` wypisuje adres |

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
| ciemny karton wychodzi szary | sheen i specular na materiale softtouch | Sheen do 0,12, specular ×0,6; część szarości to fizyka bocznego światła |
| folia jednolicie biała, czarna albo bladożółta | brak lub nadmiar blendy odbić; AgX odbarwia światła | blenda około 0,07 mocy kluczowego, na wysokości kamery po przeciwnej stronie |
| ostry blat, nieostry znak | ostrość na środku obiektu | ostrość na znaku |

## Pułapki skryptów i operatorów

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skrypt nie widzi argumentów | brak `--` przed argumentami | argumenty po `--`, odczyt z `sys.argv[sys.argv.index("--")+1:]` |
| wynik w złym miejscu | `//` w `-o` względem pliku `.blend` | ścieżka bezwzględna |
| render pusty | brak kamery w scenie | `scena.camera = …` i obejrzenie obrazu |
| kolejne kroki skryptu powłoki ruszają mimo błędu | kod wyjścia 0 przy błędzie skryptu | `--python-exit-code 1` |
| enum `bl_rna` zwraca `NONE` dla looku | taka jest odpowiedź enumu | sprawdź poprawność nazwy przypisaniem |

## Ocena, czy to usterka

Zgłoś błąd, gdy jednocześnie:

1. objawu nie ma w tabelach powyżej,
2. występuje na najmniejszej scenie zbudowanej od zera (`references/minimalne-odtworzenie.md`),
3. powtarza się za każdym uruchomieniem na ustawieniach fabrycznych,
4. nie zależy od zmiany silnika na inny poprawnie działający ani od liczby wątków w sposób
   tłumaczący go obciążeniem serwera.

Jeśli objaw znika po zmianie jednej opcji z tabel, masz rozwiązanie, nie zgłoszenie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `references/znane-pulapki.md`
