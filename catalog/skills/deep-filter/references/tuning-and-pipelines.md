---
skill: deep-filter
danaco-id: danaco-id-0492
program: deep-filter
plik: references/tuning-and-pipelines.md
temat: "Strojenie DeepFilterNet (siła, post-filtr, progi ERB i DF, stereo), obieg z wideo, potok do transkrypcji, ocena wyniku, wydajność"
---

# Strojenie i potoki

## Kiedy czytać ten plik

Gdy domyślne odszumianie brzmi zbyt sucho albo zostawia szum, gdy nagranie wraca do montażu wideo,
gdy odszumianie jest etapem potoku przed transkrypcją lub klonowaniem głosu, i gdy trzeba udowodnić
efekt osobie akceptującej materiał.

## Siła i post-filtr

Pomiar RMS fragmentu samego szumu (0,4 s, ton 440 Hz z szumem białym, 10.10.2026): wejście 0,029,
`-a 0` — 0,029 (kopia wejścia), `-a 20` — 0,0028, `-a 60` — 0,0004, domyślne `-a 100` — 0,0004,
`--pf` — 0,00036. Powyżej ok. 60 dB krzywa się wypłaszcza, więc 60–80 dB brzmi naturalniej przy prawie
tym samym tłumieniu. `--pf-beta` (domyślnie 0,02) podnoś ostrożnie — za mocny post-filtr „pompuje” tło.

Protokół doboru: wyrenderuj `-a 40`, `60`, `80`, `100`, odsłuchaj po kolei i wybierz najniższą wartość,
przy której szum znika, a mowa brzmi naturalnie. Decyzję podejmuj uchem, nie samą liczbą.

## Progi dekoderów (strojenie zaawansowane)

Model pracuje dwustopniowo: dekoder ERB tłumi szum szerokopasmowy w pasmach słuchowych, stopień DF
odtwarza drobną strukturę widma tam, gdzie mowa przeważa. `--min-db-thresh` (−15) — poniżej tego SNR
sieć podtrzymuje poprzednią maskę; `--max-db-erb-thresh` i `--max-db-df-thresh` (35) — powyżej tego
SNR dekoder przestaje ingerować. Zmieniaj je dopiero, gdy `-a` i `--pf` nie wystarczają.

## Stereo

`--reduce-mask 1` (domyślnie, `max`) tłumi agresywniej, `2` (`mean`) daje spójniejszą przestrzeń
stereo — dla mowy z jednego źródła zwykle lepsze `mean`. Wynik ma tyle kanałów co wejście.

## Obieg z wideo

```bash
ffmpeg -i wejscie.mp4 -vn -ar 48000 -ac 1 -c:a pcm_s16le audio.wav
deep-filter -D -a 80 -o czyste audio.wav
ffmpeg -i wejscie.mp4 -i czyste/audio.wav -map 0:v -map 1:a -c:v copy -shortest wynik.mp4
```

`ffmpeg` od razu zapisuje 16-bit PCM (wymóg formatu); bez `-D` dźwięk przesuwa się względem obrazu
o czas lookahead (ok. 30 ms).

## Potok przed transkrypcją i klonowaniem głosu

Kolejność: odszumianie → wyrównanie głośności (`ffmpeg-normalize`, `python-dzwiek`) → `whisperx`
albo `parakeet`. Normalizacja przed odszumianiem wzmocniłaby szum i zafałszowała pomiar głośności.
Próbkę głosu do klonowania (`python-lektor-voxcpm`, `python-lektor-chatterbox`) odszumiaj łagodnie
(`-a 40`–`60`), bo nadmierne tłumienie zmienia barwę, którą model skopiuje.

## Ocena wyniku

- RMS całego pliku mowy mówi niewiele (na 7 s nagrania spadł tylko o 7%, bo energia to mowa);
  mierz fragment ciszy przed pierwszym słowem albo między zdaniami (`scripts/rms-odcinka.sh`) —
  tam spadek wynosił ok. 99,7%.
- Spektrogram przed i po: `sox plik.wav -n spectrogram -o widmo.png` — znika szerokopasmowa „mgła”,
  zostają poziome pasma harmoniczne mowy.
- Odsłuch fragmentów z sybilantami: nadmierne tłumienie ścina „s” i „sz”.

## Wydajność

Plik 3 s — ok. 0,3–0,7 s; plik 60 s — 3,1 s (RTF ok. 0,05); godzina nagrania to rząd 3 minut CPU.
Model ładuje się raz na wywołanie, więc serię plików podawaj jednym poleceniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `deep-filter` · danaco-id-0492 · plik `references/tuning-and-pipelines.md`
