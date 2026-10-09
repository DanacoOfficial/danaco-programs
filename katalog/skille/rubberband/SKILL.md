---
name: rubberband
description: "Rubber Band 4.0 (rubberband = silnik R2, rubberband-r3 = R3) na serwerze Danaco: zmiana tempa bez zmiany wysokości, zmiana wysokości bez zmiany tempa (z zachowaniem formantów -F), dopasowanie długości do sekundy (-D), mapy czasu. Skill uczy wyboru narzędzia na podstawie pomiarów: muzyka → rubberband (Audiobox PQ 7,91–7,99 przy ×1,25, ffmpeg atempo 7,73), mowa → ffmpeg atempo (PQ 7,36 = jak oryginał; rubberband R3 6,84, R2 6,50), zrozumiałość mowy zachowana do ×1,5 (WER 4–5%); -F utrzymuje barwę głosu przy transpozycji (środek widma 1392 wobec 1430 Hz, bez -F 1511). Sięgaj przy „dopasuj lektora do długości ujęcia”, „przyspiesz/zwolnij nagranie bez efektu wiewiórki”, „transponuj podkład”, „zmień tempo muzyki”. Zamiana barwy głosu → seed-vc; odszumianie → deep-filter."
---

# rubberband — tempo i wysokość dźwięku

Rubber Band zmienia tempo i wysokość niezależnie (analiza w dziedzinie częstotliwości). Na serwerze
dwa polecenia w `/danaco-nexus/danaco-programs/bin`: `rubberband` (silnik R2 — szybszy) i `rubberband-r3`
(silnik R3 — dokładniejszy). Wersja 4.0.0, CPU, bez modeli i sieci.

Wszystkie liczby sprawdzono 02.10.2026 na danaco-nexus: lektor XTTS — wycofany 02.10.2026, zamiast niego `python-lektor-chatterbox` (45 s, 24 kHz, męski głos,
tekst 94 słów) i 60 s utworu „Cloud Dancer” (Kevin MacLeod, CC BY). Jakość mierzono Audiobox PQ
(`ocena_aes.py` ze skilla `python-dzwiek`; skala ok. 1–10, spadek > 0,3 = słyszalna degradacja),
zrozumiałość — WER z `whisperx` (`wer.py` ze skilla `whisperx`).

## 1. Które narzędzie — decyzja z pomiaru

### Zmiana tempa, mowa (lektor ×1,25 szybciej; oryginał PQ 7,35)

| Narzędzie | Czas | PQ | CE (przyjemność) |
|---|---|---|---|
| **`ffmpeg -af atempo=1.25`** | <0,1 s | **7,36** | 5,77 |
| `rubberband-r3 -T 1.25` | 0,7 s | 6,84 | 5,19 |
| `rubberband -T 1.25` (R2) | 0,2 s | 6,50 | 4,99 |
| R2 `-c 6` / R2 `--window-short` | — | 6,71 / 6,73 | — |

Przy ×1,5: R3 6,79 (WER 4,3%), R2 6,40 (WER 5,3%); przy ×0,8 (wolniej): R3 6,49 (WER 3,2%), R2 6,20.
Wniosek: **dla samej mowy używaj `atempo`** (algorytm WSOLA w ffmpeg — przy mowie praktycznie bez
słyszalnych artefaktów); rubberband zostaw do mowy z podkładem lub muzyki. Zrozumiałość zostaje
dobra w każdym wariancie do ×1,5 — problemem jest barwa („metaliczność”), nie treść.

### Zmiana tempa, muzyka (×1,25; oryginał PQ 7,87)

| Narzędzie | PQ |
|---|---|
| `rubberband -T 1.25` (R2) | **7,99** |
| `rubberband-r3 -T 1.25` | 7,91 |
| `ffmpeg atempo=1.25` | 7,73 |

Wniosek: **muzyka → rubberband** (R2 i R3 równie dobre; R3 dokładniejszy na transjentach
i stereo, R2 dwa razy szybszy).

### Zmiana wysokości mowy (+3 półtony; oryginał F0 117,9 Hz, środek widma 1430 Hz, PQ 7,35)

| Metoda | F0 | Środek widma | PQ |
|---|---|---|---|
| `rubberband-r3 -p 3 -F` | 141,1 Hz | **1392 Hz** (barwa zachowana) | 6,35 |
| `rubberband-r3 -p 3` | 139,4 Hz | 1511 Hz (przesunięte formanty) | 6,44 |
| ffmpeg `asetrate=…*1.1892,aresample,atempo=1/1.1892` | 141,1 Hz | 1468 Hz | 7,19 |

Wysokość trafia w cel (oczekiwane 140,2 Hz). `-F` zachowuje formanty — głos brzmi jak ta sama
osoba wyżej, a nie jak „mniejsza krtań”. Audiobox ocenia czystość dźwięku, nie naturalność barwy:
łańcuch ffmpeg ma mniej artefaktów, ale przesuwa formanty. Do lektora: `-F`, przesunięcie do ±3
półtonów; większe zmiany głosu → konwersja głosu (`seed-vc`). Do muzyki `-F` jest zbędne.

## 2. Przepisy

### Przepis 1. Lektor do długości ujęcia

```bash
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ujecie.mp4)
W=$(ffprobe -v error -show_entries format=duration -of csv=p=0 lektor.wav)
python3 -c "print(f'tempo ×{$W/$D:.3f}')"                 # akceptuj ok. ×0,85–1,2; poza tym skróć tekst
ffmpeg -v error -i lektor.wav -af "atempo=$(python3 -c "print($W/$D)")" lektor_dl.wav     # sama mowa
rubberband-r3 -q -D "$D" lektor_z_podkladem.wav lektor_dl.wav                               # mowa z muzyką
```

Dokładność: `-D 40` dał 40,000 s (z 45,15 s), `atempo` 40,011 s. Decyzja: zmiana tempa do ±15%
jest niezauważalna, ±15–25% słyszalna jako „pośpiech”/„wleczenie”, powyżej — przepisz tekst
albo wygeneruj lektora ponownie z innym tempem (`piper --length_scale`, `chatterbox` cfg).
`atempo` przyjmuje 0,5–100 w jednym filtrze (×2,5 sprawdzone); rubberband `-T`/`-t`/`-D` dowolnie.

### Przepis 2. Podkład muzyczny do długości montażu

```bash
rubberband -q -D 45 podklad.wav podklad45.wav          # R2 wystarcza dla muzyki (PQ jak R3)
```

Zmiana tempa muzyki zmienia BPM: 120 BPM ×1,1 = 132 BPM — jeśli montaż jest „na rytm”, policz
nowe położenia uderzeń (`beat_this`, skill `python-dzwiek`). Lepsza alternatywa przy dużych
różnicach długości: przytnij/zapętl na granicy taktu zamiast rozciągać.

### Przepis 3. Transpozycja

```bash
rubberband-r3 -q -p 3 -F glos.wav glos_wyzej.wav       # głos: z formantami
rubberband-r3 -q -p -2 podklad.wav podklad_D.wav       # muzyka o 2 półtony w dół (np. E-dur → D-dur)
```

Tonację utworu sprawdź przed i po (`essentia KeyExtractor`, skill `python-dzwiek` przepis 5).
Transpozycja muzyki o więcej niż ±3 półtony słyszalnie zmienia charakter instrumentów (perkusja,
wokal) — szukaj raczej innego podkładu.

### Przepis 4. Zmienne tempo (mapa czasu)

```bash
# mapa: pary „próbka_źródła próbka_wyniku”
printf '0 0\n44100 40000\n88200 84000\n132300 132300\n' > mapa.txt
rubberband-r3 -q -t 1.0 -M mapa.txt nagranie.wav wyrownane.wav
```

Do wyrównania fragmentów (np. przyspieszenie tylko środka); współczynnik ogólny (`-t`/`-T`/`-D`)
podaj zawsze razem z mapą. `--pitchmap` przełącza w tryb czasu rzeczywistego — długość wyniku
sprawdź `soxi -D`.

### Przepis 5. Seria plików

```bash
mkdir -p wynik
for f in lektor/*.wav; do ffmpeg -nostdin -v error -i "$f" -af atempo=1.1 "wynik/$(basename "$f")"; done
```

W pętlach z ffmpeg zawsze `-nostdin`. Rubberband jest szybki (45 s mowy w 0,2–0,8 s) — nie
wymaga `nice` dla pojedynczych plików.

## 3. Opcje

| Opcja | Znaczenie |
|---|---|
| `-T X` | tempo ×X (2 = dwa razy szybciej) |
| `-t X` | długość ×X (2 = dwa razy dłużej) |
| `-D S` | długość dokładnie S sekund |
| `-p N` | wysokość o N półtonów (ułamki dozwolone), `-f X` — częstotliwość ×X |
| `-F` | zachowanie formantów przy zmianie wysokości |
| `-2` / `-3` | silnik R2 / R3 (domyślny zależy od nazwy polecenia) |
| `-c 0–6` | ostrość transjentów (tylko R2) |
| `--centre-focus` | lepszy środek stereo (wokal w miksie) |
| `-M plik` | mapa czasu |
| `-q` | bez komunikatów (skrypty) |

Format wyjścia = format wejścia (sprawdzone: 24 kHz/16 bit → 24 kHz/16 bit); MP3 na wejściu
działa przez libsndfile, ale do obróbki trzymaj WAV.

## 4. Kontrola wyniku

1. Długość: `soxi -D` (albo `ffprobe`) zgodna z celem co do setnych.
2. Barwa: Audiobox PQ przed/po — spadek > 0,5 przy mowie = zmień narzędzie (atempo) albo zakres.
3. Wysokość: mediana F0 (`librosa.pyin`) zmieniona o 2^(N/12); środek widma głosu stabilny przy `-F`.
4. Mowa: whisperx — brak zgubionych słów przy dużych przyspieszeniach.
5. Odsłuch transjentów (perkusja, spółgłoski „t”, „k”) — tu słychać „rozmazanie”.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| głos „metaliczny”, fazujący po zmianie tempa | rubberband na samej mowie | `ffmpeg atempo` |
| głos „wiewiórki”/„olbrzyma” | zmiana wysokości bez `-F` albo `asetrate` bez korekty | `rubberband-r3 -p N -F` |
| rozmyta perkusja w podkładzie | duże rozciągnięcie, R2 z niską ostrością | R3, `-c 6` w R2, mniejsza zmiana |
| montaż „na rytm” się rozjeżdża | zmiana BPM po rozciągnięciu | przelicz uderzenia albo tnij na takt |
| długość różni się od oczekiwanej | `--pitchmap` (tryb czasu rzeczywistego) | sprawdź `soxi`, dotnij |
| zmiana > ±25% brzmi nienaturalnie | granica metody | zmień tekst/nagranie, nie tempo |

## 6. Łączenie z innymi programami

Lektor (`piper`, `chatterbox`, `python-lektor-*`) → `atempo`/`rubberband -D` → `mastering.py`
(`python-dzwiek`) → montaż `ffmpeg`/`melt`. Podkład (`stable-audio`, biblioteka) → tempo/tonacja →
głośność pod lektorem. Wideo w zwolnionym tempie (`rife`): dźwięk ×0,5 przez `rubberband-r3 -t 2`
(muzyka/otoczenie) albo `atempo=0.5` (mowa).

## 7. Licencja

Rubber Band Library — GPL-2.0-or-later (Particular Programs); przetworzony dźwięk nie jest objęty
licencją programu. ffmpeg — GPL (build statyczny).
