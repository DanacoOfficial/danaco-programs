---
name: blender-system-info-sh
description: "Pomocnik z paczki Blendera 5.2.1 LTS: blender-system-info.sh zbiera wersję Blendera, systemu i Pythona, buduje adres formularza zgłoszenia błędu na blender.org i próbuje otworzyć go w przeglądarce; na serwerze bez przeglądarki nic się nie otwiera, wynik czytasz z wyjścia. Nie renderuje i nie tworzy grafiki. Sięgaj po ten skill, gdy zlecenie dotyczy zgłoszenia błędu Blendera do twórców, wersji Blendera i systemu do raportu błędu albo przygotowania danych diagnostycznych przed zgłoszeniem. Sama wersja Blendera to blender --version, praca z modelem 3D to polecenie blender, start z konfliktem bibliotek to blender-launcher."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program blender-system-info.sh: GPL-2.0-or-later (pomocnik z paczki Blendera)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0009
  program: blender-system-info.sh
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "5.2.1"
---

# blender-system-info.sh – dane diagnostyczne do zgłoszenia błędu Blendera

## 1. Do czego służy polecenie blender-system-info.sh

Polecenie `blender-system-info.sh` to pomocnik dołączony do paczki Blendera 5.2.1 LTS. Przygotowuje zgłoszenie błędu do twórców Blendera:

1. zbiera wersję Blendera, wersję systemu i wersję Pythona;
2. buduje adres formularza zgłoszenia błędu na blender.org z wstępnie wypełnionymi danymi;
3. próbuje otworzyć ten adres w przeglądarce.

Polecenie `blender-system-info.sh` nie renderuje i nie tworzy grafiki. Na serwerze danaco-nexus nie ma przeglądarki, więc punkt trzeci nie ma skutku: nic się nie otwiera, a wynik czytasz z wyjścia polecenia. Pomocnik uruchamia Pythona dołączonego do Blendera (`python3.13`) ze skryptem `url_prefill_startup.py` z modułów Blendera i dlatego zależy od tej samej instalacji co polecenie `blender`.

Uwaga katalogowa: `blender-system-info.sh` przyszedł jako zależność innego środowiska (pomocnik z paczki Blendera, bez zastosowania w pracy agenta) i może zniknąć przy jego przebudowie. Nie opieraj na nim automatyzacji; dane diagnostyczne potrafi zebrać także sam `blender` (przepis 8.3).

## 2. Kiedy użyć polecenia blender-system-info.sh, a kiedy innego programu

| Zadanie | Program |
|---|---|
| zgłoszenie błędu Blendera do twórców | `blender-system-info.sh` |
| wersja Blendera i systemu do raportu błędu | `blender-system-info.sh` |
| sama wersja Blendera | `blender --version` |
| praca z modelem 3D: scena, render, eksport | `blender` |
| konflikt bibliotek przy starcie Blendera | `blender-launcher` |
| packshot, turntable, mockup, szacunek czasu renderu | skill `blender` |
| moduł `bpy` używany z własnego procesu Pythona | `python-bpy` |
| logo jako bryła 3D | `logo3d` |

Reguła praktyczna: jeżeli zlecenie brzmi „zgłoś błąd Blendera” albo „zbierz dane do raportu błędu”, użyj `blender-system-info.sh`. Jeżeli ktoś pyta wyłącznie o wersję, wystarczy `blender --version`.

## 3. Instalacja i ścieżki na serwerze

| Co | Ścieżka |
|---|---|
| polecenie `blender-system-info.sh` | `/danaco/programy/bin/blender-system-info.sh` |
| polecenie `blender` | `/danaco/programy/bin/blender` |
| program Blender | `/danaco/programy/3d/blender/program/blender` |
| Python Blendera | `/danaco/programy/3d/blender/program/5.2/python/bin/python3.13` |
| skrypt budujący adres zgłoszenia | `/danaco/programy/3d/blender/program/5.2/scripts/modules/_bpy_internal/system_info/url_prefill_startup.py` |
| skrypty i przykłady skilla `blender` | `/danaco/programy/katalog/skille/blender/` |

Warunek działania pomocnika to obecność dwóch plików: wykonywalnego `python3.13` i skryptu `url_prefill_startup.py`. Sprawdza je przepis 8.1.

## 4. Jak czytać wynik

Pomocnik pisze wynik na standardowe wyjście, bo przeglądarka na serwerze nie otworzy się. Z wyjścia przepisz do zgłoszenia:

- wersję Blendera (tutaj 5.2.1 LTS, jeżeli instalacja się nie zmieniła),
- wersję i nazwę systemu,
- wersję Pythona (Blender 5.2 dostarcza Pythona 3.13),
- adres formularza zgłoszenia, jeżeli się pojawił – otwiera go człowiek w swojej przeglądarce.

Zawartości wyjścia nie zgaduj z pamięci: dokładny kształt wypisanych wierszy zależy od wersji pomocnika w paczce, a skill nie utrwala wzorca, którego nie sprawdzono. Czytaj to, co polecenie faktycznie wypisało.

## 5. Procedura zgłoszenia błędu Blendera

Zanim zgłosisz błąd twórcom, wykluczysz po stronie serwera przyczyny znane i opisane. Kolejność:

1. **Zbierz dane.** Uruchom `blender-system-info.sh` i zapisz wyjście. Gdyby pomocnik nie działał, zbierz wersje przepisem 8.3 (wersja Blendera, system, Python).
2. **Odtwórz błąd minimalnym przykładem.** Zredukuj scenę do kilku obiektów albo do kilku wierszy skryptu. Przykład ma działać w pustym katalogu i tworzyć dane sam (jak przepisy w sekcji 8).
3. **Wyklucz pułapki serwera** z sekcji 10: zła nazwa silnika (`BLENDER_EEVEE_NEXT`), ścieżka `//` bez pliku `.blend`, brak `--python-exit-code 1`, brak `--cycles-device CPU`, katalog domowy zamknięty do zapisu, API z wersji 4.x w Blenderze 5.x (`Action.fcurves`, `export_mesh.stl`). Większość „błędów” w tej wersji to właśnie one.
4. **Wyklucz konflikt bibliotek.** Powtórz wywołanie przez `blender-launcher`; jeżeli błąd znika, przyczyną była biblioteka systemowa (TBB), nie Blender.
5. **Zapisz kroki odtworzenia**: polecenie, opcje, skrypt, plik wejściowy, oczekiwany i otrzymany wynik. Dołącz minimalny plik `.blend` lub skrypt.
6. **Przekaż dane człowiekowi**, który otworzy formularz w przeglądarce i wyśle zgłoszenie. Polecenie `blender-system-info.sh` niczego samo nie wysyła.

Błąd Blendera to coś innego niż błąd programu katalogu: programy katalogu działają, a usterki zgłasza się twórcom programu, nie w katalogu.

## 6. Najważniejsze opcje wiersza poleceń Blendera przy diagnozie

Do odtwarzania błędu potrzebne są opcje polecenia `blender`:

| Opcja | Znaczenie |
|---|---|
| `-b [plik.blend]` | bez okna; plik opcjonalny, bez niego scena domyślna |
| `-P skrypt.py` | wykonaj skrypt Pythona po wczytaniu sceny |
| `--python-expr "kod"` | wykonaj wyrażenie Pythona |
| `--` | koniec opcji Blendera; argumenty skryptu czytasz z `sys.argv[sys.argv.index("--")+1:]` |
| `-E CYCLES` albo `-E BLENDER_EEVEE` | silnik renderu |
| `-o WZÓR` | wzór wyjścia; `####` to numer klatki; `//` oznacza katalog pliku `.blend` |
| `-F PNG`, `JPEG`, `OPEN_EXR` | format obrazu |
| `-f N` | wyrenderuj klatkę N |
| `-a` | wyrenderuj całą animację |
| `-t N` | liczba wątków |
| `--factory-startup` | ustawienia fabryczne, powtarzalność |
| `-noaudio` | bez urządzenia dźwiękowego |
| `--python-exit-code 1` | błąd w skrypcie kończy proces kodem różnym od zera |
| `--cycles-device CPU` po `--` | wymusza CPU w Cycles |
| `--version` | wersja programu |

Kolejność ma znaczenie: opcje wykonywane są po kolei, więc `-o`, `-F` i `-E` ustaw przed `-f` albo `-a`, a `--python-exit-code` przed `-P` i `--python-expr`. Do powtarzalnej diagnozy zawsze dodawaj `--factory-startup`, `-noaudio`, `-t N` i `--python-exit-code 1`, a zmienne `BLENDER_USER_RESOURCES` i `XDG_CACHE_HOME` ustaw poza zamkniętym katalogiem domowym.

## 7. Fakty sprawdzone na serwerze (28.09–02.10.2026)

- Silniki w Pythonie i w opcji `-E`: `CYCLES` i `BLENDER_EEVEE`. `BLENDER_EEVEE_NEXT` nie istnieje: w Pythonie `TypeError`, w opcji `-E` render po cichu domyślnym silnikiem.
- EEVEE działa przez llvmpipe i wypisuje `EGL Error 0x3009` – to nie jest błąd do zgłoszenia. Nie jest szybszy od Cycles CPU na prostych scenach.
- `//` w `-o` bez pliku `.blend` kończy się błędem `Couldn't create directory`. Bez pliku używaj ścieżek bezwzględnych.
- Plik niebędący `.blend` podany jako scena (`-b plik.png`) nie daje błędu; skrypt działa na scenie domyślnej.
- Operatory 5.x: `wm.stl_export`, `wm.stl_import`, `wm.obj_export`, `wm.obj_import`, `wm.ply_import`, `export_scene.gltf`, `import_scene.gltf`, `import_scene.fbx`. Stary `export_mesh.stl` nie istnieje.
- Obiekt `Action` nie ma atrybutu `fcurves` (akcje warstwowe): `[fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]`. Domyślna interpolacja kluczy to `BEZIER`.
- Nazwy look w AgX mają przedrostek: `"AgX - Medium High Contrast"`, `"AgX - Punchy"`.
- Czasy na 32 wątkach (28.09): sześcian Cycles, 8 próbek, 320×240 – 0,6 s; kula ze światłem i kamerą 480×360 przy 16 próbkach – 2,0 s; pięć klatek animacji 320×240 przy 8 próbkach – 2,5 s. Przy znacząco dłuższych czasach na tej samej scenie sprawdź najpierw obciążenie serwera.

## 8. Przepisy sprawdzalne

Przepisy nie wywołują samego pomocnika, bo próbuje on otworzyć przeglądarkę; sprawdzają jego warunki i zbierają te same dane diagnostyczne poleceniem `blender`. Każdy przepis tworzy własne dane w pustym katalogu.

### 8.1. Warunki działania pomocnika blender-system-info.sh

```bash przepis
test -x /danaco/programy/3d/blender/program/5.2/python/bin/python3.13 && test -f /danaco/programy/3d/blender/program/5.2/scripts/modules/_bpy_internal/system_info/url_prefill_startup.py && echo pomocnik-gotowy
# oczekiwane: pomocnik-gotowy
```

### 8.2. Wersja Blendera

```bash przepis
blender --version | grep -q '5\.2\.1' && echo wersja-5.2.1
# oczekiwane: wersja-5.2.1
```

### 8.3. Dane diagnostyczne zebrane ręcznie przez bpy

Ten sam zestaw informacji co w pomocniku (wersja Blendera, system, Python), wypisany skryptem.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > dane-diagnostyczne.py <<'PY'
import bpy, platform, sys
print("blender=" + bpy.app.version_string)
print("system=" + platform.system() + " " + platform.release())
print("python=%d.%d" % (sys.version_info.major, sys.version_info.minor))
print("wersja-ok" if bpy.app.version_string.startswith("5.2.1") else "wersja-inna")
PY
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P dane-diagnostyczne.py > diagnostyka.txt 2>&1
grep -E '^(blender|system|python)=' diagnostyka.txt
grep -q 'wersja-ok' diagnostyka.txt && echo wersja-ok
# oczekiwane: python=3.13
# oczekiwane: wersja-ok
```

### 8.4. Wersja Pythona dołączonego do Blendera

```bash przepis
/danaco/programy/3d/blender/program/5.2/python/bin/python3.13 --version
# oczekiwane: Python 3.13
```

### 8.5. Minimalny przykład do zgłoszenia: render Workbench

Najmniejszy przykład, który tworzy dane sam i można go dołączyć do zgłoszenia jako dowód, że render w tej wersji działa.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -o "$PWD/r####" -F PNG -E BLENDER_WORKBENCH -f 1
test -s r0001.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 8.6. Błąd skryptu musi dać niezerowy kod wyjścia

Bez `--python-exit-code 1` zgłoszenie z logiem „sukcesu” wprowadza w błąd. Przepis pokazuje, że wyjątek jest wykrywany.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
kod=0
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 --python-expr "raise RuntimeError('celowy-blad')" > log.txt 2>&1 || kod=$?
echo "kod=$kod"
test "$kod" -ne 0 && echo blad-wykryty
# oczekiwane: blad-wykryty
```

### 8.7. Krzywe animacji w Blenderze 5.x

Częsty „błąd” zgłaszany omyłkowo: kod z wersji 4.x używa `Action.fcurves`. Przepis pokazuje poprawną ścieżkę.

```bash przepis
mkdir -p zasoby-blendera pamiec
export BLENDER_USER_RESOURCES="$PWD/zasoby-blendera" XDG_CACHE_HOME="$PWD/pamiec"
cat > krzywe.py <<'PY'
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
o = bpy.context.object
o.keyframe_insert("location", frame=1)
o.location.z = 2
o.keyframe_insert("location", frame=24)
act = o.animation_data.action
krzywe = [fc for w in act.layers for p in w.strips for kb in p.channelbags for fc in kb.fcurves]
print("krzywe=%d" % len(krzywe))
PY
blender -b --factory-startup -noaudio -t 4 --python-exit-code 1 -P krzywe.py
# oczekiwane: krzywe=3
```

### 8.8. Uruchomienie pomocnika (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: pomocnik próbuje otworzyć przeglądarkę i zbudować adres zgłoszenia na blender.org; wynik zależy od środowiska
blender-system-info.sh
```

### 8.9. Zapis wyjścia pomocnika do pliku (bez uruchomienia)

```bash przepis-bez-uruchomienia
# powód: jak wyżej; kształt wyjścia pomocnika nie został sprawdzony na serwerze
blender-system-info.sh > dane-do-zgloszenia.txt 2>&1
```

## 9. Wiedza o Blenderze potrzebna przy zgłoszeniu

### 9.1. Model mentalny renderu

1. **Skala rzeczywista w metrach.** Od niej zależą głębia ostrości, miękkość cieni i odbicia.
2. **Światło opisuje kształt, HDRI daje odbicia.** Klucz z boku i góry pod kątem 45 stopni, wypełnienie 25% klucza, kontra z tyłu.
3. **Ekspozycja liczy się na produkcie.** Prześwietlenia poniżej 0,5% pikseli; 37% przepaleń to skutek światła 4,5 razy za mocnego, nie błąd Blendera.
4. **Tanio iteruj, drogo finalizuj.** Podgląd w połowie rozdzielczości, 16–32 próbki.
5. **Weryfikuj obraz, nie log.** Blender po cichu wybiera zły silnik i złą scenę.

Różnica między błędem Blendera a błędem sceny: jeśli obraz jest blady, czarny albo przepalony, zwykle winna jest moc światła, brak HDRI do odbić lub AgX odbarwiający nasycone barwy (różnica barwy względem wzoru powyżej 15 jednostek RGB wymaga korekty koloru bazowego), a nie program.

### 9.2. Silniki i wydajność

- Cycles CPU z odszumianiem to wybór domyślny; EEVEE przez llvmpipe jest programowym OpenGL i nie przyspiesza.
- Adaptacyjne próbkowanie (`adaptive_threshold` 0,01–0,012) skraca czas bez widocznej straty.
- Finał 1600×1600 przy 128 próbkach na 8 wątkach: 95 s i 2,7 GB RAM; szacunek z małych renderów dał 79 s, więc doliczaj zapas 25%.
- Sceny papierowe przy 1600×1067 i 160 próbkach: 40–50 s na wolnym serwerze, 100–200 s na współdzielonym; szkło z płynem 2–3 razy dłużej.

### 9.3. Materiały Principled BSDF (Blender 5.x)

Nazwy wejść: `Coat Weight`, `Coat Roughness`, `Coat Normal`, `Sheen Weight`, `Specular IOR Level`, `Transmission Weight`, `Emission Color`, `Emission Strength`, `Thin Film Thickness`. Do mieszania kolorów używaj `ShaderNodeMix` z `data_type = "RGBA"` (wejścia A i B to indeksy 6 i 7, wyjście – indeks 2). Stare nazwy wejść z wersji 3.x i 4.x mogą nie istnieć.

| Materiał | Wartości, które zadziałały |
|---|---|
| papier powlekany | roughness 0,62, specular 0,35 |
| papier niepowlekany | roughness 0,78, specular 0,25 |
| satyna | roughness ×0,75 i Coat 0,35 (coat roughness 0,18) |
| połysk | roughness ×0,5 i Coat 1,0 (coat roughness 0,03) |
| folia | Metallic 1, kolor liniowy złota 0,95/0,68/0,30, roughness 0,2 |
| szkło | Transmission 1, IOR 1,5, roughness 0, `transmission_bounces = 12` |
| ekran | Base Color czarny, Emission z obrazu (moc około 1,35), roughness 0,04 |

### 9.4. Eksport i import modeli

Eksport: `wm.stl_export`, `wm.obj_export`, `export_scene.gltf` (eksporter ma Draco i meshoptimizer; dalsza kompresja na stronę: `gltfpack -cc`). Import: `import_scene.gltf`, `wm.obj_import`, `wm.stl_import`, `wm.ply_import`, `import_scene.fbx`. Model z pliku może przynieść własne kamery i światła (`CAMERA`, `LIGHT`) – usuń je po imporcie, bo psują scenę.

## 10. Pułapki: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nie otwiera się żadna przeglądarka po uruchomieniu pomocnika | serwer nie ma przeglądarki | czytaj wynik z wyjścia, adres otwiera człowiek |
| `blender-system-info.sh` kończy się błędem o braku `python3.13` albo `url_prefill_startup.py` | zmienione lub przebudowane środowisko Blendera | sprawdź warunki przepisem 8.1; dane zbierz przepisem 8.3 |
| polecenie `blender-system-info.sh` nie istnieje | pomocnik zniknął przy przebudowie środowiska | przepis 8.3 |
| `Couldn't create directory for file …` | `//` w `-o` bez pliku `.blend` | ścieżka bezwzględna |
| `TypeError: enum "BLENDER_EEVEE_NEXT" not found` | nazwa z Blendera 4.2 | `BLENDER_EEVEE` albo `CYCLES` |
| render bez błędu, ale innym silnikiem | `-E` z błędną nazwą po cichu bierze domyślny | silnik w skrypcie |
| skrypt działa na złej scenie | `-b plik.png` zamiast `.blend` | sprawdzaj rozszerzenie |
| `AttributeError: 'Action' object has no attribute 'fcurves'` | akcje warstwowe w 5.x | `layers → strips → channelbags → fcurves` |
| render zajmuje cały serwer | brak `-t` | `-t 4` do `-t 8`, `nice`, `timeout` |
| `Permission denied ~/.config/blender` | katalog domowy zamknięty do zapisu | `XDG_CACHE_HOME` i `BLENDER_USER_RESOURCES` poza `~` |
| błąd w skrypcie, a kod wyjścia 0 | brak `--python-exit-code` | `--python-exit-code 1` |
| render szuka GPU | brak `--cycles-device CPU` po `--` | `s.cycles.device = "CPU"` w skrypcie |
| `export_mesh.stl` nie istnieje | API 2.x i 3.x | `wm.stl_export`, `wm.obj_export` |
| `EGL Error 0x3009` | EEVEE przez llvmpipe | nieszkodliwe, nie zgłaszaj |
| konflikt biblioteki TBB przy starcie | biblioteki systemowe | `blender-launcher` |
| f3d nie otwiera GLB | GLB po `gltfpack` z kwantyzacją | podgląd z wersji `-noq` |

### 10.1. Światło, kamera i animacja przy odtwarzaniu błędu obrazu

Gdy zgłoszenie dotyczy wyglądu obrazu, a nie awarii programu, podaj parametry sceny, bo bez nich twórcy nie odtworzą problemu:

- światło: typ (Area, Sun), moc, rozmiar, odległość od sceny; moc skaluje się z kwadratem odległości, a rozmiar źródła względem produktu decyduje o miękkości cieni;
- HDRI: nazwa pliku z `/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/` i siła tła (zwykle 0,3–0,6 przy dodatkowym kluczu);
- kamera: ogniskowa (całość 50–55 mm, detal 85–100 mm), f-stop (całość f/4–5,6, detal f/2,8–4), odległość ostrości;
- widoczność źródeł: blenda widoczna tylko w odbiciach wymaga `visible_diffuse = False` i `visible_transmission = False`; światło z tą flagą włączoną zmienia obraz inaczej, niż zakłada autor sceny;
- silnik i próbkowanie: `CYCLES`, urządzenie `CPU`, liczba próbek, odszumianie, `adaptive_threshold`;
- zarządzanie barwą: `view_transform = "AgX"` i nazwa look z przedrostkiem `"AgX - "`;
- animacja: liczba klatek, interpolacja kluczy (`BEZIER` domyślnie, `LINEAR` dla pętli), seed szumu (`s.cycles.seed = 0`, `s.cycles.use_animated_seed = False`), bo szum zmienny między klatkami wygląda jak migotanie, a nie błąd renderu;
- wideo: polecenie `ffmpeg` z `-pix_fmt yuv420p`; wideo z kanałem alfa wymaga `-pix_fmt yuva420p` (VP9) albo ProRes 4444, a brak tej opcji gubi przezroczystość poza Blenderem.

Zgłoszenie z takim zestawem pozwala odróżnić prawdziwy błąd renderu od ustawienia sceny, które zmienia obraz zgodnie z zamierzeniem programu.

## 11. Łączenie z innymi programami

- `blender --version` – szybka wersja do zgłoszenia, gdy pomocnik nie jest potrzebny.
- `blender-launcher` – ten sam Blender z własnymi bibliotekami paczki; rozstrzyga, czy błąd to konflikt bibliotek.
- `blender` ze skryptami skilla `blender` – odtwarzanie błędu w packshocie, turntable i mockupie na minimalnym przykładzie.
- `python-bpy` – odtwarzanie błędu bez uruchamiania całej aplikacji.
- `magick identify` i `ffprobe` – dowód, jaki plik powstał, do załączenia w zgłoszeniu.
- `f3d` – podgląd modelu, gdy błąd dotyczy eksportu.

## 12. Weryfikacja wyniku

- Zgłoszenie jest kompletne, gdy zawiera: wersję Blendera, system, wersję Pythona, polecenie z opcjami, minimalny skrypt albo plik `.blend`, oczekiwany i otrzymany wynik.
- Błąd powtarza się z opcjami `--factory-startup`, `-noaudio`, `--python-exit-code 1` i z `-t N` ustawionym jawnie.
- Wykluczono pułapki z sekcji 10 oraz konflikt bibliotek (`blender-launcher`).
- Plik wynikowy sprawdzono: `magick identify plik.png`, `ffprobe` dla wideo; obraz obejrzano w 100% i w detalu.
- Dane diagnostyczne nie zawierają sekretów ani ścieżek prywatnych projektów; z wyjścia usuń wszystko, czego twórcy Blendera nie potrzebują.

## 13. Licencja programu

Pomocnik `blender-system-info.sh` pochodzi z paczki Blendera, który jest wydany na licencji GPL-2.0-or-later. Zgłoszenie błędu trafia do twórców Blendera przez formularz na blender.org i podlega zasadom tamtego serwisu; skill nie wysyła niczego samodzielnie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-system-info-sh` · danaco-id-0009 · plik `SKILL.md`
