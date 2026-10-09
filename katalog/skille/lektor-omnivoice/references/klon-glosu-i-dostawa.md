---
skill: lektor-omnivoice
danaco-id: danaco-id-0506
program: lektor-omnivoice
plik: references/klon-glosu-i-dostawa.md
temat: "Klon głosu w lektor-omnivoice: próbka i transkrypcja, zgoda właściciela głosu, wybór między trzema lektorami audio.cpp, łańcuch dostawy lektora"
---

# Klon głosu i dostawa lektora

**Kiedy czytać ten plik.** Sięgnij po niego, gdy klonujesz głos z próbki, wybierasz między trzema lektorami audio.cpp albo przygotowujesz gotowy plik lektora do dostawy. Fakty z rejestru (zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Klon głosu

- Opcja `--voice-ref PLIK.wav` wskazuje próbkę głosu, a `--reference-text "…"` dokładną transkrypcję tej próbki.
- Próbka to kilka sekund czystej mowy, bez muzyki i pogłosu.
- Zamiast próbki możesz opisać głos słowami: `--instruct "male, low pitch"`.
- Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

Przykład:

```
lektor-omnivoice --text "Dzień dobry." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

## Wybór modelu

| Polecenie | Model | Wynik | Kiedy |
|---|---|---|---|
| `lektor-audio8` | Audio8 TTS Preview 0.6B, 11 języków z polskim | WAV 44,1 kHz mono | lektor po polsku, klon z próbki |
| `lektor-moss-nano` | MOSS-TTS-Nano 100M, 19 języków z polskim | WAV 48 kHz | najlżejszy klon (około 1 GB pamięci), synteza szybsza niż czas rzeczywisty |
| `lektor-omnivoice` | OmniVoice, ponad 600 języków z polskim | WAV 24 kHz mono | rzadki język albo głos z opisu |

Rzadki język albo głos dobrany opisem: `lektor-omnivoice`.
Polski lektor z klonem: `lektor-audio8` albo `lektor-moss-nano`. Szybki szkic bez klonu daje `piper`.

## Łańcuch dostawy lektora

1. Synteza: `lektor-omnivoice --text "…" --out lektor.wav --instruct "male, low pitch"`.
2. Barwa (opcjonalnie): `airwindows zastosuj` z jednym efektem barwy i lekkim pogłosem; wynik jest 16-bitowy, więc zostaw zapas na wejściu.
3. Głośność: `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
4. Kontrola: pomiar głośności (`ebur128`) i `sox --i` (częstotliwość, kanały).
5. Dostawa: plik WAV albo MP4 z obrazem.

Wynik syntezy ma 24 kHz, więc do wideo normalizuj z `-ar 48000`; bez tej opcji `ffmpeg-normalize` ustawi własną, zbyt wysoką częstotliwość.

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `lektor-audio8` | lektor komercyjny z klonem, WAV 44,1 kHz |
| `lektor-moss-nano` | najlżejszy klon głosu |
| `python-lektor-f5` | inny silnik lektora |
| `ffmpeg-normalize` | głośność dostawy |
| `airwindows` | barwa i pogłos |
| `python-lektor-openvoice` | zmiana barwy gotowego nagrania |
| `piper` | najszybszy lektor PL bez klonu |
| skill `awatary-portretowe` | mówiąca głowa z nagrania lektora |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy `--instruct` | nieznana cecha | znane cechy: `male`, `female`, `low pitch` |
| klon brzmi inaczej niż próbka | niedokładna transkrypcja | dokładna transkrypcja w `--reference-text` |
| lektor zbyt cichy lub głośny | brak normalizacji | `ffmpeg-normalize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-omnivoice` · danaco-id-0506 · plik `references/klon-glosu-i-dostawa.md`
