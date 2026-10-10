---
name: opusenc
description: "Koduje WAV, FLAC i surowy PCM do Opus (opusenc z opus-tools 0.2, libopus 1.6.1): najmniejsze pliki przy dobrej jakości, mowa od 16–32 kb/s z --speech, muzyka 96–128 kb/s, tryby VBR, CVBR i CBR, mono, znaczniki z polskimi literami i okładka, przeniesienie znaczników i okładki z FLAC. Używaj zawsze, gdy zadanie brzmi: mały plik dźwięku na stronę WWW, lektor albo podcast w małym pliku, nagranie rozmowy do archiwum, dźwięk do aplikacji lub komunikatora, zamień WAV na Opus. MP3 dla zgodności to lame, gry z Vorbis to oggenc, archiwum bez strat to flac, AAC dla Safari to ffmpeg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0516
  program: opusenc
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "0.2 (libopus 1.6.1)"
---

# opusenc — koder Opus

`opusenc` (opus-tools 0.2, libopus 1.6.1, `/danaco-nexus/danaco-programs/bin/opusenc` →
`/usr/bin/opusenc`) zapisuje Opus w kontenerze Ogg (`.opus`). Opus koduje wewnętrznie zawsze
48 kHz, a oryginalną częstotliwość zapisuje w nagłówku, z którego korzysta `opusdec`.

## Kiedy `opusenc`, a kiedy inny program

| Zadanie | Program |
|---|---|
| dźwięk na stronę (Chrome, Firefox, Edge, Android) | `opusenc --bitrate 96` + AAC z `ffmpeg` dla Safari |
| lektor, podcast, nagranie rozmowy | `opusenc --bitrate 24…32 --speech` |
| rozmowa telefoniczna 8 kHz do archiwum | `opusenc --bitrate 12 --speech`, ok. 100 kB/min |
| zgodność ze starymi odtwarzaczami | `lame` |
| silnik gry wymagający Vorbis | `oggenc` |
| archiwum bez strat | `flac` |

## Przepływność a rozmiar (zmierzone 01.10.2026)

Muzyka 60 s stereo (WAV 10,58 MB): 64 kb/s 0,48 MB, 96 kb/s 0,73 MB, 128 kb/s 0,98 MB; czas
kodowania 0,25–0,31 s. Opus 96 kb/s brzmi jak MP3 `-V 2` przy połowie rozmiaru i zachowuje pasmo
do 20 kHz (MP3 `-V 5` obcina powyżej 16 kHz).

Mowa 13,5 s, 22 050 Hz mono (WAV 594 kB):

| Ustawienie | Rozmiar | Ocena |
|---|---|---|
| `--bitrate 16` | 30 kB | zrozumiała, słyszalne artefakty |
| `--bitrate 24` | 43 kB | dobry kompromis dla lektora |
| `--bitrate 32 --speech` | 56 kB | bardzo dobra jakość mowy |

`--bitrate` podajesz w kb/s dla całego pliku (6–256 na kanał). `--speech`/`--music` wymuszają
strojenie niskich przepływności, gdy automatyczne rozpoznanie się myli. `--comp 5` przyspiesza
kodowanie kosztem minimalnej jakości (domyślnie 10).

## Przepisy

### Przepis 1. Lektor w małym pliku ze znacznikami

```bash przepis
sox -n -r 22050 -c 1 -b 16 mowa.wav synth 5 pinknoise vol 0.3
opusenc --quiet --bitrate 24 --speech --title 'Zażółć gęślą jaźń' --artist 'Danaco' --comment 'LANGUAGE=pl' mowa.wav mowa.opus
opusinfo mowa.opus | grep -E 'title=|LANGUAGE|Original sample rate'
# oczekiwane: title=Zażółć gęślą jaźń
# oczekiwane: LANGUAGE=pl
# oczekiwane: Original sample rate: 22050 Hz
```

Głośność ustaw przed kodowaniem (`ffmpeg-normalize` albo `loudnorm` w `ffmpeg`, podcast -16 LUFS);
koder jej nie zmienia, a druga runda kodowania pogarsza dźwięk.

### Przepis 2. Muzyka na stronę i stała przepływność

```bash przepis
sox -n -r 44100 -c 2 -b 16 muzyka.wav synth 4 sine 440 sine 660 vol 0.4
opusenc --quiet --bitrate 96 muzyka.wav vbr.opus
opusenc --quiet --bitrate 96 --hard-cbr muzyka.wav cbr.opus
opusinfo cbr.opus | grep -c 'Average bitrate'
echo "vbr=$(stat -c %s vbr.opus) cbr=$(stat -c %s cbr.opus)"
# oczekiwane: 1
```

VBR (domyślny) daje najlepszą jakość na bajt. `--cvbr` ogranicza wahania, `--hard-cbr` daje stałą
przepływność dla transmisji na żywo i systemów liczących czas z rozmiaru. Na stronie podaj obok wersję
AAC: `ffmpeg -i muzyka.wav -c:a aac -b:a 128k muzyka.m4a` i dwa `<source>` w `<audio>`.

### Przepis 3. WAV 32-bit całkowity: błąd i naprawa

```bash przepis
sox -n -r 48000 -c 1 w32.wav synth 1 sine 440
kod=0; opusenc --quiet w32.wav x.opus 2>/dev/null || kod=$?; echo "kod=$kod"
sox w32.wav -b 16 w16.wav && opusenc --quiet w16.wav x.opus && echo "kod=$?"
# oczekiwane: kod=1
# oczekiwane: kod=0
```

`opusenc` przyjmuje WAV 8/16/24 bit całkowity i 32 bit zmiennoprzecinkowy; 32 bit całkowity
(domyślny wynik `sox … synth` bez `-b`) daje `ERROR: Unsupported WAV sample size.` i kod 1.

### Przepis 4. Źródło FLAC: znaczniki i okładka przechodzą same

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 2 sine 440 vol 0.5
ffmpeg -v error -f lavfi -i color=c=0x2050a0:s=500x500 -frames:v 1 okladka.jpg
flac -s -8 -T 'TITLE=Żółta łódź' --picture=okladka.jpg we.wav -o archiwum.flac
opusenc --quiet --bitrate 96 archiwum.flac z-flac.opus
opusinfo z-flac.opus | grep -E 'TITLE=|METADATA_BLOCK_PICTURE' | cut -c1-40
# oczekiwane: TITLE=Żółta łódź
# oczekiwane: METADATA_BLOCK_PICTURE=
```

`--discard-comments` i `--discard-pictures` wyłączają to przeniesienie. Okładkę z pliku dodaje
`--picture okladka.jpg` (kwadrat 500–1400 px, JPEG; szczegóły `opusenc --help-picture`).

### Przepis 5. Potok z resamplingiem bez plików pośrednich

```bash przepis
sox -n -r 44100 -c 2 -b 16 we.wav synth 3 sine 330 vol 0.5
sox --single-threaded we.wav -t wav -b 16 - rate 48k | opusenc --quiet --bitrate 64 - wynik.opus
opusdec --quiet wynik.opus z.wav
soxi -D z.wav
# oczekiwane: 3.000000
```

`-` czyta standardowe wejście. `sox` na tym serwerze uruchamiaj z `--single-threaded`: efekt `rate`
w trybie wielowątkowym zajmował 50 s czasu procesora zamiast 0,09 s.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unsupported WAV sample size` | WAV 32 bit całkowity | `sox we.wav -b 16 we16.wav` |
| `Skipping chunk of type "LIST"`/`"fact"` | dodatkowe bloki WAV | nieszkodliwe |
| plik nie gra w starszym Safari/iOS | brak Opus w Ogg | dodaj AAC/M4A z `ffmpeg` |
| `sox` nie otwiera `.opus` | SoX nie ma dekodera Opus | `opusdec` albo `ffmpeg` |
| wejście MP3 odrzucone | koder czyta WAV, FLAC, PCM | koduj ze źródła bezstratnego |
| pasek postępu w dziennikach | tryb interaktywny | `--quiet` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opusenc` · danaco-id-0516 · plik `SKILL.md`
