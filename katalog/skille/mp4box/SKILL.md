---
name: mp4box
description: "Pakuje i przepakowuje kontener MP4 bez kodowania obrazu i dźwięku (MP4Box z GPAC 26.07): pełny raport ścieżek i ciąg codecs RFC 6381, napisy SRT jako ścieżka tx3g z językiem, rozdziały z pliku tekstowego, wyodrębnienie jednej ścieżki, przeplot albo zapis płaski, fragmentacja fMP4, DASH z manifestem i segmentami, zmiana brandu. Używaj zawsze, gdy trzeba dodać napisy do MP4 jako ścieżkę zamiast wypalać, dodać rozdziały, przygotować DASH na stronę, wyciągnąć samą ścieżkę wideo albo sprawdzić budowę pliku MP4. Kodowanie i filtry robi ffmpeg, kontener MKV mkvmerge, HLS z potoku filtrów i analizę strumieni gpac, szyfrowanie DASH/HLS shaka-packager."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1122
  program: MP4Box
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "GPAC 26.07"
---

# MP4Box — pakowanie kontenera MP4

`MP4Box` (`/danaco-nexus/danaco-programs/bin/MP4Box`, GPAC 26.07, kompilacja MINI: bez koderów
i dekoderów) operuje wyłącznie na kontenerach rodziny ISOBMFF (MP4, M4A, 3GP). Przepakowuje ścieżki,
dodaje napisy i rozdziały, fragmentuje i dzieli na DASH — nigdy nie koduje obrazu ani dźwięku.

## Kiedy `MP4Box`, a kiedy inny program

| Zadanie | Program |
|---|---|
| napisy SRT jako ścieżka MP4, rozdziały, jedna ścieżka z pliku | `MP4Box` |
| raport budowy MP4, ciąg `codecs` do `<video>` lub manifestu | `MP4Box -info` |
| DASH z jednego pliku | `MP4Box -dash` |
| HLS, analiza strumieni potokiem filtrów | `gpac` |
| szyfrowanie, wiele jakości DASH/HLS | `shaka-packager` |
| kodowanie, cięcie, filtry, wypalenie napisów | `ffmpeg` |
| kontener MKV | `mkvmerge`, `mkvextract`, `mkvpropedit` |
| szybki odczyt parametrów | `ffprobe` |

## Opcje

| Opcja | Działanie |
|---|---|
| `-info PLIK` | ścieżki, kodeki, profile, ciąg RFC 6381 (`avc1.64000D`), rozdziały, fragmentacja |
| `-add PLIK[:lang=pol]` | dodaje ścieżkę (wideo, audio, napisy `.srt` → `tx3g`) z językiem ISO 639-2 |
| `-new` | tworzy nowy plik wyjściowy (z `-add`) |
| `-out PLIK` | plik wyniku — **bez niego MP4Box przepisuje wejście w miejscu** |
| `-inter N` / `-flat` | przeplot co N s (domyślnie 0,5, dobre do odtwarzania w trakcie pobierania) / zapis płaski |
| `-frag N` | fragmentacja co N ms (fMP4) |
| `-dash N -rap -segment-name P -out m.mpd` | DASH: segmenty co N ms cięte na klatkach kluczowych |
| `-single video\|audio\|text` | wyodrębnia jedną ścieżkę |
| `-chap PLIK.txt` | rozdziały z pliku `CHAPTERx=czas`, `CHAPTERxNAME=nazwa` |
| `-brand mp42:1` | główny brand; poprzednie trafiają do listy zgodności |

## Przepisy

### Przepis 1. Raport budowy pliku

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -crf 23 film.mp4
MP4Box -info film.mp4 2>&1 | grep -E 'Major Brand|Media Samples|RFC6381'
# oczekiwane: Major Brand isom
# oczekiwane: Media Samples: 50
# oczekiwane: RFC6381 Codec Parameters: avc1.
```

Ciąg `RFC6381 Codec Parameters` wpisuj do atrybutu `codecs` w `<source type='video/mp4; codecs="…"'>`
i w manifestach. Hashe SPS/PPS z raportu pozwalają sprawdzić, czy dwa pliki mają identyczne
parametry kodowania bez dekodowania obrazu.

### Przepis 2. Napisy jako ścieżka z językiem

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 film.mp4
printf '1\n00:00:00,000 --> 00:00:01,500\nZażółć gęślą jaźń\n' > napisy.srt
MP4Box -add film.mp4 -add napisy.srt:lang=pol -new z-napisami.mp4 2>/dev/null
ffprobe -v error -show_entries stream=codec_name:stream_tags=language -of csv=p=0 z-napisami.mp4
# oczekiwane: mov_text,pol
```

MP4Box zamienia SRT na natywne napisy MP4 (`tx3g`, w `ffprobe` jako `mov_text`). Widz włącza je
i wyłącza w odtwarzaczu, a zmiana tłumaczenia nie wymaga kodowania obrazu. Kilka języków: kolejne
`-add napisy-en.srt:lang=eng`. Długość linii i czas plansz przygotuj wcześniej (`srt`, `whisperx`).

### Przepis 3. Rozdziały i wyodrębnienie ścieżki

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -c:a aac -shortest film.mp4
printf 'CHAPTER1=00:00:00.000\nCHAPTER1NAME=Początek\nCHAPTER2=00:00:01.000\nCHAPTER2NAME=Środek\n' > rozdzialy.txt
MP4Box -chap rozdzialy.txt -out z-rozdzialami.mp4 film.mp4 2>/dev/null
ffprobe -v error -show_entries chapter=start_time:chapter_tags=title -of csv=p=0 z-rozdzialami.mp4
MP4Box -single video -out obraz.mp4 film.mp4 2>/dev/null && ffprobe -v error -show_entries stream=codec_type -of csv=p=0 obraz.mp4
# oczekiwane: 1.000000,Środek
# oczekiwane: video
```

`-single` daje plik z jedną ścieżką — dla platform, które przyjmują obraz i dźwięk albo napisy osobno.

### Przepis 4. Fragmentacja i DASH

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -g 50 film.mp4
MP4Box -frag 1000 -out fragmenty.mp4 film.mp4 2>/dev/null
MP4Box -info fragmenty.mp4 2>&1 | grep -c -i 'fragment'
mkdir -p dash && MP4Box -dash 2000 -rap -segment-name segment_ -out dash/manifest.mpd film.mp4 2>/dev/null
ls dash
# oczekiwane: manifest.mpd
# oczekiwane: segment_init.mp4
# limit: 120
```

Długość segmentu musi być wielokrotnością odstępu klatek kluczowych (`ffmpeg -g`), inaczej segmenty
wyjdą nierówne. Katalog z manifestem i segmentami wystawia serwer statyczny (Caddy); odtwarzacz na
innej domenie wymaga nagłówków CORS. Manifest sprawdzisz `xmllint --noout dash/manifest.mpd`.

### Przepis 5. Zmiana brandu i pułapka nadpisania w miejscu

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=1 -c:v libx264 film.mp4
cp film.mp4 kopia.mp4
MP4Box -brand mp42:1 kopia.mp4 2>&1 | grep -c 'In-place rewrite' || true
MP4Box -info kopia.mp4 2>&1 | grep 'Major Brand'
# oczekiwane: Major Brand mp42
# oczekiwane: compatible brands
```

Bez `-out` MP4Box przepisuje plik w miejscu (komunikat `In-place rewrite`) — na oryginale klienta
zawsze podawaj `-out`. Nowy brand dołącza do listy zgodności zamiast ją zastępować.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał zmieniony | brak `-out` | zawsze `-out` |
| operacja wymaga kodowania | kompilacja MINI bez koderów | najpierw `ffmpeg` |
| plik MKV odrzucony | MP4Box obsługuje tylko ISOBMFF | `mkvmerge` albo `ffmpeg -c copy wynik.mp4` |
| segmenty DASH nierówne | segment krótszy niż GOP | koduj z `-g` zgodnym z segmentem |
| film startuje po pobraniu całości | `-flat` albo indeks na końcu | domyślny przeplot albo `ffmpeg -movflags +faststart` |

Po każdej operacji sprawdź wynik `MP4Box -info` i niezależnie `ffprobe -v error plik.mp4`.

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mp4box` · danaco-id-1122 · plik `SKILL.md`
