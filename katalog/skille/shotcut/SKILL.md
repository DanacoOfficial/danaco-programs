---
name: shotcut
description: "Okienkowy edytor montażu Shotcut 26.8.1 na silniku MLT (AppImage, Qt, polski interfejs): ręczny montaż na osi czasu z podglądem, filtry, napisy, eksport; projekty .mlt otwierane i renderowane też przez melt. Używaj, gdy właściciel chce dokończyć montaż w oknie na ekranie :99, gdy trzeba przygotować dla człowieka projekt, który otworzy się w Shotcut na osi czasu (znaczniki projektu w MLT XML), albo gdy trzeba zobaczyć projekt w edytorze bez ekranu (zrzut okna pod Xvfb). Render projektu bez okna i każdy montaż programowy robi melt, wycinanie ciszy z eksportem osi do Shotcut auto-editor, edytor Kdenlive to kdenlive."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1171
  program: shotcut
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "26.8.1"
---

# shotcut

Edytor dla człowieka. Nie ma trybu wsadowego — gotowy projekt renderuje `melt` (ten sam silnik MLT
w tej samej paczce). Agent przygotowuje projekty i sprawdza je zrzutem okna pod Xvfb.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `shotcut` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/shotcut/program/app/AppRun` |
| wersja | `Shotcut 26.8.1` (MLT 7.41, FFmpeg n8.1.2 w paczce) |
| ekran | `:99`, wymaga odczytu `/etc/danaco/ekran/ekran.xauth` (grupa `ekran`); bez ekranu `xvfb-run -a` |
| bez ekranu | `QT_QPA_PLATFORM=offscreen shotcut --version`; samo `shotcut --version` kończy się abortem (kod 134) |
| dane | bez `--appdata` ustawienia w `~/.config/Meltytech/Shotcut.conf`; z `--appdata KATALOG` wszystko w tym katalogu (`shotcut.ini`, `db.sqlite3`, `thumbnails/`, `shotcut-log.txt`) |
| start okna | ok. 20 s do gotowego okna pod Xvfb; podgląd bez dźwięku (brak PulseAudio) |

## Zasady

- Zawsze `--appdata` (np. `/danaco-nexus/danaco-cache/konta/$USER/shotcut`), żeby nic nie trafiało
  do katalogu domowego, i `--noupgrade`.
- Projekt podawaj ścieżką **bezwzględną** — skrypt startowy przechodzi do katalogu programu, więc
  ścieżka względna daje „Błąd otwierania” i pusty ekran startowy.
- Projekt zapisuj w katalogu, który jest jego `root` — inaczej okno „W twoim projekcie brakuje plików”.
- Zwykły XML z `melt` otwiera się jako „Klip źródłowy”; na osi czasu wymaga znaczników `shotcut=1`
  (główny `tractor`) oraz `shotcut:video` i `shotcut:name` (ścieżka). Przejścia `-mix` Shotcut liczy
  inaczej niż melt (5 s zamiast 3 s) — oddawaj same cięcia, przejścia doda człowiek.

## Przepisy

### Wersja bez ekranu

```bash przepis
QT_QPA_PLATFORM=offscreen shotcut --version 2>/dev/null
# oczekiwane: Shotcut 26.8.1
```

### Projekt na osi czasu dla człowieka

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=4 -f lavfi -i sine=d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
melt -quiet -profile atsc_720p_25 a.mp4 in=25 out=74 a.mp4 in=0 out=49 -consumer xml:szkic.mlt
sed -e 's#^\(  <tractor id="tractor0"[^>]*>\)$#\1\n    <property name="shotcut">1</property>#' \
    -e 's#^\(  <playlist id="playlist0">\)$#\1\n    <property name="shotcut:video">1</property>\n    <property name="shotcut:name">V1</property>#' \
    szkic.mlt > projekt.mlt
grep -c 'name="shotcut' projekt.mlt
melt -quiet projekt.mlt -consumer avformat:kontrola.mp4 && ffprobe -v error -show_entries format=duration -of csv=p=0 kontrola.mp4
# oczekiwane: 3
# oczekiwane: 4.0
```

Plik otwiera się w Shotcut jako projekt ze ścieżką V1 i dwoma klipami, długość 00:00:04 — tyle
samo, ile renderuje `melt`. Oś z wyciętą ciszą daje `auto-editor … --export shotcut`.

### Zrzut okna z otwartym projektem (bez ekranu :99)

```bash przepis
# limit: 240
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
melt -quiet -profile atsc_720p_25 a.mp4 -consumer xml:szkic.mlt
sed 's#^\(  <tractor id="tractor0"[^>]*>\)$#\1\n    <property name="shotcut">1</property>#' szkic.mlt > projekt.mlt
timeout 120 xvfb-run -a -s "-screen 0 1280x800x24" bash -c 'shotcut --noupgrade --appdata "$PWD/appdata" "$PWD/projekt.mlt" >/dev/null 2>&1 & sleep 25; ffmpeg -nostdin -v error -y -f x11grab -video_size 1280x800 -i "$DISPLAY" -frames:v 1 okno.png; kill $!'
ffprobe -v error -show_entries stream=width,height -of csv=p=0 okno.png
grep -c 'MainWindow::open' appdata/shotcut-log.txt
# oczekiwane: 1280,800
# oczekiwane: 2
```

Obejrzyj `okno.png` narzędziem Read: oś czasu z klipem na V1 i polski interfejs. Dziennik
`shotcut-log.txt` w katalogu `--appdata` potwierdza otwarcie pliku.

### Otwarcie projektu dla właściciela na ekranie :99

```bash przepis-bez-uruchomienia
# powód: otwiera okno na wspólnym ekranie :99 i czeka na człowieka
DISPLAY=:99 XAUTHORITY=/etc/danaco/ekran/ekran.xauth shotcut --noupgrade \
  --appdata /danaco-nexus/danaco-cache/konta/$USER/shotcut /danaco-nexus/danaco-projects/film/projekt.mlt &
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `could not connect to display`, `Aborted (core dumped)`, kod 134 | brak ekranu albo grupy `ekran` | `QT_QPA_PLATFORM=offscreen` dla `--version`; okno pod `xvfb-run -a` |
| ekran startowy zamiast projektu, „Błąd otwierania” w dzienniku | ścieżka względna | `"$PWD/projekt.mlt"` |
| „W twoim projekcie brakuje plików” | XML w innym katalogu niż `root` | zapisz projekt w katalogu `root` |
| projekt otwiera się jako „Klip źródłowy” | brak znaczników Shotcut | `shotcut=1`, `shotcut:video`, `shotcut:name` |
| inna długość osi niż w melt | przejścia `-mix` | same cięcia; przejścia w edytorze |
| `libDeckLinkAPI.so: cannot open`, `LIBSYSTEMD_254 not found` | brak kart DeckLink, skrypt startowy | nieszkodliwe |
| render z wiersza poleceń | Shotcut nie ma trybu wsadowego | `melt projekt.mlt -consumer avformat:film.mp4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shotcut` · danaco-id-1171 · plik `SKILL.md`
