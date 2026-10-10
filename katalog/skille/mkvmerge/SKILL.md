---
name: mkvmerge
description: "Składa plik Matroska (MKV, WebM, MKA) ze ścieżek wideo, audio i napisów z innych plików bez ponownego kodowania (MKVToolNix 102.0): języki BCP 47, nazwy i flagi ścieżek (domyślna, wymuszona, oryginalna, dla niesłyszących), przesunięcie synchronizacji, napisy SRT w CP1250 z konwersją do UTF-8, rozdziały, okładka i czcionki jako załączniki, bezstratne cięcie na klatkach kluczowych, sklejanie części, identyfikacja pliku w JSON (-J). Używaj zawsze, gdy trzeba dodać napisy lub drugą wersję językową jako ścieżkę, połączyć gotowe ścieżki w jeden plik, podzielić albo skleić nagranie bez utraty jakości lub sprawdzić skład ścieżek w skrypcie. Zmiana flag istniejącego MKV w miejscu to mkvpropedit, wyciąganie ścieżek mkvextract, kodowanie i wynik MP4 ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1148
  program: mkvmerge
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v102.0 ('Little Houses')"
---

# mkvmerge

Pracuje na kontenerze, nie na próbkach: przepakowuje ścieżki do MKV, więc wszystko jest bezstratne
i trwa tyle, ile odczyt i zapis pliku.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `mkvmerge` → dowiązanie do `/danaco-nexus/danaco-programs/wideo/mkvtoolnix/program/app/usr/bin/mkvmerge` (rozpakowany AppImage) |
| wersja | `mkvmerge v102.0 ('Little Houses') 64-bit`; systemowy `/usr/bin/mkvmerge` 97.0 nie jest używany |
| komunikaty | po polsku; w skryptach `--ui-language en_US` albo `-q` |
| kody wyjścia | 0 sukces, **1 ostrzeżenie (plik powstał, ale przeczytaj komunikat)**, 2 błąd |

Kiedy inny program: zmiana tytułu, języka lub flag gotowego MKV bez przepisywania — `mkvpropedit`;
wyciągnięcie ścieżki, napisów, rozdziałów — `mkvextract`; drzewo EBML do diagnozy — `mkvinfo`;
kodowanie, filtry, cięcie z dokładnością do klatki i wynik MP4 — `ffmpeg`; MP4 z kontrolą ISOBMFF — `MP4Box`.

## Jak działają opcje

- Opcje ścieżek (`--language`, `--track-name`, `--default-track-flag`, `--sync`, `--sub-charset`)
  dotyczą **pliku, który następuje po nich**, a numer przed dwukropkiem to ID ścieżki w tym pliku
  (`mkvmerge -J plik`). `--language 0:pl napisy.srt` ustawia język napisów, nie wideo.
- Język podawaj w BCP 47 (`pl`, `en`, `pt-BR`); mkvmerge zapisze też stary kod `pol`. Bez języka
  ścieżka ma `und`, a odtwarzacz nie dopasuje jej do preferencji widza.
- Pierwsza ścieżka każdego typu dostaje `default=yes` automatycznie, także napisy — przy kilku
  ścieżkach ustaw flagi jawnie.
- `--sync ID:ms` przesuwa ścieżkę (ujemne = wcześniej); `--sync ID:0,1001/1000` koryguje dryf.

## Przepisy

### Napisy z Windows (CP1250) jako ścieżka i identyfikacja w JSON

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -f lavfi -i sine=d=4 -c:v libx264 -g 50 -pix_fmt yuv420p -c:a aac film.mp4
printf '1\r\n00:00:00,500 --> 00:00:02,000\r\nZażółć gęślą jaźń\r\n' | iconv -f utf-8 -t cp1250 > napisy.srt
mkvmerge -q -o film.mkv --language 0:pl --language 1:pl film.mp4 \
  --sub-charset 0:cp1250 --language 0:pl --track-name 0:Polski --default-track-flag 0:no napisy.srt
mkvmerge -J film.mkv | jq -c '[.tracks[] | [.id, .type, .properties.language_ietf, .properties.default_track]]'
# oczekiwane: [[0,"video","pl",true],[1,"audio","pl",true],[2,"subtitles","pl",false]]
```

Bez `--sub-charset` kod wyjścia to 1 z ostrzeżeniem „invalid 8-bit characters outside valid
multi-byte UTF-8 sequences”, a w pliku zamiast polskich liter są znaki zastępcze.

### Ostrzeżenie zamiast cichego błędu w skrypcie

```bash przepis
printf '1\n00:00:00,500 --> 00:00:02,000\nŻółw\n' | iconv -f utf-8 -t cp1250 > zle.srt
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p f.mp4
kod=0; mkvmerge --ui-language en_US -o w.mkv f.mp4 zle.srt > log.txt || kod=$?
echo "kod=$kod"; grep -o 'Warning: [^:]*' log.txt
# oczekiwane: kod=1
# oczekiwane: Warning:
```

### Bezstratne cięcie i sklejanie części

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -c:v libx264 -g 50 -pix_fmt yuv420p a.mp4
mkvmerge -q -o czesc.mkv --split duration:00:00:02 a.mp4
ls czesc-00*.mkv | wc -l
mkvmerge -q -o razem.mkv czesc-001.mkv + czesc-002.mkv + czesc-003.mkv
ffprobe -v error -show_entries format=duration -of csv=p=0 razem.mkv
# oczekiwane: 3
# oczekiwane: 6.0
```

`--split` tnie tylko na klatkach kluczowych (`-g 50` przy 25 kl./s = co 2 s). Fragment
`parts:00:00:03-00:00:06` zaczyna się od **następnej** klatki kluczowej (4 s) — początek przepada.
Dokładny początek wymaga przekodowania w `ffmpeg`. `+` skleja pliki o identycznych parametrach.

### Rozdziały i okładka

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -c:v libx264 -pix_fmt yuv420p a.mp4
ffmpeg -nostdin -v error -f lavfi -i color=c=navy:s=600x600 -frames:v 1 cover.jpg
printf 'CHAPTER01=00:00:00.000\nCHAPTER01NAME=Wstęp\nCHAPTER02=00:00:03.000\nCHAPTER02NAME=Część główna\n' > rozdzialy.txt
mkvmerge -q -o z-rozdz.mkv --chapters rozdzialy.txt --attachment-mime-type image/jpeg --attach-file cover.jpg a.mp4
mkvmerge -J z-rozdz.mkv | jq -c '[.chapters[0].num_entries, .attachments[0].file_name]'
# oczekiwane: [2,"cover.jpg"]
```

Opcje załącznika (`--attachment-mime-type`, `--attachment-name`) stoją przed `--attach-file`.
Nazwę `cover.jpg` rozpoznają menedżery mediów. Czcionki do napisów ASS: `font/ttf`, `font/otf`.

### Dwie wersje językowe z przesunięciem dźwięku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=f=440:d=3 -c:v libx264 -pix_fmt yuv420p -c:a aac pl.mp4
ffmpeg -nostdin -v error -f lavfi -i sine=f=660:d=3 -c:a libopus en.opus
# opcja-spoza-pomocy: --original-flag — mkvmerge --ui-language en_US --help (polska pomoc tłumaczy nazwy opcji)
mkvmerge -q -o dwujezyczny.mkv --language 0:pl --language 1:pl --track-name 1:Polski --original-flag 1:yes pl.mp4 \
  --language 0:en --track-name 0:English --default-track-flag 0:no --sync 0:500 en.opus
ffprobe -v error -select_streams a -show_entries stream=start_time:stream_tags=language:stream_disposition=default,original -of compact=p=0 dwujezyczny.mkv
# oczekiwane: disposition:default=1|disposition:original=1
# oczekiwane: tag:language=eng
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| krzaki w polskich napisach, kod 1 | SRT w CP1250 | `--sub-charset ID:cp1250` |
| język ustawił się nie tej ścieżce | opcja dotyczy pliku podanego po niej | kolejność: opcje, potem plik |
| napisy włączają się same | automatyczne `default=yes` | `--default-track-flag ID:no` |
| fragment krótszy niż zamówiony | cięcie tylko na klatkach kluczowych | punkty cięcia z listy klatek kluczowych albo `ffmpeg` |
| film staje na złączeniu | części o różnych parametrach | sklejanie w `ffmpeg` z przekodowaniem |
| ostrzeżenie o „append mapping” | kilka ścieżek danego typu | `--append-to` jawnie |
| skrypt nie rozpoznaje komunikatów | komunikaty po polsku | `--ui-language en_US` |
| opcji z dokumentacji nie ma w `--help` | polska pomoc tłumaczy nawet nazwy opcji | `mkvmerge --ui-language en_US --help` |

Wynik MP4: `ffmpeg -i film.mkv -map 0 -c copy -c:s mov_text film.mp4` — napisy w MP4 dostają
`default=1` i FFmpeg 9 tego nie cofa; gdy napisy mają być opcjonalne, oddaj osobny plik SRT.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mkvmerge` · danaco-id-1148 · plik `SKILL.md`
