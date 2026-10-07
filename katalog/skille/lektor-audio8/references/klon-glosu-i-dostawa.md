---
skill: lektor-audio8
danaco-id: danaco-id-0504
program: lektor-audio8
plik: references/klon-glosu-i-dostawa.md
temat: "Klon głosu w lektor-audio8: próbka i transkrypcja, zgoda właściciela głosu, wybór modelu, łańcuch dostawy lektora z normalizacją i barwą"
---

# Klon głosu i dostawa lektora

**Kiedy czytać ten plik.** Sięgnij po niego, gdy klonujesz głos z próbki, wybierasz między trzema lektorami audio.cpp albo przygotowujesz gotowy plik lektora do dostawy klientowi. Fakty z rejestru (zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Klon głosu

- Opcja `--voice-ref PLIK.wav` wskazuje próbkę głosu, a `--reference-text "…"` dokładną transkrypcję tej próbki.
- Do klonu podaj dokładną transkrypcję próbki; próbka to kilka sekund czystej mowy.
- Bez `--voice-ref` głos dobiera model sam.
- Klon głosu wykonuj wyłącznie za zgodą osoby, do której głos należy.

Przykład:

```
lektor-audio8 --text "Nowe zdanie." --out klon.wav --voice-ref probka.wav --reference-text "dokładna transkrypcja próbki"
```

## Wybór modelu

| Polecenie | Model | Wynik | Licencja wag | Kiedy |
|---|---|---|---|---|
| `lektor-audio8` | Audio8 TTS Preview 0.6B, 11 języków z polskim | WAV 44,1 kHz mono | Apache-2.0 | lektor po polsku z modelu na licencji komercyjnej, szybki lektor z opcją klonu |
| `lektor-moss-nano` | MOSS-TTS-Nano 100M, 19 języków z polskim | WAV 48 kHz | Apache-2.0 | najlżejszy klon (około 1 GB pamięci), synteza szybsza niż czas rzeczywisty |
| `lektor-omnivoice` | OmniVoice, ponad 600 języków z polskim | WAV 24 kHz mono | CC-BY-NC | rzadki język albo głos z opisu; tylko niekomercyjnie |

Komercyjnie wybieraj `lektor-audio8` albo `lektor-moss-nano`. Szybki szkic bez klonu daje `piper`.

## Łańcuch dostawy lektora

1. Synteza: `lektor-audio8 --text "…" --out lektor.wav`.
2. Barwa (opcjonalnie): `airwindows zastosuj` z jednym efektem barwy i lekkim pogłosem; wynik jest 16-bitowy, więc zostaw zapas na wejściu.
3. Głośność: `ffmpeg-normalize lektor.wav -o lektor_n.wav -t -16 -tp -1.5 -ar 48000 -f`.
4. Kontrola: pomiar głośności (`ebur128`) i `sox --i` (częstotliwość, kanały).
5. Dostawa: plik WAV albo MP4 z obrazem.

Przy łączeniu z wideo ustaw `-ar 48000`, bo wynik syntezy ma 44,1 kHz.

## Powiązane programy

| Program | Zastosowanie |
|---|---|
| `lektor-moss-nano` | najlżejszy klon głosu |
| `lektor-omnivoice` | rzadkie języki, głos z opisu |
| `python-lektor-f5` | inny silnik lektora |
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
Skill `lektor-audio8` · danaco-id-0504 · plik `references/klon-glosu-i-dostawa.md`
