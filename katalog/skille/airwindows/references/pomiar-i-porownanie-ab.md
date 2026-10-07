---
skill: airwindows
danaco-id: danaco-id-0481
program: airwindows
plik: references/pomiar-i-porownanie-ab.md
temat: "Pomiar skutku efektu skryptem pomiar-efektu.py, czytanie głośności, crest, widma i THD, porównanie A/B przy wyrównanej głośności, kontrola przed oddaniem, łańcuchy"
---

# Pomiar efektu i porównanie A/B

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz sprawdzić liczbami, co efekt zmienił w nagraniu, porównać wersje bez złudzenia „głośniej znaczy lepiej” albo przygotować kontrolę końcową przed oddaniem klientowi. Pomiary z 01.10.2026.

## Pomiar skryptem

```
airwindows zastosuj mowa.wav po.wav -e Podcast
python-dzwiek scripts/pomiar-efektu.py mowa.wav po.wav
```

Przykładowy wynik dla efektu `Podcast`:

```
głośność -17.3 -> -13.2 LUFS (+4.2), true peak 0.0 -> -1.7 dBTP, środek widma 1302 -> 1618 Hz
współczynnik szczytu (crest) 17.4 -> 11.1 dB
```

Trzeci argument `sinus` dodaje wiersz THD dla sinusa 1 kHz. Sygnał testowy: `sox -n -r 48000 -b 16 sinus.wav synth 3 sine 1000 vol -12dB`.

## Jak czytać pomiar

| Miara | Interpretacja |
|---|---|
| zmiana głośności | powyżej 1 LU efekt „oszukuje” porównanie; do odsłuchu wyrównaj głośność |
| crest (szczyt do RMS) | spadek o 3–6 dB to wyraźna kompresja; mowa 12–14 dB po kompresji brzmi radiowo, poniżej około 9 dB męcząco |
| środek widma | w górę to jaśniej (Podcast: +316 Hz), w dół to ciemniej (taśma) |
| THD na sinusie | poniżej 0,1% praktycznie przezroczysty, 0,3–1% słyszalne ciepło, powyżej 2% wyraźny brud |
| true peak | wzrost ponad 0 dBTP oznacza ryzyko przesterowania po konwersji |

## Porównanie A/B przy wyrównanej głośności

```
for f in oryginal.wav wariant_a.wav wariant_b.wav; do
  ffmpeg-normalize "$f" -o "ab_${f}" -t -20 -tp -3 -ar 48000 -f
done
```

- Dopiero tak wyrównane pliki porównuj odsłuchem.
- Bez wyrównania głośniejszy wariant zawsze wydaje się lepszy.
- Do oceny automatycznej służy `ocena_aes.py` ze skillu `python-dzwiek`: spadek PQ powyżej 0,3 oznacza, że efekt szkodzi.

## Łańcuchy

| Zadanie | Kolejność |
|---|---|
| lektor reklamowy | synteza mowy, odszumianie (tylko nagrania z mikrofonu), `airwindows` (DeBess, ToTape8, pogłos wet najwyżej 0,2), pomiar, `ffmpeg-normalize -t -16 -tp -1.5 -ar 48000`, raport |
| podcast | nagranie, odszumianie, `PodcastDeluxe`, normalizacja (−16 stereo, −19 mono) |
| podkład pod lektora | utwór, raport (true peak), normalizacja −20…−24 albo `ffmpeg sidechaincompress` z lektorem |
| dźwięk z filmu klienta | normalizacja ścieżki w wideo; gdy dialog ginie w muzyce, separacja i osobny miks |

## Kontrola przed oddaniem

1. Raport pliku: LUFS w celu ±1, true peak nie wyższy niż sufit, 0 próbek obciętych, częstotliwość zgodna z zamówieniem.
2. Pomiar oryginał do wyniku: zmiana barwy zamierzona, crest nie poniżej około 9 dB (mowa).
3. Długość: pogłos ma pełny ogon, początek nieucięty.
4. Odsłuch A/B przy wyrównanej głośności.

## Licencje

- Kod efektów Airwindows (Chris Johnson): MIT.
- Wtyczka Consolidated zbudowana na JUCE: GPL-3.0; dotyczy rozpowszechniania samej wtyczki, nie przetworzonego dźwięku.
- Przetworzony dźwięk można dostarczać klientom bez dodatkowych obowiązków; nie rozpowszechniaj plików wtyczki poza serwerem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `airwindows` · danaco-id-0481 · plik `references/pomiar-i-porownanie-ab.md`
