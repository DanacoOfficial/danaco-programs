---
skill: zynaddsubfx
danaco-id: danaco-id-0536
program: zynaddsubfx
plik: references/obrobka-wyniku.md
temat: "Obróbka wyniku, przegląd banków i dźwięki powiadomień"
---

# Obróbka wyniku, przegląd banków i dźwięki powiadomień

## Kiedy czytać ten plik

Czytaj go po wyrenderowaniu pliku WAV: obcięcie ciszy, normalizacja i kodowanie do Opus, AAC i MP3,
przegląd całego banku brzmień w poszukiwaniu pasującego instrumentu oraz krótki dźwięk powiadomienia
do strony lub aplikacji. Jakość końcowa powstaje w obróbce i w wyborze brzmienia, nie w samym syntezatorze.

## Cisza, pogłos, wyciszenie, głośność, format

```bash
sox melodia.wav ciete.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
sox ciete.wav gotowe.wav reverb 40 fade t 0.01 -0 0.3 norm -1
ffmpeg -v error -y -i gotowe.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a libopus -b:a 96k gotowe.opus
ffmpeg -hide_banner -i gotowe.opus -af ebur128=framelog=quiet -f null - 2>&1 | grep ' I:'
```

Próba: 5,03 s skróciło się do 2,41 s, Opus zajął 37 kB, zmierzone -16,0 LUFS. `fade … -0` w tym samym łańcuchu
co `silence … reverse` kończy się błędem `sox FAIL fade: audio length is unknown`, więc rozdziel na dwa
wywołania. MP3: `-c:a libmp3lame -q:a 2`, FLAC: `-c:a flac`.

## Przegląd banku

Syntezator ma 32 banki i 1318 instrumentów (Pads 16, Bass 9, Brass 18, Organ 34, Strings 39, SynthPiano 24,
Rhodes 26). Pełny przegląd trwa około 80 minut, więc ogranicz się do banków pasujących do zadania:

```bash
python3 $SKILL_DIR/scripts/przeglad-banku.py /usr/share/zynaddsubfx/banks/Brass probki 4
sox probki/*.wav proba-banku.wav
```

Cztery brzmienia Brass w 14,4 s, pliki 2,7–3,6 s. Człowiekowi podaj sklejkę z listą nazw w kolejności.

## Dźwięk powiadomienia do strony lub aplikacji

Dwie nuty w górę (E6 i H6, numery MIDI 76 i 83) z brzmienia szarpanego, potem obróbka do mono:

```bash
echo '[[0,0.4,0,76,110],[0.12,0.4,0,83,110]]' > pow.json
python3 $SKILL_DIR/scripts/renderuj.py --xiz "/usr/share/zynaddsubfx/banks/Plucked/0001-Plucked 1.xiz" --plik pow.json --wyjscie pow.wav
sox pow.wav pow-c.wav silence 1 0.005 -50d reverse silence 1 0.005 -50d reverse
sox pow-c.wav pow-g.wav fade t 0.003 -0 0.15 norm -3 remix -
ffmpeg -v error -y -i pow-g.wav -c:a libopus -b:a 48k pow.webm
ffmpeg -v error -y -i pow-g.wav -c:a aac -b:a 64k pow.m4a
```

Dźwięki interfejsu: krótsze niż 1 s, ciche (od -3 do -6 dBFS albo około -20 LUFS), mono, bez długiego pogłosu;
na stronie oba formaty w `<audio>` z kilkoma `<source>`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zynaddsubfx` · danaco-id-0536 · plik `references/obrobka-wyniku.md`
