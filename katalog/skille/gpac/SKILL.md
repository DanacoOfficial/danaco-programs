---
name: gpac
description: "Przetwarza multimedia potokiem filtrów GPAC 26.07 bez kodowania: HLS i DASH z pliku MP4 (segmenty fMP4, playlisty, manifest), przepakowanie strumieni między kontenerami, analiza strumieni i pakietów (inspect), lista filtrów i ich opcji. Używaj zawsze, gdy trzeba zrobić HLS albo DASH na stronę z gotowego pliku, sprawdzić strumienie i znaczniki czasu pakietów, przepakować MP4 do innego kontenera albo zbudować potok filtrów GPAC. Napisy, rozdziały i proste operacje na MP4 robi MP4Box, szyfrowanie i wiele jakości shaka-packager, kodowanie i filtry obrazu ffmpeg, odczyt parametrów ffprobe."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1137
  program: gpac
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "26.07"
---

# gpac — potok filtrów multimedialnych

`gpac` (`/danaco-nexus/danaco-programs/bin/gpac`, GPAC 26.07, kompilacja MINI bez koderów) łączy
filtry w potok: wejście `-i`, wyjście `-o` z opcjami po dwukropku, filtry pośrednie po nazwie.
Nakładka przenosi katalog profilu do `$TMPDIR/gpac-dom`, gdy katalog domowy jest zamknięty; `-p=0`
pomija profil całkowicie (zalecane w skryptach).

## Kiedy `gpac`, a kiedy inny program

| Zadanie | Program |
|---|---|
| HLS z pliku MP4, potok filtrów, analiza pakietów | `gpac` |
| napisy, rozdziały, jedna ścieżka, DASH jednym poleceniem | `MP4Box` |
| szyfrowanie, wiele jakości, DRM | `shaka-packager` |
| kodowanie, skalowanie, filtry obrazu | `ffmpeg` |
| parametry pliku | `ffprobe` |

## Składnia

```
gpac -p=0 -i WEJŚCIE [FILTR[:opcja=wartość]…] -o WYJŚCIE[:opcja=wartość]
```

| Element | Znaczenie |
|---|---|
| `-o katalog/index.m3u8:segdur=4` | HLS z segmentami co 4 s (format z rozszerzenia) |
| `-o katalog/manifest.mpd:segdur=4` | DASH |
| `inspect` | filtr analizy; `inspect:deep` także pakiety, `:log=plik` zapis do pliku |
| `-h filters`, `-h NAZWA` | lista filtrów i opcje filtra |
| `-p=0` | bez profilu użytkownika |

## Przepisy

### Przepis 1. HLS z pliku MP4

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -f lavfi -i sine=d=6 -c:v libx264 -g 50 -c:a aac -shortest film.mp4
mkdir -p hls && gpac -p=0 -i film.mp4 -o hls/index.m3u8:segdur=2 2>/dev/null
echo "segmenty=$(ls hls | grep -c '\.m4s$') playlisty=$(ls hls | grep -c '\.m3u8$')"
# oczekiwane: segmenty=6 playlisty=3
# limit: 120
```

Powstają playlista główna `index.m3u8`, playlisty ścieżek (obraz i dźwięk osobno — 6 s daje po 3 segmenty na ścieżkę), pliki inicjalizacji i segmenty `.m4s`
obok manifestu — dlatego wynik zawsze w osobnym katalogu. `segdur` dopasuj do odstępu klatek
kluczowych (`ffmpeg -g` = segdur × fps); przy rzadszych klatkach kluczowych gpac sam wydłuża segment
z ostrzeżeniem.

### Przepis 2. DASH tym samym potokiem

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -g 50 film.mp4
mkdir -p dash && gpac -p=0 -i film.mp4 -o dash/manifest.mpd:segdur=2 2>/dev/null
grep -o '<MPD' dash/manifest.mpd
ls dash | grep -c '\.m4s$'
# oczekiwane: <MPD
# oczekiwane: 2
# limit: 120
```

### Przepis 3. Analiza strumieni

```bash przepis
ffmpeg -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -f lavfi -i sine=d=2 -c:v libx264 -c:a aac -shortest film.mp4
gpac -p=0 -i film.mp4 inspect:log=raport.txt 2>/dev/null
grep -o 'codec [^ ]*' raport.txt | sort
# oczekiwane: codec avc1.64000D
# oczekiwane: codec mp4a.40.2
# limit: 120
```

`inspect` wypisuje wiersz na strumień (PID): długość, wymiary, fps, przepływność, liczbę klatek i ciąg kodeka RFC 6381;
`inspect:deep` dodaje pakiety — przydatne przy problemach z synchronizacją i klatkami kluczowymi.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd zapisu `GPAC.cfg` albo `Cannot create directory …/.gpac` | zamknięty katalog domowy | `-p=0`; komunikat nieszkodliwy przy kodzie 0 |
| segmenty dłuższe niż `segdur` | rzadkie klatki kluczowe | koduj z `-g` zgodnym z segmentem |
| segmenty rozsypane w katalogu roboczym | manifest w bieżącym katalogu | `-o katalog/index.m3u8` |
| filtr kodowania niedostępny | kompilacja MINI | kodowanie w `ffmpeg` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gpac` · danaco-id-1137 · plik `SKILL.md`
