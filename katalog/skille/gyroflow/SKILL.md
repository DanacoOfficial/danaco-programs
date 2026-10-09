---
name: gyroflow
description: "Gyroflow 1.6.3 na serwerze Nexusa — stabilizacja nagrań wideo na podstawie danych żyroskopu/akcelerometru z kamery (GoPro, DJI, Sony, Insta360, metadane wbudowane w plik albo boczny plik .gcsv), praca wsadowa bez okna, tylko CPU. Sięgaj po ten skill, gdy materiał z ręki/drona/akcji ”trzęsie się” i klient dostarczył kamerę z żyroskopem (albo plik ma wbudowane metadane telemetrii), gdy trzeba dociąć FOV pod stabilizację, wyeksportować metadane telemetrii do JSON, albo gdy pada „stabilizacja”, „trzęsące się nagranie”, „Gyroflow”, „dane żyroskopu”, „gcsv”."
---

# Gyroflow na serwerze Nexusa

## Do czego służy i kiedy sięgać

Gyroflow to stabilizator wideo, który **nie zgaduje ruchu kamery z obrazu** (jak to robią stabilizatory
oparte o analizę pikseli), tylko czyta rzeczywiste dane fizyczne żyroskopu i akcelerometru zapisane przez
kamerę w chwili nagrywania (albo dostarczone osobno w pliku `.gcsv`). Dzięki temu stabilizacja jest
dokładniejsza niż software'owa (np. warp stabilizer) — zwłaszcza przy szybkich, nieregularnych ruchach
(akcja, dron, gimbal-less handheld) — i nie wprowadza typowych dla stabilizacji obrazowej artefaktów
(„pływanie" tła, rozmycia przy szybkim ruchu).

Sięgaj po Gyroflow, gdy:
- materiał z GoPro/DJI/Insta360/Sony pochodzi z ręki, drona albo akcji i „trzęsie się",
- kamera zapisuje telemetrię IMU bezpośrednio w kontenerze wideo (GoPro `.mp4` z GPMF, Insta360, niektóre
  DJI) — Gyroflow wykrywa to automatycznie z samego pliku wideo,
- dostawca danych (aplikacja towarzysząca kamerze, log lotu drona) eksportuje telemetrię jako osobny plik
  `.gcsv` (Gyroflow General Camera Sync CSV) obok wideo bez wbudowanych metadanych,
- trzeba dociąć pole widzenia (FOV) pod stabilizację z kontrolą, ile marginesu zostaje.

### Kiedy NIE używać i czym zastąpić

- **Brak jakichkolwiek danych żyroskopu/akcelerometru** (telefon bez zapisu IMU w pliku, kamera bez
  wsparcia, zrzut ekranu) — Gyroflow **nie ma czego czytać** i nie stabilizuje (patrz Pułapki, przepis 2).
  Do stabilizacji „z samego obrazu” służy dwuprzebiegowy `vidstab` w `ffmpeg` (przepis 10, zmierzony);
  filtr `deshake` NIE koryguje obrotu (pomiar w sekcji „Ocena jakości”).
- **Synchronizacja ruchu ust z nagraniem głosu** — to `latentsync`/`musetalk`, nie Gyroflow.
- **Interpolacja klatek / zwolnione tempo** — `rife`.
- **Wycinanie ciszy/montaż osi czasu** — `auto-editor`/`python-wideo`, nie Gyroflow (Gyroflow tylko
  stabilizuje, nie tnie).
- **Fotogrametria/rekonstrukcja 3D z serii zdjęć** — `colmap`/`openmvs`, zupełnie inna dziedzina mimo że
  też korzysta z geometrii kamery.

## Jak działa stabilizacja z żyroskopu – wiedza do decyzji

1. **Orientacja kamery w czasie** – całkowanie prędkości kątowej żyroskopu (próbki 200–2000 Hz) daje
   obrót kamery w każdej chwili. Akcelerometr służy do wyznaczenia pionu (blokada horyzontu).
2. **Synchronizacja** – próbki IMU muszą trafić w odpowiednie klatki. Kamery z wbudowaną telemetrią
   (GoPro GPMF, Sony, DJI, Insta360) mają wspólny zegar; zewnętrzny log (`.gcsv`, Betaflight) wymaga
   automatycznej synchronizacji z ruchu obrazu (`-s`, `search_size`) albo `frame_offset`.
3. **Wygładzenie trajektorii** (`smoothness`, 0–1) – stabilizator nie zeruje ruchu, tylko zostawia
   wygładzoną drogę kamery; różnica między drogą rzeczywistą a wygładzoną to korekta obrazu.
4. **Model obiektywu** – korekta to obrót obrazu w przestrzeni 3D, więc potrzebny jest profil obiektywu
   (ogniskowa, dystorsja). Bez profilu obrót wokół osi optycznej (roll) działa poprawnie, ale pan/tilt
   na obiektywie szerokokątnym daje „falowanie” krawędzi.
5. **Rolling shutter** (`frame_readout_time`, ms) – matryca CMOS czyta wiersze kolejno; przy szybkich
   drganiach obraz się „galaretuje”. Gyroflow koryguje to wiersz po wierszu, jeśli zna czas odczytu
   (z metadanych kamery albo profilu). `0.0` = brak korekty – na materiale z drona z wibracjami to
   najczęstsza przyczyna resztkowego „żelka”.
6. **Kadrowanie** – po obrocie obrazu w rogach powstają puste pola. `adaptive_zoom_window` (s) i `fov`
   decydują, czy kadr jest powiększany dynamicznie, stale, czy w ogóle (wtedy czarne rogi).

**Kiedy Gyroflow, a kiedy stabilizacja z obrazu (`vidstab`):**

| Sytuacja | Wybór | Dlaczego |
|---|---|---|
| jest telemetria IMU, szybkie ruchy, rozmycie ruchu, noc, mało tekstury, woda/niebo | Gyroflow | dane fizyczne nie zależą od treści obrazu |
| rolling shutter, wibracje drona | Gyroflow z `frame_readout_time` | `vidstab` nie koryguje galaretowania |
| brak telemetrii, scena statyczna z teksturą, łagodne drgania | `vidstab` (przepis 10) | wystarcza; na teście syntetycznym tak samo dobry |
| duże ruchome obiekty w kadrze (tłum, samochody) | Gyroflow | `vidstab` „łapie” ruch obiektów zamiast kamery |
| chcesz zachować zamierzony ruch (panorama, najazd) | oba, z wyższą `smoothness`/`smoothing` | niska wygładza zbyt słabo, za wysoka „zamraża” ruch |

## Uruchamianie na serwerze Nexusa

```
gyroflow --version
→ Gyroflow v1.6.3 (gh2453)   [na stderr też log Qt/DEBUG — nieszkodliwy]
```
Polecenie `gyroflow` jest w `/danaco-nexus/danaco-programs/bin` (w PATH). Program (silnik + 12409 profili obiektywów)
leży pod `/danaco-nexus/danaco-programs/wideo/gyroflow/program/` — nie wywołuj plików stamtąd wprost, zawsze przez
polecenie `gyroflow`. Praca w pełni bez okna (nie ma trybu GUI w tym środowisku — `--open`
próbowałby otworzyć okno, którego tu nie ma, więc go nie używaj), na CPU (`--no-gpu-decoding` wymusza
dekodowanie programowe; render obrazu i tak dzieje się przez CPU na tej maszynie — nie ma karty NVIDIA/AMD,
próby użycia sprzętowego dekodowania VAAPI/VDPAU/CUDA kończą się nieszkodliwymi błędami na stderr, patrz
Pułapki). `DISPLAY=:99` jest już ustawiony w środowisku i wystarcza, by silnik Qt się zainicjował mimo
braku fizycznego ekranu.

Podstawowa forma: `gyroflow WEJŚCIE.mp4 [-g DANE.gcsv] [-f] [-p "{...parametry wyjścia...}"] [--stdout-progress]`.
Bez `-g` Gyroflow szuka telemetrii **wbudowanej w sam plik wideo** (GoPro GPMF i podobne); z `-g` wskazujesz
osobny plik `.gcsv`. `-f` nadpisuje istniejący plik wynikowy (bez tego drugie uruchomienie na tym samym
wejściu kończy się błędem `file_exists`).

## Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-g, --gyro-file <plik.gcsv>` | wskazuje osobny plik telemetrii, gdy wideo nie ma jej wbudowanej |
| `-p, --out-params "{...}"` | JSON/Python-dict-like: `output_folder`, `output_filename`, `codec` (np. `'H.265/HEVC'`), `bitrate` (Mb/s), `use_gpu`, `audio` |
| `-f, --overwrite` | nadpisz istniejący plik wynikowy |
| `-t, --suffix <sufiks>` | sufiks domyślnej nazwy wyjścia zamiast `_stabilized` (gdy nie podajesz `-p`) |
| `-j, --parallel-renders <N>` | ile plików renderować równolegle przy wielu wejściach naraz (spacja przed liczbą — `-j 2`, nie `-j2`) |
| `--preset "{...}"` | JSON z ustawieniami stabilizacji, np. `{'version': 2, 'stabilization': {'fov': 1.2}}` — FOV steruje przycięciem: niżej = mniej przycięcia, ale więcej pustych krawędzi przy mocnym ruchu |
| `--export-project <1-4>` | zamiast/oprócz renderu zapisuje plik `.gyroflow` (projekt) — `4` = wideo + projekt naraz, do dalszej ręcznej korekty w GUI Gyroflow na innej maszynie |
| `--export-metadata <typ>:<plik.json>` | eksport samej telemetrii do JSON zamiast renderu — `1` pełne dane, `2` sparsowane (przeliczone przez `gscale`/`ascale`), `3` dane kamery; przydatne do sprawdzenia, czy plik `.gcsv`/metadane wbudowane w ogóle się wczytały, zanim wystartuje długi render |
| `-s, --sync-params "{...}"` | parametry synchronizacji obrazu z telemetrią (np. `search_size`, `processing_resolution`), gdy trzeba dostroić automatyczne dopasowanie klatek do próbek IMU |
| `--no-gpu-decoding` | wymuś dekodowanie CPU zamiast sprzętowego (na tej maszynie nieszkodliwe, ale nie eliminuje logów prób VAAPI/CUDA/VDPAU na stderr) |
| `--watch <katalog>` | tryb usługi: obserwuje katalog i stabilizuje nowe pliki automatycznie (do procesu długożyjącego, nie do jednorazowego zadania) |

## Format pliku `.gcsv` (gdy telemetria nie jest wbudowana w wideo)

Gdy kamera/dron dostarcza telemetrię osobno, Gyroflow oczekuje formatu „GCSV" (Gyroflow General Camera
Sync CSV) — tekstowy nagłówek z metadanymi, potem tabela próbek:

```
GYROFLOW IMU LOG
version,1.3
id,nazwa_kamery
orientation,YxZ
tscale,0.001
gscale,0.001
ascale,0.001
t,gx,gy,gz,ax,ay,az
0.000,0.00,0.00,0.00,0.00,0.00,1000.00
5.000,0.12,0.05,0.01,0.00,0.00,1000.00
...
```
`t` w jednostkach `tscale` (tu ms→s, czyli `tscale=0.001` i wartości w `t` są w milisekundach), `gx/gy/gz`
w jednostkach `gscale` (żyroskop: wartość × `gscale` = **rad/s**), `ax/ay/az` przez `ascale` (wartość ×
`ascale` = **g**; spoczynek ≈ 1,0 na osi pionowej). `orientation` mapuje osie IMU na osie kamery: trzy
litery, mała litera = oś odwrócona (np. `XYz`). Zła orientacja to najczęstszy błąd – patrz przepis 9. **Zweryfikowano na tym serwerze**:
zbudowany od zera plik `.gcsv` (200 próbek/s, 3 s, przebieg sinusoidalny) został poprawnie wczytany i
przeliczony przez Gyroflow — `--export-metadata 2:...` pokazał realne, poprawnie przeskalowane wartości
`gyro`/`accl` w wyjściowym JSON. Jeśli klient/kamera dostarcza telemetrię w innym formacie (np. surowy log
z aplikacji drona), najpierw sprawdź, czy to już GCSV (nagłówek `GYROFLOW IMU LOG`) — jeśli nie, trzeba go
przekonwertować (Gyroflow ma wbudowane parsery dla wielu formatów kamer przy wczytywaniu **wideo**
bezpośrednio, ale osobny plik `-g` musi być w GCSV).

## Przepisy krok po kroku (przetestowane na tym serwerze)

Materiał testowy: 3-sekundowy syntetyczny klip 960×540/30fps (`ffmpeg testsrc2`) — bez ruchu kamery
(niemożliwe zweryfikować wizualnie efekt stabilizacji na sztucznym materiale), plus ręcznie zbudowany
`dane.gcsv` (patrz wyżej) — **testy potwierdzają, że cały potok CLI działa poprawnie i akceptuje realne
dane telemetrii**; na prawdziwym materiale z drgającą kamerą różnica jest wizualnie oczywista.

### 1. Sprawdzenie wersji i dostępności
```bash
gyroflow --version
```
Czas: natychmiastowy. Sprawdź: napis `Gyroflow v1.6.3` na stderr.

### 2. Próba bez żadnej telemetrii (przypadek brzegowy, ważny do zrozumienia)
```bash
gyroflow klip.mp4 -f --stdout-progress
```
Wynik próby: proces **kończy render** (90/90 klatek) i zapisuje `klip_stabilized.mp4` obok wejścia (sufiks
domyślny `_stabilized`) — plik ma poprawny czas trwania i liczbę klatek (`ffprobe` potwierdza: 3,0 s,
90 klatek). Bez danych IMU Gyroflow **nie ma czego stabilizować**, więc efektywnie kopiuje/koduje materiał
praktycznie bez zmiany geometrii — to nie jest błąd programu, tylko brak danych wejściowych. **Zawsze
najpierw sprawdzaj `--export-metadata`** (przepis 5), zanim uruchomisz pełny render — to natychmiastowy
sposób, by wiedzieć, czy plik faktycznie ma telemetrię, bez czekania na render.

### 3. Stabilizacja z osobnym plikiem `.gcsv`, poprawny zapis wyniku
```bash
gyroflow klip.mp4 -g dane.gcsv -f \
  -p "{ 'output_folder': '/sciezka/bezwzgledna/wynik/', 'output_filename': 'stabilne.mp4' }" \
  --stdout-progress
```
Czas: ~3-4 s dla 3 s materiału 960×540 (real 3,2-3,9 s). Sprawdź: `ffprobe -show_entries format=duration`
— czas trwania wyjścia musi odpowiadać wejściu; plik nie może być pusty (0 B).

### 4. Eksport pliku projektu `.gyroflow` (do dalszej ręcznej korekty w GUI na innej maszynie)
```bash
gyroflow klip.mp4 -g dane.gcsv -f --export-project 4
```
Czas: ~2,8 s. Wynik: `klip.gyroflow` (u nas 21 410 B) obok wejścia — JSON z pełną telemetrią i ustawieniami,
można go otworzyć w desktopowym Gyroflow GUI (u klienta/na stacji roboczej) do ręcznego dostrojenia krzywej
stabilizacji, potem wyrenderować ponownie z linii poleceń podając ten plik `.gyroflow` jako wejście zamiast
surowego wideo.

### 5. Eksport samej telemetrii do JSON — szybka kontrola przed długim renderem
```bash
gyroflow klip.mp4 -g dane.gcsv --export-metadata "2:/sciezka/bezwzgledna/meta.json"
```
Czas: ~0,3 s (bez renderu obrazu — tylko parsowanie telemetrii). **Ścieżka wyjścia musi być bezwzględna**
(patrz Pułapki) — nazwa względna kończy się `NotAFile`. Wynik (`raw_imu`, `quaternions`, `imu_orientation`,
`frame_readout_time`…) zawiera próbki `gyro` w **stopniach/s** i `accl` w **m/s²** (sprawdzone 02.10.2026:
0,6283 rad/s z pliku GCSV przy `gscale,1.0` → `gyro: 36.0`; `accl 9.81` przy `ascale,1.0` → 96,2, czyli
akcelerometr w GCSV podaje się w **g**, nie w m/s²). Sprawdź, czy wartości nie są same zerami i czy
`len(raw_imu)` ≈ częstotliwość próbkowania × czas klipu.

### 6. Zmniejszenie przycięcia (mniejszy FOV — mniej ubytku kadru kosztem większego marginesu)
```bash
gyroflow klip.mp4 -g dane.gcsv -f \
  --preset "{ 'version': 2, 'stabilization': { 'fov': 1.0 } }" \
  -p "{ 'output_folder': '/sciezka/wynik/', 'output_filename': 'fov_niski.mp4' }" \
  --stdout-progress
```
Czas: ~2,8 s. `fov` w okolicach 1.0-1.5: niżej = więcej oryginalnego kadru zostaje widoczne, ale przy
mocnych, szybkich ruchach mogą pojawić się puste/czarne krawędzie przy ekstremach trajektorii — dla
materiału z dużym trzęsieniem trzymaj się `fov` ≥ 1.3-1.5 (wartość domyślna dobiera to automatycznie, gdy
pominiesz `--preset`).

### 7. Kodowanie wyjścia do H.265/HEVC z kontrolą bitrate (mniejszy plik do dostawy)
```bash
gyroflow klip.mp4 -g dane.gcsv -f \
  -p "{ 'output_folder': '/sciezka/wynik/', 'output_filename': 'wynik_h265.mp4', 'codec': 'H.265/HEVC', 'bitrate': 8 }" \
  --stdout-progress
```
Czas: ~5 s (x265 wolniejszy niż H.264). Sprawdź: `ffprobe -show_entries stream=codec_name` → `hevc`.
`bitrate` w Mb/s — dla dostawy 1080p/4K licz orientacyjnie: web ~6-10 Mb/s, archiwum/master wyżej.

### 8. Kilka plików naraz, własny sufiks wyjścia, renderowanie równoległe
```bash
gyroflow klip1.mp4 klip2.mp4 -g dane.gcsv -f -j 2 -t "_stab" --stdout-progress
```
Czas: ~3,2 s **łącznie** na oba pliki (renderowane równolegle, `-j 2`) — przy jednym pliku naraz (`-j 1`,
domyślnie) czas rósłby w przybliżeniu liniowo z liczbą plików. Wynik: `klip1_stab.mp4`, `klip2_stab.mp4`.
Na produkcyjnym serwerze z limitem „jeden ciężki proces naraz" trzymaj `-j 1` dla dużych plików 4K/60fps —
równoległość jest tu opłacalna głównie dla wielu krótkich/małych klipów.

### 9. Kontrola orientacji IMU – zmierz, nie zgaduj
Zła orientacja osi (np. odwrócony znak) nie daje błędu: Gyroflow renderuje plik, który trzęsie się
**bardziej** niż oryginał. Sprawdź na 3–5 s wycinku obie wersje i zmierz drgania (sekcja „Ocena jakości”):
```bash
sed 's/^orientation,XYZ/orientation,XYz/' dane.gcsv > dane_odwr.gcsv
for g in dane dane_odwr; do
  gyroflow wycinek.mp4 -g $g.gcsv -f -p "{ 'output_folder': '$PWD/', 'output_filename': 'stab_$g.mp4' }"
done
$PY references/drgania.py wycinek.mp4 stab_dane.mp4 stab_dane_odwr.mp4
```
Sprawdzone 02.10.2026 (klip 1280×720 z syntetycznym kołysaniem 2,9° 2 Hz i zgodnym plikiem GCSV):
oryginał 0,839° RMS obrotu między klatkami; dobra orientacja **0,015°** (−98 %); odwrócona oś
**1,673°** (dwa razy gorzej niż bez stabilizacji). Zmiana znaku przez `XYz` dała wynik identyczny
z odwróceniem danych. Wybierz wariant z najmniejszym RMS – jeśli żaden nie spada poniżej ~30 %
oryginału, problemem jest synchronizacja (`-s`) albo przestawione osie (`YXZ`, `ZYX`…).

### 10. Brak telemetrii – stabilizacja z obrazu (`ffmpeg` vidstab, dwa przebiegi)
```bash
ffmpeg -threads 8 -i we.mp4 -vf vidstabdetect=shakiness=8:accuracy=15:result=t.trf -f null -
ffmpeg -threads 8 -i we.mp4 -vf vidstabtransform=input=t.trf:smoothing=30:optzoom=1,unsharp=5:5:0.6 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy wy.mp4
```
Ten sam klip testowy: 2,3 s, obrót 0,839° → **0,007°**, bez pustych rogów. Scena była statyczna i bogata
w teksturę – idealne warunki dla metody obrazowej; na prawdziwym materiale (ruch w kadrze, rozmycie)
`vidstab` wypada gorzej niż Gyroflow. `smoothing` = liczba klatek okna (30 ≈ 1 s przy 30 fps).
Filtr `deshake` na tym samym klipie: obrót **bez zmiany 0,839°**, a przesunięcie środka kadru
**wzrosło** z 0,15 do 4,60 px – nie używaj go do drgań obrotowych.

## Ocena jakości stabilizacji (pomiar zamiast oglądania)

Narzędzia w `references/` (OpenCV ze środowiska `ocena`):
```bash
PY=/danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python
$PY references/drgania.py przed.mp4 po.mp4       # obrót i przesunięcie środka między klatkami
$PY references/puste-rogi.py po.mp4              # klatki z czarnymi rogami
```
`drgania.py` dopasowuje punkty ORB między kolejnymi klatkami i podaje RMS/maksimum obrotu (°) i
przesunięcia środka kadru (px). Wymaga tekstury w kadrze (na gładkim gradiencie 0 punktów – wtedy
wynik `nan`). Na materiale z zamierzonym ruchem kamery (panorama) RMS nie spadnie do zera – porównuj
wersje między sobą, nie z zerem.

| Wskaźnik | Dobrze | Źle / co zmienić |
|---|---|---|
| obrót RMS po / przed | < 0,2 (−80 %) | > 1 → orientacja osi (przepis 9) lub synchronizacja |
| przesunięcie RMS po | < 1 px przy 1080p | rośnie po stabilizacji → zła oś albo `deshake` |
| klatki z pustymi rogami | 0 % | > 0 → włącz/wydłuż `adaptive_zoom_window`, obniż `fov` |
| powiększenie kadru | ≤ 1,15 | > 1,2 → widoczna utrata rozdzielczości; obniż `smoothness` |
| ruch zamierzony | zachowany płynnie | „szarpnięcia” na początku i końcu panoramy → obniż `smoothness` |

**Wpływ parametrów `--preset` (pomiar 02.10.2026 na tym samym klipie):**

| Ustawienie | Obrót RMS | Powiększenie | Puste rogi |
|---|---|---|---|
| domyślne (`smoothness 0.5`, `fov 1.0`, okno zoomu 4 s) | 0,015° | 1,096 | 0 % |
| `smoothness 0.1` | 0,250° | 1,067 | 0 % |
| `smoothness 0.9` | 0,014° | 1,097 | 0 % |
| `fov 1.2` | 0,014° | 0,914 | **100 % klatek, do 16,4 % kadru** |
| `adaptive_zoom_window 0.0` (bez zoomu) | 0,014° | 1,000 | **71,7 % klatek** |
| `horizon_lock_amount 1.0` | 0,015° | – | – |

Wnioski: `fov` > 1 oddala obraz i odsłania czarne pola – zostaw 1,0, chyba że kadr zostanie
docięty w montażu. Niska `smoothness` zostawia część drgań, ale mniej przybliża. `--preset`
przyjmuje częściowy JSON: `{'version': 2, 'stabilization': {'smoothing_params': [{'name':
'smoothness', 'value': 0.3}]}}`. Pełną listę kluczy pokaże `--export-project 1` (plik `.gyroflow`,
sekcja `stabilization`).

## Jakość, wydajność na CPU, pułapki

**Jakość**: Gyroflow działa na rzeczywistych danych fizycznych, więc jakość stabilizacji zależy głównie od
(1) gęstości i precyzji próbek IMU w źródle (typowe kamery akcji: 200-400 Hz) i (2) doboru `fov`/metody
interpolacji obiektywu (profil obiektywu z biblioteki `camera_presets` — 12409 gotowych profili, dobierany
automatycznie po metadanych kamery z pliku wideo, gdy je ma). Dla materiału bez wbudowanego profilu
obiektywu (nietypowa kamera) rozważ import ręcznego profilu — poza zakresem tego skilla, patrz dokumentacja
Gyroflow (`rawpedia`-podobna, w GUI).

**Wydajność CPU**: render 3 s materiału 960×540/H.264 ≈ 3-4 s (praktycznie czas rzeczywisty; 4 s 1280×720 – 2,9–3,3 s); H.265 ok. 1,5× wolniej niż H.264 przy tej samej rozdzielczości. Dla materiału 4K/60fps z
akcji licz się z czasem zbliżonym do długości materiału albo dłuższym — testuj zawsze najpierw na krótkim
wycinku (`ffmpeg -t 3 ...`) zanim puścisz pełny plik.

**Pułapki (zweryfikowane na tym serwerze)**:
- **`output_folder` w `-p` musi być ścieżką bezwzględną z końcowym `/`** — `'.'` albo ścieżka względna
  kończy się `ffmpeg::Error(13: Brak dostępu)` i renderem, który **nie tworzy pliku wynikowego** mimo że
  proces kończy się kodem sukcesu i loguje postęp do 100%. Zawsze podawaj pełną ścieżkę.
- **`-j` wymaga spacji przed liczbą** (`-j 2`, nie `-j2`) — sklejona forma kończy się `Unrecognized
  argument`.
- **`--export-metadata`/inne eksporty do plików wymagają ścieżki bezwzględnej** — nazwa względna (np.
  `meta.json`) kończy się `NotAFile`/`IOError NotFound`, mimo że katalog roboczy istnieje.
- **Linie `[ERROR] No cached wgpu found for key: ...` i `Rendering failed: <nazwa>` na stderr/stdout w
  trakcie renderu bywają nieszkodliwym szumem** — potwierdź zawsze wynikiem `ffprobe` na pliku wyjściowym
  zamiast ufać samemu komunikatowi „failed" w logu; w naszych testach plik i tak powstawał poprawny mimo
  tych linii (to log wewnętrznego cache GPU shaderów, nieistotny przy renderze CPU).
- **Powtórne uruchomienie na tym samym wejściu bez `-f` kończy się błędem `file_exists`** — zawsze dodawaj
  `-f` w zautomatyzowanym potoku (nadpisywanie jest bezpieczne, bo agent sam kontroluje nazwy plików w
  katalogu roboczym zadania).
- **Bez `-g` i bez wbudowanej telemetrii program „się udaje" bez ostrzeżenia** (patrz przepis 2) — zawsze
  najpierw zrób szybki `--export-metadata`, żeby nie odkryć braku danych dopiero po długim renderze.

## Łączenie z innymi programami i weryfikacja wyniku

- **Wejście**: materiał prosto z kamery (GoPro/DJI/Insta360 — telemetria wbudowana) albo po wstępnym cięciu
  w `auto-editor`/`ffmpeg` (przytnij długość PRZED stabilizacją, nie po — cięcie nie psuje synchronizacji
  IMU, bo Gyroflow czyta znaczniki czasu względem początku pliku).
  Uwaga: dla przycinania ustawiaj wyłącznie re-encode bez zmiany liczby klatek/fps (nie zmieniaj `-r` przy
  przycinaniu przed Gyroflow), inaczej synchronizacja klatka-próbka IMU może się rozjechać.
- **Wyjście → dalszy montaż**: stabilny plik wynikowy wstaw do `kdenlive`/`shotcut`/`melt` albo dalszej
  obróbki `ffmpeg` (np. `auto-editor` do wycięcia ciszy, `rife` do interpolacji klatek) — Gyroflow zostawia
  standardowy H.264/H.265 MP4, kompatybilny z każdym kolejnym narzędziem w łańcuchu.
- **Weryfikacja wyniku**: (1) `ffprobe -show_entries format=duration,size` — czas trwania i rozmiar zgodne
  z oczekiwaniem, plik nie jest pusty; (2) `ffprobe -show_entries stream=codec_name,width,height` —
  parametry kodeka/rozdzielczości zgodne z zamówionymi w `-p`; (3) pomiar drgań i pustych rogów skryptami z sekcji „Ocena jakości” (przed/po, progi w tabeli); (4) arkusz
  kilku klatek (`ffmpeg -vf select='not(mod(n\,30))',scale=320:-1,tile=4x2`) do oceny, czy ruch zamierzony został zachowany.

## Licencja

Gyroflow: GPL-3.0 (otwarte źródło, silnik `gyroflow-core` + GUI Qt) — dozwolone użycie komercyjne, kod
źródłowy własnych modyfikacji podlega copyleft GPL, ale **sama stabilizacja materiałów klienta tym
narzędziem nie jest dystrybucją modyfikacji** i nie rodzi obowiązku publikacji kodu. Profile obiektywów w
`camera_presets` pochodzą ze społecznościowej bazy Gyroflow (różne licencje danych, zwykle CC/MIT) —
używane wyłącznie do przeliczeń geometrycznych, nie trafiają do wyniku jako treść.
