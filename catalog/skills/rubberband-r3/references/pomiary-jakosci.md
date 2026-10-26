---
skill: rubberband-r3
danaco-id: danaco-id-0530
program: rubberband-r3
plik: references/pomiary-jakosci.md
temat: "Pomiary jakości Rubber Band R3 i R2 wobec ffmpeg atempo na mowie i muzyce: Audiobox PQ, WER, F0 i środek widma przy -F"
---

# Pomiary jakości: R3, R2 i ffmpeg atempo

## Kiedy czytać ten plik

Czytaj go, gdy musisz uzasadnić wybór narzędzia do zmiany tempa albo wysokości (mowa czy muzyka, R3 czy R2,
rubberband czy `ffmpeg atempo`) albo ocenić, czy spadek jakości po obróbce jest normalny.

## Warunki pomiaru

Pomiary z 02.10.2026 na danaco-nexus: 45 s lektora z `python-lektor-chatterbox` (24 kHz, głos męski,
94 słowa) i 60 s utworu „Cloud Dancer” (Kevin MacLeod). Jakość: Audiobox Aesthetics PQ (skala ok. 1–10,
spadek ponad 0,3 to słyszalna degradacja), zrozumiałość: WER z `whisperx`.

## Zmiana tempa mowy (×1,25 szybciej, oryginał PQ 7,35)

| Narzędzie | Czas | PQ | CE |
|---|---|---|---|
| `ffmpeg -af atempo=1.25` | poniżej 0,1 s | 7,36 | 5,77 |
| `rubberband-r3 -T 1.25` | 0,7 s | 6,84 | 5,19 |
| `rubberband -T 1.25` (R2) | 0,2 s | 6,50 | 4,99 |
| R2 `-c 6` / R2 `--window-short` | — | 6,71 / 6,73 | — |

Przy ×1,5: R3 PQ 6,79 (WER 4,3%), R2 6,40 (WER 5,3%); przy ×0,8: R3 6,49 (WER 3,2%), R2 6,20.
Wniosek: samą mowę przyspieszaj `atempo` (WSOLA); rubberband zostaw do mowy z podkładem i muzyki.
Do ×1,5 treść zostaje zrozumiała — problemem jest barwa („metaliczność”), nie słowa.

## Zmiana tempa muzyki (×1,25, oryginał PQ 7,87)

| Narzędzie | PQ |
|---|---|
| `rubberband -T 1.25` (R2) | 7,99 |
| `rubberband-r3 -T 1.25` | 7,91 |
| `ffmpeg atempo=1.25` | 7,73 |

Wniosek: muzyka → rubberband; R3 dokładniejszy na transjentach i stereo, R2 dwa razy szybszy.

## Zmiana wysokości mowy (+3 półtony; oryginał F0 117,9 Hz, środek widma 1430 Hz, PQ 7,35)

| Metoda | F0 | Środek widma | PQ |
|---|---|---|---|
| `rubberband-r3 -p 3 -F` | 141,1 Hz | 1392 Hz (barwa zachowana) | 6,35 |
| `rubberband-r3 -p 3` | 139,4 Hz | 1511 Hz (formanty przesunięte) | 6,44 |
| ffmpeg `asetrate=…*1.1892,aresample,atempo=1/1.1892` | 141,1 Hz | 1468 Hz | 7,19 |

Oczekiwane F0 to 140,2 Hz. `-F` zachowuje formanty: głos brzmi jak ta sama osoba wyżej. Audiobox ocenia
czystość, nie naturalność barwy, dlatego łańcuch ffmpeg ma wyższe PQ mimo przesuniętych formantów.
Do lektora: `-F` i przesunięcie najwyżej ±3 półtony; większa zmiana głosu → `python-glos-konwersja`.

## Granice akceptacji tempa

| Zmiana | Odbiór |
|---|---|
| do ±15% | niezauważalna |
| ±15–25% | słyszalny „pośpiech” albo „wleczenie” |
| powyżej 25% | skróć tekst albo wygeneruj lektora ponownie z innym tempem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rubberband-r3` · danaco-id-0530 · plik `references/pomiary-jakosci.md`
