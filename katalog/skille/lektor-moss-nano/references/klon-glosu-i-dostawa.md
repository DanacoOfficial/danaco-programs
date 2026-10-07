---
skill: lektor-moss-nano
danaco-id: danaco-id-0505
program: lektor-moss-nano
plik: references/klon-glosu-i-dostawa.md
temat: "Klon głosu w lektor-moss-nano: próbka i transkrypcja, zgoda właściciela głosu, wybór między trzema lektorami audio.cpp, łańcuch dostawy lektora z normalizacją i barwą"
---

# Klon głosu i dostawa lektora

**Kiedy czytać ten plik.** Sięgnij po niego, gdy klonujesz głos z próbki, wybierasz między trzema lektorami audio.cpp albo przygotowujesz gotowy plik lektora do dostawy klientowi. Fakty z rejestru (zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Klon głosu

- Opcja `--voice-ref PLIK.wav` wskazuje próbkę głosu, a `--reference-text "…"` dokładną transkrypcję tej próbki.
- Próbka to kilka sekund czystej mowy, bez muzyki i pogłosu.
- Bez `--voice-ref` głos jest losowy; do powtarzalnego lektora zawsze podawaj próbkę.
- Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

Przykład:

```
lektor-moss-nano --text "Dzień dobry." --out lektor.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

## Wybór modelu

| Polecenie | Model | Wynik | Licencja wag | Kiedy |
|---|---|---|---|---|
| `lektor-audio8` | Audio8 TTS Preview 0.6B, 11 języków z polskim | WAV 44,1 kHz mono | Apache-2.0 | lektor po polsku z modelu na licencji komercyjnej, klon z próbki |
| `lektor-moss-nano` | MOSS-TTS-Nano 100M, 19 języków z polskim | WAV 48 kHz | Apache-2.0 | najlżejszy klon (około 1 GB pamięci), synteza szybsza niż czas rzeczywisty |
| `lektor-omnivoice` | OmniVoice, ponad 600 języków z polskim | WAV 24 kHz mono | CC-BY-NC | rzadki język albo głos z opisu; tylko niekomercyjnie |

Komercyjnie wybieraj `lektor-moss-nano` albo `lektor-audio8`. Szybki szkic bez klonu daje `piper`.
Gdy liczy się pamięć lub czas, wybierz `lektor-moss-nano`: ma RTF około 0,85 i zajmuje około 1 GB.

## Łańcuch dostawy lektora

1. Synteza: `lektor-moss-nano --text "…" --out lektor.wav --voice-ref probka.wav --reference-text "…"`.
2. Barwa (opcjonalnie): `airwindows zastosuj` z jednym efektem barwy i lekkim pogłosem; wynik jest 16-bitowy, więc zostaw zapas na wejściu.
3. Głośność: `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
4. Kontrola: pomiar głośności (`ebur128`) i `sox --i` (częstotliwość, kanały).
5. Dostawa: plik WAV albo MP4 z obrazem.

Wynik syntezy ma już 48 kHz, czyli częstotliwość typową dla wideo, ale normalizacja i tak wymaga jawnego `-ar 48000`: bez niego `ffmpeg-normalize` podnosi częstotliwość wyniku.

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `lektor-audio8` | lektor z modelu Audio8, WAV 44,1 kHz |
| `lektor-omnivoice` | rzadkie języki, głos z opisu |
| `python-lektor-f5` | inny silnik lektora |
| `moss-tts` | większy MOSS-TTS przez llama.cpp |
| `ffmpeg-normalize` | głośność dostawy |
| `airwindows` | barwa i pogłos |
| `python-lektor-openvoice` | zmiana barwy gotowego nagrania |
| `piper` | najszybszy lektor PL bez klonu |
| skill `awatary-portretowe` | mówiąca głowa z nagrania lektora |

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| klon brzmi inaczej niż próbka | zła lub niedokładna transkrypcja | dokładna transkrypcja w `--reference-text` |
| głos zmienia się między uruchomieniami | brak próbki | zawsze `--voice-ref` dla powtarzalnego lektora |
| lektor zbyt cichy lub głośny | brak normalizacji | `ffmpeg-normalize` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-moss-nano` · danaco-id-0505 · plik `references/klon-glosu-i-dostawa.md`
