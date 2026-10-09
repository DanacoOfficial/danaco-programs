---
skill: lektor-audio8
danaco-id: danaco-id-0504
program: lektor-audio8
plik: references/nakladka-i-opcje-audiocpp.md
temat: "Polecenie lektor-audio8 jako nakładka na audiocpp_cli: opcje, zmienna LEKTOR_WATKI, położenie modelu, zapis wyniku, wydajność RTF"
---

# Nakładka lektor-audio8 i opcje audiocpp_cli

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz opcji spoza podstawowego zestawu (`--seed`, `--metrics`, `--request-option`), chcesz ustawić liczbę wątków, sprawdzić, gdzie leży model, albo ocenić czas syntezy. Fakty z rejestru (Audio8 TTS Preview 0.6B, zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Co robi polecenie

- `lektor-audio8` to nakładka na `audiocpp_cli --task tts --backend cpu` z właściwą rodziną i modelem Audio8 TTS Preview 0.6B (pakiet GGUF Q8_0).
- Zamienia tekst na plik WAV 44,1 kHz mono.
- Model obsługuje 11 języków, w tym polski, na licencji Apache-2.0, więc nadaje się do prac komercyjnych.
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
| `--request-option temperature=0.7` | opcja żądania modelu Audio8 (temperatura) |
| `-h`, `--help` | skrót opcji |

Zmienna `LEKTOR_WATKI` ustawia liczbę wątków; domyślnie 16.

## Położenie modelu i silnika

| Co | Ścieżka |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/lektor-audio8` |
| pakiet modelu GGUF Q8_0 | `/danaco-nexus/danaco-programs/modele/lektor/audio8-tts-0.6b/gguf` |
| silnik | `/danaco-nexus/danaco-programs/dzwiek/audio-cpp` (skill `audiocpp`) |

## Zapis wyniku

- Katalog programu jest tylko do odczytu; plik WAV zapisuj w katalogu roboczym albo w katalogu projektu.
- Zapis do katalogu konta działa z kont `agent` i `danaco-nexus`.
- Nie zapisuj wyników w katalogu domowym.

## Wydajność

| Pomiar | Wynik |
|---|---|
| zdanie polskie | 3,58 s mowy w 4,6 s |
| współczynnik czasu RTF | około 1,3 (1,28) |
| częstotliwość wyniku | 44,1 kHz |

RTF to stosunek czasu syntezy do długości nagrania: wartość powyżej 1 oznacza syntezę wolniejszą niż czas rzeczywisty. Dla długich tekstów planuj czas z zapasem.

## Zasady wywołania

- Podawaj `--out` zawsze, z rozszerzeniem `.wav`, w katalogu, do którego konto ma zapis.
- Tekst z cudzysłowem lub znakami specjalnymi umieszczaj w cudzysłowach powłoki.
- Dla serii zdań wywołuj program osobno dla każdego zdania i numeruj pliki wynikowe.
- Przy kilku syntezach naraz ogranicz `LEKTOR_WATKI`, żeby procesy nie rywalizowały o procesor.
- Skrót opcji pokazuje `-h`; pełny zestaw opcji silnika pochodzi z `audiocpp_cli`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | ścieżka w katalogu roboczym |
| zbyt wolna synteza | za mało wątków | `LEKTOR_WATKI` |
| głos inny przy każdym uruchomieniu | brak `--seed` i `--voice-ref` | podaj próbkę głosu i ziarno |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-audio8` · danaco-id-0504 · plik `references/nakladka-i-opcje-audiocpp.md`
