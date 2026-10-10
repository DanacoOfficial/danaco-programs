---
name: kdenlive
description: "Edytor montażu Kdenlive 26.08.1 (AppImage, KDE, silnik MLT): ręczny montaż w oknie na ekranie :99 oraz render projektu .kdenlive bez okna poleceniem kdenlive --render z nastawami Kdenlive (MP4-H264/AAC, WebM-VP9/Opus, Matroska, H.265, FFV1, GIF, WAV, FLAC i inne). Używaj, gdy trzeba wyrenderować projekt .kdenlive dokładnie tak, jak zrobiłby to edytor (nastawa, profil projektu), sprawdzić projekt klienta, przygotować oś czasu do ręcznej poprawki w Kdenlive albo otworzyć projekt dla właściciela w oknie. Szybszy render projektu MLT i montaż programowy robi melt, oś z wyciętą ciszą dla Kdenlive daje auto-editor --export kdenlive, edytor Shotcut to shotcut."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1140
  program: kdenlive
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "26.08.1"
---

# kdenlive

Kdenlive ma własny tryb wsadowy: `kdenlive --render projekt.kdenlive wynik.mp4` otwiera projekt bez
okna (platforma Qt offscreen), renderuje go nastawą Kdenlive i kończy pracę. Wynik odpowiada temu,
co dałby edytor — także profil zapisany w projekcie, którego `melt` nie odczytuje.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kdenlive` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/kdenlive/program/app/AppRun` |
| wersja | `kdenlive 26.08.1`; w paczce własny `melt-7` i `kdenlive_render` |
| bez ekranu | `QT_QPA_PLATFORM=offscreen` przed każdym wywołaniem (`--version`, `--render`) |
| ekran okna | `:99`, odczyt `/etc/danaco/ekran/ekran.xauth` (grupa `ekran`) |
| dane i ustawienia | `$XDG_CONFIG_HOME` (bez niej `~/.config`), `$XDG_DATA_HOME/kdenlive`, `$XDG_CACHE_HOME` |
| czas | projekt 3,6 s 720p: render ok. 14 s (start KDE i MLT kilka sekund) |

## Opcje

| Opcja | Działanie |
|---|---|
| `--render PROJEKT WYNIK` | render bez okna i wyjście; wynik podawaj ścieżką bezwzględną |
| `--render-preset "NAZWA"` | nastawa Kdenlive; domyślnie `MP4-H264/AAC` |
| `--render-async` | wyjście zaraz po starcie renderu odłączonego |
| `-i klip1,klip2` | klipy do dodania do pojemnika projektu (tryb okna) |
| `--config PLIK` | własny plik ustawień |
| `--setup-report PLIK.json` | raport składników instalacji |
| `-v`, `--help` | wersja i pomoc (komunikaty po polsku) |

Nastawy (`usr/share/kdenlive/export/profiles.xml`): `MP4-H264/AAC`, `Matroska-H264/AAC`,
`MP4-H265 (HEVC)`, `WebM-VP9/Opus (libre)`, `WebM-AV1/Opus (libre-dav1d)`, `WebM-VP8/Vorbis (libre)`,
`FFmpeg FFV1`, `GIF High Quality`, `Alpha VP9`, `Alpha MOV`, `MPEG-2`, `WAV`, `FLAC`, `MP3`, `OGG`,
`PNG with alpha`. Nastawy NVENC, VAAPI, Quick Sync, AMF i VideoToolBox wymagają sprzętu, którego
serwer nie ma.

## Przepisy

Przepisy budują projekt z wzorca `assets/projekt-wzorcowy.kdenlive` (dwa fragmenty jednego klipu,
profil `atsc_720p_25`), podstawiając katalog roboczy za `@KATALOG@`.

### Wersja bez ekranu

```bash przepis
QT_QPA_PLATFORM=offscreen kdenlive --version 2>/dev/null | tail -1
# oczekiwane: kdenlive 26.08.1
```

### Render projektu bez okna nastawą domyślną

```bash przepis
# limit: 300
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=5 -f lavfi -i sine=d=5 -c:v libx264 -pix_fmt yuv420p -c:a aac klip.mp4
sed "s#@KATALOG@#$PWD#g" "$SKILL_DIR/assets/projekt-wzorcowy.kdenlive" > projekt.kdenlive
QT_QPA_PLATFORM=offscreen XDG_CONFIG_HOME="$PWD/konfig" XDG_DATA_HOME="$PWD/dane" XDG_CACHE_HOME="$PWD/podr" \
  nice -n 10 kdenlive --render projekt.kdenlive "$PWD/film.mp4" > render.log 2>&1
ffprobe -v error -show_entries stream=codec_name,width,height -of csv=p=0 film.mp4
# oczekiwane: h264,1280,720
# oczekiwane: aac
```

Wynik ma wymiary profilu projektu (`atsc_720p_25`), nie klipu źródłowego. `XDG_*` kierują
ustawienia i pamięć podręczną poza katalog domowy.

### Inna nastawa: WebM VP9 z Opus

```bash przepis
# limit: 300
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=5 -f lavfi -i sine=d=5 -c:v libx264 -pix_fmt yuv420p -c:a aac klip.mp4
sed "s#@KATALOG@#$PWD#g" "$SKILL_DIR/assets/projekt-wzorcowy.kdenlive" > projekt.kdenlive
QT_QPA_PLATFORM=offscreen XDG_CONFIG_HOME="$PWD/konfig" XDG_DATA_HOME="$PWD/dane" XDG_CACHE_HOME="$PWD/podr" \
  nice -n 10 kdenlive --render --render-preset "WebM-VP9/Opus (libre)" projekt.kdenlive "$PWD/film.webm" > render.log 2>&1
ffprobe -v error -show_entries stream=codec_name:format=duration -of csv=p=0 film.webm
# oczekiwane: vp9
# oczekiwane: opus
# oczekiwane: 3.6
```

### Ten sam projekt w melt (szybciej, profil z nagłówka MLT)

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=5 -f lavfi -i sine=d=5 -c:v libx264 -pix_fmt yuv420p -c:a aac klip.mp4
sed "s#@KATALOG@#$PWD#g" "$SKILL_DIR/assets/projekt-wzorcowy.kdenlive" > projekt.kdenlive
melt -quiet projekt.kdenlive -consumer avformat:szybko.mp4 vcodec=libx264 preset=veryfast threads=2
ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 szybko.mp4
# oczekiwane: 640,360
```

`melt` bierze profil z nagłówka `<profile>` (tu 640×360), a Kdenlive — z właściwości
`kdenlive:docproperties.profile` (1280×720). Gdy wynik musi odpowiadać edytorowi, użyj
`kdenlive --render` albo podaj w melt `-profile` jawnie.

### Otwarcie projektu dla właściciela na ekranie :99

```bash przepis-bez-uruchomienia
# powód: otwiera okno na wspólnym ekranie :99 i czeka na człowieka
DISPLAY=:99 XAUTHORITY=/etc/danaco/ekran/ekran.xauth kdenlive /danaco-nexus/danaco-projects/film/projekt.kdenlive &
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| abort „could not connect to display” | brak ekranu albo grupy `ekran` | `QT_QPA_PLATFORM=offscreen` (także przy `--render`) |
| wynik w innym miejscu niż oczekiwany | ścieżka wyniku względna | ścieżka bezwzględna |
| czarne klatki w renderze | projekt z innego komputera, brakujące pliki | lista zasobów i poprawka `root` (skill `melt`, skrypt `zasoby-projektu.sh`) |
| inne wymiary niż w melt | profil projektu Kdenlive a nagłówek MLT | `kdenlive --render` albo jawny `-profile` w melt |
| setki wierszy diagnostyki na stderr | dziennik KDE i MLT | przekieruj do pliku; wynik sprawdzaj `ffprobe` |
| pliki ustawień w katalogu domowym | brak `XDG_CONFIG_HOME` | ustaw `XDG_*` na katalog konta w `/danaco-nexus/danaco-cache` |
| nastawy NVENC, VAAPI kończą się błędem | brak GPU | nastawy programowe (H.264, VP9, AV1) |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/projekt-wzorcowy.kdenlive` | wzorzec projektu (dwa cięcia jednego klipu, `@KATALOG@` do podstawienia) do prób renderu i jako punkt wyjścia do własnych projektów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kdenlive` · danaco-id-1140 · plik `SKILL.md`
