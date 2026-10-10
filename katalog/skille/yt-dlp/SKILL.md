---
name: yt-dlp
description: "Pobiera wideo i dźwięk z serwisów internetowych (ponad 1700 ekstraktorów: Wikimedia Commons, archive.org, Vimeo, YouTube i inne) oraz z manifestów HLS i DASH: wybór formatu i jakości (-f, -S), sam dźwięk do MP3 albo WAV 16 kHz do transkrypcji, napisy SRT, metadane bez pobierania, wycinki czasu, archiwum pobranych do cyklicznego dociągania (yt-dlp 2026.08.19, FFmpeg 9 do łączenia ścieżek). Używaj zawsze, gdy zlecenie brzmi „pobierz film z linku”, „ściągnij nagranie z YouTube lub Vimeo”, „wyciągnij dźwięk z filmu online”, „jakie formaty ma ten film”, „pobierz napisy”, „tylko fragment od 1:20 do 2:00”. Pojedynczy plik pod bezpośrednim adresem pobiera curl, obróbkę pobranego pliku robi ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1175
  program: yt-dlp
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "stable@2026.08.19"
---

# yt-dlp

Rozpoznaje stronę z materiałem, odczytuje listę formatów, pobiera wybrany wariant i przez FFmpeg
łączy ścieżki, zmienia kontener, wyciąga dźwięk i osadza napisy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `yt-dlp` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/yt-dlp/program/yt-dlp` (binarka PyInstaller z Pythonem 3.14.7) |
| wersja | `2026.08.19` (stable) |
| FFmpeg | z PATH: `ffmpeg n9.0.2` (`yt-dlp -v --simulate URL` pokazuje `exe versions`) |
| środowisko JS | deno 2.9.7 |
| start | ok. 0,5 s i ok. 85 MB rozpakowania do `$TMPDIR/_MEI*` przy każdym uruchomieniu |
| sieć | Wikimedia Commons i archive.org działają bez logowania; YouTube i Vimeo wymagają ciasteczek |
| aktualizacja | `yt-dlp -U` tylko administrator (plik roota) |

Kiedy inny program: plik pod bezpośrednim adresem (`.mp4`, `.zip`) — `curl -fLO`; obróbka
pobranego pliku — `ffmpeg`; dołożenie ścieżek do MKV — `mkvmerge`; transkrypcja — `whisperx`.

## Wybór formatu w skrócie

- `-F` pokazuje formaty; kolumna `ACODEC` = `video only` oznacza plik bez dźwięku.
- `b` najlepszy z obrazem i dźwiękiem, `bv*+ba/b` najlepszy obraz plus najlepszy dźwięk (łączenie
  przez FFmpeg) z zapasem; filtry `[height<=1080]`, `[ext=mp4]`; `-S res:720` wybiera najbliższy 720p.
- `--merge-output-format mp4` działa **tylko przy łączeniu** dwóch formatów; gwarantowane MP4 daje
  `--recode-video mp4` (koduje) albo `-t mkv` (MKV przyjmie prawie każdy kodek bez kodowania).
- Przy `A+B`, gdy oba formaty mają obraz, B jest odrzucany w całości razem z dźwiękiem.

## Przepisy

### Metadane i formaty bez pobierania

```bash przepis
U='https://commons.wikimedia.org/wiki/File:Big_Buck_Bunny_Trailer_400p.ogv'
yt-dlp --print '%(title)s|%(duration)s|%(license)s' "$U"
yt-dlp -F "$U" | grep 'video only'
# oczekiwane: Big Buck Bunny Trailer 400p|32.996875|Creative Commons Attribution 3.0
# oczekiwane: video only
```

Samo `--print` włącza symulację — nie pobiera ani bajtu materiału. Pełne dane: `-j` (JSON).

### Dźwięk do transkrypcji z pliku lokalnego

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=d=3 -c:v libx264 -pix_fmt yuv420p -c:a aac nagranie.mp4
yt-dlp --enable-file-urls -q -x --audio-format wav --postprocessor-args 'ExtractAudio:-ar 16000 -ac 1' \
  -o 'mowa.%(ext)s' "file://$PWD/nagranie.mp4"
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -of csv=p=0 mowa.wav
# oczekiwane: pcm_s16le,16000,1
```

WAV 16 kHz mono przyjmuje `whisperx` bez konwersji. `-x` usuwa pobrany plik pośredni; `-k` go
zostawia. Adresy `file://` działają tylko z `--enable-file-urls`.

### Fragment nagrania z dokładnym cięciem

```bash przepis
U='https://commons.wikimedia.org/wiki/File:Big_Buck_Bunny_Trailer_400p.ogv'
yt-dlp -q -f 0 --download-sections '*0:05-0:10' --force-keyframes-at-cuts -o 'fragment.%(ext)s' "$U"
ffprobe -v error -show_entries format=duration -of csv=p=0 fragment.webm
# oczekiwane: 5.0
```

`--force-keyframes-at-cuts` przekodowuje okolice cięcia (dokładnie 5,007 s); bez niego cięcie
trafia w klatki kluczowe (10,0 s). Od końca: `'*-3-inf'`.

### Cykliczne dociąganie z archiwum

```bash przepis
U='https://commons.wikimedia.org/wiki/File:Big_Buck_Bunny_Trailer_400p.ogv'
yt-dlp -q -f worst --download-archive pobrane.txt -o '%(id)s.%(ext)s' "$U"
yt-dlp -f worst --download-archive pobrane.txt -o '%(id)s.%(ext)s' "$U" | tail -1
cat pobrane.txt
# oczekiwane: has already been recorded in the archive
# oczekiwane: wikimedia 4171566
```

Drugie uruchomienie pomija pozycję i kończy się kodem 0. `--break-on-existing` kończy pracę na
pierwszej znanej pozycji kodem 101 (to nie błąd).

### Szablon nazwy i bezpieczne nazwy plików

```bash przepis
U='https://commons.wikimedia.org/wiki/File:Big_Buck_Bunny_Trailer_400p.ogv'
yt-dlp -f 0 --restrict-filenames --print filename \
  -o '%(upload_date>%Y-%m-%d)s_%(title).20B_%(width&szeroki|waski)s.%(ext)s' "$U"
# oczekiwane: 2008-06-06_Big_Buck_Bunny_Trail_szeroki.webm
```

`%(pole).20B` ucina do 20 bajtów, `%(a&tekst|inaczej)s` wstawia tekst, gdy pole istnieje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Sign in to confirm you’re not a bot` (YouTube) | anonimowe zapytania z serwera blokowane | `--cookies plik.txt` z zalogowanej sesji (references) |
| `The web client only works when logged-in` (Vimeo) | Vimeo wymaga logowania | ciasteczka albo `--netrc-cmd` |
| `Postprocessing: Conversion failed!` i pusty `.mp4` | remux theora/vorbis do MP4 | `--recode-video mp4` albo `-t mkv`; usuń plik 0 B |
| plik bez dźwięku | wybrany format „video only” | `-f 'bv*+ba/b'`, sprawdź `-F` |
| brak MP4 mimo `--merge-output-format` | jeden format, nie było łączenia | `--recode-video mp4` |
| `-P` bez efektu | `-o` ze ścieżką bezwzględną | ścieżka w `-P home:`, w `-o` sama nazwa |
| kod `tail` zamiast yt-dlp | potok | `${PIPESTATUS[0]}` |
| kod 101 | `--max-downloads` albo `--break-on-existing` | traktuj jako sukces |
| katalogi `_MEI*` w `$TMPDIR` | przerwany proces | usuń; przy wielu adresach jeden proces z `-a lista.txt` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-konfiguracja.md` | konfiguracja projektu `yt-dlp.conf`, pliki tymczasowe, pełne tabele opcji (sieć, listy, pobieranie, napisy, obróbka), kody wyjścia, ciasteczka YouTube i Vimeo, HLS i DASH, uprzejme pobieranie |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yt-dlp` · danaco-id-1175 · plik `SKILL.md`
