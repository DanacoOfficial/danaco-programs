---
skill: llama-tts
danaco-id: danaco-id-1311
program: llama-tts
plik: references/languages-and-voice-cloning.md
temat: "llama-tts z Qwen3-TTS: języki, przygotowanie próbki głosu, parametry losowania, praca na dłuższych tekstach, kontrola wyniku"
---

# Języki, klon głosu i dłuższe teksty w llama-tts

## Kiedy czytać ten plik

Czytaj, gdy wynik `llama-tts` ma być użyty w gotowym materiale (zapowiedź, lektor do wideo, wiele zdań), gdy
masz własną próbkę głosu do sklonowania albo musisz dobrać język i sprawdzić, czy mowa jest zrozumiała.

## Języki i wymowa

Model rozpoznaje kody `en`, `de`, `fr`, `es`, `it`, `pt`, `ru`, `zh`, `ja`, `ko`; domyślny to `en`. Kod
musi zgadzać się z językiem tekstu: tekst niemiecki z `--tts-lang en` brzmi jak niemiecki czytany z
angielskim akcentem. Cyfry, skróty i daty zapisuj słowami („twenty twenty-six”), bo model czyta je według
swoich zwyczajów, a przy niektórych językach zgaduje.

Polski nie jest obsługiwany. Dla polskiego lektora wybierz według potrzeby:

| Potrzeba | Program |
|---|---|
| naturalna mowa, klon głosu, 11 języków z polskim | `lektor-audio8` |
| długa narracja, kontrola intonacji, 48 kHz | `python-lektor-voxcpm` |
| bardzo szybki lektor o jednym głosie | `piper` |

## Próbka głosu do klonowania

`--tts-speaker-file` przyjmuje WAV albo MP3. Zasady doboru próbki:

- 5–15 sekund czystej mowy jednego mówcy, bez muzyki i pogłosu;
- ten sam język co tekst do syntezy;
- poziom głośności umiarkowany, bez przesterowania; w razie szumu odszum `deep-filter` przed użyciem;
- mowa spokojna i naturalna — model przenosi także tempo i emocję.

Bez `--tts-speaker-file` model Base mówi głosem domyślnym, który zależy od ziarna losowania.

## Parametry losowania

| Parametr | Domyślnie | Skutek |
|---|---|---|
| `-s LICZBA` | losowe | powtarzalność: to samo ziarno i tekst dają ten sam wynik |
| `--temp` | 0,8 | niżej (0,5–0,7) spokojniejsza mowa, wyżej bardziej zmienna |
| `--top-k` | 40 | liczba kandydatów na każdym kroku |
| `--top-p` | 0,95 | skumulowane prawdopodobieństwo kandydatów |

Wybór dobrej realizacji polega na wygenerowaniu 3–5 wariantów z różnymi ziarnami i wskazaniu najlepszego
na słuch; ziarno zapisz w raporcie.

## Dłuższe teksty

Model najlepiej radzi sobie ze zdaniami do kilkunastu sekund mowy. Dla dłuższych materiałów:

1. Podziel tekst na zdania lub krótkie akapity (jedna wypowiedź = jedno wywołanie).
2. Dla spójnego głosu użyj tej samej próbki `--tts-speaker-file` w każdym wywołaniu.
3. Połącz pliki w całość, np. `ffmpeg -f concat -safe 0 -i lista.txt -c copy calosc.wav` (lista wierszy
   `file 'zdanie1.wav'`), a między zdaniami wstaw 300–500 ms ciszy (`ffmpeg -f lavfi -i anullsrc=r=24000:cl=mono`).
4. Normalizuj głośność całości jednym przejściem (`ffmpeg -i calosc.wav -af loudnorm=I=-16 wynik.wav`), nie
   każdy plik osobno.

Czas pracy: 1 sekunda mowy to ok. 1,4 s pracy na 4 wątkach (wczytanie modelu 1,4 s dochodzi do każdego
wywołania); minuta mowy trwa więc ok. 1,5 minuty. Zadania dłuższe niż kilka minut dziel i uruchamiaj kolejno z
`nice -n 10`, nie równolegle.

## Kontrola wyniku

Wynik sprawdzaj na słuch oraz maszynowo: `parakeet plik.wav` zamienia mowę z powrotem na tekst, a różnica
między tekstem źródłowym a transkrypcją pokazuje pominięte lub przekręcone słowa. Zdanie angielskie „Welcome
to Danaco.” zostało rozpoznane jako „Welcome to Danico.”, czyli nazwy własne wymagają odsłuchu i ewentualnej
zmiany zapisu (np. „Danaco” → „Dana-co”).

Parametry techniczne pliku: `ffprobe -v error -show_entries stream=sample_rate,channels,duration -of csv=p=0
plik.wav` (oczekiwane `24000,1`). Do dalszej obróbki zamień mono 24 kHz na format docelowy
(`ffmpeg -i mowa.wav -ar 48000 -ac 2 mowa-48k.wav`).

## Inne modele TTS w llama-tts

Narzędzie jest ogólne: przyjmuje każdy model TTS obsługiwany przez libmtmd, np. Pocket TTS (wymaga próbki
głosu i konwersji wag do GGUF skryptem `convert_hf_to_gguf.py` z katalogu źródeł llama.cpp).
Na serwerze zainstalowany jest wyłącznie Qwen3-TTS; zmiana modelu: `-m model.gguf -mm projektor.gguf`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-tts` · danaco-id-1311 · plik `references/languages-and-voice-cloning.md`
