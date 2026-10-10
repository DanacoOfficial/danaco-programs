---
name: ffprobe
description: "Odczytuje parametry plików audio, wideo i obrazów bez ich zmieniania (FFprobe 9.0.2, para domyślnego ffmpeg): kodeki, czas trwania, rozdzielczość, liczba klatek na sekundę, przepływność, ścieżki dźwięku i napisów z językami, znaczniki, rozdziały, klatki kluczowe i pakiety, wynik JSON, CSV albo pojedyncza wartość do skryptu; kod wyjścia wykrywa pliki uszkodzone. Używaj zawsze, gdy trzeba sprawdzić kodek, długość, rozdzielczość albo fps filmu, policzyć ścieżki audio i napisów, odczytać metadane, sprawdzić odstęp klatek kluczowych albo zweryfikować wynik kodowania w skrypcie. Kodowanie i filtry robi ffmpeg, budowę MKV z identyfikatorami ścieżek mkvmerge -J i mkvinfo, strukturę MP4 MP4Box, znaczniki zdjęć exiftool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1133
  program: ffprobe
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "9.0.2"
---

# ffprobe — parametry pliku audio i wideo

`ffprobe` (`/danaco-nexus/danaco-programs/bin/ffprobe` → `wideo/ffmpeg-9/program/bin/ffprobe`,
n9.0.2) to ten sam program co alias `ffprobe9` i para polecenia `ffmpeg`. Czyta wszystko, co dekoduje
FFmpeg 9, także JPEG XL, AV1 i VVC. Niczego nie zapisuje.

## Kiedy `ffprobe`, a kiedy inny program

| Zadanie | Program |
|---|---|
| kodek, długość, rozdzielczość, fps, ścieżki, znaczniki | `ffprobe` |
| identyfikatory ścieżek MKV do `mkvextract`, budowa EBML | `mkvmerge -J`, `mkvinfo` |
| atomy MP4, fragmentacja, DASH | `MP4Box -info` |
| głośność LUFS i true peak | `ffmpeg -af ebur128`, `python-dzwiek` |
| jakość względem wzorca (VMAF) | `ffmpeg-quality-metrics` |
| EXIF i znaczniki zdjęć | `exiftool` |

## Zasady wywołania

- Zawsze `-v error` — bez niego program wypisuje baner i nagłówki na stderr.
- `-show_entries format=…:stream=…` wybiera pola; `-select_streams v:0` (`a`, `s`, `v:1`) zawęża ścieżki.
- Format wyniku: `-of json` (do `jq`), `-of csv=p=0` (wartości po przecinku), `-of default=nw=1:nk=1`
  (same wartości w wierszach), `-of compact` (czytelny podgląd).
- Kod wyjścia 1 i komunikat `Invalid data found when processing input` oznaczają plik nieczytelny.
- `nb_frames` bywa puste (MKV, WebM) — liczbę klatek daje `-count_frames` i `nb_read_frames`
  (dekoduje cały plik, więc trwa).

## Przepisy

### Przepis 1. Parametry filmu jako JSON

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=d=3 -c:v libx264 -c:a aac -shortest film.mp4
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate -of json film.mp4 > info.json
jq -r '.streams[] | "\(.codec_type) \(.codec_name) \(.width // .sample_rate)"' info.json
jq -r '.format.duration' info.json
# oczekiwane: video h264 320
# oczekiwane: audio aac 44100
# oczekiwane: 3.000000
```

`r_frame_rate` jest ułamkiem (`25/1`, `30000/1001`) — do obliczeń podziel licznik przez mianownik.

### Przepis 2. Pojedyncze wartości do skryptu

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=640x360:r=30:d=2 -c:v libx264 film.mp4
dlugosc=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 film.mp4)
wymiary=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 film.mp4)
klatki=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 film.mp4)
echo "dlugosc=$dlugosc wymiary=$wymiary klatki=$klatki"
# oczekiwane: dlugosc=2.000000 wymiary=640x360 klatki=60
```

`-of csv=s=x:p=0` łączy pola znakiem `x`. Przy kontroli wyniku kodowania porównuj długość z oryginałem
z tolerancją jednej klatki.

### Przepis 3. Ścieżki, języki, napisy i tytuł

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -c:a aac -shortest f.mp4
printf '1\n00:00:00,000 --> 00:00:01,000\nNapis\n' > n.srt
ffmpeg -v error -i f.mp4 -i n.srt -map 0 -map 1 -c copy -c:s mov_text -metadata title='Próba' -metadata:s:a:0 language=pol z-napisami.mp4
ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:format_tags=title -of compact z-napisami.mp4
ffprobe -v error -select_streams s -show_entries stream=index -of csv=p=0 z-napisami.mp4 | wc -l
# oczekiwane: stream|index=1|codec_type=audio|tag:language=pol
# oczekiwane: format|tag:title=Próba
# oczekiwane: 1
```

`stream_tags=language` pokazuje język ścieżki (`und` = nieokreślony). Liczba wierszy z
`-select_streams a` albo `s` to liczba ścieżek dźwięku albo napisów.

### Przepis 4. Odstęp klatek kluczowych

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -g 25 film.mp4
ffprobe -v error -select_streams v:0 -skip_frame nokey -show_entries frame=pts_time -of default=nw=1:nk=1 film.mp4 | tr '\n' ' '
echo
ffprobe -v error -select_streams v:0 -read_intervals '%+0.2' -show_entries packet=pts_time,flags -of csv=p=0 film.mp4 | head -2
# oczekiwane: 0.000000 1.000000 2.000000 3.000000
# oczekiwane: 0.000000,K__
```

`-skip_frame nokey` dekoduje tylko klatki kluczowe — szybki pomiar GOP (tu co 1 s przy `-g 25`).
Platformy streamingowe wymagają klatki kluczowej co 2 s. `-read_intervals '%+0.2'` czyta tylko
pierwsze 0,2 s; flaga `K` w pakiecie oznacza klatkę kluczową.

### Przepis 5. Plik uszkodzony i obraz JPEG XL

```bash przepis
echo 'to nie jest film' > zly.mp4
kod=0; ffprobe -v error zly.mp4 2>&1 || kod=$?
echo "kod=$kod"
ffmpeg -v error -f lavfi -i testsrc2=s=64x64 -frames:v 1 obraz.jxl
ffprobe -v error -show_entries stream=codec_name,width -of csv=p=0 obraz.jxl
# oczekiwane: Invalid data found when processing input
# oczekiwane: kod=1
# oczekiwane: jpegxl,64
```

Kod 1 i komunikat na stderr to sygnał, że pliku nie da się otworzyć. Plik ucięty w środku często
otwiera się poprawnie — pełną kontrolę daje dekodowanie `ffmpeg -v error -i plik -f null -`
z pustym stderr.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| baner i nagłówki w zmiennej | brak `-v error` | `-v error` |
| `nb_frames` puste | MKV, WebM, strumień bez indeksu | `-count_frames` i `nb_read_frames` |
| `N/A` jako długość ścieżki | kontener nie zapisuje długości ścieżek | `format=duration` |
| fps `30000/1001` w obliczeniach | wartość jest ułamkiem | podziel w `awk` albo `jq` |
| duży plik czytany długo | `-count_frames` albo `-show_frames` dekoduje całość | `-read_intervals`, `-skip_frame nokey` |
| `stream_groups`, `programs` w JSON | puste sekcje kontenera | pomiń w `jq` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffprobe` · danaco-id-1133 · plik `SKILL.md`
