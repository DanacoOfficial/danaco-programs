---
name: mkvtoolnix
description: "MKVToolNix (mkvmerge, mkvextract, mkvinfo, mkvpropedit) do pracy z kontenerem Matroska (.mkv) na serwerze Danaco Nexus — łączenie ścieżek wideo/audio/napisów w jeden plik MKV, wersje językowe z poprawnymi flagami (domyślna, wymuszona, oryginalna, dla niesłyszących), napisy SRT/ASS z właściwym kodowaniem i czcionkami, przesunięcie synchronizacji, rozdziały i okładki, wyciąganie ścieżek, bezstratne cięcie i sklejanie, edycja metadanych bez ponownego kodowania. Sięgaj po ten skill zawsze, gdy trzeba złożyć finalny kontener z gotowych ścieżek, naprawić krzaki w polskich napisach, przesunąć dźwięk względem obrazu, wyciąć fragment bez rekompresji albo poprawić tytuł/flagi bez utraty jakości — to jest narzędzie od kontenera, nie od kodowania obrazu/dźwięku (do tego ffmpeg)."
---

# MKVToolNix — kontener Matroska bez utraty jakości

## 1. Do czego służy i kiedy sięgać

Cztery programy działające na **kontenerze**, nie na próbkach – wszystko jest bezstratne i trwa
milisekundy–sekundy (ogranicza tylko dysk):

| Program | Rola |
|---|---|
| `mkvmerge` | składanie ścieżek z wielu plików w MKV, cięcie, sklejanie, identyfikacja (`-J`) |
| `mkvextract` | wyciąganie ścieżek, rozdziałów, tagów, załączników |
| `mkvinfo` | drzewo struktury EBML do diagnostyki |
| `mkvpropedit` | zmiana tytułu, flag, języka ścieżek **w miejscu**, bez przepisywania pliku |

**Kiedy NIE:** kodowanie, skalowanie, filtry, normalizacja głośności → `ffmpeg`; wynik w MP4 →
złóż MKV, potem `ffmpeg -c copy` (sekcja 6); cięcie z dokładnością do klatki → `ffmpeg` z ponownym
kodowaniem (mkvmerge tnie tylko na klatkach kluczowych, 4.6); konwersja formatów napisów → `ffmpeg`
lub narzędzia napisów; montaż → `kdenlive`/`melt`.

## 2. Uruchamianie na serwerze Nexusa

```
mkvmerge --version      # mkvmerge v102.0 ('Little Houses') 64-bit
mkvpropedit --version   # v102.0, w PATH (bez LD_LIBRARY_PATH)
```
`mkvmerge`, `mkvextract`, `mkvinfo`, `mkvpropedit` i okienkowe `mkvtoolnix-gui` pochodzą z jednej paczki
MKVToolNix 102.0 (`/danaco-nexus/danaco-programs/wideo/mkvtoolnix/program/app`; polecenia w
`/danaco-nexus/danaco-programs/bin` to dowiązania do plików tej paczki). Okienkowe `mkvtoolnix-gui` – dla agenta tylko
`QT_QPA_PLATFORM=offscreen mkvtoolnix-gui --version` (bez tej zmiennej zrzut pamięci). Komunikaty są
po polsku (locale) – w skryptach szukaj słowa `Ostrzeżenie`/`Błąd` albo uruchamiaj z `LC_ALL=C`.
Kod wyjścia: 0 – OK, **1 – ostrzeżenia (plik powstał)**, 2 – błąd. Kod 1 traktuj poważnie (4.2).

## 3. Wiedza potrzebna do dobrego pliku

**Identyfikatory ścieżek.** W `mkvmerge` opcja `--language 1:pl` dotyczy ścieżki 1 **pliku, który
następuje po opcjach** (numeracja z `mkvmerge -i plik_źródłowy`). W `mkvextract` – ID z `-J` pliku MKV.
W `mkvpropedit` – `track:N` (od 1, kolejność w pliku) albo `track:a2` (druga ścieżka audio), `track:s1`.

**Flagi ścieżek – co widzi odtwarzacz:**

| Flaga (`mkvmerge` / `mkvpropedit`) | Znaczenie | Typowe użycie |
|---|---|---|
| `--default-track-flag` / `flag-default` | wybierana automatycznie | jedna na typ: lektor PL, napisy zwykle `no` |
| `--forced-display-flag` / `flag-forced` | wyświetlana zawsze | napisy tylko do obcojęzycznych wstawek |
| `--original-flag` / `flag-original` | ścieżka w języku oryginału | audio z planu |
| `--hearing-impaired-flag` / `flag-hearing-impaired` | dla niesłyszących (SDH) | napisy z opisami dźwięków |
| `--commentary-flag` / `flag-commentary` | komentarz | ścieżka reżyserska |
| `--visual-impaired-flag` | audiodeskrypcja | wersja dla niewidomych |

**Pułapka:** mkvmerge sam ustawia `default=yes` na **pierwszej ścieżce każdego typu**, także napisach.
Przy kilku ścieżkach audio i napisach ustawiaj flagi jawnie dla każdej.

**Język:** podawaj kod BCP 47 (`pl`, `en`, `pt-BR`); mkvmerge zapisze go jako `language_ietf` i
równolegle stary ISO 639-2 (`pol`). Brak języka = `und` – odtwarzacze nie dopasują ścieżki do
preferencji widza.

**Kodowanie napisów.** MKV przechowuje napisy tekstowe w UTF-8. Polskie SRT z Windows są często w
**CP1250** – bez `--sub-charset` powstają krzaki (U+FFFD) zamiast „ąęłśżź”.

**Napisy ASS/SSA** odwołują się do czcionek po nazwie. Na odbiorcy czcionki może nie być – dołącz plik
czcionki jako załącznik (`font/ttf`, `font/otf`), odtwarzacze (mpv, VLC, Plex) go użyją.

**Klatki kluczowe.** Bez rekompresji można zacząć fragment tylko od klatki kluczowej. Materiał z
kamer/telefonów ma je co 1–2 s, z serwisów streamingowych co 2–10 s.

## 4. Przepisy (sprawdzone 02.10.2026 na v97.0; obecna wersja 102.0)

Materiał: `a.mp4` (H.264 1280×720 25 fps, GOP 50, AAC, 10 s), `en.opus`, napisy PL w UTF-8 i CP1250.

### 4.1 Rozpoznanie pliku przed pracą
```bash
mkvmerge -J plik.mkv | python3 -c "
import json,sys; d=json.load(sys.stdin)
for t in d['tracks']:
    p=t['properties']; print(t['id'], t['type'], t['codec'], p.get('language_ietf'), p.get('track_name'),
          'def', p.get('default_track'), 'forced', p.get('forced_track'))"
```
`-J` daje też `attachments`, `chapters`, `container.properties.duration` (ns). Dla plików MP4/AVI
pokazuje numerację, której użyjesz w opcjach `mkvmerge`.

### 4.2 Polskie napisy z Windows (CP1250)
```bash
file napisy.srt                    # „Non-ISO extended-ASCII text” = nie UTF-8
mkvmerge -o film.mkv wideo.mp4 --sub-charset 0:cp1250 --language 0:pl napisy.srt
```
Sprawdzone: bez `--sub-charset` mkvmerge kończy się kodem 1 i ostrzeżeniem „Ta ścieżka napisów
tekstowych zawiera nieprawidłowe 8-bitowe znaki…”, a wyciągnięte napisy mają `�` zamiast „żółć”; z
`--sub-charset 0:cp1250` – „Zażółć gęślą jaźń” poprawnie. Inne częste kodowania: `iso-8859-2`
(starsze pliki z Linuksa), `utf-16` (eksporty z niektórych edytorów – mkvmerge rozpozna BOM sam).

### 4.3 Wersja dwujęzyczna z poprawnymi flagami i przesunięciem ścieżki
```bash
mkvmerge -o film.mkv \
  --language 0:pl --language 1:pl --track-name 1:"Polski" --original-flag 1:yes wideo.mp4 \
  --language 0:en --track-name 0:"English" --default-track-flag 0:no --sync 0:500 en.opus \
  --language 0:pl --sub-charset 0:cp1250 --default-track-flag 0:no --hearing-impaired-flag 0:yes napisy.srt
```
Wynik w `ffprobe -show_entries stream_disposition=default,original,hearing_impaired`: audio PL
`default=1, original=1`; EN `default=0`, start 0,493 s (500 ms opóźnienia minus pre-skip Opus);
napisy `default=0, hearing_impaired=1`.

**`--sync ID:ms`** przesuwa ścieżkę (ujemne – wcześniej). Dźwięk spóźniony względem ust o 120 ms →
`--sync 1:-120`. Dryf narastający w czasie (inne fps nagrań) → `--sync 1:0,1001/1000`
(współczynnik). Ocena: obejrzyj fragment z wyraźnym klaśnięciem/zgłoskami „p”, „b”.

### 4.4 Napisy ASS z dołączoną czcionką
```bash
F=$(fc-match -f '%{file}' "DejaVu Sans")
mkvmerge -o film.mkv wideo.mp4 --language 0:pl napisy.ass --attachment-mime-type font/ttf --attach-file "$F"
```
`-J` → `attachments: [('DejaVuSans.ttf', 'font/ttf', 759720)]`. Dołączaj tylko czcionki faktycznie
użyte w stylach (`grep -i '^Style:' napisy.ass`) – i sprawdź licencję czcionki na redystrybucję.

### 4.5 Zmiana flag i tytułu w gotowym pliku (bez remuksu)
```bash
mkvpropedit film.mkv --edit info --set "title=Materiał Nexus" \
  --edit track:a2 --set flag-default=1 --edit track:a1 --set flag-default=0 \
  --edit track:s1 --set flag-forced=1 --set language=pl
```
0,02 s niezależnie od rozmiaru pliku. Plik jest zmieniany w miejscu – przy jedynej kopii materiału
klienta zrób kopię. Po edycji zawsze odczytaj wynik (4.1).

### 4.6 Bezstratne cięcie fragmentu – tylko na klatkach kluczowych
```bash
ffprobe -v error -select_streams v -show_entries frame=key_frame,pts_time -of csv=p=0 a.mp4 \
  | awk -F, '$1==1{print $2}'                       # 0 2 4 6 8 – klatki kluczowe
mkvmerge -o fragment.mkv --split parts:00:00:04-00:00:06 a.mp4
mkvmerge -o skrot.mkv --split parts:00:00:01-00:00:03,+00:00:07-00:00:09 a.mp4   # „+” = sklej w jeden plik
```
Sprawdzone: `parts:00:00:03-00:00:06` dał plik **2,014 s, 50 klatek – od 4,0 s**, czyli mkvmerge
zaczyna fragment od **najbliższej następnej** klatki kluczowej i **gubi 3,0–4,0 s**. (`ffmpeg -ss 3
-c copy` zachowuje się odwrotnie – zaczyna od poprzedniej klatki kluczowej.) Zasada: punkty cięcia
ustawiaj na klatkach kluczowych z listy; gdy potrzebny dokładny początek – przekoduj sam fragment w
`ffmpeg`. Inne tryby: `--split duration:00:10:00`, `--split size:2G`, `--split chapters:all`.

### 4.7 Sklejanie plików jednej sesji nagraniowej
```bash
mkvmerge -o calosc.mkv czesc1.mp4 + czesc2.mp4
```
Działa dla plików o identycznych parametrach (kodek, rozdzielczość, profil, częstotliwość audio) –
np. kolejne pliki z kamery dzielącej nagranie co 4 GB. Inne parametry → mkvmerge odmówi albo powstanie
plik, który zatrzymuje się na złączeniu; wtedy `ffmpeg` concat z przekodowaniem. Przy kilku ścieżkach
danego typu podaj `--append-to` jawnie (inaczej ostrzeżenie o domyślnym mapowaniu).

### 4.8 Rozdziały, okładka, wyciąganie
```bash
mkvmerge -o z-rozdz.mkv --chapters rozdzialy.txt film.mkv        # CHAPTER01=00:00:00.000 / CHAPTER01NAME=Intro
mkvmerge -o z-okladka.mkv --attachment-mime-type image/jpeg --attachment-name cover.jpg --attach-file okladka.jpg film.mkv
mkvextract film.mkv tracks 0:v.h264 1:a.aac 2:n.srt               # ID z -J
mkvextract film.mkv chapters rozdzialy.xml
mkvmerge -o tylko-obraz.mkv --no-audio --no-subtitles film.mkv
```
Okładka: nazwa `cover.jpg`/`cover.png` (tak rozpoznają ją menedżery mediów), 600×600–1000×1500 px.
Format rozdziałów i XML: `references/formaty-i-diagnostyka.md`.

## 5. Typowe błędy i jak je rozpoznać

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| krzaki w napisach, kod wyjścia 1 | SRT w CP1250 | `--sub-charset ID:cp1250` (4.2) |
| odtwarzacz gra zły język | flagi default na kilku ścieżkach / `und` | jawne flagi i języki (4.3), `mkvpropedit` (4.5) |
| napisy pojawiają się same | `default=yes` nadany automatycznie | `--default-track-flag ID:no` |
| ASS w innym kroju niż projekt | brak czcionki u odbiorcy | załącznik czcionki (4.4) |
| fragment krótszy niż zamówiony | cięcie poza klatką kluczową | 4.6 |
| zatrzymanie na złączeniu | różne parametry plików | `ffmpeg` z przekodowaniem |
| ostrzeżenie o „append mapping” | kilka ścieżek danego typu | `--append-to` |
| flagi zniknęły po konwersji do MP4 | muxer MP4 ustawia default po swojemu | sekcja 6 |

## 6. MKV → MP4 (publikacja na platformach)

```bash
ffmpeg -i film.mkv -map 0 -c copy -c:s mov_text film.mp4
ffprobe -v error -show_entries stream=index,codec_name:stream_tags=language:stream_disposition=default -of compact film.mp4
```
Sprawdzone: H.264, AAC i Opus przechodzą bez zmian, SRT → `mov_text`, języki zachowane – ale
**napisy dostały `default=1`**, choć w MKV miały 0 – i w ffmpeg 7.0.2 ani 9.0.2 nie da się tego cofnąć
(`-disposition:s:0 -default`, `-disposition:3 0`, `-disposition:s -default` – bez zmian, sprawdzone).
Część odtwarzaczy pokaże więc takie napisy od razu. Gdy napisy mają być opcjonalne, oddaj MP4 bez
napisów i osobny plik `.srt`/`.vtt` (platformy wideo i tak przyjmują napisy osobno). ASS w MP4 traci style; PGS (napisy obrazkowe z Blu-ray) MP4 nie
obsługuje wcale – zostaw MKV albo wypal napisy w obraz (`ffmpeg -vf subtitles=…`).

## 7. Weryfikacja wyniku

1. `mkvmerge -J` (4.1) – liczba ścieżek, języki, nazwy, flagi, załączniki, rozdziały.
2. Kod wyjścia `mkvmerge` = 0 (1 oznacza ostrzeżenie – przeczytaj).
3. `ffprobe -show_entries format=duration` – czas zgodny z oczekiwanym; po cięciu i sklejaniu zsumuj
   części.
4. Napisy: `mkvextract … tracks ID:kontrola.srt` i `grep -c '�' kontrola.srt` = 0.
5. Synchronizacja: odtwórz 5–10 s z wyraźną mową lub klaśnięciem (`ffmpeg -ss 30 -t 10 -i film.mkv
   probka.mp4`) – przesunięcie > 45 ms (dźwięk przed obrazem) lub > 125 ms (po) jest zauważalne
   dla widza (zalecenia ITU-R BT.1359).

## 8. Łączenie z innymi programami

`ffmpeg`/`ffmpeg9` (kodowanie ścieżek, konwersja do MP4) → **mkvmerge** (złożenie, flagi, napisy) →
`mkvpropedit` (poprawki) → `ffprobe` (kontrola). Lektor/dubbing z `piper`/`python-lektor-*` jako osobna
ścieżka audio z `--sync`; napisy z `whisperx` (`--output_format srt`, już w UTF-8).

## 9. Licencja

MKVToolNix – GNU GPL v2. Kodeki w kontenerze mają własne licencje; MKVToolNix ich nie koduje.
