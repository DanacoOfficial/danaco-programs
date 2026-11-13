---
name: melt
description: "Renderuje bez okna projekty Kdenlive i Shotcut (MLT XML) oraz osie czasu składane w wierszu poleceń silnikiem MLT 7.41 z paczki Shotcut: przycinanie i sklejanie klipów, przenikania, napisy i kod czasowy, logo, wejścia z czerni i wyciszenia, lektor lub muzyka na drugiej ścieżce, wypalanie SRT, przyspieszenie z zachowaniem wysokości dźwięku, format pionowy 9:16, eksport MP4, WAV i klatek PNG, zapis osi czasu do XML. Używaj zawsze, gdy trzeba wyrenderować projekt .mlt lub .kdenlive bez okna, zmontować film programowo z kilku klipów, zrobić pokaz slajdów, dodać napis albo logo na osi czasu albo sprawdzić projekt z innego komputera pod kątem brakujących plików. Jeden plik bez osi czasu szybciej obrobi ffmpeg, wycinanie ciszy robi auto-editor, okno montażu dla człowieka to shotcut i kdenlive."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1145
  program: melt
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "melt 7.41.0"
---

# melt

Silnik montażu bez okna: czyta projekt MLT XML albo buduje oś czasu z argumentów i koduje wynik
przez FFmpeg wbudowany w paczkę. Te same projekty otwierają `shotcut` i `kdenlive`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `melt` → nakładka `/danaco-nexus/danaco-programs/bin/melt` (ustawia `QT_QPA_PLATFORM=offscreen` i `LC_NUMERIC=C`) → `wideo/shotcut/program/app/usr/bin/melt` |
| wersja | `melt 7.41.0` (MLT z paczki Shotcut 26.8.1, FFmpeg n8.1.2 wewnątrz) |
| usługi | 13 konsumentów, 45 producentów, 1048 filtrów, 59 przejść, 76 profili, 113 presetów (`melt -query …`) |
| start | 1,7–3,4 s i ok. 185 MB na samo uruchomienie |

Kiedy inny program: jeden plik (konwersja, cięcie, skalowanie, drawtext) — `ffmpeg`; wycinanie ciszy
i bezruchu — `auto-editor` (oddaje oś czasu do renderu w melt); animacje z kodu — `manim`, `remotion`;
pion ze śledzeniem osoby — `verthor`; napisy słowo po słowie — `pycaps`; ręczny montaż — `shotcut`,
`kdenlive`.

## Trzy zasady

1. Zawsze `-consumer avformat:PLIK` — bez niego melt otwiera podgląd SDL, kończy się kodem 0
   i nic nie zapisuje. Katalog docelowy musi istnieć.
2. Podawaj `-profile` jawnie (`melt -query profiles`). Bez niego profil bierze się z pierwszego klipu,
   a gdy pierwszy jest plansza `color:`, z PAL 720×576 z przeplotem. Nieznana nazwa profilu cicho
   wraca do PAL.
3. Kod 0 niczego nie gwarantuje: brakujący plik, obcy `root` projektu, niewidoczny tekst dają sukces
   z wadliwym filmem. Po renderze sprawdź wymiary, liczbę klatek i treść klatki.

`out` jest włączne (`in=25 out=74` = 50 klatek); `-mix N` nakłada N klatek, więc skraca film o N.

## Przepisy

### Sklejanie fragmentów z przenikaniem

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=4 -f lavfi -i sine=d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
ffmpeg -nostdin -v error -f lavfi -i smptehdbars=s=640x360:r=25:d=4 -f lavfi -i sine=f=880:d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac b.mp4
melt -quiet -profile atsc_720p_25 a.mp4 in=25 out=74 b.mp4 in=0 out=49 -mix 25 -mixer luma \
  -consumer avformat:przenikanie.mp4 vcodec=libx264 crf=20 preset=veryfast threads=2 acodec=aac
ffprobe -v error -select_streams v -count_frames -show_entries stream=width,height,nb_read_frames -of csv=p=0 przenikanie.mp4
# oczekiwane: 1280,720,75
```

50 + 50 − 25 = 75 klatek. Przy trzech i więcej klipach `-mix` wstawiaj po każdym kolejnym klipie.

### Napis z jawnym kolorem

```bash przepis
melt -quiet color:black out=48 -filter dynamictext:"Danaco #timecode#" fgcolour="#FFFFFFFF" bgcolour="#80000000" size=72 \
  -consumer avformat:napis.mp4
ffmpeg -nostdin -hide_banner -nostats -i napis.mp4 -vf "select=eq(n\,24),signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 \
  | grep -o 'YAVG=[0-9.]*' | awk -F= '{print ($2 > 17) ? "tekst widoczny" : "brak tekstu"}'
# oczekiwane: tekst widoczny
```

Domyślny `fgcolour` filtrów `dynamictext` i `subtitle` to czarny (`0x000000ff`) — bez jawnego koloru
tekst na ciemnym tle jest niewidoczny, a melt nie zgłasza błędu. Kolor z `#` to `#AARRGGBB` (alfa
pierwsza). Słowa kluczowe: `#timecode#`, `#frame#`, `#localtime %H:%M#`.

### Wejście z czerni i wyciszenie klatkami kluczowymi

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=4 -f lavfi -i sine=d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
melt -quiet -profile atsc_720p_25 a.mp4 -attach-clip brightness level="0=0;24=1;-25=1;-1=0" \
  -attach-clip volume level="0=-60;24=0;-25=0;-1=-60" -consumer avformat:czern.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
jasnosc() { ffmpeg -nostdin -hide_banner -nostats -i czern.mp4 -vf "select=eq(n\,$1),signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | grep -o 'YAVG=[0-9]*' | cut -d= -f2; }
echo "klatka 0: $(jasnosc 0), klatka 50: $(jasnosc 50)"
# oczekiwane: klatka 0: 16, klatka 50: 125
```

`klatka=wartość;…`, liczby ujemne liczą od końca. `brightness level` to mnożnik 0–1, `volume level`
— dB. Każdy filtr dołączaj przez `-attach-clip`: drugi `-attach` zagnieżdża się w pierwszym
i bywa pomijany.

### Pion 9:16 z własnego profilu

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
printf '%s\n' 'description=Pion 1080x1920 25 fps' frame_rate_num=25 frame_rate_den=1 width=1080 height=1920 progressive=1 \
  sample_aspect_num=1 sample_aspect_den=1 display_aspect_num=9 display_aspect_den=16 colorspace=709 > pion_1080x1920_25
melt -quiet -profile ./pion_1080x1920_25 a.mp4 out=24 -attach-clip crop center=1 -consumer avformat:pion.mp4 vcodec=libx264 preset=veryfast threads=2
ffprobe -v error -select_streams v -show_entries stream=width,height,sample_aspect_ratio,field_order -of csv=p=0 pion.mp4
# oczekiwane: 1080,1920,1:1,progressive
```

`crop center=1` tnie środek kadru; bez niego klip 16:9 dostaje pasy. `s=1080x1920` na domyślnym
profilu daje zły SAR i przeplot — odtwarzacz rozciągnie obraz.

### Projekt z innego komputera: brakujące pliki

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
cp a.mp4 b.mp4
melt -quiet -profile atsc_720p_25 a.mp4 b.mp4 -consumer xml:projekt.mlt
rm b.mp4
"$SKILL_DIR/scripts/zasoby-projektu.sh" projekt.mlt > zasoby.txt || echo "kod skryptu: $?"
grep -c BRAK zasoby.txt
melt -quiet projekt.mlt -consumer avformat:film.mp4 && echo "melt: kod 0 mimo braku"
# oczekiwane: kod skryptu: 1
# oczekiwane: melt: kod 0 mimo braku
```

Brakujący plik daje czarne klatki i ciszę w jego miejscu, a obcy `root="/home/…"` — cały film
czarny. Poprawka: `sed "s#root=\"[^\"]*\"#root=\"$PWD\"#" projekt.mlt > projekt-lokalny.mlt`.

### Przyspieszenie z zachowaniem wysokości dźwięku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=640x360:r=25:d=4 -f lavfi -i sine=f=440:d=4 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
melt -quiet -profile atsc_720p_25 timewarp:2.0:a.mp4 warp_pitch=1 -consumer avformat:szybciej.mp4 vcodec=libx264 preset=veryfast threads=2 acodec=aac
ffprobe -v error -show_entries format=duration -of csv=p=0 szybciej.mp4
# oczekiwane: 2.0
```

Bez `warp_pitch=1` ton 440 Hz przechodzi w 880 Hz.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| nic nie powstaje, `Failed to initialize SDL`, kod 0 | brak `-consumer` | `-consumer avformat:PLIK` |
| napis niewidoczny | domyślny czarny `fgcolour` | jawny `fgcolour="#FFFFFFFF"` |
| czarne klatki i cisza, `failed to load producer` | brakujący plik albo obcy `root` | `scripts/zasoby-projektu.sh`, poprawka `root` |
| 720×576 z przeplotem | brak profilu i plansza na początku albo zła nazwa profilu | `-profile` z `melt -query profiles` |
| brak logo lub drugiego efektu | łańcuch `-attach` | `-attach-clip` dla każdego filtra |
| plik `.png` jest JPEG-iem | domyślny koder image2 | `vcodec=png update=1` |
| `Too many bits … clamping` | `b=` trafia też do AAC | `vb=` dla obrazu, `ab=` dla dźwięku |
| serwer przeciążony | koder bierze wiele rdzeni i 1,3 GB | `threads=2` (także po `properties=`) |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/zasoby-projektu.sh` | przed renderem projektu z innego komputera albo z `auto-editor` — lista plików OK/BRAK |
| `references/options-and-services.md` | pełna lista opcji wiersza poleceń, producenci, właściwości konsumenta `avformat`, presety, zmienne, wydajność |
| `references/additional-recipes.md` | logo i kod czasowy naraz, SRT, lektor na drugiej ścieżce, klatki PNG i WAV, obrazy i Lottie jako klipy, XML i `.melt`, pokaz slajdów z Pythona |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `melt` · danaco-id-1145 · plik `SKILL.md`
