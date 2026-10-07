---
skill: lektor-omnivoice
danaco-id: danaco-id-0506
program: lektor-omnivoice
plik: references/nakladka-i-opcje-audiocpp.md
temat: "Polecenie lektor-omnivoice jako nakładka na audiocpp_cli: opcje, --instruct, --text-chunk-size, speed, LEKTOR_WATKI, położenie modelu, zapis wyniku, wydajność RTF"
---

# Nakładka lektor-omnivoice i opcje audiocpp_cli

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz opcji spoza podstawowego zestawu (`--instruct`, `--text-chunk-size`, `--request-option speed=…`), chcesz ustawić liczbę wątków, sprawdzić położenie modelu albo ocenić czas syntezy. Fakty z rejestru (OmniVoice, k2-fsa, zweryfikowano 2026-10-02) i opisu rodziny `lektor-audiocpp`.

## Co robi polecenie

- `lektor-omnivoice` to nakładka na `audiocpp_cli --task tts --backend cpu` z właściwą rodziną i modelem OmniVoice (k2-fsa).
- Zamienia tekst na plik WAV 24 kHz mono.
- Model obsługuje ponad 600 języków, w tym polski.
- Głos można dobrać opisem słownym (`--instruct`) albo sklonować z próbki.
- Wagi mają licencję CC-BY-NC, więc program służy wyłącznie do użytku niekomercyjnego.
- Praca odbywa się na procesorze, lokalnie i bez sieci.
- Pozostałe opcje `audiocpp_cli` przechodzą bez zmian.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--text "TEKST"` | tekst do przeczytania |
| `--out PLIK.wav` | plik wynikowy |
| `--instruct "OPIS"` | głos z opisu cech, np. `"male, low pitch"` |
| `--text-chunk-size N` | rozmiar fragmentu, na jaki dzielony jest długi tekst (przykład: 160) |
| `--request-option speed=0.9` | opcja żądania modelu OmniVoice: tempo mowy |
| `--voice-ref PLIK.wav` | próbka głosu do klonowania |
| `--reference-text "TEKST"` | dokładna transkrypcja próbki |
| `--metrics` | wypisuje miary czasu syntezy |
| `-h`, `--help` | skrót opcji |

Zmienna `LEKTOR_WATKI` ustawia liczbę wątków; domyślnie 16.

## Opis głosu: --instruct

- `--instruct` przyjmuje tylko znane cechy, na przykład `male`, `female`, `low pitch`.
- Cechy łączysz przecinkami: `"male, low pitch"`.
- Nieznana wartość kończy się błędem. To oczekiwane zachowanie, a nie awaria programu.
- Gdy chcesz dokładnie ten głos, który znasz, użyj próbki `--voice-ref`, a nie opisu.

## Długi tekst: --text-chunk-size

- Dłuższy tekst dziel opcją `--text-chunk-size`; w opisie rodziny użyto wartości 160.
- Tekst z pliku podajesz przez podstawienie: `--text "$(cat dlugi.txt)"`.
- Przy bardzo długich materiałach rozbij tekst na osobne wywołania i połącz pliki po obróbce.

## Położenie modelu i silnika

| Co | Ścieżka |
|---|---|
| polecenie | `/danaco/programy/bin/lektor-omnivoice` |
| model OmniVoice | `/danaco/programy/modele/lektor/omnivoice` |
| silnik | `/danaco/programy/dzwiek/audio-cpp` (skill `audiocpp`) |

## Zapis wyniku

- Katalog programu jest tylko do odczytu; plik WAV zapisuj w katalogu roboczym albo w katalogu projektu.
- Zapis do katalogu konta działa z kont `agent` i `danaco-nexus`.
- Nie zapisuj wyników w katalogu domowym.

## Wydajność

| Pomiar | Wynik |
|---|---|
| współczynnik czasu RTF | około 3 |
| częstotliwość wyniku | 24 kHz |
| liczba kanałów | 1 (mono) |

RTF to stosunek czasu syntezy do długości nagrania: wartość 3 oznacza, że nagranie trwające minutę powstaje około trzech minut.
`lektor-omnivoice` jest najwolniejszym z trzech lektorów audio.cpp (`lektor-audio8` ma RTF około 1,3, `lektor-moss-nano` około 0,85).

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd przy `--instruct` | nieznana cecha głosu | użyj znanych cech: `male`, `female`, `low pitch` |
| brak pliku wynikowego | zapis do katalogu tylko do odczytu | ścieżka w katalogu roboczym |
| bardzo wolna synteza | RTF około 3 | `LEKTOR_WATKI`, krótsze fragmenty |
| zlecenie komercyjne | licencja CC-BY-NC | `lektor-audio8` albo `lektor-moss-nano` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lektor-omnivoice` · danaco-id-0506 · plik `references/nakladka-i-opcje-audiocpp.md`
