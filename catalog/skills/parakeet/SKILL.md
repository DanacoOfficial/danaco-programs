---
name: parakeet
description: "Szybko transkrybuje mowę na CPU modelem NVIDIA Parakeet-TDT-0.6B-v3 INT8 przez sherpa-onnx: 25 języków europejskich z polskim bez wskazywania języka, interpunkcja i wielkie litery, czasy słów, wynik TXT, SRT, VTT i JSON zgodny z układem whisperx, dowolny plik audio lub wideo. Kilkadziesiąt razy szybciej niż whisperx (3 s nagrania w 0,2 s po 2,3 s ładowania modelu; 127 s w 5,6 s). Używaj zawsze, gdy trzeba szybko spisać nagranie, zrobić napisy SRT do filmu, sprawdzić, co mówi lektor, przetranskrybować wiele plików albo długie nagranie po polsku. Podział na mówców i najwyższą dokładność trudnych nagrań daje whisperx, wycięcie ciszy auto-editor, odszumianie deep-filter. Wydanie modelu przypięte przez Code CLI i biblioteki sherpa-onnx dla Node i Bun w pięciu celach są w katalogach programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1242
  program: parakeet
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "sherpa-onnx 1.13.8, parakeet-tdt-0.6b-v3-int8"
---

# parakeet — szybka transkrypcja mowy

`parakeet` (`/danaco-nexus/danaco-programs/bin/parakeet`) uruchamia program
`/danaco-nexus/danaco-programs/audio/parakeet/program/parakeet.py` w środowisku
`python-lektor-lekkie` (sherpa-onnx 1.13.8) z modelem
`/danaco-nexus/danaco-programs/models/mowa/parakeet-tdt-0.6b-v3-int8` (640 MB, INT8). Działa bez sieci.
Nagranie dekoduje `ffmpeg` do 16 kHz mono, długie tnie na kawałki do 60 s w najcichszym miejscu
ostatnich 10 s i rozpoznaje je kolejno.

## Kiedy `parakeet`, a kiedy `whisperx`

| Zadanie | Program |
|---|---|
| szybki tekst nagrania, napisy SRT/VTT, wiele plików | `parakeet` |
| kontrola, czy lektor powiedział tekst (WER) | `parakeet` (szybko) albo `whisperx` |
| podział na mówców (diaryzacja) | `whisperx --diarize` |
| najtrudniejsze nagrania, nazwy własne, języki spoza UE | `whisperx` |
| tłumaczenie mowy na angielski | `whisperx --task translate` |

Pomiar 10.10.2026 na obciążonym serwerze (load 150–250), te same nagrania:

| Nagranie | `parakeet` | `whisperx` turbo |
|---|---|---|
| lektor Piper, ok. 40 s | 13,0 s, 1,3 GB RAM | 316,6 s, 2,8 GB |
| inny głos, ok. 40 s | 11,3 s | 303,9 s |
| ten sam lektor z szumem | 4,8 s | 74,0 s |
| 127 s mowy | 8,0 s (rozpoznanie 5,6 s) | — |

Przy lżejszym obciążeniu: ładowanie modelu 2,3 s, rozpoznanie 3 s mowy 0,2 s. Jakość na czystej
polskiej mowie bliska `whisperx`; typowe błędy to pojedyncze litery w odmianie („życzemy”, „każdy etapie”).

## Opcje (`parakeet --help`)

| Opcja | Znaczenie |
|---|---|
| `PLIK…` | audio albo wideo; przy wielu plikach model ładuje się raz |
| `-o KATALOG` | katalog wyników `<nazwa>.<format>`; bez niego tekst na stdout |
| `-f txt,srt,vtt,json,all` | formaty, kilka po przecinku (domyślnie `txt`) |
| `--watki N` | wątki ONNX Runtime (domyślnie 8; na wspólnym serwerze 4) |
| `--okno S` | najdłuższy kawałek w sekundach (domyślnie 60) |
| `--znaki N`, `--max-s S` | znaków w linii napisów (42) i najdłuższa plansza (7 s) |
| `--wersja` | wersja sherpa-onnx i ścieżka modelu |

Komunikaty postępu (`[model, 2.3 s]`, `[plik: nagranie …, rozpoznanie …]`) idą na stderr. Inny model
wskazuje zmienna `PARAKEET_MODEL`.

## Przepisy

### Przepis 1. Tekst nagrania na stdout

```bash przepis
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q --noise_scale 0 --noise_w 0 -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f mowa.wav
OMP_NUM_THREADS=4 parakeet --watki 4 mowa.wav 2>czas.txt
cat czas.txt
# oczekiwane: Warszawie
# oczekiwane: rozpoznanie
# limit: 300
```

Model sam dodaje interpunkcję i wielkie litery; języka nie trzeba podawać.

### Przepis 2. Napisy SRT i JSON z czasami słów

```bash przepis
echo 'Pierwsze zdanie lektora. Drugie zdanie jest trochę dłuższe i kończy nagranie.' | piper -q --noise_scale 0 --noise_w 0 -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f mowa.wav
OMP_NUM_THREADS=4 parakeet --watki 4 -o wynik -f srt,json mowa.wav 2>/dev/null
ls wynik
head -2 wynik/mowa.srt
jq -r '.segments[0].words[0] | "\(.word) \(.start)"' wynik/mowa.json
# oczekiwane: mowa.json
# oczekiwane: --> 00:00:0
# oczekiwane: Pierwsze 0
# limit: 300
```

JSON ma układ jak `whisperx` (`segments[].words[]` z `word`, `start`, `end`), więc skrypty napisane
dla `whisperx` (np. WER, napisy słowo po słowie) działają bez zmian. Plansze SRT dzielą się na końcu
zdania, po `--max-s` sekundach albo po dwóch liniach po `--znaki` znaków.

### Przepis 3. Kilka plików, także wideo, jednym wywołaniem

```bash przepis
P=/danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx
echo 'Nagranie pierwsze.' | piper -q --noise_scale 0 --noise_w 0 -m "$P" -f a.wav
echo 'Film z dźwiękiem lektora.' | piper -q --noise_scale 0 --noise_w 0 -m "$P" -f b.wav
ffmpeg -v error -f lavfi -i testsrc2=s=160x120:r=10 -i b.wav -shortest -c:v libx264 -c:a aac film.mp4
OMP_NUM_THREADS=4 parakeet --watki 4 -o wynik -f txt a.wav film.mp4 2>log.txt
cat wynik/film.txt
grep -c '^\[model' log.txt
# oczekiwane: lektora
# oczekiwane: 1
# limit: 300
```

Model ładuje się raz (jeden wiersz `[model …]`), więc partię plików podawaj w jednym wywołaniu,
a nie w pętli.

### Przepis 4. Nagranie z szumem tła

```bash przepis
echo 'Prosimy o kontakt mailowy albo telefoniczny.' | piper -q --noise_scale 0 --noise_w 0 -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f mowa.wav
sox mowa.wav -p synth pinknoise vol 0.05 | sox -m mowa.wav - szum.wav
OMP_NUM_THREADS=4 parakeet --watki 4 szum.wav 2>/dev/null
# oczekiwane: telefoniczny
# limit: 300
```

Umiarkowany szum nie przeszkadza; przy silnym szumie odszum najpierw `deep-filter` i porównaj wynik.

### Przepis 5. Wydanie modelu przypięte przez Code CLI i biblioteki natywne

Danaco Code CLI wymaga dokładnie tych plików modelu, które wskazuje jego manifest zasobów (rewizja `ed5d7456`
repozytorium Hugging Face; `encoder.int8.onnx` i `decoder.int8.onnx` różnią się od plików archiwum, z którego
pochodzi model domyślny). Leżą w `/danaco-nexus/danaco-programs/models/mowa/parakeet-tdt-0.6b-v3-int8-hf-ed5d7456`
i działają z poleceniem `parakeet` przez zmienną `PARAKEET_MODEL`. Biblioteki natywne sherpa-onnx 2.0.2 dla Node i Bun
w pięciu celach (linux-x64, linux-arm64, darwin-x64, darwin-arm64, windows-x64) są w
`/danaco-nexus/danaco-programs/audio/parakeet/native/<cel>/node_modules`; na tym serwerze działa cel linux-x64.

```bash przepis
echo 'Dzień dobry, zapraszamy do biura w Warszawie.' | piper -q --noise_scale 0 --noise_w 0 -m /danaco-nexus/danaco-programs/models/piper/pl_PL-gosia-medium.onnx -f mowa.wav
M=/danaco-nexus/danaco-programs/models/mowa/parakeet-tdt-0.6b-v3-int8-hf-ed5d7456
PARAKEET_MODEL=$M OMP_NUM_THREADS=4 parakeet --watki 4 mowa.wav 2>/dev/null
printf 'const s = require("/danaco-nexus/danaco-programs/audio/parakeet/native/linux-x64/node_modules/sherpa-onnx-node");\nconsole.log("sherpa-onnx", s.version, typeof s.OfflineRecognizer);\n' > sherpa.cjs
bun sherpa.cjs
(cd $M && sha256sum -c SHA256SUMS | grep -c OK)
# oczekiwane: Warszawie
# oczekiwane: sherpa-onnx 2.0.2 function
# oczekiwane: 4
# limit: 300
```

Sumy czterech plików modelu zgadzają się z manifestem Code CLI (`SHA256SUMS` w katalogu modelu), a sumy SHA-512
pakietów natywnych z jego plikiem `bun.lock` (`INTEGRITY` w katalogu `native`). Model domyślny w katalogu
`parakeet-tdt-0.6b-v3-int8` zostaje bez zmian i nadal obsługuje polecenie `parakeet` bez zmiennej.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer obciążony podczas transkrypcji | domyślnie 8 wątków | `--watki 4` |
| brak podziału na mówców | model tego nie robi | `whisperx --diarize` |
| plansze napisów za długie | długie zdania bez przerw | mniejsze `--max-s`, `--znaki` |
| nazwy własne zniekształcone | brak słownika i podpowiedzi | `whisperx --initial_prompt` albo poprawka ręczna |
| `ffmpeg nie odczytał pliku` | plik uszkodzony albo bez ścieżki dźwiękowej | sprawdź `ffprobe` |

## Pliki paczki

Paczka składa się wyłącznie z tego pliku `SKILL.md`; wszystkie przepisy są powyżej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `parakeet` · danaco-id-1242 · plik `SKILL.md`
