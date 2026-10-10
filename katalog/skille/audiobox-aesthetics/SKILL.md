---
name: audiobox-aesthetics
description: "Ocenia jakość nagrań bez odsłuchu modelem Audiobox Aesthetics (Meta) na CPU: dla każdego pliku wiersz JSON z czterema osiami w skali ok. 1–10 — PQ jakość produkcji (szum, zniekształcenia, pasmo), PC złożoność, CE przyjemność odbioru, CU użyteczność. Używaj zawsze, gdy trzeba automatycznie sprawdzić lektora, muzykę albo efekty przed oddaniem pracy, porównać warianty obróbki (przed i po odszumianiu, masteringu, kodowaniu), wybrać najlepszą z kilku wersji wygenerowanej mowy lub muzyki albo wykryć, że obróbka pogorszyła dźwięk. Pomiary techniczne LUFS i true peak daje python-dzwiek, poprawność transkrypcji whisperx, odszumianie deep-filter."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1251
  program: audiobox-aesthetics
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "audiobox_aesthetics 0.0.4"
---

# audiobox-aesthetics — ocena jakości dźwięku modelem

`audiobox-aesthetics` (`/danaco-nexus/danaco-programs/bin/audiobox-aesthetics`) uruchamia program
`/danaco-nexus/danaco-programs/dzwiek/audiobox-aesthetics/program/ocena.py` interpreterem środowiska
`python-dzwiek` (pakiet `audiobox_aesthetics` 0.0.4) z modelem
`/danaco-nexus/danaco-programs/modele/ocena/audiobox-aesthetics/checkpoint.pt`. Działa bez sieci.
Pliki czyta `soundfile`, a inne formaty dekoduje `ffmpeg` (polecenie `audio-aes` z pakietu
pada na `ImportError: TorchCodec is required`, dlatego powstała ta nakładka).

## Osie oceny

| Oś | Znaczenie | Na co reaguje |
|---|---|---|
| PQ | jakość produkcji | szum, zniekształcenia, wąskie pasmo, artefakty kodeka |
| PC | złożoność produkcji | liczba warstw i źródeł; szum podnosi PC |
| CE | przyjemność odbioru | ogólne wrażenie słuchacza |
| CU | użyteczność | czy nagranie nadaje się do użycia jako materiał |

Porównuj **warianty tego samego materiału**. Wartości bezwzględne między gatunkami (mowa a muzyka
elektroniczna) nie są porównywalne. Spadek PQ o ponad 0,3 po obróbce to sygnał, że obróbka szkodzi.

## Kiedy `audiobox-aesthetics`, a kiedy inny program

| Zadanie | Program |
|---|---|
| czy obróbka poprawiła albo pogorszyła dźwięk | `audiobox-aesthetics` przed i po |
| wybór najlepszej z kilku wersji lektora lub muzyki | `audiobox-aesthetics` |
| LUFS, true peak, obcięte próbki | `python-dzwiek` (`raport_audio.py`) |
| czy lektor mówi to, co w tekście | `whisperx` (WER) |
| odszumianie | `deep-filter` |

## Opcje

| Opcja | Znaczenie |
|---|---|
| `pliki…` | WAV, FLAC, MP3, OGG i inne formaty czytane przez `ffmpeg` |
| `--watki N` | wątki CPU (domyślnie `OMP_NUM_THREADS`, nakładka ustawia 8) — na wspólnym serwerze 4 |
| `--okna-w-partii N` | ile okien 10 s liczyć naraz (domyślnie 6); mniej = mniej pamięci |
| `--zaokraglij N` | miejsca po przecinku (domyślnie 2) |
| `--tablica` | jedna tablica JSON zamiast wiersza JSON na plik |
| `--model PLIK` | inny punkt kontrolny (albo zmienna `AUDIOBOX_AESTHETICS_MODEL`) |

Kody wyjścia: 0 — wszystkie pliki ocenione; 1 — co najmniej jeden plik pominięty (komunikat na
stderr, pozostałe ocenione); 2 — brak pliku modelu. Długie nagrania model dzieli na okna 10 s, a wynik
to średnia ważona długością fragmentów.

## Przepisy

### Przepis 1. Czyste nagranie a zaszumione

```bash przepis
ffmpeg -v error -f lavfi -i "aevalsrc='0.4*sin(2*PI*(200+8*t+55*floor(mod(floor(t*4)*floor(t*4)*7\,11)))*t)':s=44100:d=8" czysty.wav
sox czysty.wav -p synth whitenoise vol 0.3 | sox -m czysty.wav - zaszumiony.wav
OMP_NUM_THREADS=4 audiobox-aesthetics --watki 4 czysty.wav zaszumiony.wav > oceny.jsonl
jq -r '"\(.plik) PQ=\(.PQ)"' oceny.jsonl
jq -s -r 'if .[0].PQ > .[1].PQ + 0.5 then "szum obniżył PQ" else "brak różnicy" end' oceny.jsonl
# oczekiwane: czysty.wav PQ=
# oczekiwane: szum obniżył PQ
# limit: 300
```

W próbie: czysty 7,76, z szumem białym 6,48; ładowanie modelu i ocena dwóch plików po 8 s — 8,4 s
na 4 wątkach. Na lektorze Piper: czysty 7,44, z szumem 5,15, po `deep-filter` 6,89, po `noisereduce`
5,62–5,84.

### Przepis 2. Tablica JSON i wybór najlepszej wersji

```bash przepis
for f in 300 500 700; do
  ffmpeg -v error -f lavfi -i "aevalsrc='0.4*sin(2*PI*$f*t)*(0.6+0.4*sin(2*PI*2*t))':s=44100:d=5" "ton$f.wav"
done
sox ton500.wav -b 8 ton500-8bit.wav dither -s
OMP_NUM_THREADS=4 audiobox-aesthetics --watki 4 --tablica ton300.wav ton500-8bit.wav ton700.wav > oceny.json
jq -r 'max_by(.PQ) | "najlepszy: \(.plik)"' oceny.json
jq -r 'length' oceny.json
# oczekiwane: najlepszy: ton
# oczekiwane: 3
# limit: 300
```

`--tablica` daje jeden dokument JSON, wygodny do `jq` i Pythona. Przy wyborze wersji wygenerowanego
lektora (`python-lektor-voxcpm`, `python-lektor-chatterbox`) oceniaj wszystkie wersje jednym
wywołaniem — model ładuje się raz.

### Przepis 3. Brakujący plik nie przerywa partii

```bash przepis
sox -n -r 44100 -c 1 -b 16 a.wav synth 3 pinknoise vol -12dB
kod=0; OMP_NUM_THREADS=4 audiobox-aesthetics --watki 4 a.wav brak.wav > wynik.jsonl 2> bledy.txt || kod=$?
echo "kod=$kod ocenione=$(wc -l < wynik.jsonl)"
cat bledy.txt
# oczekiwane: kod=1 ocenione=1
# oczekiwane: brak.wav: brak pliku
# limit: 300
```

Plik brakujący, uszkodzony albo krótszy niż 0,1 s trafia na stderr, a pozostałe są oceniane. W skryptach
sprawdzaj kod wyjścia i liczbę wierszy wyniku.

## Kontrola przed oddaniem pracy

1. Oceń wersję przed obróbką i po niej jednym wywołaniem.
2. PQ nie może spaść o więcej niż 0,3; CU poniżej ok. 5 przy mowie oznacza nagranie słabo użyteczne.
3. Liczby nie zastępują odsłuchu: model nie wykryje ucięcia pierwszej sylaby ani złego słowa —
   do treści mowy użyj `whisperx`, do poziomów `python-dzwiek`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ImportError: TorchCodec is required` | uruchomiono `audio-aes` z pakietu | używaj `audiobox-aesthetics` |
| serwer obciążony podczas oceny | domyślnie 8 wątków | `--watki 4` albo `OMP_NUM_THREADS=4` |
| duże zużycie pamięci przy długich plikach | wiele okien naraz | `--okna-w-partii 2` |
| różnica PQ między mową a muzyką | skala zależy od rodzaju materiału | porównuj tylko warianty tego samego nagrania |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiobox-aesthetics` · danaco-id-1251 · plik `SKILL.md`
