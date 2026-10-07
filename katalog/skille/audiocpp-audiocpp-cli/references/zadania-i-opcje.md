---
skill: audiocpp-audiocpp-cli
danaco-id: danaco-id-0484
program: audiocpp-audiocpp_cli
plik: references/zadania-i-opcje.md
temat: "Zadania task, rodziny modeli, opcje sesji i żądania, specyfikacje rodzin, opis pakietu inspect i błędy ładowania audio.cpp"
---

# Zadania, rodziny i opcje polecenia audiocpp-audiocpp_cli

## Kiedy czytać ten plik

Czytaj go, gdy dobierasz zadanie i rodzinę modelu, gdy ustawiasz opcje sesji lub żądania, gdy GGUF nie ma wbudowanej specyfikacji rodziny albo gdy ładowanie
pakietu kończy się błędem. Generowanie muzyki opisuje `references/muzyka-minimax-music3.md`, a pomiary `references/pomiar-i-diagnostyka.md`.

## Składnia

```
audiocpp-audiocpp_cli --task ZADANIE --family RODZINA --model KATALOG --backend cpu [OPCJE]
audiocpp-audiocpp_cli --version
audiocpp-audiocpp_cli --list-devices
audiocpp-audiocpp_cli --help
```

`--version` pokazuje kompilację (wersję rozwojową, typ Release i backend CPU), a `--list-devices` jedno urządzenie `CPU:0`. Pełną listę opcji wypisuje `--help`;
opcji spoza tego pliku nie dopisuj z pamięci.

## Zadania

| `--task` | Co robi | Typowa rodzina |
|---|---|---|
| `vad` | wykrywa fragmenty mowy | silero_vad, marblenet_vad |
| `asr` | rozpoznaje mowę | qwen3_asr, parakeet_tdt, citrinet_asr |
| `diar` | wskazuje, kto mówi kiedy | sortformer_diar |
| `sep` | rozdziela ścieżki | htdemucs, mel_band_roformer |
| `gen` | tworzy muzykę lub dźwięk z opisu | minimax_music3, ace_step |
| `tts` | syntetyzuje mowę | kokoro_tts, qwen3_tts, omnivoice, moss_tts_nano |
| `clon` | klonuje głos | rodziny syntezy z klonowaniem |
| `vc` | zamienia głos | seed_vc, vevo2 |
| `align` | wyrównuje tekst z mową | qwen3_forced_aligner |
| `midi`, `svc`, `spk`, `vdes`, `s2s` | zadania pomocnicze | zależnie od rodziny |

Lista rodzin z kolumny "Typowa rodzina" pochodzi z przypadków pomiarowych narzędzia `audiocpp-model_perf` oraz ze specyfikacji w `src/model_specs`. Wagi na
dysku obejmują tylko MiniMax Music 3 i pakiety lektora; pozostałe zadania wymagają wag, które trzeba dostarczyć.

## Opcje wspólne

| Opcja | Działanie |
|---|---|
| `--threads N` | liczba wątków; przy obciążonym serwerze 8–12 |
| `--seed N` | ziarno losowania; ten sam seed przy tych samych parametrach daje powtarzalny wynik |
| `--max-tokens N` | limit tokenów generowania |
| `--temperature X`, `--top-k N`, `--top-p X` | próbkowanie |
| `--num-inference-steps N` | liczba kroków modeli dyfuzyjnych |
| `--guidance-scale X` | siła prowadzenia opisem |
| `--out PLIK` | plik wynikowy |
| `--out-format pcm16\|pcm24\|float32` | format próbek |
| `--metrics` | wypisuje czas, długość dźwięku i RTF |
| `--inspect` | opisuje pakiet bez uruchamiania modelu |

## Opcje sesji i żądania

Opcja sesji dotyczy ładowania modelu i ma postać `--session-option rodzina.klucz=wartość`. Opcja żądania dotyczy pojedynczego zadania i ma postać
`--request-option klucz=wartość`. Przykłady z pakietu MiniMax Music 3:

| Opcja | Znaczenie |
|---|---|
| `--session-option minimax_music3.language_model_gguf=language_model_q4_k.gguf` | plik modelu językowego |
| `--session-option minimax_music3.rvq_depth_decoder_gguf=rvq_depth_decoder_q4_k.gguf` | plik dekodera RVQ |
| `--session-option minimax_music3.flow_transformer_gguf=transformer_q4_k.gguf` | plik transformera przepływu |
| `--request-option duration_sec=5` | długość generowanej muzyki w sekundach |

Domyślny zestaw komponentów szuka plików q4_0, a na dysku są q4_k, dlatego trzy opcje sesji z plikami q4_k są konieczne. Bez nich program zgłasza, że plik
`language_model_q4_0.gguf` nie istnieje.

## Opis pakietu bez uruchamiania modelu

```bash
M=/danaco/programy/modele/muzyka/minimax-music3-gguf
audiocpp-audiocpp_cli --task gen --family minimax_music3 --model $M --backend cpu --inspect
```

`--inspect` pokazuje komponenty pakietu, ich pliki i kwantyzację w ułamku sekundy. Ignoruje `--backend` i wypisuje wtedy ostrzeżenie o ignorowanej opcji, co nie jest
błędem. Zawsze zaczynaj od inspekcji, zanim zajmiesz CPU na kilkanaście minut.

## Specyfikacja rodziny spoza wbudowanych

Gdy GGUF nie ma wbudowanej specyfikacji, program zgłasza `model spec not found for family 'X' (provide --model-spec-override, embed it in the GGUF, ...)`.
Wskaż wtedy plik z katalogu źródeł:

```bash
audiocpp-audiocpp_cli --task gen --family RODZINA --model KATALOG --backend cpu --inspect \
  --model-spec-override /danaco/programy/dzwiek/audio-cpp/src/model_specs/RODZINA.json
```

Specyfikacja nie zastąpi brakujących plików pakietu: zestaw musi mieć układ opisany w `src/docs/models/<rodzina>.md` (tabela "Model directory"). Lista rodzin to
nazwy plików w `src/model_specs`; opcja `--list-loaders` bez modelu kończy się błędem o braku specyfikacji, więc nie służy do wypisania rodzin.

## Błędy ładowania

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `language_model_gguf file does not exist … q4_0.gguf` | pakiet ma pliki q4_k | trzy opcje sesji z plikami q4_k |
| `requires lyrics` | brak tekstu piosenki | `--lyrics '[Instrumental]'` albo tekst z sekcjami |
| `model spec not found for family` | GGUF bez specyfikacji | `--model-spec-override` |
| `missing model package file 'dit_base_config'` | katalog wag w innym układzie niż pakiet audio.cpp | program dedykowany, na przykład `acestep-cpp` |
| błąd inicjalizacji CUDA | domyślny backend | `--backend cpu` |

## Licencje

Licencja programu leży w `src/LICENSE`, a każdy model ma własną licencję w `src/docs/model_licenses.md`. Sprawdź ją przed użyciem komercyjnym, bo część modeli
zabrania takiego użycia albo wymaga oznaczenia treści jako wygenerowanej.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-cli` · danaco-id-0484 · plik `references/zadania-i-opcje.md`
