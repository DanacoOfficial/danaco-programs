---
name: opusdec
description: "Dekoduje pliki Opus (.opus w kontenerze Ogg) do WAV albo surowego PCM (opusdec z opus-tools 0.2, libopus 1.6.1): przywraca oryginalną częstotliwość z nagłówka albo wymusza --rate, zapis 16 bit z ditherem albo 32 bit float, korekta głośności --gain, wymuszenie stereo, dokładna liczba próbek bez ciszy kodera. Używaj zawsze, gdy zadanie brzmi: zamień Opus na WAV, przygotuj nagranie .opus do montażu, transkrypcji albo obróbki w sox, sprawdź, czy plik Opus się dekoduje. Kontenery inne niż Ogg (WebM, M4A, MKV) i dekodowanie z filtrami obsługuje ffmpeg; kodowanie do Opus robi opusenc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0515
  program: opusdec
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "0.2 (libopus 1.6.1)"
---

# opusdec — dekoder Opus

`opusdec` (opus-tools 0.2, libopus 1.6.1, `/danaco-nexus/danaco-programs/bin/opusdec` →
`/usr/bin/opusdec`) dekoduje Opus w kontenerze Ogg do WAV albo surowego PCM. `sox` nie ma dekodera
Opus (`no handler for detected file type 'opus'`), więc `opusdec` jest pierwszym krokiem przed każdą
obróbką nagrania `.opus` w `sox`.

## Kiedy `opusdec`, a kiedy inny program

| Zadanie | Program |
|---|---|
| `.opus` (Ogg) do WAV do montażu, transkrypcji, `sox` | `opusdec` |
| Opus w WebM, MKV, M4A, CAF | `ffmpeg -i plik -ar 48000 wynik.wav` |
| dekodowanie z cięciem, filtrami, zmianą formatu | `ffmpeg` |
| parametry pliku bez dekodowania | `opusinfo` (pakiet opus-tools) |
| kodowanie do Opus | `opusenc` |

## Częstotliwość wyniku

Opus koduje zawsze 48 kHz, ale zapisuje oryginalną częstotliwość w nagłówku. `opusdec` bez `--rate`
**przywraca tę oryginalną** (źródło 22 050 Hz → WAV 22 050 Hz). Do montażu wideo i większości
narzędzi podawaj `--rate 48000`; do modeli mowy, które chcą 16 kHz, `--rate 16000`.

## Przepisy

### Przepis 1. Oryginalna częstotliwość i 48 kHz do montażu

```bash przepis
sox -n -r 22050 -c 1 -b 16 mowa.wav synth 3 pinknoise vol 0.3
opusenc --quiet --bitrate 24 --speech mowa.wav mowa.opus
opusdec --quiet mowa.opus oryg.wav
opusdec --quiet --rate 48000 mowa.opus m48.wav
echo "oryg=$(soxi -r oryg.wav) m48=$(soxi -r m48.wav) probki=$(soxi -s oryg.wav)"
# oczekiwane: oryg=22050 m48=48000 probki=66150
```

Liczba próbek jest równa źródłu (3 s × 22 050 = 66 150): `opusdec` pomija próbki wstępne kodera
(pre-skip 312) i dopełnienie końcowe, więc nagranie nie przesuwa się względem obrazu.

### Przepis 2. 32 bit float, korekta głośności i stereo

```bash przepis
sox -n -r 48000 -c 1 -b 16 we.wav synth 2 sine 440 vol 0.5
opusenc --quiet --bitrate 64 we.wav we.opus
opusdec --quiet --float --gain -6 --force-stereo we.opus f.wav
soxi f.wav | grep -E 'Channels|Precision|Sample Encoding'
# oczekiwane: Channels       : 2
# oczekiwane: 32-bit Floating Point PCM
```

`--float` zapisuje 32 bit zmiennoprzecinkowy (bez przycinania i bez ditheru) — wybieraj go, gdy
nagranie idzie do dalszej obróbki. `--gain` zmienia poziom w dB przy dekodowaniu; `--no-dither`
wyłącza dither wyjścia 16 bit.

### Przepis 3. Surowy PCM i potok do innego programu

```bash przepis
sox -n -r 48000 -c 2 -b 16 we.wav synth 1 sine 440 vol 0.5
opusenc --quiet --bitrate 96 we.wav we.opus
opusdec --quiet --rate 48000 we.opus surowe.pcm
echo "bajty=$(stat -c %s surowe.pcm)"
opusdec --quiet --force-wav we.opus - | sox -t wav - -n stat 2>&1 | grep 'Length (seconds)'
# oczekiwane: bajty=192000
# oczekiwane: 1.000000
```

Rozszerzenie inne niż `.wav` daje surowy PCM 16 bit little-endian bez nagłówka (1 s × 48 000 ×
2 kanały × 2 bajty = 192 000). Na standardowe wyjście (`-`) `opusdec` wysyła PCM bez nagłówka —
`--force-wav` dodaje nagłówek, dzięki czemu `sox -t wav -` zna parametry strumienia.

### Przepis 4. Kontrola pliku Opus w skrypcie

```bash przepis
sox -n -r 48000 -c 1 -b 16 we.wav synth 2 sine 440 vol 0.5
opusenc --quiet --bitrate 32 we.wav dobry.opus
head -c 9000 dobry.opus > uciety.opus
head -c 3000 dobry.opus > szczatek.opus
for f in dobry.opus uciety.opus szczatek.opus; do
  if opusdec --quiet "$f" z.wav 2>/dev/null; then echo "$f: $(soxi -D z.wav) s"; else echo "$f: błąd"; fi
done
# oczekiwane: dobry.opus: 2.000000 s
# oczekiwane: uciety.opus: 0.993500 s
# oczekiwane: szczatek.opus: błąd
```

Plik ucięty w środku (9000 z 12 281 bajtów) dekoduje się z kodem 0 do miejsca uszkodzenia — tu 0,99 s
zamiast 2 s — więc kod wyjścia nie wystarcza: porównaj długość wyniku (`soxi -D`) z oczekiwaną.
Dopiero szczątek bez kompletnych stron Ogg daje `Failed to open` i kod 1.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Cannot open /dev/dsp` albo brak pliku | nie podano pliku wyjściowego, program próbuje grać | zawsze podawaj `wynik.wav` |
| WAV 22 050 Hz zamiast 48 kHz | brak `--rate` | `--rate 48000` |
| plik `.opus` nie otwiera się | kontener WebM, MKV albo M4A | `ffmpeg` |
| surowe dane zamiast WAV na stdout | wyjście `-` bez nagłówka | `--force-wav` |
| przesterowanie po `--gain` dodatnim | wynik 16 bit przycina szczyty | `--float` albo mniejsze `--gain` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opusdec` · danaco-id-0515 · plik `SKILL.md`
