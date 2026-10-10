---
name: sox
description: "Obrabia i analizuje dźwięk z wiersza poleceń (SoX_ng 14.7, sox i soxi): konwersja WAV, FLAC, MP3, OGG i dziesiątek innych formatów, resampling, przycinanie, sklejanie i miksowanie, normalizacja szczytowa, gain, fade, usuwanie ciszy i detekcja mowy, filtry, kompresja dynamiki, redukcja szumu profilem, tempo bez zmiany wysokości, generator tonów, statystyki (szczyt, RMS, DC) i spektrogram PNG. Używaj zawsze, gdy trzeba szybko przyciąć, skonwertować, wyciszyć, połączyć albo zdiagnozować nagranie, przygotować wejście dla modelu mowy (mono, częstotliwość, cisza) albo obejrzeć widmo. Głośność w LUFS ustawia ffmpeg-normalize, odszumianie mowy siecią deep-filter, separację ścieżek demucs, zmianę tempa najwyższej jakości rubberband-r3."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0533
  program: sox
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "SoX_ng v14.7.0.9"
---

# sox

Model: `sox [opcje globalne] WEJŚCIE… [opcje formatu] WYJŚCIE [efekt argumenty]…`. Efekty działają
po kolei jak łańcuch — kolejność zmienia wynik. `-n` jako wyjście oznacza samą analizę, jako
wejście — generator (`synth`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sox` → nakładka `/danaco-nexus/danaco-programs/bin/sox` (ustawia `OMP_NUM_THREADS=1`) → `/usr/bin/sox` |
| wersja | `SoX_ng v14.7.0.9` |
| `soxi` | `/usr/bin/soxi` — metadane pliku (`soxi -D` = sama długość w sekundach) |
| formaty | WAV, FLAC, MP3 (odczyt i zapis), OGG Vorbis i dziesiątki surowych; Opus — nie (najpierw `opusdec` albo `ffmpeg`) |

Wielowątkowy sox na 32 rdzeniach był ok. 18× wolniejszy (aktywne czekanie wątków OpenMP) — nakładka
wymusza jeden wątek; `/usr/bin/sox` wprost wymaga `--single-threaded`.

## Trzy zasady

1. **Nigdy to samo wejście i wyjście** (`sox a.wav a.wav …` niszczy plik) — zapisz nowy i podmień.
2. **Opcje formatu należą do pliku, przy którym stoją**: `-r 48000 -b 16` przed wyjściem zmienia jego
   parametry; przed wejściem tylko opisuje surowe dane. Resampling: `-r` przed wyjściem albo `rate -v`.
3. **Kolejność łańcucha**: czyszczenie (`highpass`, `silence`, `noisered`) → poziom (`compand`, `norm`)
   → kształt (`fade`). `norm` to normalizacja szczytowa, nie LUFS.

## Przepisy

### Generator, metadane i statystyki

```bash przepis
sox -n ton.wav synth 2 sine 440 vol 0.5
soxi -D ton.wav
sox ton.wav -n stat 2>&1 | grep -E 'Maximum amplitude|RMS +amplitude'
# oczekiwane: 2.000000
# oczekiwane: Maximum amplitude:     0.500000
# oczekiwane: RMS     amplitude:     0.353553
```

Diagnoza przed obróbką: `soxi` (częstotliwość, kanały, długość) → `stat` lub `stats` (szczyt bliski 1
= przester, RMS poniżej 0,05 = za cicho, DC offset) → `spectrogram` (szum, obcięte pasmo).

### Gotowy plik: 48 kHz, 16 bitów, szczyt −1 dBFS, fade

```bash przepis
sox -n ton.wav synth 2 sine 440 vol 0.5
sox ton.wav -r 48000 -b 16 gotowe.wav norm -1 fade 0.2 -0 0.5
soxi gotowe.wav | grep -E 'Sample Rate|Precision'
sox gotowe.wav -n stats 2>&1 | grep 'Pk lev dB'
# oczekiwane: Sample Rate    : 48000
# oczekiwane: Precision      : 16-bit
# oczekiwane: -1.00
```

### Usunięcie ciszy z początku i końca

```bash przepis
sox -n -r 48000 cisza.wav synth 1 sine 0
sox -n -r 48000 ton.wav synth 2 sine 440 vol 0.5
sox cisza.wav ton.wav cisza.wav z-cisza.wav
sox z-cisza.wav bez-ciszy.wav silence 1 0.1 1% reverse silence 1 0.1 1% reverse
soxi -D bez-ciszy.wav | awk '{printf "%.1f s\n", $1}'
# oczekiwane: 2.0 s
```

Mowa z szumem: `highpass 80 vad -t 3 reverse vad -t 3 reverse` (detekcja mowy zamiast progu).

### Tempo bez zmiany wysokości, sklejanie i miks

```bash przepis
sox -n -r 48000 a.wav synth 2 sine 440 vol 0.4
sox -n -r 44100 b.wav synth 1 sine 660 vol 0.4
sox a.wav szybciej.wav tempo 1.25 && soxi -D szybciej.wav
sox a.wav b.wav zle.wav 2>bledy.txt || grep -o 'same sample-rate' bledy.txt
sox b.wav b48.wav rate -v 48000 && sox -m a.wav b48.wav miks.wav && soxi -D miks.wav
# oczekiwane: 1.600000
# oczekiwane: same sample-rate
# oczekiwane: 2.000000
```

`tempo` zachowuje wysokość, `speed` zmienia oba (efekt taśmy), `pitch N` zmienia wysokość o N centów.
Bez `-m` pliki łączą się po kolei, z `-m` nakładają; oba tryby wymagają tej samej częstotliwości
i liczby kanałów. Przy miksie obniż `vol` przed sumą, potem `norm -1`.

### Spektrogram i konwersja do MP3

```bash przepis
sox -n -r 48000 ton.wav synth 2 sine 440 vol 0.5
sox ton.wav -n spectrogram -o widmo.png
ffprobe -v error -show_entries stream=width,height -of csv=p=0 widmo.png
sox ton.wav -C 192 ton.mp3 && soxi ton.mp3 | grep -E 'Bit Rate|Sample Encoding'
# oczekiwane: 944,628
# oczekiwane: Bit Rate       : 192k
# oczekiwane: MPEG-1 audio layer III
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wejście uszkodzone | to samo wejście i wyjście | inny plik wyjściowy |
| `-r` nie zmienił częstotliwości | opcja przed wejściem | `-r` przed wyjściem albo `rate -v` |
| głośność inna niż w ffmpeg-normalize | `norm` = szczyt, nie LUFS | `ffmpeg-normalize` |
| `clipped N samples; decrease volume?` | `compand`, `highpass` przy szczycie bliskim 0 dBFS | zacznij od `gain -n -3` albo `-G` |
| głos „spod wody” po `noisered` | profil z fragmentu z mową, za duża siła | profil z czystego szumu, siła 0,2–0,3; mowa — `deep-filter` |
| `input files must have the same sample-rate` | różne parametry przy sklejaniu lub miksie | `rate`, `channels` na każdym pliku |
| efekt „wiewiórki” | `speed` zamiast `tempo` | `tempo` |
| Opus nie czyta | brak obsługi | `opusdec` albo `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/efekty-i-diagnostyka.md` | przegląd efektów, redukcja szumu profilem z pomiarami, kompresja dynamiki, mono i kanały, przygotowanie mowy pod TTS i ASR, czytanie diagnostyki, wydajność |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sox` · danaco-id-0533 · plik `SKILL.md`
