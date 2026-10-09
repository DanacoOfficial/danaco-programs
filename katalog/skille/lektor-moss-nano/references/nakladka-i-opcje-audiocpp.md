---
skill: lektor-moss-nano
danaco-id: danaco-id-0505
program: lektor-moss-nano
plik: references/nakladka-i-opcje-audiocpp.md
temat: "Polecenie lektor-moss-nano jako nakładka na audiocpp_cli: opcje, LEKTOR_WATKI, położenie wag i specyfikacji modelu, zapis wyniku, wydajność RTF i pamięć"
---

# Nakładka lektor-moss-nano i opcje audiocpp_cli

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz opcji spoza podstawowego zestawu (`--seed`, `--metrics`, `--max-tokens`, `--temperature`), chcesz ustawić liczbę wątków, sprawdzić położenie wag modelu albo ocenić czas syntezy i zużycie pamięci. Fakty z rejestru (MOSS-TTS-Nano 100M, zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Co robi polecenie

- `lektor-moss-nano` to nakładka na `audiocpp_cli --task tts --backend cpu` z właściwą rodziną i modelem MOSS-TTS-Nano 100M (OpenMOSS).
- Zamienia tekst na plik WAV 48 kHz.
- Model obsługuje 19 języków, w tym polski, na licencji Apache-2.0, więc nadaje się do prac komercyjnych.
- Jest najlżejszym lektorem z klonem głosu: zużywa około 1 GB pamięci.
- Praca odbywa się na procesorze, lokalnie i bez sieci.
- Pozostałe opcje `audiocpp_cli` przechodzą bez zmian.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--text "TEKST"` | tekst do przeczytania |
| `--out PLIK.wav` | plik wynikowy |
| `--seed N` | ziarno losowania |
| `--voice-ref PLIK.wav` | próbka głosu do klonowania |
| `--reference-text "TEKST"` | dokładna transkrypcja próbki |
| `--metrics` | wypisuje miary czasu syntezy |
| `--max-tokens N` | opcja modelu MOSS-TTS-Nano: limit generowanych tokenów |
| `--temperature X` | opcja modelu MOSS-TTS-Nano: temperatura losowania |
| `-h`, `--help` | skrót opcji |

Zmienna `LEKTOR_WATKI` ustawia liczbę wątków; domyślnie 16.

## Położenie wag i silnika

| Co | Ścieżka |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lektor-moss-nano` |
| wagi (safetensors) i tokenizer | `/danaco-nexus/danaco-programs/modele/lektor/moss-tts-nano` |
| specyfikacja modelu | `audio-cpp/src/model_specs/moss_tts_nano.json` w katalogu silnika |
| silnik | `/danaco-nexus/danaco-programs/dzwiek/audio-cpp` (skill `audiocpp`) |

Wagi leżą w formacie safetensors razem z tokenizerem, a nie w pakiecie GGUF jak w `lektor-audio8`.

## Zapis wyniku

- Katalog programu jest tylko do odczytu; plik WAV zapisuj w katalogu roboczym albo w katalogu projektu.
- Zapis do katalogu konta działa z kont `agent` i `danaco-nexus`.
- Nie zapisuj wyników w katalogu domowym.

## Wydajność i pamięć

| Pomiar | Wynik |
|---|---|
| zdanie polskie | 3,52 s mowy w 2,99 s |
| współczynnik czasu RTF | około 0,85 |
| częstotliwość wyniku | 48 kHz |
| zużycie pamięci | około 1 GB |

RTF to stosunek czasu syntezy do długości nagrania: wartość poniżej 1 oznacza syntezę szybszą niż czas rzeczywisty.
`lektor-moss-nano` jako jedyny z trzech lektorów audio.cpp jest szybszy niż czas rzeczywisty (`lektor-audio8` ma RTF około 1,3, `lektor-omnivoice` około 3).

## Zasady wywołania

- Podawaj `--out` zawsze, z rozszerzeniem `.wav`, w katalogu, do którego konto ma zapis.
- Tekst z cudzysłowem lub znakami specjalnymi umieszczaj w cudzysłowach powłoki.
- Bez `--voice-ref` głos jest losowy, więc do powtarzalnego lektora zawsze podawaj próbkę.
- Dla serii zdań wywołuj program osobno dla każdego zdania i numeruj pliki wynikowe.
- Przy kilku syntezach naraz ogranicz `LEKTOR_WATKI`, żeby procesy nie rywalizowały o procesor.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | ścieżka w katalogu roboczym |
| zbyt wolna synteza | za mało wątków | `LEKTOR_WATKI` |
| głos inny przy każdym uruchomieniu | brak `--voice-ref` | podaj próbkę głosu |
| klon brzmi inaczej niż próbka | niedokładna transkrypcja | dokładny `--reference-text` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-moss-nano` · danaco-id-0505 · plik `references/nakladka-i-opcje-audiocpp.md`
