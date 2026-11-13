---
skill: audiocpp-audiocpp-gguf
danaco-id: danaco-id-0485
program: audiocpp-audiocpp_gguf
plik: references/package-inspection.md
temat: "Inspekcja plików GGUF modeli dźwięku: opcja inspect, odczyt liczby tensorów i rodziny specyfikacji, pakiet MiniMax Music 3, odróżnienie od modeli językowych llama.cpp"
---

# Inspekcja plików GGUF i pakietów audio.cpp

## Kiedy czytać ten plik

Czytaj go, gdy chcesz poznać zawartość pliku GGUF modelu dźwięku (liczbę tensorów, rodzinę, typ), gdy sprawdzasz komplet plików pakietu przed uruchomieniem modelu albo
gdy wybierasz między tym programem a narzędziami llama.cpp. Konwersję opisuje `references/conversion-and-quantization.md`.

## Polecenie

```bash
audiocpp-audiocpp_gguf --inspect PLIK.gguf
```

Inspekcja czyta nagłówek i metadane pliku, nie ładuje wag do pamięci i trwa ułamek sekundy. Nie zmienia pliku. Dla pliku `vocoder.gguf` z pakietu MiniMax Music 3
program wypisał między innymi `tensors=121` oraz `model_spec_family=minimax_music3`, bez osadzonych plików pomocniczych.

## Co pokazuje inspekcja

| Wskaźnik | Znaczenie |
|---|---|
| `tensors` | liczba tensorów w pliku |
| `model_spec_family` | rodzina modelu zapisana w metadanych specyfikacji |
| osadzone pliki pomocnicze | pliki towarzyszące zapisane w GGUF, na przykład tokenizer |
| typy tensorów | kwantyzacja warstw |

Brak `model_spec_family` oznacza, że plik nie ma wbudowanej specyfikacji rodziny; przy uruchomieniu modelu podaj wtedy `--model-spec-override` w poleceniu
`audiocpp-audiocpp_cli`.

## Pakiet MiniMax Music 3

Pakiet leży w `/danaco-nexus/danaco-programs/models/muzyka/minimax-music3-gguf/` i składa się z plików:

| Plik | Rozmiar | Rola |
|---|---|---|
| `language_model_q4_k.gguf` | 7,2 GB | model językowy |
| `transformer_q4_k.gguf` | 1,4 GB | transformer przepływu |
| `rvq_depth_decoder_q4_k.gguf` | 406 MB | dekoder RVQ |
| `vocoder.gguf` | 217 MB | wokoder |
| `condition_encoder.gguf` | 101 MB | koder warunków |

Dodatkowo `config.json` i katalog `tokenizer/`. Opis całego pakietu bez ładowania modelu daje polecenie
`audiocpp-audiocpp_cli --task gen --family minimax_music3 --model KATALOG --backend cpu --inspect`, a opis pojedynczego pliku to `--inspect` tego programu.
Skrypt `scripts/opisz-pakiet-gguf.sh KATALOG` opisuje wszystkie pliki GGUF katalogu jednym poleceniem.

## Granica z narzędziami llama.cpp

Ten program dotyczy modeli dźwięku audio.cpp. Do podglądu i kwantyzacji modeli językowych GGUF służą narzędzia llama.cpp. Model dźwięku w formacie spoza
audio.cpp nie jest przedmiotem tego programu. Gdy nie wiesz, do jakiej rodziny należy plik, zacznij od inspekcji tym programem: brak rodziny w metadanych jest
wskazówką, że to plik innego typu lub plik bez specyfikacji.

## Typowe pomyłki

| Pomyłka | Skutek | Poprawka |
|---|---|---|
| inspekcja pliku z innego narzędzia niż audio.cpp | brak rodziny lub błąd odczytu | użyj narzędzi właściwych dla tego modelu |
| założenie, że brak rodziny to uszkodzony plik | niepotrzebna konwersja | podaj specyfikację przy uruchomieniu |
| zapis wyniku w katalogu programu | błąd uprawnień | katalog projektu lub `$TMPDIR` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-gguf` · danaco-id-0485 · plik `references/package-inspection.md`
