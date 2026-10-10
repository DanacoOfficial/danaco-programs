---
skill: piper
danaco-id: danaco-id-0518
program: piper
plik: references/glosy-i-produkcja.md
temat: "Głosy Pipera, pomiary czasu, spot z muzyką, głośność LUFS i typowe błędy"
---

# Głosy, pomiary i produkcja nagrań Pipera

## Kiedy czytać ten plik

Czytaj przy wyborze głosu, planowaniu długich nagrań i wsadów (czasy, rdzenie), przy montażu lektora
z muzyką i wyrównywaniu głośności oraz przy diagnozie błędu. Podstawowe użycie opisuje `SKILL.md`.

## Głosy polskie

| Głos | Plik modelu | Jakość | Próbkowanie |
|---|---|---|---|
| gosia (żeński) | `modele/piper/pl_PL-gosia-medium.onnx` | medium | 22 050 Hz |
| darkman (męski) | `modele/piper/pl_PL-darkman-medium.onnx` | medium | 22 050 Hz |
| mc_speech (męski) | `modele/piper/pl_PL-mc_speech-medium.onnx` | medium | 22 050 Hz |
| bass (męski) | `modele/piper/wszystkie-pl/pl/pl_PL/bass/high/pl_PL-bass-high.onnx` | high | 22 050 Hz |
| mls_6892 | `modele/piper/wszystkie-pl/pl/pl_PL/mls_6892/low/pl_PL-mls_6892-low.onnx` | low | 16 000 Hz |

Ścieżki względem `/danaco-nexus/danaco-programs/`. Każdy katalog głosu w `wszystkie-pl/…` ma
`MODEL_CARD` i próbki `samples/speaker_0.mp3` — odsłuchaj je przed wyborem. Wszystkie modele są
jednogłosowe (`num_speakers: 1`), więc `-s/--speaker` nic nie zmienia.

## Pomiary czasu

| Pomiar | Wynik |
|---|---|
| zdanie, gosia (10.10.2026, obciążenie około 30) | 0,63 s łącznie ze startem, 3,0 s mowy |
| zdanie, bass-high (10.10.2026) | 2,6 s, 22 s czasu procesora |
| zdanie z `--debug`, gosia | współczynnik czasu rzeczywistego 0,08 |
| 1040 słów, gosia / bass-high (29.09.2026, obciążenie 155) | 39 s / 129,5 s (RTF 0,074 / 0,237) |
| 88 słów (43 s mowy), gosia, 10.10.2026 | poniżej 3 s |

ONNX Runtime bierze wszystkie rdzenie (w `ps` do 2000% CPU). Na obciążonym serwerze ograniczaj
proces: `taskset -c 0-3 piper …` dawało prawie ten sam czas (8,24 s wobec 8,05 s) przy dużo mniejszym
obciążeniu innych zadań. Start i ładowanie modelu to 0,3–0,5 s — wiele komunikatów generuj w jednym
procesie (`--json-input`).

## Spot: lektor na tle muzyki z automatycznym przyciszaniem

```bash
MUZ="/danaco-nexus/danaco-programs/zasoby/media/muzyka/incompetech-kevin-macleod/korporacyjny/Cloud Dancer.mp3"
ffmpeg -v error -y -i lektor.wav -i "$MUZ" -filter_complex \
  '[0:a]aresample=44100,apad=pad_dur=1,asplit=2[l1][l2];[1:a]atrim=0:9,volume=0.35[m];[m][l1]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=300[md];[md][l2]amix=inputs=2:duration=shortest:normalize=0' \
  -c:a libmp3lame -b:a 128k spot.mp3
```

Muzyka cichnie tylko wtedy, gdy mówi lektor (`sidechaincompress` sterowany głosem). Głos rozdziel
`asplit` — ta sama etykieta użyta dwa razy daje `Invalid stream specifier`.

## Głośność

Piper daje około −16,5 LUFS (darkman). Pomiar i wyrównanie do −16 LUFS:

```bash
ffmpeg -hide_banner -i lektor.wav -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1
ffmpeg -v error -y -i lektor.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 44100 lektor-16.wav
```

`loudnorm` podnosi częstotliwość próbkowania, więc podawaj `-ar`. Dla serii nagrań wygodniejszy jest
`ffmpeg-normalize`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Model file doesn't exist`, kod 134 | zła ścieżka `-m` | pełna ścieżka do `.onnx` |
| `Model config doesn't exist`, kod 134 | brak `.onnx.json` obok modelu | `-c ścieżka/do/.onnx.json` |
| `--espeak_data is required …` | `piper_phonemize` bez danych | `--espeak_data /danaco-nexus/danaco-programs/dzwiek/lektor/piper/program/espeak-ng-data` |
| nagranie za szybkie i za wysokie po ffmpeg | `-ar` inne niż próbkowanie modelu | 22050 (16000 dla mls_6892) |
| „zet eł”, „zero dziewięć” | liczby i skróty czytane dosłownie | zapis słowny przed syntezą |
| pliki o nazwach-liczbach | `-d` bez `-f` ani `output_file` | nazwy w `--json-input` |
| brak pliku | wejście zupełnie puste (`printf ''`) | sprawdzaj wejście i wynik; sam znak nowej linii daje 0,2 s ciszy |
| każde uruchomienie daje inny plik | szum generatora | `--noise_scale 0 --noise_w 0` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `piper` · danaco-id-0518 · plik `references/glosy-i-produkcja.md`
