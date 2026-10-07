---
name: lektor-audiocpp
description: "Lektor (synteza mowy z tekstu) przez audio.cpp na CPU, trzy modele z polskim: lektor-audio8 (Audio8 TTS 0.6B, Apache-2.0, 44,1 kHz, klon głosu z próbki), lektor-moss-nano (MOSS-TTS-Nano 100M, Apache-2.0, 48 kHz, najlżejszy klon głosu, ok. 1 GB RAM) i lektor-omnivoice (OmniVoice, ponad 600 języków, głos z opisu --instruct albo klon; wagi CC-BY-NC – tylko niekomercyjnie). Sięgaj, gdy pada „nagraj lektora”, „przeczytaj tekst głosem”, „sklonuj głos z próbki”, „lektor w rzadkim języku”. Zmiana barwy gotowego nagrania — python-lektor-openvoice; inne silniki lektora — piper, python-lektor-f5, moss-tts."
license: audio.cpp – licencja projektu (zgodna z MIT); wagi – Audio8 TTS i MOSS-TTS-Nano Apache-2.0, OmniVoice CC-BY-NC (wyłącznie niekomercyjnie).
---

# Lektor przez audio.cpp: Audio8, MOSS-TTS-Nano, OmniVoice

## 1. Który model

| Polecenie | Model | Wynik | Klon głosu | Szybkość na CPU (2026-10-02) | Licencja wag |
|---|---|---|---|---|---|
| `lektor-audio8` | Audio8 TTS Preview 0.6B (GGUF Q8_0), 11 języków z polskim | WAV 44,1 kHz mono | `--voice-ref` + `--reference-text`; bez próbki głos dobiera model | RTF ok. 1,3 | Apache-2.0 |
| `lektor-moss-nano` | MOSS-TTS-Nano 100M (OpenMOSS), 19 języków z polskim | WAV 48 kHz | jak wyżej; bez próbki głos jest losowy | RTF ok. 0,85 (szybciej niż czas rzeczywisty) | Apache-2.0 |
| `lektor-omnivoice` | OmniVoice (k2-fsa), ponad 600 języków z polskim | WAV 24 kHz mono | jak wyżej albo głos z opisu `--instruct` | RTF ok. 3 | CC-BY-NC |

Komercyjnie: `lektor-audio8` albo `lektor-moss-nano`. Mało pamięci albo szybki klon: `lektor-moss-nano`.
Rzadki język albo głos dobrany opisem: `lektor-omnivoice` (tylko niekomercyjnie).
Klon głosu tylko za zgodą osoby, do której głos należy.

## 2. Wywołania

```bash
lektor-audio8 --text "Dzień dobry." --out lektor.wav --seed 42
lektor-moss-nano --text "Dzień dobry." --out lektor.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
lektor-omnivoice --text "Dzień dobry." --out lektor.wav --instruct "male, low pitch"
lektor-omnivoice --text "$(cat dlugi.txt)" --out lektor.wav --text-chunk-size 160
```

Każde polecenie to nakładka na `audiocpp_cli --task tts --backend cpu` z właściwą rodziną i modelem; pozostałe opcje
`audiocpp_cli` przechodzą bez zmian: `--seed`, `--metrics`, `--request-option temperature=0.7` (Audio8),
`--max-tokens`, `--temperature` (MOSS-TTS-Nano), `--request-option speed=0.9` (OmniVoice).
Zmienna `LEKTOR_WATKI` ustala liczbę wątków (domyślnie 16). `-h` wypisuje skrót opcji.

Modele: `/danaco/programy/modele/lektor/{audio8-tts-0.6b,moss-tts-nano,omnivoice}`; silnik:
`/danaco/programy/dzwiek/audio-cpp` (skill `audiocpp`).

## 3. Pułapki

- Do klonu podawaj dokładną transkrypcję próbki w `--reference-text`; próbka: kilka sekund czystej mowy.
- `lektor-moss-nano` bez `--voice-ref` daje losowy głos — do powtarzalnego lektora zawsze próbka.
- `lektor-omnivoice --instruct` przyjmuje tylko znane cechy (np. `male`, `female`, `low pitch`); nieznana wartość kończy
  się błędem — to oczekiwane zachowanie. Dłuższy tekst dziel `--text-chunk-size`.
- Licencja OmniVoice (CC-BY-NC) wyklucza użycie komercyjne.

## 4. Powiązane

`python-lektor-openvoice` (zmiana barwy gotowego nagrania), `piper` (najszybszy lektor PL bez klonu), `python-lektor-f5`,
`moss-tts` (większy MOSS-TTS przez llama.cpp), skill `awatary-portretowe` (mówiąca głowa z nagrania lektora).
