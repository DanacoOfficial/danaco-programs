---
name: llama-tts
description: "Zamienia tekst na mowę modelem Qwen3-TTS 1.7B przez llama.cpp na CPU, w 10 językach (angielski, niemiecki, francuski, hiszpański, włoski, portugalski, rosyjski, chiński, japoński, koreański) z klonowaniem głosu z krótkiej próbki WAV lub MP3; wynik WAV 24 kHz mono. Używaj, gdy zlecenie wymaga lektora w jednym z tych języków bez Pythona i dużych środowisk, ręcznego klonu głosu z próbki albo szybkiej zapowiedzi do wideo, także gdy użytkownik nie wymienia llama.cpp. Polski lektor to lektor-audio8, python-lektor-voxcpm lub piper, a transkrypcję mowy robi parakeet."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/llama-tts), CPU, bez sieci i bez okna; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1311
  program: llama-tts
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "llama.cpp 0.5.0-dev (build 308883b)"
---

# llama-tts — synteza mowy Qwen3-TTS przez llama.cpp

`llama-tts` to narzędzie z pakietu llama.cpp, które zamienia tekst na mowę dowolnym modelem TTS w formacie
GGUF z projektorem dźwięku. Na serwerze leży model Qwen3-TTS 12Hz 1.7B Base (Q8_0) i jego projektor w
`modele/lektor/qwen3-tts-12hz-1.7b-gguf/`; nakładka `bin/llama-tts` wskazuje je domyślnie przez
zmienne `LLAMA_ARG_MODEL` i `LLAMA_ARG_MMPROJ`, więc wystarczy podać tekst, język i plik wyjściowy.
Opcje `-m` i `-mm` w wywołaniu mają pierwszeństwo przed nakładką.

| Element | Wartość (sprawdzone 12.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/llama-tts` → `kod/llama-cpp/program/src/build/bin/llama-tts` |
| model | `Qwen3-TTS-12Hz-1.7B-Base-Q8_0.gguf` (1,8 GB) + `mmproj-Qwen3-TTS-12Hz-1.7B-Base-Q8_0.gguf` (0,45 GB) |
| języki `--tts-lang` | `en` (domyślny), `de`, `fr`, `es`, `it`, `pt`, `ru`, `zh`, `ja`, `ko`; `pl` → błąd `unknown language` |
| wyjście | WAV 24 kHz, mono, 16 bitów |
| tempo (4 wątki) | zdanie 2,5 s mowy w 3,5 s razem z wczytaniem modelu; ok. 16 klatek/s generowania |

## Kiedy `llama-tts`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| lektor po polsku | `lektor-audio8`, `python-lektor-voxcpm` albo `piper` (szybki, mniej naturalny) |
| lektor w en, de, fr, es, it, pt, ru, zh, ja, ko bez Pythona | `llama-tts` |
| klon głosu z próbki w jednym z tych języków | `llama-tts --tts-speaker-file` |
| długa narracja i audiobook | `python-lektor-voxcpm` (kontrola intonacji) |
| spisanie albo sprawdzenie, co mówi nagranie | `parakeet` |

## Podstawowe wywołanie

```bash
llama-tts -p "Welcome to Danaco." --tts-lang en -t 4 -o powitanie.wav
llama-tts -p "Guten Tag." --tts-lang de --tts-speaker-file probka.wav -t 4 -o tag.wav
```

- `-p` to tekst, `-o` plik wynikowy (domyślnie `output.wav` w bieżącym katalogu), `--tts-lang` język.
- `-t 4` ogranicza wątki; domyślnie program bierze wszystkie wątki serwera, a do mowy wystarczą cztery.
- `-n LICZBA` ogranicza liczbę klatek (jedna klatka to ok. 80 ms mowy); bez niego generowanie kończy się samo,
  gdy model uzna tekst za wypowiedziany.
- `--tts-speaker-file` wskazuje próbkę głosu (WAV albo MP3, kilka sekund czystej mowy w tym samym języku co
  tekst); model naśladuje barwę i tempo.
- `-s LICZBA` ustala ziarno losowania, `--temp` temperaturę (domyślnie 0,8): niższa daje spokojniejszą mowę,
  wyższa bardziej zmienną. Bez `-s` każde wywołanie daje nieco inną realizację.

Szczegóły o językach, klonowaniu głosu i jakości mowy: `references/languages-and-voice-cloning.md`.

## Przepisy

### Zdanie po angielsku do WAV

```bash przepis
llama-tts -p "Hello world, this is a test." --tts-lang en -n 60 -t 4 -o mowa.wav > log.txt 2>&1
python3 -c "
import wave
w = wave.open('mowa.wav')
print('hz', w.getframerate(), 'kanaly', w.getnchannels(), 'dluzsze-niz-1s', w.getnframes() > w.getframerate())"
# oczekiwane: hz 24000 kanaly 1 dluzsze-niz-1s True
# opcja-spoza-pomocy: --tts-lang — opcja tego narzędzia, opis w pliku tools/tts/README.md źródeł llama.cpp
```

Wynik zapisuje się dopiero na końcu generowania; w `log.txt` stoją czasy `prompt eval`, `generation` i `vocoder`.

### Klon głosu z próbki wytworzonej w poprzednim kroku

```bash przepis
llama-tts -p "Hello world, this is a test." --tts-lang en -n 60 -t 4 -s 7 -o probka.wav > /dev/null 2>&1
llama-tts -p "Good morning, welcome to our office." --tts-lang en --tts-speaker-file probka.wav -n 80 -t 4 -o klon.wav 2>&1 | grep -E 'generated|wrote'
# oczekiwane: WAV audio (24000 Hz)
# oczekiwane: wrote klon.wav
```

Próbka może pochodzić z dowolnego nagrania mowy; im czystsza i dłuższa (5–15 s), tym wierniejszy głos.
Skrót `-s 7` daje powtarzalną próbkę.

### Inny język: niemiecki

```bash przepis
llama-tts -p "Guten Tag, willkommen bei Danaco." --tts-lang de -n 60 -t 4 -o de.wav 2>&1 | grep -E 'generated|speed'
# oczekiwane: generated
```

### Polski nie jest obsługiwany: komunikat o nieznanym języku

```bash przepis
(llama-tts -p "Dzien dobry" --tts-lang pl -n 10 -t 4 -o pl.wav 2>&1 || true) | grep -c "unknown language 'pl'"
# oczekiwane: 1
```

Dla polskiego użyj innego lektora z tabeli wyżej; model Qwen3-TTS nie ma języka `pl`, a podanie angielskiego
tekstu polskimi literami daje zniekształconą wymowę.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unknown language 'pl'` | model nie zna polskiego | `lektor-audio8`, `python-lektor-voxcpm`, `piper` |
| serwer zwalnia w czasie syntezy | brak `-t`, program używa wszystkich wątków | `-t 4` i `nice -n 10` |
| mowa ucięta w połowie zdania | `-n` zbyt małe | zwiększ `-n` (jedna klatka ≈ 80 ms) albo pomiń opcję |
| mowa trwa bez końca | bardzo długi tekst bez `-n` | dziel tekst na zdania, każde osobno |
| inny głos przy każdym wywołaniu | losowe ziarno | `-s LICZBA`, a głos stały daje `--tts-speaker-file` |
| `audio input is in experimental stage` | ostrzeżenie projektora dźwięku llama.cpp | do zignorowania, wynik jest poprawny |
| `-hf` próbuje pobierać model | model z Hugging Face zamiast lokalnego | zostań przy domyślnym modelu z nakładki |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/languages-and-voice-cloning.md](references/languages-and-voice-cloning.md) | gdy dobierasz język, próbkę głosu, parametry losowania albo składasz z syntezy dłuższy materiał |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-tts` · danaco-id-1311 · plik `SKILL.md`
