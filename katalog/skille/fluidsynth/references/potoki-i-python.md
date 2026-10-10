---
skill: fluidsynth
danaco-id: danaco-id-0498
program: fluidsynth
plik: references/potoki-i-python.md
temat: "Potoki z fluidsynth: MP3, nuty z lilypond, podkład do filmu w LUFS, render w Pythonie, wydajność"
---

# Potoki i Python

## Kiedy czytać ten plik

Gdy wynik ma trafić do MP3 albo filmu, gdy MIDI pochodzi z lilypond, gdy render ma się odbyć
w Pythonie (pretty_midi, pyfluidsynth) albo gdy planujesz wsad wielu utworów.

## MP3 przez potok surowych próbek

```bash
fluidsynth -qni -T raw -O s16 -E little -r 48000 "$GU" utwor.mid -F - 2>/dev/null \
  | ffmpeg -hide_banner -loglevel error -y -f s16le -ar 48000 -ac 2 -i - -c:a libmp3lame -q:a 2 utwor.mp3
```

## Nuty z lilypond

Blok `\midi { }` jest konieczny, `midiInstrument = "flute"` trafia do pliku jako program 73.
`lilypond -s -o kotek kotek.ly` daje `kotek.midi`, potem `fluidsynth -qni "$GU" kotek.midi -F kotek.wav -r 48000`.

## Podkład do filmu

```bash
OMP_NUM_THREADS=1 sox utwor.wav podklad.wav silence 1 0.01 -60d reverse silence 1 0.01 -60d reverse
ffmpeg-normalize podklad.wav -o podklad-16lufs.wav -t -16 -tp -1.5 -ar 48000 -f
ffmpeg -i film.mp4 -i podklad-16lufs.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest film-z-podkladem.mp4
```

Bez `-ar 48000` `ffmpeg-normalize` zapisuje WAV 192 kHz. `sox stats` mierz z `OMP_NUM_THREADS=1`
(inaczej kilkadziesiąt sekund przy obciążonym serwerze) i nie na plikach float (przycina do ±1) —
do float `ffmpeg -af astats`.

## Python

`python-dzwiek` (mido 1.3.3, pretty_midi 0.2.11, pyfluidsynth 1.4.0):

```python
import pretty_midi, soundfile as sf
pm = pretty_midi.PrettyMIDI("test.mid")
audio = pm.fluidsynth(fs=48000, synthesizer=GU)   # mono, znormalizowane do 1.0
sf.write("pretty.wav", audio, 48000, subtype="PCM_16")
```

`sf2_path` jest przestarzałe — `synthesizer=`. Niższy poziom (`import fluidsynth`: `Synth`,
`sfload`, `program_select`, `noteon`, `get_samples`) daje stereo int16 z przeplotem. Do całych plików
MIDI polecenie `fluidsynth -F` jest prostsze i daje efekty.

## Stemy i miks

`scripts/rozdziel_kanaly.py` tworzy pliki po jednym kanale; render każdego osobno, miks
`sox -m -v 1 a.wav -v 1 b.wav miks.wav` (bez `-v 1` sox dzieli przez liczbę wejść). Suma stemów nie
jest bit w bit równa pełnemu renderowi (RMS różnicy −67,6 dB) — do miksu wystarczy.

## Wydajność (obciążenie 60–110)

| Zadanie | Czas | Pamięć |
|---|---|---|
| `Dance.mid` → 125 s WAV 48 kHz, GeneralUser GS | 2,8 s | 67 MB |
| ten sam utwór, FluidR3_GM | 2,2 s | 177 MB |
| 9 utworów demo po kolei / `xargs -P 4` | 36,8 / ok. 10 s | — |
| `-a file` zamiast `-F` | czas rzeczywisty | — |

Render jest jednowątkowy i lekki; równoleglij pliki (`xargs -P 4`), nie `synth.cpu-cores`.
WAV 48 kHz 16 bit to ok. 11,5 MB na minutę — przy seriach zapisuj FLAC.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fluidsynth` · danaco-id-0498 · plik `references/potoki-i-python.md`
