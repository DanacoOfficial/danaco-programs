---
skill: gyroflow
danaco-id: danaco-id-1138
program: gyroflow
plik: references/telemetry-and-parameters.md
temat: "Zasada działania, format GCSV, opcje CLI, parametry presetu, ocena jakości, Gyroflow a vidstab"
---

# gyroflow — telemetria i parametry

Kiedy czytać ten plik: gdy telemetria przychodzi w osobnym pliku albo nie wczytuje się, gdy wynik
stabilizacji jest słaby (resztkowe drgania, galaretowanie, czarne rogi, zbyt duże powiększenie) albo
gdy trzeba wybrać między Gyroflow a stabilizacją obrazową.

## Jak działa stabilizacja z żyroskopu

1. Orientacja kamery w czasie — całkowanie prędkości kątowej żyroskopu (200–2000 próbek/s);
   akcelerometr wyznacza pion (blokada horyzontu).
2. Synchronizacja — kamery z wbudowaną telemetrią (GoPro GPMF, Sony, DJI, Insta360) mają wspólny
   zegar; zewnętrzny log wymaga automatycznego dopasowania z ruchu obrazu (`-s`).
3. Wygładzenie trajektorii (`smoothness`) — zostaje wygładzona droga kamery, różnica to korekta.
4. Model obiektywu — korekta to obrót obrazu w 3D; bez profilu roll działa, a pan i tilt na
   obiektywie szerokokątnym falują na krawędziach. Profil dobiera się z metadanych kamery.
5. Rolling shutter (`frame_readout_time`, ms) — korekta wiersz po wierszu; `0` = brak korekty,
   najczęstsza przyczyna resztkowego „żelka” na materiale z drona.
6. Kadrowanie — `adaptive_zoom_window` (s) i `fov` decydują, czy kadr jest powiększany dynamicznie,
   stale, czy wcale (wtedy czarne rogi).

## Format GCSV

```text
GYROFLOW IMU LOG
version,1.3
id,nazwa_kamery
orientation,XYZ
tscale,0.001
gscale,1.0
ascale,1.0
t,gx,gy,gz,ax,ay,az
0.0,0,0,0.6359,0,1,0
```

`t × tscale` = sekundy, `g? × gscale` = rad/s, `a? × ascale` = g (spoczynek ≈ 1 na osi pionowej).
`orientation` mapuje osie IMU na osie kamery; mała litera = oś odwrócona. Osobny plik `-g` musi być
w GCSV (nagłówek `GYROFLOW IMU LOG`); formaty kamer są czytane tylko z samego pliku wideo.

## Opcje wiersza poleceń

| Opcja | Działanie |
|---|---|
| `-g PLIK.gcsv` | telemetria z osobnego pliku |
| `-p "{…}"` | `output_folder`, `output_filename`, `codec` (`'H.265/HEVC'`), `bitrate` (Mb/s), `audio` |
| `-t SUFIKS` | sufiks domyślnej nazwy zamiast `_stabilized` |
| `-j N` | równoległe rendery przy wielu wejściach |
| `--preset "{…}"` albo plik | ustawienia stabilizacji (niżej) |
| `--export-project 1–4` | plik `.gyroflow` (4 = wideo i projekt) do pracy w GUI na stacji roboczej |
| `--export-metadata TYP:PLIK` | 1 pełne, 2 sparsowane (`raw_imu`, `quaternions`…), 3 dane kamery |
| `--export-stmap TYP:KATALOG` | mapy STmap do kompozycji w programach VFX |
| `-s "{…}"` | synchronizacja: `search_size`, `processing_resolution` |
| `--no-gpu-decoding` | dekodowanie programowe |
| `--watch KATALOG` | tryb usługi — stabilizuje nowe pliki w katalogu |
| `-d N` | **akcja po zakończeniu (wyłączenie, restart) — nie używać na serwerze** |

## Parametry presetu i ich wpływ

`--preset` przyjmuje częściowy JSON, np. `{'version': 2, 'stabilization': {'smoothing_params':
[{'name': 'smoothness', 'value': 0.3}]}}`. Pełną listę kluczy pokazuje `--export-project 1`
(sekcja `stabilization`). Pomiary z 02.10.2026 na klipie 1280×720 z kołysaniem:

| Ustawienie | Obrót RMS | Powiększenie | Puste rogi |
|---|---|---|---|
| domyślne (`smoothness 0.5`, `fov 1.0`, okno zoomu 4 s) | niski | 1,096 | 0% |
| `smoothness 0.1` | wyraźnie wyższy | 1,067 | 0% |
| `smoothness 0.9` | jak domyślne | 1,097 | 0% |
| `fov 1.2` | jak domyślne | 0,914 | 100% klatek, do 16–18% kadru |
| `adaptive_zoom_window 0.0` | jak domyślne | 1,000 | 71,7% klatek |

## Ocena wyniku

| Wskaźnik (`scripts/drgania.py`, `scripts/puste-rogi.py`) | Dobrze | Źle — co zmienić |
|---|---|---|
| obrót RMS po / przed | < 0,3 | > 1 — orientacja osi albo synchronizacja |
| przesunięcie RMS po | < 1–2 px przy 720p | rośnie — zła oś |
| klatki z pustymi rogami | 0% | `adaptive_zoom_window`, `fov` 1,0 |
| powiększenie kadru | ≤ 1,15 | > 1,2 — utrata rozdzielczości; niższa `smoothness` |
| ruch zamierzony (panorama) | płynny | szarpnięcia — niższa `smoothness` |

Na materiale z zamierzonym ruchem RMS nie spada do zera — porównuj warianty między sobą.

## Gyroflow a stabilizacja obrazowa

| Sytuacja | Wybór |
|---|---|
| telemetria, szybki ruch, rozmycie, noc, mało tekstury, woda, niebo | Gyroflow |
| rolling shutter, wibracje drona | Gyroflow z `frame_readout_time` |
| brak telemetrii, scena statyczna z teksturą, łagodne drgania | `ffmpeg` vidstab |
| duże ruchome obiekty w kadrze | Gyroflow (vidstab łapie ruch obiektów) |

vidstab w dwóch przebiegach:

```bash
ffmpeg -threads 4 -i we.mp4 -vf vidstabdetect=shakiness=8:accuracy=15:result=t.trf -f null -
ffmpeg -threads 4 -i we.mp4 -vf vidstabtransform=input=t.trf:smoothing=30:optzoom=1,unsharp=5:5:0.6 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy wy.mp4
```

Przycinaj materiał przed stabilizacją bez zmiany klatkażu — zmiana `-r` rozjeżdża synchronizację
klatek z próbkami IMU.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gyroflow` · danaco-id-1138 · plik `references/telemetry-and-parameters.md`
