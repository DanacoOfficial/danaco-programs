---
name: kodeki-dzwieku
description: "Kodery i dekodery dźwięku z wiersza poleceń na serwerze Danaco: lame 3.101 (MP3), oggenc 1.4.3 (Ogg Vorbis), opusenc/opusdec 0.2 z libopus 1.6.1 (Opus – mowa od 16–24 kb/s, muzyka 96–128 kb/s), flac 1.5 (FLAC bezstratny, test integralności) i metaflac (znaczniki, okładka, ReplayGain bez ponownego kodowania), plus vorbiscomment, opusinfo, ogginfo. Skill zawiera zmierzoną tabelę rozmiarów i czasów dla muzyki i mowy, dobór formatu do zastosowania (strona WWW, podcast, archiwum, gra, e-mail), znaczniki z polskimi literami i okładką w MP3/Ogg/Opus/FLAC, kontrolę integralności, bezprzerwowe dekodowanie i równoległe przetwarzanie katalogów. Użyj, gdy pada: zamień WAV na MP3/Opus/Ogg/FLAC, mały plik dźwięku na stronę, nagranie lektora, archiwum bez strat, ustaw tytuł i wykonawcę, okładka, ReplayGain, sprawdź uszkodzony plik. Złożone operacje (cięcie, efekty, AAC/M4A, wideo) – ffmpeg i sox."
license: "LAME – LGPL; vorbis-tools (oggenc, vorbiscomment, ogginfo) oraz flac i metaflac (programy) – GPL, biblioteki libvorbis i libFLAC – BSD; opus-tools i libopus – BSD. Pliki wynikowe bez ograniczeń; patenty MP3 wygasły (2017)."
---

# Kodeki dźwięku – lame, oggenc, opusenc/opusdec, flac, metaflac

## 1. Do czego służą i kiedy nie

Wyspecjalizowane kodery referencyjne dla czterech najważniejszych formatów dźwięku. Dają pełną
kontrolę nad parametrami kodowania i znacznikami, są szybkie i nie wymagają ffmpeg.

| Zastosowanie | Format i polecenie | Ustawienie wyjściowe |
|---|---|---|
| Najszersza zgodność (e-mail, stare odtwarzacze, samochód) | MP3 – `lame` | `-V 2` (muzyka), `-V 7` lub `-b 48 -m m` (mowa) |
| Dźwięk na stronę WWW, aplikację, grę (nowoczesne przeglądarki) | Opus – `opusenc` | 96 kb/s muzyka, 24–32 kb/s mowa |
| Podcast, lektor, nagrania rozmów | Opus (`opusenc --speech`) lub MP3 mono | 24–32 kb/s Opus; MP3 64 kb/s mono dla zgodności |
| Gry i silniki, które preferują Vorbis (Godot, Unity, starsze) | Ogg Vorbis – `oggenc` | `-q 4…6` |
| Archiwum, przekaz do dalszej obróbki | FLAC – `flac` | `-8` (mniej miejsca) albo `-5` (szybciej) |
| Znaczniki/okładka/ReplayGain w FLAC bez ponownego kodowania | `metaflac` | – |

Kiedy **nie** używać: AAC/M4A (Safari, iOS, wideo) – `ffmpeg -c:a aac`; cięcie, łączenie, efekty,
normalizacja głośności – `sox`, `ffmpeg`; dźwięk w pliku wideo – `ffmpeg`. Nigdy nie koduj stratnie
pliku już stratnego (MP3→Opus) – źródłem zawsze WAV albo FLAC.

## 2. Co jest na serwerze

| Polecenie | Wersja | Uwagi |
|---|---|---|
| `lame` | LAME 3.101 (beta 3) | koder MP3, `--decode` dekoduje do WAV |
| `oggenc`, `oggdec` | vorbis-tools 1.4.3 | koder i dekoder Ogg Vorbis |
| `opusenc`, `opusdec` | opus-tools 0.2, libopus 1.6.1 | Opus w kontenerze Ogg (`.opus`) |
| `flac`, `metaflac` | flac 1.5.0 | kodowanie/dekodowanie/test; metadane |
| `vorbiscomment`, `ogginfo`, `opusinfo` | – | znaczniki i kontrola plików Ogg/Opus |
| `ffmpeg`, `ffprobe` (`ffmpeg9`, `ffprobe9`) | – | odczyt znaczników, kontrola, AAC |

Wszystkie w `PATH` (`/danaco-nexus/danaco-programs/bin` → `/usr/bin`). Wyniki zapisuj w katalogu projektu albo w
`$TMPDIR`, nigdy w `~`.

## 3. Wejście i podstawowe opcje

- `oggenc` i `opusenc` przyjmują WAV 8/16/24-bit i 32-bit float, **nie** 32-bit całkowity (domyślny
  wynik `sox -n … synth`): `opusenc` kończy się `ERROR: Unsupported WAV sample size.` (kod 1), a `oggenc`
  wypisuje `BŁĄD: plik WAV jest w nieobsługiwanym podformacie` i **pada z naruszeniem ochrony pamięci
  (kod 139)** – w skryptach sprawdzaj kod wyjścia. Naprawa: `sox we.wav -b 16 we16.wav`.
  `lame` i `flac` przyjmują takie pliki. Wszystkie przyjmują też FLAC (`oggenc`, `opusenc`) lub
  surowy PCM z opcjami.
- Opus zawsze koduje wewnętrznie 48 kHz; `opusdec` bez `--rate` **przywraca oryginalną częstotliwość**
  zapisaną w nagłówku (próba: źródło 44,1 kHz → dekodowanie 44,1 kHz; mowa 22 050 Hz → `Original sample
  rate: 22050 Hz` w `opusinfo`). `--rate 48000` wymusza 48 kHz.

| Polecenie | Najważniejsze opcje |
|---|---|
| `lame` | `-V 0…9` VBR (0 najlepsza), `-b 128` CBR, `-m m/j/s` tryb kanałów, `--resample 22.05`, `--id3v2-utf16 --tt --ta --tl --ty --tn --tg --ti okładka.jpg`, `--quiet`, `--decode` |
| `oggenc` | `-q -1…10` (domyślnie 3), `-b`/`-m`/`-M` przepływność, `-t -a -l -N -c 'POLE=wartość'` znaczniki, `-o`, `-Q` cicho, `--downmix`, `--resample` |
| `opusenc` | `--bitrate kb/s`, `--vbr` (domyślnie), `--cvbr`, `--hard-cbr`, `--speech`/`--music`, `--comp 0–10`, `--framesize`, `--downmix-mono`, `--title --artist --album --comment POLE=… --picture plik`, `--quiet` |
| `opusdec` | `--rate`, `--float`, `--quiet`, `--force-wav` |
| `flac` | `-0…-8`, `-d` dekoduj, `-t` test, `-s` cicho, `-o`, `-f` nadpisz, `--keep-foreign-metadata` |
| `metaflac` | `--set-tag`, `--remove-tag`, `--import-tags-from`, `--import-picture-from`, `--add-replay-gain`, `--list`, `--show-tag` |

## 4. Pomiary: ile miejsca i czasu (muzyka i mowa)

Muzyka: 60 s fragment utworu elektronicznego (render demo LMMS), WAV 44,1 kHz stereo 16 bit – 10,58 MB.

| Polecenie | Rozmiar | Śr. przepływność | Czas kodowania |
|---|---|---|---|
| `lame -V 0` | 1,97 MB | ≈ 262 kb/s | 0,42 s |
| `lame -V 2` | 1,50 MB | ≈ 200 kb/s | 0,38 s |
| `lame -V 5` | 1,09 MB | ≈ 145 kb/s | 0,34 s |
| `lame -b 128` (CBR) | 0,96 MB | 128 kb/s | 0,37 s |
| `oggenc -q 3` | 0,83 MB | ≈ 111 kb/s | 0,42 s |
| `oggenc -q 6` | 1,57 MB | ≈ 209 kb/s | 0,36 s |
| `opusenc --bitrate 64` | 0,48 MB | 64 kb/s | 0,25 s |
| `opusenc --bitrate 96` | 0,73 MB | 96 kb/s | 0,28 s |
| `opusenc --bitrate 128` | 0,98 MB | 128 kb/s | 0,31 s |
| `flac -5` | 7,76 MB (73 %) | – | 0,07 s |
| `flac -8` | 7,72 MB (73 %) | – | 0,15 s |

Mowa: lektor `piper` (głos `pl_PL-gosia-medium`), 13,5 s, WAV 22 050 Hz mono – 594 kB.

| Polecenie | Rozmiar | Uwagi |
|---|---|---|
| `opusenc --bitrate 16` | 30 kB | zrozumiała mowa, słyszalne artefakty |
| `opusenc --bitrate 24` | 43 kB | dobry kompromis dla lektora |
| `opusenc --bitrate 32 --speech` | 56 kB | bardzo dobra jakość mowy |
| `oggenc -q 0` | 54 kB | Vorbis przy niskich przepływnościach słabszy od Opus |
| `lame -b 48 -m m` | 81 kB | MP3 mono dla zgodności |
| `lame -V 7` | 102 kB | |
| `flac -8` | 362 kB | 61 % oryginału |

Wnioski: Opus daje najmniejsze pliki przy tej samej jakości (muzyka 96 kb/s ≈ MP3 `-V 2` przy połowie
rozmiaru; mowa 24 kb/s); FLAC muzyki elektronicznej to ok. 73 % WAV (akustyczna zwykle 50–60 %);
`flac -8` zamiast `-5` daje 0,5 % mniej przy dwukrotnym czasie. Wszystkie kodery to jeden rdzeń na plik –
katalogi koduj równolegle (przepis 7).

## 5. Przepisy (sprawdzone na serwerze 01.10.2026)

### Przepis 1. MP3 z pełnymi znacznikami, polskimi literami i okładką

```bash
lame --quiet -V 2 --id3v2-only --id3v2-utf16 \
  --tt 'Zażółć gęślą jaźń' --ta 'Danaco' --tl 'Album' --ty 2026 --tn 1/10 --tg 'Electronic' \
  --ti okladka.jpg muzyka.wav utwor.mp3
ffprobe -v error -show_entries format_tags -of compact utwor.mp3
# format|tag:encoder=LAME …|tag:title=Zażółć gęślą jaźń|tag:artist=Danaco|tag:album=Album|tag:track=1/10|tag:genre=Electronic|tag:date=2026
```

`--id3v2-utf16` musi stać **przed** `--tt/--ta/--tl` (inaczej krzaki w polskich literach);
`--id3v2-only` pomija stary ID3v1 (128 bajtów, bez UTF). Okładka trafia jako strumień `mjpeg` z
`disposition:attached_pic=1` (widoczny w `ffprobe -show_streams`). Okładka: kwadrat 500–1400 px, JPEG.

### Przepis 2. Opus i Ogg ze znacznikami i okładką; przeniesienie znaczników z FLAC

```bash
opusenc --quiet --bitrate 32 --title 'Mowa' --artist 'Danaco' --comment 'LANGUAGE=pl' --picture okladka.jpg mowa.wav mowa.opus
opusinfo mowa.opus | grep -E 'title|artist|LANGUAGE|PICTURE|Original sample rate'
oggenc -Q -q 4 -t 'Żółw' -a 'Danaco' -c 'COMMENT=próba' muzyka.wav -o muzyka.ogg
vorbiscomment -l muzyka.ogg                     # COMMENT=próba / title=Żółw / artist=Danaco
```

Z FLAC jako źródła `opusenc` i `oggenc` **przenoszą znaczniki same** (sprawdzone: `TITLE=Żółta łódź`,
`ARTIST`, `DATE` i okładka `METADATA_BLOCK_PICTURE` z FLAC trafiły do `.opus`; do `.ogg` – znaczniki
tekstowe). Dlatego archiwum FLAC z kompletem metadanych to najlepsze źródło wszystkich wersji.
Zmiana znaczników Ogg bez kodowania: `vorbiscomment -a -t 'TITLE=Nowy' plik.ogg` (dopisuje). Uwaga:
`-w` **zastępuje wszystkie** znaczniki – po `vorbiscomment -w -t 'TITLE=Nowy'` zostało tylko `TITLE=Nowy`
(ARTIST i DATE zniknęły).

### Przepis 3. FLAC: archiwum, znaczniki, okładka, ReplayGain, test

```bash
flac -s -8 nagranie.wav -o nagranie.flac
metaflac --set-tag=TITLE='Tytuł' --set-tag=ARTIST='Danaco' --set-tag=DATE=2026 nagranie.flac
metaflac --import-picture-from=okladka.jpg nagranie.flac
metaflac --add-replay-gain nagranie.flac
metaflac --show-tag=REPLAYGAIN_TRACK_GAIN --show-tag=REPLAYGAIN_TRACK_PEAK nagranie.flac
# REPLAYGAIN_TRACK_GAIN=-3.65 dB  /  REPLAYGAIN_TRACK_PEAK=0.79376221
flac -t nagranie.flac                            # nagranie.flac: ok
flac -d -s nagranie.flac -o z-flac.wav           # z powrotem do WAV, bit w bit
```

ReplayGain zapisuje sugerowaną korektę głośności (tu -3,65 dB) – odtwarzacz ją stosuje, plik się nie
zmienia. Dla albumu podaj wszystkie pliki naraz (`metaflac --add-replay-gain *.flac` – liczy też
`REPLAYGAIN_ALBUM_*`); pliki muszą mieć tę samą częstotliwość – inaczej `ERROR: sample rate of 22050 Hz
does not match previous files' 44100 Hz`.

### Przepis 4. Dekodowanie bez przerw i zmian długości

```bash
lame --quiet --decode utwor.mp3 z-mp3.wav
opusdec --quiet utwor.opus z-opus.wav
oggdec -Q utwor.ogg -o z-ogg.wav
soxi -s muzyka.wav z-mp3.wav z-opus.wav z-ogg.wav    # wszędzie 2646000 próbek
```

Sprawdzone: wszystkie trzy formaty (i `ffmpeg -i utwor.mp3 x.wav`) zwracają **dokładnie** 2 646 000
próbek jak oryginał – nagłówek LAME i pre-skip Opus (312 próbek) usuwają opóźnienie kodera. Ważne przy
pętlach w grach i ścieżkach do montażu; do pętli bez kliknięć i tak wybieraj Ogg/Opus (MP3 w niektórych
silnikach i przeglądarkach nie jest bezprzerwowe).

### Przepis 5. Dźwięk na stronę WWW (Opus + AAC dla Safari)

```bash
opusenc --quiet --bitrate 96 muzyka.wav muzyka.opus            # Chrome, Firefox, Edge, Android
ffmpeg -v error -i muzyka.wav -c:a aac -b:a 128k muzyka.m4a     # Safari/iOS (AAC), 1,0 MB / 60 s
```

```html
<audio controls preload="metadata">
  <source src="muzyka.opus" type="audio/ogg; codecs=opus">
  <source src="muzyka.m4a" type="audio/mp4">
</audio>
```

Dźwięki interfejsu (kliknięcia, powiadomienia): mono, 48–64 kb/s Opus, kilka kB. Podkład tła strony:
Opus 64–96 kb/s, ok. 0,5–0,7 MB na minutę. Uniwersalnie jednym plikiem: MP3 `-V 5` (wszędzie).

### Przepis 6. Podcast / lektor: głośność, potem kodowanie

```bash
ffmpeg -v error -y -i mowa.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 mowa-ln.wav
opusenc --quiet --bitrate 32 --speech mowa-ln.wav odcinek.opus
lame --quiet -V 7 -m m mowa-ln.wav odcinek.mp3                   # wersja dla zgodności
ffmpeg -hide_banner -i odcinek.opus -af ebur128=framelog=quiet -f null - 2>&1 | grep ' I:'   # I: -16.6 LUFS
```

Normalizacja (-16 LUFS – standard podcastów; -19 dla mono wg niektórych platform) **przed** kodowaniem,
bo koder stratny nie zmienia głośności. `opusenc` wypisuje `Skipping chunk of type "LIST"` dla WAV z
ffmpeg – nieszkodliwe. Pomiar po kodowaniu: -16,6 LUFS (różnica 0,6 dB to typowa tolerancja).

### Przepis 7. Cały katalog równolegle (z odstępami i polskimi literami w nazwach)

```bash
mkdir -p wy
find we -name '*.wav' -print0 | xargs -0 -P 8 -I{} sh -c 'f="{}"; b=$(basename "$f" .wav); lame --quiet -V 2 "$f" "wy/$b.mp3"'
```

Próba: 16 plików po 60 s (`utwór 1.wav` …) – równolegle 8 procesów **0,82 s**, kolejno 6,03 s (7,4×).
Koder używa jednego rdzenia na plik, więc `-P` = liczba rdzeni, które wolno zająć (serwer ma 32 –
na wspólnej maszynie 8). `-print0`/`-0` i cudzysłowy chronią nazwy z odstępami. Ten sam wzór dla
`opusenc`, `oggenc`, `flac`.

### Przepis 8. Kontrola plików: uszkodzone, ucięte, niezgodne

```bash
flac -s -t plik.flac; echo $?                       # 0 = ok; uszkodzony: ERROR while decoding data, kod 1
ogginfo plik.ogg | tail -2                          # Average bitrate … / Strumień logiczny 1 zakończony
opusinfo plik.opus | grep -E 'Playback gain|Pre-skip|Original sample rate'
ffmpeg -v error -i plik.mp3 -f null -               # MP3: brak wyjścia = brak błędów dekodera
```

Pułapka: ucięty MP3 (`head -c 200000 m.mp3 > u.mp3`) daje `ffmpeg … invalid new backstep -1`, ale
**kod 0** – w skryptach traktuj każdy tekst na stderr jako błąd: `[ -z "$(ffmpeg -v error -i f.mp3 -f
null - 2>&1)" ]`. FLAC ma wbudowaną sumę MD5 próbek, więc `flac -t` wykrywa też ciche uszkodzenia
(dlatego FLAC to dobre archiwum).

### Przepis 9. Usunięcie metadanych (prywatność) bez ponownego kodowania

```bash
ffmpeg -v error -y -i tag.mp3 -map 0:a -map_metadata -1 -fflags +bitexact -c copy czysty.mp3
ffprobe -v error -show_entries format_tags -of compact czysty.mp3     # format|  – brak znaczników
metaflac --remove-all-tags plik.flac && metaflac --remove --block-type=PICTURE plik.flac   # FLAC: dwa wywołania
```

`metaflac` nie łączy „operacji głównej” (`--remove`) ze skrótami (`--remove-all-tags`) w jednym
wywołaniu: `ERROR: you may not mix shorthand and major operations` (kod 1). `-map 0:a` pomija strumień okładki, `-map_metadata -1` – znaczniki, `-fflags +bitexact` – znacznik
`encoder=Lavf…` dopisywany przez ffmpeg. Nagrania od klientów i z dyktafonów często zawierają nazwę
urządzenia, datę i lokalizację – usuwaj je przed publikacją.

### Przepis 10. Potoki: bez plików pośrednich, surowy PCM, FLAC → MP3

```bash
sox --single-threaded muzyka.wav -t wav -b 16 - rate 48k | opusenc --quiet --bitrate 96 - wynik.opus
flac -s -d -c archiwum.flac | lame --quiet -V 2 - wynik.mp3                       # 60,03 s – długość zachowana
ffmpeg -v error -i we.wav -f s16le -ac 2 -ar 44100 - | lame --quiet -r -s 44.1 --bitwidth 16 -V 2 - raw.mp3
```

Wszystkie kodery czytają `-` jako standardowe wejście. **Pułapka wydajności `sox`**: efekt `rate` w
domyślnym trybie wielowątkowym (OpenMP) na 32 rdzeniach trwał **1,66 s i zużył 49,7 s CPU**, z
`--single-threaded` (albo `OMP_NUM_THREADS=1`) – **0,09 s / 0,09 s CPU**; w potoku z `opusenc` 5,4 s
zamiast ułamka sekundy. Na wspólnym serwerze zawsze `sox --single-threaded`; ffmpeg (`-ar 48000`)
– 0,02 s. `lame -r` (surowy PCM) wypisuje ostrzeżenie o libsndfile – nieszkodliwe, wynik poprawny.

### Przepis 11. Hi-res i telefon – skrajne przypadki

```bash
sox --single-threaded muzyka.wav -b 24 -r 96000 hires.wav && flac -s -8 hires.wav -o hires.flac  # 34,6 MB → 18,3 MB
sox --single-threaded hires.flac -b 16 -r 44100 cd.flac dither        # do CD/streamingu: 16 bit + dither
sox --single-threaded mowa.wav -r 8000 tel.wav && opusenc --quiet --bitrate 12 --speech tel.wav tel.opus   # 21,8 kB / 13,5 s
```

Zmniejszając głębię z 24 do 16 bitów, używaj `dither` (maskuje szum kwantyzacji). FLAC z 24-bit/96 kHz
przy materiale „podniesionym” z 16-bit/44,1 kHz to 53 % WAV, ale nie poprawia jakości – nie podnoś
parametrów sztucznie. Nagrania rozmów telefonicznych (8 kHz): Opus 12 kb/s `--speech` – ok. 100 kB na
minutę, wystarczające do archiwum i transkrypcji.

### Przepis 12. Obiektywna kontrola: co koder obciął w górnym paśmie

```bash
for f in muzyka.wav m-v2.mp3 m-v5.mp3 m-128.mp3 m-q3.ogg; do
  echo "$f $(sox --single-threaded "$f" -n sinc 16k stats 2>&1 | awk '/RMS lev dB/{print $4}') dB powyżej 16 kHz"
done
ffmpeg -v error -y -i m-96.opus -ar 44100 o.wav && sox --single-threaded o.wav -n sinc 16k stats 2>&1 | grep 'RMS lev'
sox --single-threaded m-v5.mp3 -n spectrogram -x 800 -y 300 -o widmo.png     # obraz widma do oceny wzrokowej
```

Energia powyżej 16 kHz (RMS): oryginał -39,3 dB; MP3 `-V 2` -41,7; Ogg `-q 3` -44,5; MP3 CBR 128 -50,3;
MP3 `-V 5` **-53,1** (górne pasmo prawie usunięte); Opus 96 i 64 kb/s ok. -40,2 (zachowane do 20 kHz).
To nie jest pełna miara jakości (ucho ocenia inaczej), ale szybko pokazuje agresywne filtry koderów –
do muzyki z blachami perkusji i nagrań przestrzennych wybieraj MP3 `-V 2` lub Opus ≥ 96 kb/s.

## 6. Integracja z innymi programami serwera

- `sox` – przygotowanie wejścia (`-b 16`, `-r 48000`, `-c 1`), cięcie, efekty; `sox` czyta FLAC, Ogg Vorbis i MP3, ale **nie Opus**
  (`sox FAIL formats: no handler for detected file type 'opus'`) – Opus najpierw `opusdec` lub `ffmpeg`.
- `ffmpeg` – AAC/M4A, normalizacja `loudnorm`, pomiar `ebur128`, dźwięk w wideo, usuwanie metadanych.
- `piper`, `kokoro` (lektor), `zynaddsubfx`, `lmms`, `scsynth` (muzyka i efekty) – źródła WAV do kodowania.
- `whisper`/`whisperx` – transkrypcja; najlepiej z WAV/FLAC, Opus 24–32 kb/s też wystarcza.
- `magick` – okładka (kwadrat, JPEG, 500–1400 px) przed `--ti`/`--picture`/`--import-picture-from`.
- Strony WWW – pliki z przepisu 5 w `<audio>`; serwery `caddy`/`nginx` podają właściwe typy MIME.

## 7. Wydajność

- Kodowanie 60 s stereo: MP3/Vorbis 0,34–0,42 s, Opus 0,25–0,31 s, FLAC 0,07–0,15 s (ok. 150–850× szybciej
  niż czas rzeczywisty), jeden rdzeń na plik.
- Równoległość: `xargs -P N` skaluje prawie liniowo (przepis 7).
- `opusenc --comp 5` przyspiesza kodowanie kosztem minimalnej jakości (domyślnie 10 – najwolniej, najlepiej).
- Przygotowanie wejścia `sox` zawsze z `--single-threaded`: zmiana częstotliwości 60 s muzyki 0,09 s
  zamiast 1,66 s i 50 s czasu procesora (przepis 10); w pętlach po setkach plików to różnica minut i
  zajętości całego serwera.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ERROR: Unsupported WAV sample size.` (opusenc) / naruszenie ochrony pamięci, kod 139 (oggenc) | WAV 32-bit całkowity | `sox we.wav -b 16 we16.wav` |
| Krzaki w tytułach MP3 | brak `--id3v2-utf16` przed `--tt`/`--ta` | kolejność opcji jak w przepisie 1 |
| Znaczniki Ogg zniknęły po edycji | `vorbiscomment -w` zastępuje wszystkie | `-a` (dopisz) |
| `ERROR: you may not mix shorthand and major operations` | `metaflac` z dwoma rodzajami operacji | rozdziel na dwa wywołania |
| `ERROR: sample rate … does not match previous files` | ReplayGain albumu z różnymi częstotliwościami | ujednolić `sox -r`, albo liczyć osobno |
| `Skipping chunk of type "LIST"`/`"fact"` | dodatkowe bloki w WAV z ffmpeg/sox | nieszkodliwe |
| Uszkodzony MP3, ale kod 0 z ffmpeg | ffmpeg zgłasza błędy dekodowania tylko na stderr | sprawdzaj pusty stderr (przepis 8) |
| Opus w Safari nie gra (starsze iOS) | brak obsługi Opus w Ogg | dodaj AAC/M4A (przepis 5) |
| Plik „większy niż oczekiwany” przy MP3 VBR | `-V 0`/`-V 2` dla trudnego materiału | `-V 5` albo CBR `-b 128`; mowa `-V 7 -m m` |
| Pasek postępu w dziennikach | tryb interaktywny koderów | `--quiet` (lame, opusenc), `-Q` (oggenc), `-s` (flac) |
| Ponowne kodowanie pogarsza dźwięk | stratne → stratne | źródłem zawsze WAV/FLAC |

## 9. Checklista

- [ ] Źródło bezstratne (WAV 16/24-bit lub FLAC), głośność ustawiona przed kodowaniem (`loudnorm`).
- [ ] Format dobrany do odbiorcy (tabela w sekcji 1); dla stron – Opus + AAC.
- [ ] Znaczniki z polskimi literami (UTF), okładka, rok, numer utworu; prywatne metadane usunięte.
- [ ] Kontrola: `flac -t`, `ogginfo`, `opusinfo`, `ffmpeg -v error … -f null -` z pustym stderr, `soxi -D` (długość).
- [ ] Katalogi kodowane równolegle z ograniczeniem `-P`; wyniki w katalogu projektu.

## 10. Ścieżka nauki i licencja

1. Sekcja 4 (pomiary) i przepis 5 – wybór formatu i przepływności.
2. Przepisy 1–3 – znaczniki, okładki, ReplayGain, archiwum FLAC.
3. Przepisy 4, 6, 8 – bezprzerwowość, podcast, kontrola jakości.
4. Przepisy 7, 9 – praca wsadowa i prywatność.

Zasada: koduj raz, ze źródła bezstratnego, i zawsze sprawdzaj wynik (długość, znaczniki, kontrola błędów).

Licencje: LAME – LGPL; programy `flac`/`metaflac`/`oggenc` – GPL, biblioteki libFLAC/libvorbis – BSD;
opus-tools i libopus – BSD (Opus bez opłat patentowych). Patenty MP3 wygasły w 2017 r. – MP3 można
swobodnie tworzyć i rozpowszechniać. Pliki wynikowe należą do autora nagrania; licencje programów nie
dotyczą zakodowanych plików.
