---
skill: audacity
danaco-id: danaco-id-0483
program: audacity
plik: references/odpowiedniki-menu-sox-ffmpeg.md
temat: "Operacje z menu Audacity wykonane wsadowo: cięcie, fade, kompresor, korektor, tempo, podział po ciszy, eksport, miks, generowanie, spektrogram"
---

# Odpowiedniki menu Audacity: sox i ffmpeg

## Kiedy czytać ten plik

Czytaj go, gdy użytkownik opisuje zadanie słowami z menu Audacity (przytnij, wycisz, kompresor, korektor,
zmień tempo, podziel po ciszy, eksportuj) i trzeba je wykonać bez okna, wsadowo i powtarzalnie programami z
katalogu.

## Zasady wspólne

- Pomiary pochodzą z nagrania testowego 8 s, 48 kHz, mono; każda operacja trwała poniżej 0,25 s.
- Wynik zapisuj do nowego pliku: `sox` i `ffmpeg` nie robią kopii zapasowej.
- Informacje o pliku: `sox --i nagranie.wav` (częstotliwość, kanały, długość, kodowanie) oraz
  `ffprobe -hide_banner nagranie.mp3` (kontener, kodek, bitrate, metadane).

## Przytnij i wytnij (Edycja → Przytnij audio / Usuń)

```bash
sox nagranie.wav fragment.wav trim 1.5 3
sox nagranie.wav bez-poczatku.wav trim 2.0
sox nagranie.wav bez-konca.wav trim 0 -1.0
ffmpeg -y -ss 00:01:05 -to 00:02:10 -i dlugie.wav -c copy fragment.wav
```

`trim 1.5 3` bierze od 1,5 s długość 3 s. `trim 0 -1.0` usuwa ostatnią sekundę. Cięcie `ffmpeg` z `-c copy` nie
dekoduje, więc jest szybkie (dla WAV i FLAC). Wycięcie środka i sklejenie: dwa `trim` i `sox a.wav b.wav
wynik.wav`; pliki muszą mieć tę samą częstotliwość i liczbę kanałów, inaczej `sox FAIL ... must have the same
sample-rate`. Wyrównanie: `sox wejscie.wav -r 48000 -c 1 wyjscie.wav`.

## Narastanie i zanikanie (Fade In, Fade Out)

```bash
sox nagranie.wav fade.wav fade t 0.5 -0 1.0
```

Kształt krzywej: `t` trójkątna (liniowa), `q` ćwiartka sinusa, `h` połowa sinusa, `l` logarytmiczna, `p`
paraboliczna. Wartość `0.5` to czas narastania, `-0` oznacza „do końca pliku”, `1.0` to czas zanikania.

## Kompresor i limiter

```bash
sox nagranie.wav kompr.wav compand 0.02,0.20 -60,-60,-30,-15,-20,-10,0,-3 -3 -90 0.1
ffmpeg -y -i nagranie.wav -af "acompressor=threshold=-18dB:ratio=3:attack=20:release=250,alimiter=limit=-1dB" wynik.wav
```

`compand`: atak 20 ms, zwolnienie 200 ms; krzywa przenosi -30 dB na -15 dB, -20 na -10, 0 na -3.
Kolejność dla mowy: odszumianie, korektor, kompresor, normalizacja głośności, limiter.

## Korektor (Filter Curve EQ, Bass and Treble, High-Pass)

```bash
ffmpeg -y -i mowa.wav -af "highpass=f=80,equalizer=f=3000:t=q:w=1:g=3,lowpass=f=16000" eq.wav
sox muzyka.wav cieplej.wav bass +3 treble -2
```

Filtr 80 Hz górnoprzepustowy usuwa dudnienie, a +3 dB przy 3 kHz poprawia zrozumiałość mowy.

## Tempo i wysokość

```bash
rubberband -T 1.1 mowa.wav szybciej.wav
rubberband -p 2 piosenka.wav wyzej.wav
sox mowa.wav tempo.wav tempo -s 1.1
```

`rubberband -T` zmienia tempo bez zmiany wysokości (najlepsza jakość), `-p` zmienia wysokość o półtony. `sox
tempo -s` to szybki odpowiednik w trybie mowy. Tryby `--fine` i `--formant` opisuje skill `rubberband`.

## Podział po ciszy (Etykiety dźwięków i Eksport wielu plików)

```bash
sox nagranie.wav czesc.wav silence 1 0.1 1% 1 0.5 1% : newfile : restart
```

Powstają `czesc001.wav`, `czesc002.wav` i kolejne: nowy plik po każdej ciszy dłuższej niż 0,5 s poniżej 1
procent amplitudy. Próg ciszy dobierz do szumu tła (1 procent to około -40 dBFS; nagrania z szumem 2 do 3
procent). Dla mowy z naturalnymi pauzami lepszy jest podział według transkrypcji (`whisperx` daje znaczniki
czasu, potem `trim`).

## Eksport do formatów (Plik → Eksportuj audio)

```bash
ffmpeg -y -i master.wav -c:a libmp3lame -q:a 2 wynik.mp3
lame -V 2 master.wav wynik.mp3
flac -f -8 -o wynik.flac master.wav
oggenc -q 6 -o wynik.ogg master.wav
opusenc --bitrate 96 master.wav wynik.opus
ffmpeg -y -i master.wav -ar 44100 -sample_fmt s16 cd.wav
```

MP3 VBR `-q:a 2` daje około 190 kb/s. Dla mowy w Opus wystarcza 32 do 48 kb/s. Metadane przy eksporcie:
`ffmpeg ... -metadata title="..." -metadata artist="..."`; FLAC: `metaflac --set-tag=TITLE=... plik.flac`.

## Miks wielu ścieżek (Ścieżki → Miksuj)

```bash
sox -m glos.wav podklad.wav miks.wav
sox -m -v 1.0 glos.wav -v 0.3 podklad.wav miks.wav
ffmpeg -y -i glos.wav -i podklad.wav -filter_complex "[1]volume=0.3[p];[0][p]amix=inputs=2:normalize=0" miks.wav
```

Suma `sox -m` może przesterować; ściszenie podkładu `-v 0.3`. Ducking (ściszanie podkładu pod głosem):
`ffmpeg ... sidechaincompress` (skill `ffmpeg-9`).

## Generowanie sygnałów (Generuj → Ton, Szum, Cisza)

```bash
sox -n -r 48000 -c 1 ton.wav synth 3 sine 440 vol 0.5
sox -n -r 48000 -c 1 szum.wav synth 8 pinknoise vol 0.03
sox -n -r 48000 -c 2 cisza.wav trim 0 2
```

## Spektrogram i przebieg (Analizuj → Wykres widma)

```bash
sox nagranie.wav -n spectrogram -o spektrogram.png
sox nagranie.wav -n spectrogram -x 1600 -y 513 -z 90 -t "Nagranie" -o spektrogram.png
audiowaveform -i nagranie.wav -o fala.png --width 1200 --height 200
```

Porównanie przed i po obróbce: dwa spektrogramy obok siebie, `magick a.png b.png +append por.png`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audacity` · danaco-id-0483 · plik `references/odpowiedniki-menu-sox-ffmpeg.md`
