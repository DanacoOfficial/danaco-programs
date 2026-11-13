---
name: gyroflow
description: "Stabilizuje nagrania wideo na podstawie danych żyroskopu i akcelerometru zapisanych przez kamerę (GoPro GPMF, DJI, Sony, Insta360) albo dostarczonych w pliku .gcsv, bez okna i na CPU (Gyroflow 1.6.3, 12409 profili obiektywów): wygładzanie trajektorii, korekta rolling shutter, dynamiczne kadrowanie bez czarnych rogów, eksport telemetrii do JSON, projekt .gyroflow do dalszej pracy w GUI, wyjście H.264 lub H.265. Używaj, gdy materiał z ręki, drona albo kamery sportowej trzęsie się i plik ma telemetrię IMU, gdy pada „stabilizacja”, „trzęsące się nagranie”, „dane żyroskopu”, „gcsv”, „galaretowanie obrazu”. Nagranie bez telemetrii (telefon, zwykła kamera) stabilizuje ffmpeg filtrami vidstabdetect i vidstabtransform."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1138
  program: gyroflow
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.6.3 (gh2453)"
---

# gyroflow

Nie zgaduje ruchu kamery z obrazu, tylko czyta fizyczne pomiary żyroskopu z chwili nagrania. Dlatego
działa przy rozmyciu ruchu, w nocy, nad wodą i przy ruchomych obiektach w kadrze — tam, gdzie
stabilizacja obrazowa zawodzi. Bez telemetrii nie ma czego stabilizować: kończy się kodem 0
i zapisuje praktycznie niezmienioną kopię.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `gyroflow` → `/danaco-nexus/danaco-programs/video/gyroflow/program/` (silnik i profile obiektywów) |
| wersja | `Gyroflow v1.6.3 (gh2453)` |
| tryb | bez okna; render na CPU; stderr pełen nieszkodliwych błędów CUDA, VDPAU, wgpu |
| ustawienia | `$XDG_DATA_HOME/Gyroflow/settings.json` (katalog konta w `/danaco-nexus/danaco-cache`) |
| czas | 2 s 1280×720: render 3,7 s (ok. 18 s CPU — wiele wątków), eksport metadanych 0,4 s |
| OpenCV do pomiarów | `/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python` |

Kiedy inny program: brak telemetrii — `ffmpeg` z `vidstabdetect` i `vidstabtransform` (filtr
`deshake` nie koryguje obrotu); interpolacja klatek — `rife`; montaż — `kdenlive`, `melt`.

## Zasady wywołania

- `gyroflow WEJŚCIE.mp4 [-g DANE.gcsv] -f -p "{'output_folder': '/ścieżka/bezwzględna/', 'output_filename': 'wynik.mp4'}"`.
- `output_folder` **musi być bezwzględny i kończyć się `/`** — względny daje log „100%” i kod 0, ale
  pliku brak. Tak samo ścieżka w `--export-metadata TYP:/ścieżka/plik.json`.
- `-f` zawsze w skryptach (bez niego powtórka kończy się `file_exists`).
- **Nigdy `-d`** — to akcja po zakończeniu: 1 wyłączenie, 2 restart serwera.
- `-j 2` ze spacją; `-j2` daje `Unrecognized argument`.
- Przed długim renderem sprawdź telemetrię eksportem metadanych (0,4 s).

## Przepisy

Przepisy tworzą klip testowy z kołysaniem kamery i zgodny plik GCSV skryptem paczki
(`scripts/kolysanie-testowe.py`: obrót 2,9° z częstotliwością 2 Hz, żyroskop 200 próbek/s).

### Stabilizacja z plikiem GCSV i pomiar efektu

```bash przepis
PY=/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python
$PY "$SKILL_DIR/scripts/kolysanie-testowe.py" klip --czas 2 --szer 1280 --wys 720
nice -n 10 gyroflow klip.mp4 -g klip.gcsv -f -p "{'output_folder': '$PWD/', 'output_filename': 'stabilny.mp4'}" >log.txt 2>&1
$PY "$SKILL_DIR/scripts/drgania.py" klip.mp4 stabilny.mp4 \
  | awk -F'\t' 'NR==2{a=$3} NR==3{b=$3} END{print (b < a/2) ? "obrót zmniejszony ponad połowę" : "słaba stabilizacja"}'
$PY "$SKILL_DIR/scripts/puste-rogi.py" stabilny.mp4 | tail -1 | cut -f3
# limit: 300
# oczekiwane: obrót zmniejszony ponad połowę
# oczekiwane: 0.0
```

Zmierzone: obrót RMS między klatkami 0,926° → 0,216° (−76%), 0% klatek z pustymi rogami.

### Kontrola telemetrii przed renderem

```bash przepis
PY=/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python
$PY "$SKILL_DIR/scripts/kolysanie-testowe.py" klip --czas 2
gyroflow klip.mp4 -g klip.gcsv --export-metadata "2:$PWD/z-gcsv.json" >/dev/null 2>&1
gyroflow klip.mp4 --export-metadata "2:$PWD/bez.json" >/dev/null 2>&1
jq '.raw_imu | length' z-gcsv.json bez.json
# oczekiwane: 401
# oczekiwane: 0
```

401 próbek = 200/s × 2 s; 0 oznacza brak telemetrii (render zrobiłby kopię bez stabilizacji).
W eksporcie żyroskop jest w °/s, akcelerometr w m/s² (1 g z GCSV → 9,80665).

### Orientacja osi IMU — zmierz, nie zgaduj

```bash przepis
# limit: 300
PY=/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python
$PY "$SKILL_DIR/scripts/kolysanie-testowe.py" klip --czas 2 --szer 1280 --wys 720
sed 's/^orientation,XYZ/orientation,XYz/' klip.gcsv > odwrocona.gcsv
for g in klip odwrocona; do
  nice -n 10 gyroflow klip.mp4 -g $g.gcsv -f -p "{'output_folder': '$PWD/', 'output_filename': 's-$g.mp4'}" >/dev/null 2>&1
done
$PY "$SKILL_DIR/scripts/drgania.py" klip.mp4 s-klip.mp4 s-odwrocona.mp4 \
  | awk -F'\t' 'NR==2{o=$3} NR==3{d=$3} NR==4{z=$3} END{print (d < o && z > o) ? "zła oś pogarsza drgania" : "sprawdź ręcznie"}'
# oczekiwane: zła oś pogarsza drgania
```

Zła orientacja nie daje błędu — plik trzęsie się bardziej niż oryginał (zmierzone 1,88° wobec
0,92°). Wybierz wariant z najmniejszym RMS; jeśli żaden nie spada poniżej ok. 30% oryginału,
problemem jest synchronizacja (`-s "{'search_size': 3}"`) albo przestawione osie (`YXZ`, `ZYX`).

### Wyjście H.265 i dynamiczne kadrowanie

```bash przepis
# limit: 300
PY=/danaco-nexus/danaco-programs/images/ocena/srodowisko/bin/python
$PY "$SKILL_DIR/scripts/kolysanie-testowe.py" klip --czas 2 --szer 1280 --wys 720
nice -n 10 gyroflow klip.mp4 -g klip.gcsv -f -p "{'output_folder': '$PWD/', 'output_filename': 'h265.mp4', 'codec': 'H.265/HEVC', 'bitrate': 4}" >/dev/null 2>&1
nice -n 10 gyroflow klip.mp4 -g klip.gcsv -f --preset "{'version': 2, 'stabilization': {'fov': 1.2}}" \
  -p "{'output_folder': '$PWD/', 'output_filename': 'fov12.mp4'}" >/dev/null 2>&1
ffprobe -v error -show_entries stream=codec_name,width,height -of csv=p=0 h265.mp4
$PY "$SKILL_DIR/scripts/puste-rogi.py" fov12.mp4 | tail -1 | cut -f3
# oczekiwane: hevc,1280,720
# oczekiwane: 100.0
```

`fov` powyżej 1,0 oddala obraz i odsłania czarne rogi (100% klatek, do 18% kadru) — zostaw domyślne
1,0, chyba że kadr zostanie docięty w montażu. `bitrate` w Mb/s.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0, log 100%, brak pliku | względny `output_folder` | ścieżka bezwzględna z `/` na końcu |
| wynik identyczny z wejściem | brak telemetrii | `--export-metadata` przed renderem; `-g plik.gcsv` |
| drgania większe niż w oryginale | zła orientacja osi | porównanie wariantów (przepis 3) |
| `NotAFile` przy eksporcie | względna ścieżka eksportu | ścieżka bezwzględna |
| `file_exists` | brak `-f` | `-f` |
| czarne rogi | `fov` > 1 albo wyłączony zoom | `fov` 1,0, `adaptive_zoom_window` > 0 |
| „galaretowanie” zostaje | brak czasu odczytu matrycy | `frame_readout_time` w presecie (references) |
| `[ERROR] … CUDA`, `VDPAU`, `wgpu` | próby sprzętu, którego nie ma | ignoruj; sprawdzaj wynik `ffprobe` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kolysanie-testowe.py` | gdy potrzebny klip z kołysaniem i zgodny GCSV do prób ustawień |
| `scripts/drgania.py` | pomiar obrotu i przesunięcia między klatkami przed i po stabilizacji |
| `scripts/puste-rogi.py` | udział klatek z czarnymi rogami po stabilizacji |
| `references/telemetry-and-parameters.md` | jak działa stabilizacja z żyroskopu, format GCSV, opcje CLI, parametry presetu (smoothness, fov, zoom, horyzont, rolling shutter), progi oceny, Gyroflow a vidstab |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gyroflow` · danaco-id-1138 · plik `SKILL.md`
