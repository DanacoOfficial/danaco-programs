---
name: mkvextract
description: "Wyciąga z pliku Matroska (MKV, WebM, MKA) pojedyncze ścieżki wideo, audio i napisów do surowych plików, a także załączniki (czcionki, okładki), rozdziały (XML albo prosty format OGM), tagi, cue sheet i znaczniki czasu, bez ponownego kodowania (MKVToolNix 102.0). Używaj zawsze, gdy trzeba wyjąć napisy SRT lub ASS z filmu, zapisać ścieżkę dźwiękową bez konwersji, odzyskać czcionki napisów albo okładkę, przenieść rozdziały do innego pliku lub sprawdzić napisy pod kątem kodowania. Identyfikatory ścieżek podaje mkvmerge -J, ścieżki z MP4 wyjmuje ffmpeg -c copy albo MP4Box, konwersję formatu napisów robi ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1146
  program: mkvextract
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v102.0 ('Little Houses')"
---

# mkvextract

Składnia: `mkvextract PLIK TRYB [opcje] ID:WYJŚCIE …`. Tryby: `tracks`, `attachments`,
`chapters`, `tags`, `cuesheet`, `timestamps_v2`, `cues`. ID ścieżek to numeracja z `mkvmerge -J`
(od 0), a ID załączników — z pola `attachments[].id` (od 1).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mkvextract` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/mkvtoolnix/program/app/usr/bin/mkvextract` |
| wersja | `mkvextract v102.0 ('Little Houses') 64-bit` |
| komunikaty | po polsku („Wyodrębnianie ścieżki…”); w skryptach `--ui-language en_US` |
| BOM | napisy tekstowe zapisuje z BOM UTF-8 (`EF BB BF`); `--no-bom` wyłącza |

Kiedy inny program: ścieżki z MP4 — `ffmpeg -map 0:a:0 -c copy` albo `MP4Box -raw`; zmiana
formatu napisów lub dźwięku — `ffmpeg`; sam podgląd składu — `mkvmerge -J` albo `mkvinfo`.

## Rozszerzenie pliku wyjściowego

mkvextract zapisuje strumień w formacie wynikającym z kodeka, nie z rozszerzenia. Nadaj zgodne:
H.264 `.h264`, H.265 `.h265`, AV1 `.ivf`, AAC `.aac` (ADTS), Opus `.opus` (Ogg), FLAC `.flac`,
SRT `.srt`, ASS `.ass`, PGS `.sup`. Kodek pokazuje `mkvmerge -J plik | jq '.tracks[].codec'`.

## Przepisy

### Napisy i dźwięk bez konwersji

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=d=3 -c:v libx264 -pix_fmt yuv420p -c:a aac a.mp4
printf '1\n00:00:00,500 --> 00:00:02,000\nZażółć gęślą jaźń\n' > n.srt
mkvmerge -q -o film.mkv a.mp4 --language 0:pl n.srt
mkvextract film.mkv tracks 2:napisy.srt 1:dzwiek.aac >/dev/null
sed -n 3p napisy.srt; ffprobe -v error -show_entries stream=codec_name -of csv=p=0 dzwiek.aac
# oczekiwane: Zażółć gęślą jaźń
# oczekiwane: aac
```

### Napisy bez BOM do dalszego przetwarzania

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
printf '1\n00:00:00,500 --> 00:00:01,500\nTest\n' > n.srt
mkvmerge -q -o film.mkv a.mp4 n.srt
mkvextract film.mkv tracks 1:z-bom.srt >/dev/null
mkvextract film.mkv tracks 1:bez-bom.srt --no-bom >/dev/null
head -c 3 z-bom.srt | od -An -tx1; head -c 1 bez-bom.srt
# oczekiwane: ef bb bf
# oczekiwane: 1
```

BOM psuje skrypty czytające pierwszy wiersz (numer napisu staje się `﻿1`); w Pythonie czytaj
`encoding="utf-8-sig"` albo wyciągaj z `--no-bom`.

### Rozdziały w prostym formacie i załącznik

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -pix_fmt yuv420p a.mp4
printf 'CHAPTER01=00:00:00.000\nCHAPTER01NAME=Wstęp\nCHAPTER02=00:00:02.000\nCHAPTER02NAME=Koniec\n' > rozdz.txt
printf 'opis kroju\n' > opis-kroju.txt
mkvmerge -q -o film.mkv --chapters rozdz.txt --attachment-mime-type text/plain --attach-file opis-kroju.txt a.mp4
mkvextract film.mkv chapters --simple rozdzialy.txt
mkvextract film.mkv attachments 1:odzyskany.txt >/dev/null
cat rozdzialy.txt; cmp odzyskany.txt opis-kroju.txt && echo "załącznik zgodny"
# oczekiwane: CHAPTER02NAME=Koniec
# oczekiwane: załącznik zgodny
```

Bez `--simple` rozdziały wychodzą jako XML Matroska (z UID i językami) — ten format przyjmuje
`mkvmerge --chapters` i `mkvpropedit --chapters` bez utraty informacji.

### Znaczniki czasu klatek

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p a.mp4
mkvmerge -q -o film.mkv a.mp4
mkvextract film.mkv timestamps_v2 0:czasy.txt >/dev/null
head -1 czasy.txt; tail -n +2 czasy.txt | wc -l
# oczekiwane: # timestamp format v2
# oczekiwane: 51
```

Plik `timestamps_v2` (czas każdej klatki w ms, a na końcu czas zakończenia ostatniej — stąd 51 wierszy dla 50 klatek) służy do diagnozy zmiennej liczby klatek i do
`mkvmerge --timestamps` przy ponownym składaniu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wyciągnięta zła ścieżka | użyto „Track number” z `mkvinfo` (od 1) | ID z `mkvmerge -J` (od 0) |
| pierwszy napis nie parsuje się | BOM UTF-8 | `--no-bom` albo `utf-8-sig` |
| plik nie odtwarza się mimo kodu 0 | rozszerzenie niezgodne z kodekiem | rozszerzenie według tabeli wyżej |
| `Błąd: Nie ma nic do zrobienia` | brak elementu (np. załącznika) w pliku | sprawdź `mkvmerge -J` |
| skrypt szuka angielskich komunikatów | interfejs po polsku | `--ui-language en_US` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkvextract` · danaco-id-1146 · plik `SKILL.md`
