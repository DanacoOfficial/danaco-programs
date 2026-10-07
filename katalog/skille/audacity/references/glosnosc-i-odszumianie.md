---
skill: audacity
danaco-id: danaco-id-0483
program: audacity
plik: references/glosnosc-i-odszumianie.md
temat: "Normalizacja głośności (LUFS, True Peak, dwa przebiegi loudnorm) i odszumianie (deep-filter, noiseprof i noisered)"
---

# Głośność i odszumianie

## Kiedy czytać ten plik

Czytaj go, gdy podcast lub nagranie mowy ma osiągnąć docelową głośność, gdy trzeba zmierzyć poziom przed
obróbką, gdy w nagraniu jest szum tła albo pogłos albo gdy `noisered` brzmi metalicznie.

## Normy głośności

| Zastosowanie | Głośność docelowa |
|---|---|
| podcast i mowa (stereo) | -16 LUFS |
| podcast i mowa (mono) | -19 LUFS |
| YouTube, Spotify | około -14 LUFS |
| radio EBU R128 | -23 LUFS |

Szczyt prawdziwy (True Peak) nie większy niż od -1,0 do -1,5 dBTP.

## Pomiar

```bash
ffmpeg -hide_banner -i nagranie.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 \
  | grep -E '"input_(i|tp|lra|thresh)"|"target_offset"'
```

Zmierzone na nagraniu testowym: -11,75 LUFS, True Peak -7,96 dBTP, LRA 2,0. Pomiar wypisuje `input_i`,
`input_tp`, `input_lra`, `input_thresh` i `target_offset`.

## Normalizacja w dwóch przebiegach

Dwa przebiegi są dokładniejsze niż jeden: wartości z pomiaru podajesz w drugim przebiegu.

```bash
ffmpeg -y -i nagranie.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-11.75:measured_TP=-7.96:measured_LRA=2.00:measured_thresh=-24.07:offset=-0.01:linear=true" -ar 48000 znormalizowane.wav
```

`loudnorm` przelicza dźwięk wewnętrznie na 192 kHz, więc zawsze podawaj `-ar 48000` (albo częstotliwość
oryginału); inaczej plik wyjściowy ma 192 kHz.

Hurtem: `ffmpeg-normalize *.wav -nt ebu -t -16 -tp -1.5 -of wynik -ext wav` (skill `ffmpeg-9`).

## Odszumianie mowy: deep-filter

DeepFilterNet usuwa szum tła i pogłos z mowy wyraźnie lepiej niż klasyczny profil szumu:

```bash
deep-filter --help
deep-filter nagranie.wav -o wynik/
```

Praca przy 48 kHz; wynik trafia do katalogu `wynik/`. Program działa na CPU w czasie rzeczywistym lub szybciej
(zależnie od obciążenia serwera). Skill `deepfilternet` opisuje opcje.

## Klasyczne odszumianie: profil szumu

Podejście Audacity: profil szumu z fragmentu samej ciszy, potem odjęcie:

```bash
sox nagranie.wav -n trim 0 0.5 noiseprof szum.prof
sox nagranie.wav czyste.wav noisered szum.prof 0.21
```

Wartość `0.21` to siła: od 0,1 do 0,3 jest bezpieczna, powyżej 0,3 pojawia się metaliczny dźwięk. Profil musi
pochodzić z fragmentu bez mowy i muzyki; zły fragment wycina użyteczny sygnał. Odsłuchaj wynik (eksport do MP3)
i porównaj widma przed i po (spektrogram).

## Łańcuch dla mowy

Kolejność: odszumianie, korektor, kompresor, normalizacja głośności, limiter. Skrypt `scripts/lancuch-mowy.sh`
wykonuje korektor, kompresor, normalizację i limiter w jednym przebiegu `ffmpeg`; odszumianie wykonaj wcześniej.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik po `loudnorm` ma 192 kHz | filtr pracuje wewnętrznie na 192 kHz | dodaj `-ar 48000` |
| mowa po `noisered` brzmi metalicznie | za duża siła albo zły profil | siła 0,1 do 0,25; profil z samej ciszy; `deep-filter` |
| głośność nie zgadza się z normą | jeden przebieg zamiast dwóch | pomiar i drugi przebieg z `measured_*` |
| szczyty powyżej -1 dBTP | brak limitera | `alimiter=limit=-1dB` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audacity` · danaco-id-0483 · plik `references/glosnosc-i-odszumianie.md`
