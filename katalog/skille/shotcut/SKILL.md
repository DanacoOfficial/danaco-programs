---
name: shotcut
description: "melt 7.41.0 (silnik MLT z paczki Shotcut) i Shotcut 26.8.1 (okienkowy edytor montażu, AppImage) na serwerze Danaco — jeden skill dla obu poleceń. melt bez okna renderuje projekty Shotcut i Kdenlive (MLT XML) oraz osie czasu budowane w wierszu poleceń: przycinanie i sklejanie klipów, przenikania, napisy i logo, wejścia z czerni i wyciszenia, lektor albo muzyka na drugiej ścieżce, wypalanie SRT, przyspieszenie, format pionowy 9:16, eksport MP4, WAV i klatek PNG. Shotcut służy do ręcznego montażu w oknie i do przygotowania projektu, który człowiek dokończy w edytorze. Sięgaj po ten skill, gdy pada „shotcut”, „melt”, „MLT”, „wyrenderuj projekt Shotcut albo Kdenlive bez okna”, „montaż programowy z pliku mlt”, „sklej klipy z przejściem w wierszu poleceń”, „dodaj napis albo logo do filmu”, „pokaz slajdów z obrazów”, „zrób wersję pionową”, „otwórz projekt .mlt w edytorze”."
---

# melt 7.41.0 i Shotcut 26.8.1 — montaż MLT bez okna i edytor okienkowy

Na serwerze Danaco całą pracę bez okna wykonuje `melt`: czyta pliki projektów MLT XML (Shotcut,
Kdenlive) albo buduje oś czasu z argumentów i koduje wynik przez FFmpeg z paczki. `shotcut` to ten sam
silnik z interfejsem Qt — agent uruchamia go tylko pod `xvfb-run` (podgląd projektu, zrzut okna), a do
renderu zawsze używa `melt`.

## 1. Do czego służy i kiedy go używać

Wpisy rejestru przypisane do tego skilla: `melt` („render projektu kdenlive albo shotcut bez okna”,
„montaż programowy z pliku mlt”, „sklej klipy z przejściem w wierszu poleceń”) i `shotcut` („ręczny
montaż w oknie na ekranie :99”, „otwarcie projektu Shotcut .mlt w edytorze”). Zadania z przepisów:
render projektu i kontrola jego plików (2, 3), montaż programowy i pokaz slajdów (5, 15), napis, logo
i SRT (4, 7, 10), dźwięk i tempo (8, 9, 12), formaty docelowe (6, 11, 13), obrazy i Lottie jako klipy
(14), projekt dla człowieka w Shotcut i podgląd okna (16, 17).

Trzy zasady, które wynikają z prób i obowiązują w każdym przepisie:

1. Filtry i producenci z modułu Qt (tekst `dynamictext`, `subtitle`, obrazy PNG przez `qimage`, Lottie
   przez `glaxnimate`) potrzebują platformy Qt. Przed `melt` dopisuj `QT_QPA_PLATFORM=offscreen` —
   działa tak samo jak `xvfb-run -a` (sprawdzone: identyczny obraz i odchylenie jasności klatki), ale nie uruchamia serwera X.
2. Zawsze podawaj `-consumer avformat:PLIK` — bez niego `melt` próbuje otworzyć okno SDL, kończy się
   kodem 0 i nie zapisuje niczego.
3. Kod wyjścia 0 niczego nie gwarantuje: brak tekstu, brakujący plik źródłowy, zła nazwa profilu i obce
   `root` kończą się sukcesem z wadliwym filmem. Po każdym renderze sprawdź wymiary, liczbę klatek
   i treść klatki (funkcje `klatki` i `odch` z sekcji 5).

### Kiedy NIE używać — alternatywy na tym serwerze

- Jeden plik bez osi czasu (konwersja, cięcie po czasie, skalowanie, zmiana kodeka) — `ffmpeg` (od 02.10.2026 = `ffmpeg9`, 9.0.2);
  sam start `melt` z jedną klatką trwa 1,7–3,4 s.
- Tekst na pojedynczym filmie filtrem drawtext — `ffmpeg9`.
- Automatyczne wycinanie ciszy albo bezruchu — `auto-editor`; umie oddać oś czasu do Shotcut
  i Kdenlive, którą potem renderuje `melt` (przepis 16).
- Animacje i grafika ruchoma z kodu — `manim`, `remotion`, `hyperframes`, `glaxnimate`, `synfig`;
  `melt` składa gotowe klipy, nie animuje kształtów.
- Kompozycja węzłowa, kluczowanie, śledzenie — `NatronRenderer`.
- Pion 9:16 z kadrem prowadzonym za osobą — `verthor`; `crop center=1` w `melt` tnie środek kadru
  (stałe przesunięcie daje `center_bias`), bez śledzenia.
- Napisy animowane słowo po słowie — `pycaps`.
- Montaż w Pythonie na klatkach i klipach — `python-wideo` (MoviePy, PySceneDetect).
- Przepakowanie bez kodowania (ścieżki, rozdziały, napisy jako strumień) — `mkvmerge`, `MP4Box`.
- GIF wysokiej jakości — `gifski`; normalizacja głośności do LUFS — `ffmpeg-normalize`.
- Ręczny montaż z podglądem na żywo — człowiek w oknie Shotcut na ekranie `:99` (konta z grupą `ekran`),
  nie agent.

## 2. Ścieżki na serwerze

| Element | Wartość na serwerze Danaco |
|---|---|
| Polecenie `melt` | `/danaco-nexus/danaco-programs/bin/melt` — nakładka `sh` (Qt `offscreen`, `LC_NUMERIC=C`) uruchamiająca `/danaco-nexus/danaco-programs/wideo/shotcut/program/app/usr/bin/melt` (skrypt `sh` z paczki) |
| Co ustawia skrypt `melt` | `LD_LIBRARY_PATH` (`…/usr/bin/lib`), `MLT_REPOSITORY` (`lib/mlt-7`), `MLT_DATA`, `MLT_PROFILES_PATH`, `MLT_MOVIT_PATH`, `FREI0R_PATH`, `LADSPA_PATH`, `PYTHONHOME`, `QT_PLUGIN_PATH`, `QML2_IMPORT_PATH`; potem uruchamia `bin/melt` → `melt-7` |
| Polecenie `shotcut` | `/danaco-nexus/danaco-programs/bin/shotcut` → dowiązanie do `…/program/app/AppRun` (plik ELF środowiska AppImage) |
| Co robi AppRun | czyta `app/shotcut.desktop` (`Exec=shotcut`), dopisuje katalogi paczki do `PATH`, `LD_LIBRARY_PATH` i `XDG_DATA_DIRS`, uruchamia skrypt `usr/bin/shotcut`; ten ustawia zmienne MLT jak wyżej, `LADSPA_PATH` tylko na wtyczki z paczki, przechodzi do katalogu programu i startuje `bin/shotcut` |
| Katalog programu | `/danaco-nexus/danaco-programs/wideo/shotcut` (580 MB): `README.md`, `program/app` w postaci z wydania — nie zmieniać |
| Wersje | `melt -version` → `melt 7.41.0`; `QT_QPA_PLATFORM=offscreen shotcut --version` → `Shotcut 26.8.1`. Plik `…/usr/bin/versions` podaje rewizje źródeł (mlt v7.40.0-27, shotcut v26.7.30, FFmpeg n8.1.2, x265 4.1, SVT-AV1 3.1.0, libvpx 1.15.2, opus 1.5.2, frei0r 3.2.3, movit 1.6.3, rubberband 4.0.0, vid.stab 1.1.2, OpenCV 4.14, whisper.cpp 1.8.3) — o wersji rozstrzygają binaria |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`: wpisy `melt` i `shotcut`, oba `status: dziala`, `zweryfikowano: 2026-09-29`, `skill: shotcut` |
| Próby z rejestru | `melt -version` — kod 0. `shotcut --version` bez ekranu — kod 134, `Aborted (core dumped)`; działa z `QT_QPA_PLATFORM=offscreen` albo pod `xvfb-run -a` |
| Moduły MLT | `…/usr/bin/lib/mlt-7`: 27 modułów, m.in. avformat, core, qt6, glaxnimate-qt6, kdenlive, plus, plusgpl, frei0r, movit, sox, rubberband, vidstab, opencv, xml |
| Dane MLT | `…/usr/bin/share/mlt-7`: `profiles/` (76 profili), `presets/` (113 presetów), opisy usług `.yml` |
| Konfiguracja | `melt` nie ma pliku konfiguracji — tylko zmienne (`MLT_PROFILE`, `QT_QPA_PLATFORM`). `shotcut`: `$HOME/.config/Meltytech/Shotcut.conf` i `$XDG_DATA_HOME/Meltytech/Shotcut/` albo jeden katalog `--appdata` (sekcja 3) |
| Ekran okienkowy | `:99` — gniazdo `/tmp/.X11-unix/X99` (`nobody:ekran`), xauth `/etc/danaco/ekran/ekran.xauth` → katalog `/etc/danaco/ekran` (`root:ekran`, 750) |
| Inne pliki paczki | `…/usr/bin/ffmpeg`, `ffprobe`, `ffplay`, `whisper-cli` — skrypty paczki Shotcut, nie polecenia rejestru; README każe wołać programy tylko z `/danaco-nexus/danaco-programs/bin` |
| Modele i dane | brak modeli; w `lib/` są biblioteki `libggml*` (whisper.cpp) bez plików modeli |

## 3. Pliki tymczasowe i pamięć podręczna

- `$TMPDIR` to `/danaco-nexus/danaco-cache/konta/$USER/tmp` (nieużywane pliki usuwa `systemd-tmpfiles` po 2 dniach).
  Próby i materiał testowy trzymaj tam, prawdziwe projekty i gotowe filmy — w katalogu projektu. Nigdy
  w katalogu domowym.
- `melt` zapisuje tylko to, co wskazujesz w `-consumer` (film, WAV, PNG, XML) albo w `-serialise`.
  Katalog docelowy musi istnieć — inaczej `Could not open '…'` albo `error writing video frame: -2`
  i kod 1.
- Moduł Qt przy rysowaniu tekstu buduje pamięć podręczną fontconfig. Przy środowisku serwera trafia ona
  do `$XDG_CACHE_HOME/fontconfig` (`/danaco-nexus/danaco-cache/konta/$USER/xdg/fontconfig`), a w podstawionym
  katalogu domowym nie powstał żaden plik. Bez `XDG_CACHE_HOME` fontconfig zapisał 225 plików
  w `$HOME/.cache/fontconfig` (dom podstawiony w `$TMPDIR`); na serwerze `$HOME/.cache` jest
  dowiązaniem do `/danaco-nexus/danaco-cache/konta/$USER/xdg`, więc i wtedy nic nie ląduje w domu. W sesji bez
  zmiennych serwera wczytaj je najpierw: `. /etc/profile.d/51-danaco-cache.sh`.
- `shotcut --version` i `--help` nie zapisują niczego.
- Okno Shotcut bez `--appdata`: ustawienia w `$HOME/.config/Meltytech/Shotcut.conf` (serwer nie
  ustawia `XDG_CONFIG_HOME`), dane w `$XDG_DATA_HOME/Meltytech/Shotcut/` — `db.sqlite3`, `thumbnails/`,
  `proxies/`, `recent.ini`, `shotcut-log.txt`. Z `--appdata KATALOG` wszystko (ustawienia jako
  `shotcut.ini`) trafia do wskazanego katalogu, a w domu nie powstaje nic. Do prób:
  `--appdata "$TMPDIR/shotcut-appdata"`; do stałej pracy: `--appdata /danaco-nexus/danaco-cache/konta/$USER/shotcut`.
- `Permission denied` przy katalogu domowym w próbach nie wystąpił. Gdyby Shotcut go zgłosił — użyj
  `--appdata`; gdyby fontconfig — ustaw `XDG_CACHE_HOME`. Praw katalogu domowego nie zmieniaj.
- Awaria `shotcut` bez ekranu (`Aborted (core dumped)`) nie zostawia pliku `core` w katalogu bieżącym:
  `core_pattern` przekazuje zrzut do apport, a `ulimit -c` wynosi 0 (w katalogu bieżącym nie
  pojawił się żaden plik).

## 4. Przegląd opcji i podkomend

### melt — opcje wiersza poleceń (`melt -help`)

| Opcja | Działanie |
|---|---|
| `-profile NAZWA` albo `-profile ./plik` | profil (wymiary, kl/s, proporcje, przeplot); działa też ścieżka do własnego pliku profilu |
| `-consumer avformat:PLIK [klucz=wartość]…` | wyjście do pliku przez FFmpeg; `xml:PLIK.mlt` zapisuje oś czasu zamiast renderu; `null` tylko przetwarza |
| `-filter USŁUGA[:arg]` | filtr na bieżącej ścieżce |
| `-attach-clip USŁUGA[:arg]` | filtr na ostatnim klipie — kilka takich filtrów działa obok siebie |
| `-attach USŁUGA[:arg]` | filtr „na wyjściu”; kolejny `-attach` zagnieżdża się w poprzednim filtrze |
| `-attach-track`, `-attach-cut` | filtr na ścieżce albo na cięciu |
| `-mix N` + `-mixer USŁUGA` | przejście długości N klatek między dwoma ostatnimi cięciami (skraca oś o N) |
| `-track`, `-audio-track` (`-hide-video`), `-video-track` (`-hide-audio`), `-null-track` | nowa ścieżka: zwykła, tylko dźwięk, tylko obraz, ukryta |
| `-transition USŁUGA [a_track=… b_track=…]` | przejście między ścieżkami (np. `mix` dla dźwięku) |
| `-blank N`, `-repeat N`, `-split N`, `-swap`, `-remove`, `-join N` | edycja listy cięć: przerwa, powtórzenie, podział, zamiana, usunięcie, złączenie |
| `-group klucz=wartość…`, `-chain`, `-link` | wspólne właściwości kilku klipów; łańcuch z linkami (`timeremap`, `crop`, …) |
| `-query [consumers\|producers\|filters\|transitions\|links\|profiles\|presets\|formats\|audio_codecs\|video_codecs]` | katalog usług; `-query filter=NAZWA` wypisuje parametry w YAML |
| `-serialise [PLIK]` | zapis argumentów do pliku tekstowego `.melt` bez renderu |
| `-progress`, `-progress2` | postęp; `-progress2` pisze każdą pozycję w nowej linii — dobre do dziennika |
| `-quiet`, `-silent`, `-verbose`, `-debug`, `-timings`, `-loglevel POZIOM` | poziom komunikatów (`-quiet` ukrywa też ostrzeżenia koderów) |
| `-repository`, `-setlocale`, `-getc`, `-jack`, `-version`, `-help` | katalog modułów, liczby wg locale, klawiatura, synchronizacja JACK, wersja, pomoc |

### Źródła (producenci) w argumentach

| Zapis | Znaczenie (próba) |
|---|---|
| `plik.mp4 in=N out=M` | cięcie; `out` jest włączne: `in=25 out=74` to 50 klatek |
| `color:red`, `color:#1a1a2e` | plansza w jednym kolorze |
| `projekt.mlt`, `projekt.kdenlive` | projekt MLT XML; `in=`/`out=` za nazwą renderuje fragment |
| `plik.melt` | plik zapisany przez `-serialise` |
| `plik.png` | obraz jako klip: z offscreen przez `qimage`, bez niego awaryjnie przez `avformat` z przekłamanymi kolorami |
| `timewarp:2.0:plik.mp4` | zmiana tempa; `warp_pitch=1` zachowuje wysokość dźwięku |
| `glaxnimate:anim.json` | animacja Lottie (wymaga offscreen) |
| `tone`, `count`, `noise`, `blank`, `hold`, `qtext`, `kdenlivetitle`, `pgm` | inni producenci z `-query producers` (niesprawdzone w tych próbach) |

### Konsument `avformat` — właściwości używane w przepisach

| Właściwość | Działanie |
|---|---|
| `vcodec=libx264` `crf=20` `preset=veryfast` | koder obrazu i jakość; bez `vcodec` do `.mp4` też powstał H.264 + AAC |
| `acodec=aac` `ab=192k`, `vb=4M` | koder dźwięku i osobne przepływności (3,995 Mb/s i 192 kb/s) |
| `b=4M` | wspólna przepływność — trafia też do AAC: `Too many bits … clamping to max` |
| `threads=2` | wątki kodera; domyślnie koder bierze wiele rdzeni (sekcja 7) |
| `real_time=-2` | 2 wątki przetwarzania bez gubienia klatek; wartość dodatnia włącza gubienie klatek (opis z `-query`) |
| `properties=YouTube` | preset z `share/mlt-7/presets/consumer/avformat` |
| `an=1`, `vn=1` | bez dźwięku, bez obrazu |
| `vcodec=png` | prawdziwy PNG; bez tego plik `.png` zawiera JPEG |
| `s=SZERxWYS` | tylko wymiary — proporcje pikseli i przeplot zostają z profilu |
| `f=`, `movflags=+faststart`, `g=`, `bf=`, `pix_fmt=` | kontener i parametry FFmpeg, jak w presetach |

### Zmienne środowiska

| Zmienna | Działanie |
|---|---|
| `QT_QPA_PLATFORM=offscreen` | moduł Qt pracuje bez serwera X |
| `MLT_PROFILE=vertical_hd_30` | profil domyślny zamiast PAL |
| `MLT_REPOSITORY`, `MLT_DATA`, `MLT_PROFILES_PATH`, `FREI0R_PATH`, `LADSPA_PATH` | ustawia nakładka — nie nadpisuj |
| `MLT_CONSUMER`, `MLT_PRODUCER`, `MLT_NORMALISATION`, `MLT_SLICES_COUNT`, `MLT_DEFAULT_PRODUCER_LENGTH` | nazwy z biblioteki `libmlt-7.so.7` (niesprawdzone) |

Katalog usług tej wersji (`melt -query …`): 13 konsumentów (m.in. avformat,
xml, null, sdl2, multi), 45 producentów, 1048 filtrów (357 lv2, 296 avfilter, 112 ladspa, 112 frei0r,
63 sox, 14 movit, 1 opencv i 93 własne MLT, np. `dynamictext`, `subtitle`, `watermark`, `crop`,
`brightness`, `volume`, `autofade`, `loudness`, `vidstab`), 59 przejść (`luma`, `mix`, `composite`,
`affine`, `qtblend`, 49 z frei0r), 303 linki, 76 profili, 113 presetów.

### shotcut — opcje (`QT_QPA_PLATFORM=offscreen shotcut --help`)

| Opcja `shotcut` | Działanie |
|---|---|
| `[PLIK]…` | pliki albo katalogi do otwarcia |
| `--appdata KATALOG` | jeden katalog na ustawienia i dane |
| `--noupgrade` | bez pytania o aktualizację |
| `--fullscreen`, `--clear-recent` | pełny ekran; czyszczenie listy ostatnich przy wyjściu |
| `--gpu`, `--experimental` | przetwarzanie GPU; menu dodatkowych filtrów (niesprawdzone) |
| `--glaxnimate` | uruchamia Glaxnimate zamiast Shotcut (niesprawdzone: w paczce jest tylko moduł MLT glaxnimate; osobny program `glaxnimate` ma własny skill) |
| `--QT_SCALE_FACTOR`, `--QT_SCREEN_SCALE_FACTORS`, `--QT_SCALE_FACTOR_ROUNDING_POLICY` | skalowanie interfejsu |
| `--SDL_AUDIODRIVER NAZWA` | sterownik dźwięku podglądu (alsa, pulseaudio, pipewire, jack, …) |
| `-v`, `--version`, `-h`, `--help`, `--help-all` | wersja i pomoc — bez ekranu tylko z `QT_QPA_PLATFORM=offscreen` |

## 5. Przepisy krok po kroku

Przepisy zakładają katalog roboczy z podkatalogami `media/` i `wyniki/`. Wszystkie przepisy sprawdzono
29.09.2026, a bloki kodu tej sekcji powtórzono dosłownie w czystym katalogu. Czasy zmierzono przy obciążeniu serwera 9–59 (średnia 1 min), więc traktuj je jako rząd
wielkości. Materiał próbny i funkcje kontrolne:

```bash
mkdir -p "$TMPDIR/montaz/media" "$TMPDIR/montaz/wyniki" && cd "$TMPDIR/montaz"
ffmpeg -v error -y -threads 2 -f lavfi -i testsrc2=s=1280x720:r=25:d=4 -f lavfi -i sine=f=440:d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest media/klip-a.mp4
ffmpeg -v error -y -threads 2 -f lavfi -i smptehdbars=s=1280x720:r=25:d=4 -f lavfi -i sine=f=880:d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest media/klip-b.mp4
ffmpeg -v error -y -threads 2 -f lavfi -i testsrc2=s=1920x1080:r=25:d=10 -f lavfi -i sine=f=440:d=10 -c:v libx264 -preset veryfast -threads 2 -pix_fmt yuv420p -c:a aac -shortest media/hd10.mp4
magick -size 240x90 xc:none -fill "#E0301E" -draw "roundrectangle 0,0 239,89 18,18" -fill white -pointsize 44 -gravity center -annotate +0+0 DANACO media/logo.png
# szerokość, wysokość, kl/s i zliczone klatki pierwszego strumienia obrazu
klatki() { ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 "$1"; }
# odchylenie standardowe jasności klatki N w skali 0-255; 0 oznacza klatkę jednolitą
odch() { ffmpeg -v error -y -i "$1" -vf "select=eq(n\,${2:-24})" -frames:v 1 -update 1 "$TMPDIR/klatka.png" && magick "$TMPDIR/klatka.png" -colorspace gray -format '%[fx:255*standard_deviation]\n' info:; }
```

### Przepis 1. Sprawdzenie silnika i domyślnego profilu

Cel: w kilka sekund upewnić się, że silnik działa, i zobaczyć, co robi bez profilu.

```bash
melt color:red out=48 -consumer avformat:wyniki/test.mp4
klatki wyniki/test.mp4
```

Wynik: kod 0, `720,576,25/1,49`, czas pliku 1,962 s. Bez `-profile` MLT bierze PAL 720×576
z przeplotem (koder pisze `interlace + weightp is not implemented`), a `out` jest włączne: `out=48` to
49 klatek. Komunikat `The MLT Qt module requires a X11 or Wayland environment` pojawia się przy każdym
wywołaniu bez offscreen — sam nie przerywa pracy, ale zapowiada, że filtry Qt nie zadziałają
(przepis 4). Ostrzeżenie o bibliotece JACK ze starszych wersji tego skilla już nie występuje:
`libjack.so.0` jest w systemie.

### Przepis 2. Render gotowego projektu Shotcut albo Kdenlive

Cel: zamienić projekt na film, najpierw na próbce, potem w całości z postępem w dzienniku.

```bash
melt projekt.mlt in=0 out=249 -consumer avformat:wyniki/probka.mp4 vcodec=libx264 preset=veryfast threads=2
melt -progress2 projekt.mlt -consumer avformat:wyniki/film.mp4 vcodec=libx264 crf=20 acodec=aac threads=2 2> wyniki/render.log
klatki wyniki/film.mp4
```

Wynik: projekt 1080p25 z dwoma planszami i przejściem `luma`, uruchomiony z innego katalogu bieżącego,
dał `1920,1080,25/1,50`. `in=25 out=49` na pliku projektu wyrenderowało 25 klatek. Projekt
`.kdenlive` z `auto-editor` wyrenderował się bez Kdenlive: 111 klatek, obraz obecny. `-progress2`
zapisało 36 linii w rodzaju `Current Frame: 249, percentage: 99`. Jeśli projekt zawiera napisy,
obrazy PNG albo Lottie, dopisz przed `melt` `QT_QPA_PLATFORM=offscreen`.

### Przepis 3. Projekt z innego komputera — brakujące pliki i atrybut root

Cel: przed renderem wykryć pliki, których nie ma na serwerze, bo `melt` ich nie zgłasza błędem.

```bash
zasoby() {
  local p=$1 root r f
  root=$(grep -o '<mlt [^>]*root="[^"]*"' "$p" | sed 's/.*root="//;s/"$//')
  [ -n "$root" ] || root=$(dirname "$(readlink -f "$p")")
  echo "root: $root"
  grep -o '<property name="resource">[^<]*' "$p" | sed 's/.*">//' | sort -u | while read -r r; do
    case "$r" in color:*|colour:*|'#'*|0x*|black) continue ;; esac
    case "$r" in /*) f=$r ;; *) f=$root/$r ;; esac
    if [ -e "$f" ]; then echo "OK    $f"; else echo "BRAK  $f"; fi
  done
}
zasoby projekt.mlt
sed "s#root=\"[^\"]*\"#root=\"$PWD\"#" projekt.mlt > projekt-lokalny.mlt
```

Co się dzieje bez kontroli: klip wskazujący nieistniejący plik daje `[producer_xml] failed to load
producer "…"`, kod 0 i pełną długość filmu, ale w jego miejscu czarne klatki (średnie RGB 0,0,0)
i ciszę (szczyt `-inf` dB). Projekt z `root="/home/ktos/Wideo"` wyrenderował się w całości
czarny. Bez atrybutu `root` ścieżki względne liczą się od katalogu pliku projektu, niezależnie
od katalogu bieżącego. Funkcja `zasoby` wskazała dokładnie te braki w czterech projektach;
plansze `color:` i `#RRGGBB` pomija, więc projekt z samych plansz wypisze tylko `root`.
Poprawiony projekt zapisuj do nowego pliku, jak w ostatniej linii (uruchomionej w katalogu z materiałem
o tym samym układzie podkatalogów): na projekcie z obcym `root` dała `root` równy katalogowi bieżącemu, dwa
wpisy `OK` i render 75 klatek z treścią.

### Przepis 4. Napis na obrazie bez ekranu

Cel: napis albo kod czasowy, który na pewno jest widoczny.

```bash
QT_QPA_PLATFORM=offscreen melt color:black out=48 -filter dynamictext:"Danaco" fgcolour="#FFFFFFFF" bgcolour="#00000000" size=96 -consumer avformat:wyniki/napis.mp4
odch wyniki/napis.mp4
```

| Wariant (plansza czarna, klatka 24) | Komunikaty | Odchylenie |
|---|---|---|
| bez offscreen i bez xvfb-run | `QT or GTK modules required for text.` `Unable to create text filter.`, kod 0 | 0 — brak tekstu |
| `xvfb-run -a`, domyślne kolory | brak | 0 — czarny tekst na czarnym |
| `xvfb-run -a`, `fgcolour="#FFFFFFFF"` | brak | 32,26 |
| `xvfb-run -a`, domyślne kolory, plansza biała | brak | 33,41 |
| `QT_QPA_PLATFORM=offscreen`, jawne kolory | brak | 32,26 — obraz jak z `xvfb-run -a` |

Przyczyna niewidocznego tekstu: domyślny `fgcolour` filtra to `0x000000ff` (czarny), `bgcolour`
`0x00000020`. Kolor z `#` zapisuje się jako `#AARRGGBB` (najpierw alfa): `bgcolour="#80000000"` dało
półprzezroczyste czarne tło pod tekstem. Argument może zawierać słowa kluczowe `#timecode#`,
`#frame#`, `#localtime %H:%M#`, `#resource#` i dowolną właściwość klatki; położenie: `halign=center`,
`valign=bottom`, `geometry=`. Klatkę sprawdzono też naocznie: bez offscreen pusta, z offscreen napis
„Danaco” w lewym górnym rogu.

### Przepis 5. Sklejanie klipów z przycięciem i przenikaniem

Cel: fragmenty kilku nagrań w jednym filmie, z przejściem albo bez.

```bash
melt -profile atsc_720p_25 media/klip-a.mp4 in=25 out=74 media/klip-b.mp4 in=0 out=49 -consumer avformat:wyniki/sklejka.mp4 vcodec=libx264 crf=20 preset=veryfast acodec=aac ab=128k
melt -profile atsc_720p_25 media/klip-a.mp4 in=25 out=74 media/klip-b.mp4 in=0 out=49 -mix 25 -mixer luma -consumer avformat:wyniki/przenikanie.mp4 vcodec=libx264 crf=20 preset=veryfast threads=2
klatki wyniki/przenikanie.mp4
```

Wynik: sklejka ma 100 klatek i dźwięk w obu połowach (szczyt −20,6 dB i −16,7 dB). Z `-mix 25`
wychodzi 75 klatek — przejście nakłada końcówkę pierwszego klipu na początek drugiego; dwie
plansze po `out=48` z `-mix 12` dały 49+49−12 = 86 klatek. `luma` bez pliku maski działa jak
przenikanie: klatka w środku przejścia dwóch jednolitych plansz jest jednolita (odchylenie 0).
Przy trzech i więcej klipach `-mix` wstawiaj po każdym kolejnym klipie (przepis 15).

### Przepis 6. Format pionowy 9:16 bez pasów i bez przeplotu

Cel: wersja 1080×1920 z poziomego nagrania, z pikselami kwadratowymi.

```bash
printf '%s\n' 'description=Pion 1080x1920 25 fps' 'frame_rate_num=25' 'frame_rate_den=1' 'width=1080' 'height=1920' 'progressive=1' 'sample_aspect_num=1' 'sample_aspect_den=1' 'display_aspect_num=9' 'display_aspect_den=16' 'colorspace=709' > pion_1080x1920_25
melt -profile ./pion_1080x1920_25 media/klip-a.mp4 out=49 -attach-clip crop center=1 -consumer avformat:wyniki/pion.mp4 vcodec=libx264 crf=23 acodec=aac
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,sample_aspect_ratio,display_aspect_ratio,field_order -of compact=p=0 wyniki/pion.mp4
```

Wynik: `1080,1920,25/1,50`, SAR 1:1, DAR 9:16, `field_order=progressive`, kadr wypełniony
środkiem obrazu. Wbudowany `-profile vertical_hd_30` (albo `MLT_PROFILE=vertical_hd_30`) daje
1080×1920 przy 30 kl/s, a klip 16:9 bez `crop center=1` dostaje czarne pasy u góry i u dołu.
Stary sposób `s=1080x1920` na domyślnym profilu jest błędny: wymiary się zgadzają, ale plik ma SAR 16:15,
DAR 3:5 i przeplot `tt`, więc odtwarzacze pokażą go rozciągniętego.

### Przepis 7. Logo i kilka filtrów naraz

Cel: logo w rogu i kod czasowy na tym samym filmie.

```bash
QT_QPA_PLATFORM=offscreen melt -profile atsc_720p_25 media/klip-a.mp4 -attach-clip watermark:media/logo.png composite.rect="1020 610 240 90" -attach-clip dynamictext:"#timecode#" fgcolour="#FFFFFFFF" bgcolour="#80000000" size=48 halign=center valign=bottom -consumer avformat:wyniki/logo-i-czas.mp4 vcodec=libx264 preset=veryfast crf=20 threads=2
ffmpeg -v error -y -i wyniki/logo-i-czas.mp4 -vf "select=eq(n\,50)" -frames:v 1 -update 1 wyniki/logo-klatka.png
magick wyniki/logo-klatka.png -format '%[pixel:p{1030,620}]\n' info:
```

`composite.rect` to `x y szerokość wysokość` w pikselach profilu. Sam `watermark` dał w pikselu logo
`srgb(226,45,28)` przy źródle `(224,48,30)`. Pułapka: `-attach dynamictext … -attach watermark …`
zgubiło logo (piksel równy źródłu), a `-attach dynamictext … -attach brightness …` —
przyciemnienie. Zapis tej linii do XML pokazał przyczynę: drugi `-attach` ląduje wewnątrz
pierwszego filtra, a `dynamictext` nie wykonuje zagnieżdżonych filtrów. Z `-attach-clip` oba
filtry są rodzeństwem i działają (logo i tekst obecne).

### Przepis 8. Wejście z czerni, wyjście w czerń i wyciszenie

Cel: łagodny początek i koniec obrazu i dźwięku bez liczenia długości klipu.

```bash
melt -profile atsc_720p_25 media/klip-a.mp4 -attach-clip brightness level="0=0;24=1;-25=1;-1=0" -attach-clip volume level="0=-60;24=0;-25=0;-1=-60" -consumer avformat:wyniki/czern.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Klatki kluczowe mają postać `klatka=wartość;…`; liczby ujemne liczą od końca (`-1` to ostatnia klatka).
`brightness level` to mnożnik 0–1, `volume level` — wzmocnienie w dB. Wynik wejścia: średnia
jasność klatki 0 = 0, klatki 12 = 55, klatki 40 = 127 przy źródle 128; dźwięk na początku −74,9 dB RMS,
po 2 s −24,1 dB. Wyjście: klatki 80, 90, 99 mają jasność 97, 37 i 0.
Polecenie w tym brzmieniu dało: jasność klatek 0/12/40/80/99 = 0/55/127/97/0, dźwięk −74,9 dB
na początku i −72,1 dB od 3,7 s. `brightness` dołączony
przez `-filter` dał całkowicie czarną klatkę — przyczyny nie ustalono, więc do przejść używaj
`-attach-clip` i sprawdzaj klatki.

### Przepis 9. Lektor albo muzyka na drugiej ścieżce

Cel: dołożyć nagranie (np. z `piper`) do dźwięku filmu.

```bash
ffmpeg -v error -y -f lavfi -i "sine=f=300:d=3,volume=0.5" -ar 48000 media/lektor.wav
melt -profile atsc_720p_25 media/klip-a.mp4 -audio-track media/lektor.wav -transition mix a_track=0 b_track=1 sum=1 always_active=1 -consumer avformat:wyniki/z-lektorem.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Wynik: 100 klatek, 4,01 s (długość dłuższej ścieżki); w dźwięku są oba tony — 300 Hz z lektora
i 440 Hz z klipu (pomiar widma). `sum=1` dodaje próbki bez domyślnego ściszenia obu źródeł o połowę;
przy głośnych nagraniach pilnuj przesterowania. Poziom lektora ustawisz filtrem `volume` na klipie WAV
(niesprawdzone w tym układzie; sam filtr `volume` — przepis 8).

### Przepis 10. Napisy SRT wypalone w obraz

Cel: stałe napisy z pliku SRT, także z polskimi znakami.

```bash
printf '1\n00:00:00,500 --> 00:00:02,000\nZażółć gęślą jaźń\n\n2\n00:00:02,200 --> 00:00:03,800\nDruga linia napisów\n' > media/napisy.srt
QT_QPA_PLATFORM=offscreen melt -profile atsc_720p_25 media/klip-a.mp4 -attach-clip subtitle resource=media/napisy.srt fgcolour="#FFFFFFFF" olcolour="#FF000000" outline=3 size=56 -consumer avformat:wyniki/z-napisami.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Wynik: 100 klatek, napis „Zażółć gęślą jaźń” z poprawnymi znakami (klatka 30 obejrzana).
Domyślne pole `geometry` to `20%/80%:60%x20%`, tekst stoi przy lewej krawędzi pola. Filtr ma ten sam
domyślny czarny `fgcolour` co `dynamictext`, więc kolor podawaj zawsze. Plik SRT z transkrypcji
przygotuje `whisperx` (tu niesprawdzone — SRT napisany ręcznie).

### Przepis 11. Klatka PNG, sekwencja klatek, sam dźwięk, sam obraz

Cel: miniatura, klatki do dalszej obróbki albo oddzielne ścieżki.

```bash
melt -profile atsc_720p_25 media/klip-a.mp4 in=50 out=50 -consumer avformat:wyniki/kadr.png vcodec=png update=1
mkdir -p wyniki/klatki && melt -profile atsc_720p_25 media/klip-a.mp4 in=0 out=9 -consumer avformat:wyniki/klatki/k%04d.png vcodec=png
melt media/klip-a.mp4 media/klip-b.mp4 -consumer avformat:wyniki/tylko-audio.wav vn=1 acodec=pcm_s16le
melt media/klip-a.mp4 out=49 -consumer avformat:wyniki/tylko-obraz.mp4 an=1 vcodec=libx264 preset=veryfast
```

Wynik: `kadr.png` to PNG 1280×720 — bez `vcodec=png` plik o tej nazwie był JPEG-iem
(`file` pokazuje `JPEG image data`). Bez `update=1` mukser image2 ostrzega `The specified filename … does
not contain an image sequence pattern`, choć plik powstaje; z `update=1` ostrzeżenia nie ma.
Sekwencja dała 10 plików `k0001.png`…`k0010.png` — numeracja od 1; do nieistniejącego katalogu `melt` nie zapisze niczego i zwróci kod 1. WAV: `pcm_s16le`,
48 kHz, 2 kanały, 8,0 s. Plik z `an=1` ma tylko strumień obrazu.

### Przepis 12. Przyspieszenie klipu z zachowaniem wysokości dźwięku

```bash
melt -profile atsc_720p_25 timewarp:2.0:media/klip-a.mp4 warp_pitch=1 -consumer avformat:wyniki/szybciej.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
```

Wynik: klip 4 s skrócił się do 50 klatek (2,005 s). Bez `warp_pitch=1` ton 440 Hz przeszedł w 880 Hz,
z nim zostało 440 Hz. Spowolnienia (`timewarp:0.5:`) nie sprawdzano.

### Przepis 13. Presety eksportu, przepływność i wątki

```bash
melt -query presets | grep 'consumer/avformat/' | head -20
melt -quiet -profile atsc_1080p_25 media/hd10.mp4 -consumer avformat:wyniki/youtube.mp4 properties=YouTube threads=2
melt -quiet -profile atsc_1080p_25 media/hd10.mp4 -consumer avformat:wyniki/4mbit.mp4 vcodec=libx264 preset=veryfast threads=2 vb=4M acodec=aac ab=192k
```

Presety to pliki `klucz=wartość` w `…/share/mlt-7/presets/consumer/avformat/` (np. `YouTube`,
`x264-medium`, `webm`, `AV1`, `SVT-AV1`, `GIF`, `stills/PNG`, `ten_bit/ProRes HQ`). `YouTube` ustawia
MP4 z `movflags=+faststart`, H.264 High `preset=fast crf=23`, AAC 384k i `threads=0`. Wynik:
profil High, 2 klatki B; sam preset zajął 424% CPU i 1,4 GB RAM, z dopisanym `threads=2` — 253% i 700 MB
(właściwość po `properties=` nadpisuje preset). Osobne `vb=4M ab=192k` dały 3,995 Mb/s i 192 kb/s bez
ostrzeżeń; wspólne `b=4M` wywołuje `Too many bits 85333.333333 > 12288 per frame requested` od AAC.

### Przepis 14. Obraz PNG i animacja Lottie jako klipy

```bash
QT_QPA_PLATFORM=offscreen melt -profile atsc_720p_25 media/logo.png out=49 -consumer avformat:wyniki/plansza.mp4 vcodec=libx264 preset=veryfast
printf '%s\n' '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400">' '<rect x="0" y="0" width="400" height="400" fill="#16213e"/>' '<circle cx="200" cy="200" r="120" fill="#E0301E"/>' '</svg>' > media/znak.svg
lottie-convert media/znak.svg media/znak.json --svg-n-frames 50 --svg-framerate 25
QT_QPA_PLATFORM=offscreen melt -profile atsc_720p_25 glaxnimate:media/znak.json -consumer avformat:wyniki/animacja.mp4 vcodec=libx264 preset=veryfast threads=2
```

Wynik: z offscreen PNG wczytał producent `qimage` i czerwień logo wyszła `srgb(205,27,30)` przy źródle
`(224,48,30)`; bez offscreen MLT sięgnął awaryjnie po `avformat` i dał `srgb(182,23,42)` z szarym zamiast
białego tekstem (oba pliki oznaczone BT.709). Obraz jest skalowany do kadru z zachowaniem proporcji.
Lottie: 50 klatek, w środku kadru `srgb(222,46,28)`; bez offscreen `The MLT Glaxnimate module
requires a X11 or Wayland environment`, kod 1, brak pliku.

### Przepis 15. Oś czasu zapisana jako XML, plik .melt i pokaz slajdów z Pythona

```bash
melt -profile atsc_720p_25 media/klip-a.mp4 in=25 out=74 media/klip-b.mp4 in=0 out=49 -mix 25 -mixer luma -consumer xml:os.mlt
melt color:red out=24 color:blue out=24 -mix 10 -mixer luma -serialise wyniki/os.melt
melt -quiet wyniki/os.melt -consumer avformat:wyniki/z-pliku-melt.mp4
```

`-consumer xml:` zapisuje oś bez renderu; w nagłówku stoi `root` równy katalogowi bieżącemu, a ścieżki
są względne. Render tego XML dał te same 75 klatek co render wprost. Konsument `xml` ma też
`no_root=1`, `no_meta=1`, `root=KATALOG` (z `-query consumer=xml`). `-serialise` zapisało argumenty po
jednym w linii i komunikat `Project saved as wyniki/os.melt.`; render pliku `.melt` — 40 klatek.
Pokaz slajdów z listy obrazów w Pythonie (trzy PNG po 75 klatek i `-mix 12` = 201 klatek):

```python
import os, subprocess
slajdy = ["media/slajd1.png", "media/slajd2.png", "media/slajd3.png"]
args = ["melt", "-quiet", "-profile", "atsc_720p_25"]
for i, plik in enumerate(slajdy):
    args += [plik, "out=74"] + (["-mix", "12", "-mixer", "luma"] if i else [])
env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
subprocess.run(args + ["-consumer", "xml:wyniki/pokaz.mlt"], check=True, env=env)
subprocess.run(["melt", "-quiet", "wyniki/pokaz.mlt", "-consumer", "avformat:wyniki/pokaz.mp4",
                "vcodec=libx264", "preset=veryfast", "crf=20", "threads=2", "an=1"], check=True, env=env)
```

### Przepis 16. Projekt do dalszej edycji w Shotcut

Cel: oddać człowiekowi plik, który otworzy się w Shotcut na osi czasu, a nie jako pojedynczy klip.

```bash
melt -profile atsc_720p_25 media/klip-a.mp4 in=25 out=74 media/klip-b.mp4 in=0 out=49 -consumer xml:szkic-ciec.mlt
sed -e 's#^\(  <tractor id="tractor0"[^>]*>\)$#\1\n    <property name="shotcut">1</property>#' -e 's#^\(  <playlist id="playlist0">\)$#\1\n    <property name="shotcut:video">1</property>\n    <property name="shotcut:name">V1</property>#' szkic-ciec.mlt > projekt-ciecia.mlt
auto-editor "$PWD/media/mowa.mp4" --export shotcut -o wyniki/ae-shotcut --no-open
```

Co pokazały zrzuty okna Shotcut 26.8.1:

| Plik | Jak się otworzył |
|---|---|
| zwykły XML z `melt` | jako „Klip źródłowy”, oś czasu pusta |
| XML z dopisanymi `shotcut=1` (główny `tractor`) i `shotcut:video`, `shotcut:name` (ścieżka), same cięcia | projekt, ścieżka V1, 00:00:04.000 — tyle samo co render `melt` |
| to samo z `-mix` (główny `tractor1`) | projekt, ale 00:00:05.000 i trzy odcinki, a `melt` renderuje ten plik do 3 s |
| XML zapisany w innym katalogu niż jego `root` | okno „W twoim projekcie brakuje plików” — Shotcut liczy ścieżki od katalogu pliku |
| `auto-editor --export shotcut` | projekt, V1 z dwoma klipami, 00:00:04.400 |

Zasady: zapisuj XML w katalogu, który jest jego `root` (tam, skąd uruchamiasz `melt`), dla Shotcut buduj
same cięcia, a przejścia niech człowiek doda w edytorze. `auto-editor` wpisuje ścieżkę wejścia tak, jak
ją podano: ze ścieżką względną `melt` wyrenderował czarny obraz, z `$PWD/…` — poprawne 4,416 s
zamiast 6 s z wyciętą ciszą.

### Przepis 17. Okno Shotcut bez ekranu — zrzut do kontroli projektu

Cel: zobaczyć, jak projekt wygląda w edytorze, bez dostępu do ekranu `:99`.

```bash
mkdir -p "$TMPDIR/shotcut-appdata"
timeout 90 xvfb-run -a -s "-screen 0 1600x900x24" bash -c 'shotcut --noupgrade --appdata "$TMPDIR/shotcut-appdata" "$PWD/projekt-ciecia.mlt" > wyniki/shotcut.log 2>&1 & sleep 20; magick import -window root wyniki/okno.png; kill $!'
```

Ścieżka do projektu musi być bezwzględna: skrypt startowy Shotcut przechodzi do katalogu programu, więc
`projekt-ciecia.mlt` bez `$PWD/` zamienił się w `…/program/app/usr/bin/projekt-ciecia.mlt`, dziennik
zapisał `Błąd otwierania`, a zrzut pokazał tylko ekran startowy. Wynik z pełną ścieżką: okno
z polskim interfejsem po 20–25 s, projekt na osi czasu, zrzut 1600×900, zamknięcie sygnałem TERM daje
kod 143. Dziennik `shotcut-log.txt` w katalogu `--appdata` zawiera
`graphics backend = OpenGL`, `GPU processing false` i `Failed to initialize SDL: Could not setup
connection to PulseAudio` — podgląd nie ma dźwięku. Na stderr pojawia się też `libDeckLinkAPI.so: cannot
open shared object file` (brak kart DeckLink, bez znaczenia). Tryb okienkowy na `:99` wymaga odczytu
`/etc/danaco/ekran/ekran.xauth`: konto `admin` figuruje w grupie `ekran` (`getent group ekran`), ale bieżąca
sesja jej nie ma (`id -Gn` → `admin`), więc odczyt nie działa. Dla konta z grupą `ekran` w sesji
wywołanie wyglądałoby tak (niesprawdzone — w tej sesji brak dostępu):
`DISPLAY=:99 XAUTHORITY=/etc/danaco/ekran/ekran.xauth shotcut --appdata /danaco-nexus/danaco-cache/konta/$USER/shotcut "$PWD/projekt.mlt"`.

## 6. Integracja z innymi programami serwera

- `ffprobe` i `ffmpeg` (9.0.2, `/danaco-nexus/danaco-programs/bin` → `wideo/ffmpeg-9`; 7.0.2 usunięto 02.10.2026) — materiał próbny, kontrola
  wyniku (`klatki`, `odch`, `astats` na poziom dźwięku) i wycinanie klatek. FFmpeg n8.1.2 z paczki
  Shotcut koduje wewnątrz `melt`; jego skryptów powłoki z katalogu programu nie wołaj.
- `magick` — logo i plansze, piksel `%[pixel:p{x,y}]`, odchylenie jasności, `magick import -window root`
  do zrzutu okna pod Xvfb (przepis 17).
- `xvfb-run` (`/usr/bin/xvfb-run`) — okno Shotcut bez ekranu; dla `melt` zamiennik offscreen.
- `auto-editor` 31.6 — `--export shotcut` i `--export kdenlive` oddają oś czasu z wyciętą ciszą, którą
  `melt` renderuje; ścieżkę wejścia podawaj bezwzględną.
- `lottie-convert` → producent `glaxnimate:` w `melt`; samodzielne animacje robi program
  `glaxnimate` (osobny skill).
- `python-wideo` — OpenTimelineIO 0.18.1 ma tylko adaptery `otio_json`, `otiod`, `otioz`, więc nie
  zapisze MLT; oś dla `melt` buduj listą argumentów w Pythonie (przepis 15).
- `piper` → WAV → `-audio-track` (przepis 9; mechanizm sprawdzony na WAV z `ffmpeg`, sam `piper`
  w tych próbach nieuruchamiany). `whisperx` → SRT → filtr `subtitle` (przepis 10; `whisperx`
  nieuruchamiany). `ffmpeg-normalize` — głośność gotowego eksportu do LUFS (nieuruchamiany).
- `verthor` — pion 9:16 ze śledzeniem obiektu, gdy `crop center=1` (przepis 6) ucina ważną treść.
- `bramka` nie uruchamia ani `melt`, ani `shotcut` (w `/danaco-nexus/danaco-programs/kod/bramka/bramka/*.py` nie ma
  odwołań) — to nie są narzędzia do kodu.

## 7. Wydajność

| Próba | Obciążenie | Czas | CPU | Pamięć (maxRSS) |
|---|---|---|---|---|
| start: 1 klatka do `null` (3 powtórzenia) | 59 | 2,94–3,38 s | — | 185 MB |
| start: 1 klatka do `null` | 11 | 1,69 s | — | 185 MB |
| 1080p25, 10 s, `libx264 preset=veryfast crf=20`, wątki domyślne | 13 | 2,91 s | 359% | 1,30 GB |
| to samo z `threads=2` | 14 | 3,45 s | 284% | 675 MB |
| `threads=2 real_time=-2` | 13 | 3,49 s | 279% | 686 MB |
| `threads=2` + `dynamictext` + `watermark`, offscreen | 12 | 5,64 s | 199% | 629 MB |
| preset `YouTube` (`preset=fast`, `threads=0`) | 9 | 3,15 s | 424% | 1,42 GB |
| preset `YouTube` + `threads=2` | 10 | 4,89 s | 253% | 700 MB |

- Narzut startu (1,7–3,4 s, 185 MB) dominuje przy krótkich klipach: pojedyncze rendery klipów 2–4 s
  trwały 1,6–2,6 s łącznie. Wiele krótkich renderów łącz w jedną oś czasu zamiast wołać `melt` w pętli.
- Bez `threads=` koder bierze wiele rdzeni i dwukrotnie więcej pamięci; na obciążonym serwerze dawaj
  `threads=2`. `real_time=-2` nie zmienił czasu w tej próbie; dodatniego `real_time` do plików nie używaj
  (włącza gubienie klatek).
- Filtr `brightness` ma parametr `threads` (0 = liczba plasterków, domyślnie liczba rdzeni — opis
  z `-query`); zmienna `MLT_SLICES_COUNT` istnieje w bibliotece, jej działania nie mierzono.
- Okno Shotcut pod Xvfb było gotowe do zrzutu po 20 s; dokładnego czasu startu nie mierzono.
- Materiału dłuższego niż 10 s nie mierzono (niesprawdzone). Długie projekty renderuj najpierw na próbce
  `in=…`/`out=…` (przepis 2), a pełny render puszczaj z `-progress2` i `timeout`.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Film bez napisu, kod 0, `QT or GTK modules required for text.` | moduł Qt bez X11/Wayland | `QT_QPA_PLATFORM=offscreen` przed `melt` albo `xvfb-run -a melt …` |
| Napis niewidoczny na ciemnym tle, brak komunikatów | domyślny `fgcolour=0x000000ff` (czarny) | zawsze jawne `fgcolour`, np. `#FFFFFFFF` |
| Czarne klatki i cisza w części filmu, kod 0, `[producer_xml] failed to load producer` | brak pliku źródłowego | funkcja `zasoby` (przepis 3), dostarcz plik, popraw ścieżkę |
| Cały film czarny, pełna długość | `root` wskazuje katalog z innego komputera | `sed` z `$PWD` na `root` do nowego pliku albo usunięcie `root` |
| Czarny obraz z osi `auto-editor` | ścieżka względna liczona od katalogu pliku XML | wejście `auto-editor` jako `$PWD/…` |
| 720×576 zamiast oczekiwanych wymiarów, `Failed to open properties file …/profiles/hdv_540_25p` | nieistniejąca nazwa profilu, cichy powrót do PAL | nazwy z `melt -query profiles` |
| Pion 1080×1920 rozciągnięty, DAR 3:5, przeplot | `s=` na domyślnym profilu PAL | profil pionowy albo własny plik profilu (przepis 6) |
| Nic nie powstaje, `Failed to initialize SDL: No available video device`, kod 0 | brak `-consumer` — domyślny podgląd SDL | zawsze `-consumer avformat:PLIK` |
| Brak logo albo drugiego efektu, kod 0 | drugi `-attach` zagnieżdżony w `dynamictext` | `-attach-clip` dla każdego filtra |
| Klatka całkiem czarna po `-filter brightness level=0.5` | niewyjaśnione (`-attach brightness` samo działało) | `-attach-clip`, kontrola klatki |
| Plik `.png` jest JPEG-iem | domyślny koder obrazu dla image2 | `vcodec=png` |
| `Could not open '…'` albo `error writing video frame: -2`, kod 1 | katalog docelowy nie istnieje | `mkdir -p` przed renderem |
| `Too many bits … per frame requested, clamping to max` | `b=` trafia też do AAC | `vb=` dla obrazu, `ab=` dla dźwięku |
| Przekłamane kolory planszy PNG | PNG wczytany awaryjnie przez `avformat` | offscreen — wczyta go `qimage` |
| `The MLT Glaxnimate module requires a X11 or Wayland environment`, kod 1 | Lottie bez platformy Qt | `QT_QPA_PLATFORM=offscreen` |
| Po przyspieszeniu dźwięk o oktawę wyżej | `timewarp` bez kompensacji | `warp_pitch=1` |
| `shotcut --version`: `could not connect to display`, `Aborted (core dumped)`, kod 134 | brak ekranu dla Qt xcb | `QT_QPA_PLATFORM=offscreen shotcut --version`; okno tylko pod `xvfb-run -a` |
| `dirname: …/libsystemd.so.0: version LIBSYSTEMD_254 not found` i `sed: … brak poprzedniego wyrażenia regularnego` przy każdym `shotcut` | skrypt `usr/bin/shotcut` woła `dirname` po ustawieniu `LD_LIBRARY_PATH` na bibliotekę z paczki, więc czyszczenie `XDG_DATA_DIRS` się nie udaje | nieszkodliwe, pomiń |
| Shotcut pokazuje ekran startowy, w `shotcut-log.txt` `Błąd otwierania/danaco/programy/wideo/shotcut/program/app/usr/bin/…` | skrypt startowy robi `cd` do katalogu programu, ścieżka względna liczy się od niego | podawaj projekt jako `"$PWD/plik.mlt"` |
| `The specified filename '….png' does not contain an image sequence pattern` | mukser image2 bez wzorca `%04d` | dla jednej klatki `update=1` |
| W Shotcut okno „W twoim projekcie brakuje plików” | XML w innym katalogu niż `root` | zapisz projekt w katalogu `root` |
| Plik z `melt` otwiera się w Shotcut jako „Klip źródłowy” | brak znaczników projektu Shotcut | dopisz `shotcut=1` i `shotcut:video`/`shotcut:name` (przepis 16) |

## 9. Checklista

- [ ] Środowisko serwera wczytane (`XDG_CACHE_HOME`, `TMPDIR`); próby w `$TMPDIR`, wynik w projekcie.
- [ ] Projekt z zewnątrz: `zasoby projekt.mlt` bez linii `BRAK`, `root` pasuje do serwera.
- [ ] Profil podany jawnie (`-profile …`) i sprawdzony w `melt -query profiles`; pion — profil pionowy.
- [ ] Jest `-consumer avformat:…` i istnieje katalog docelowy.
- [ ] Napisy, PNG, Lottie, SRT: `QT_QPA_PLATFORM=offscreen` i jawny `fgcolour`.
- [ ] Kilka filtrów: każdy przez `-attach-clip`, nie łańcuch `-attach`.
- [ ] `threads=2` na koderze (także po `properties=…`); `vb=`/`ab=` zamiast `b=`.
- [ ] Długi projekt: najpierw próbka `in=`/`out=`, potem całość z `-progress2` i `timeout`.
- [ ] Po renderze `klatki` (wymiary, kl/s, liczba klatek zgodna z rachunkiem `out` włącznie i `-mix`),
      `odch` albo piksel na klatce z napisem lub logo, poziom dźwięku w obu połowach.
- [ ] Plik dla człowieka do Shotcut: znaczniki projektu, XML w katalogu `root`, bez `-mix`, zrzut okna
      z `xvfb-run` przed oddaniem.
- [ ] Shotcut uruchamiany z `--appdata`, żeby nic nie trafiało do katalogu domowego.

## 10. Ścieżka nauki

1. **Silnik i klatki.** Przepis 1, potem sklejka z przepisu 5. Ćwiczenie: przed renderem zapisz, ile
   klatek wyjdzie z `color:blue out=30 color:green out=30 -mix 10` (odpowiedź: 31+31−10 = 52), potem
   sprawdź funkcją `klatki`. Cel: rachunek `out` włącznie i skracania przez `-mix` bez zgadywania.
2. **Profile i formaty.** Przepisy 6, 11 i 13. Ćwiczenie: ten sam klip jako poziomy 1080p (`atsc_1080p_25`),
   pionowy z własnego pliku profilu i kadr PNG; porównaj `ffprobe` (SAR, DAR, `field_order`)
   z wariantem `s=1080x1920` z przepisu 6.
3. **Warstwy.** Przepisy 4, 7, 8 i 10. Ćwiczenie: kod czasowy u dołu, logo w rogu, wejście z czerni i SRT
   w jednym renderze — wszystkie filtry przez `-attach-clip`; sprawdź piksel logo, `odch` pola napisu
   i jasność klatki 0. Potem celowo zamień jeden `-attach-clip` na `-attach` i zapisz oś przez
   `-consumer xml:`, żeby zobaczyć zagnieżdżenie opisane w przepisie 7.
4. **Dźwięk i tempo.** Przepisy 9 i 12. Ćwiczenie: klip przyspieszony `timewarp:1.5:` z `warp_pitch=1`,
   pod nim lektor z WAV; zmierz `astats` przed i po miksie.
5. **Projekty i automatyzacja.** Przepisy 2, 3, 15, 16 i 17. Ćwiczenie: skrypt Pythona buduje pokaz
   z katalogu obrazów, zapisuje XML w katalogu `root`, dopisuje znaczniki Shotcut, renderuje próbkę
   `in=0 out=49`, a na koniec robi zrzut okna Shotcut pod Xvfb i porównuje długość osi z liczbą klatek
   z `melt`.

## 11. Licencja

Shotcut — GNU GPL w wersji 3 (plik `COPYING` w `…/program/app/usr/bin`, sprawdzone). MLT (biblioteka
i `melt`) — LGPL-2.1 lub nowsza według poprzedniej wersji tego skilla (niesprawdzone: w katalogu programu
nie ma pliku licencji MLT, a `melt -version` odsyła tylko do źródeł: „This is free software; see the
source for copying conditions”).
