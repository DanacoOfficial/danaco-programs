---
name: python-mowa
description: "Python 3.13 ze środowiskiem rozpoznawania mowy: faster-whisper 1.2.1 (CTranslate2 4.8.2) z dwoma modelami Whisper na dysku — szybkim small i dokładnym large-v3-turbo — znaczniki czasu i pewność każdego słowa, filtr ciszy VAD, podpowiedź słownictwa, tłumaczenie mowy na angielski, odczyt audio i wideo przez PyAV bez ffmpeg oraz konwertery ct2-*-converter modeli do formatu CTranslate2; skrypt paczki daje tekst, SRT i listę niepewnych słów. Używaj zawsze, gdy pada: transkrypcja we własnym skrypcie Pythona, przepisz nagranie i zaznacz niepewne słowa, napisy SRT bez diaryzacji, porównaj nastawy Whispera, przekonwertuj model Transformers do CTranslate2. Gotowe napisy z podziałem na mówców i wyrównaniem słów daje whisperx, szybką transkrypcję ONNX parakeet, poprawki napisów srt."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0527
  program: python-mowa
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "faster-whisper 1.2.1, ctranslate2 4.8.2"
---

# python-mowa

Interpreter Pythona ze środowiskiem `mowa`: niższy poziom niż `whisperx` (ten sam silnik bez diaryzacji
i wyrównania fonemowego), za to z pełną kontrolą parametrów, przetwarzaniem tablic numpy bez plików
pośrednich i ok. dwa razy szybszy, gdy wystarcza sam tekst ze znacznikami słów.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-mowa` → `/danaco-nexus/danaco-programs/dzwiek/mowa/srodowisko/bin/python` (Python 3.13.15) |
| pakiety | `faster-whisper` 1.2.1, `ctranslate2` 4.8.2, `av` (PyAV) 18.1.0, `onnxruntime` (VAD Silero), `torch` 2.14.0+cpu, `transformers` 5.17.0 |
| model szybki | `/danaco-nexus/danaco-programs/modele/mowa` (small, 464 MB, CTranslate2 int8) |
| model dokładny | `/danaco-nexus/danaco-programs/modele/whisper-large-v3-turbo` (1,6 GB) |
| konwertery | `ct2-transformers-converter`, `ct2-marian-converter`, `ct2-opus-mt-converter`, `ct2-opennmt-py-converter`, `ct2-openai-gpt2-converter`, `ct2-fairseq-converter`, `ct2-opennmt-tf-converter` |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| napisy z podziałem na mówców, wyrównanie słów, gotowe CLI | `whisperx` |
| bardzo szybka transkrypcja na CPU (25 języków UE) | `parakeet` |
| łączenie, przesuwanie i kontrola napisów SRT | `srt` |
| odszumienie albo oddzielenie mowy przed transkrypcją | `deep-filter`, `demucs` |
| tłumaczenie tekstu na inny język niż angielski | `madlad` (polski i angielski także `translateLocally`) |

## Opcje `transcribe()`

| Parametr | Działanie |
|---|---|
| `language="pl"` | wymusza język; pomija autodetekcję i jej pomyłki na krótkich nagraniach |
| `beam_size` | domyślnie 5; w pomiarach 1 dawało ten sam albo lepszy WER szybciej |
| `word_timestamps=True` | czas i `probability` każdego słowa — niska pewność wskazuje miejsca do sprawdzenia |
| `vad_filter=True` | pomija ciszę (Silero); przydatne przy przerwach i muzyce, przy ciągłej mowie bez zysku |
| `initial_prompt` | podpowiedź pisowni nazw własnych i terminów |
| `task="translate"` | tłumaczenie wyłącznie na angielski |
| `condition_on_previous_text=False` | przy pętlach i halucynacjach w długich nagraniach |
| `compute_type` (w `WhisperModel`) | `int8` na CPU (szybciej o ok. 35% od `float32`, ten sam tekst) |

## Przepisy

### Środowisko i modele

```bash przepis
python-mowa -c "import faster_whisper, ctranslate2, av; print('faster-whisper', faster_whisper.__version__, 'ct2', ctranslate2.__version__, 'av', av.__version__)"
test -f /danaco-nexus/danaco-programs/modele/mowa/model.bin && test -f /danaco-nexus/danaco-programs/modele/whisper-large-v3-turbo/model.bin && echo modele-gotowe
# oczekiwane: faster-whisper 1.2.1 ct2 4.8.2 av 18.1.0
# oczekiwane: modele-gotowe
```

### Transkrypcja z napisami SRT i listą niepewnych słów

Nagranie próbne robi lektor Piper z `python-lektor-lekkie`.

```bash przepis
# limit: 300
# opcja-spoza-pomocy: --srt — pomoc skryptu scripts/transkrybuj.py (argparse)
python-lektor-lekkie -c "
import wave; from piper import PiperVoice
v = PiperVoice.load('/danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx')
w = wave.open('mowa.wav', 'wb'); v.synthesize_wav('Dzień dobry, tu biuro obsługi klienta.', w); w.close()" 2>/dev/null
python-mowa "$SKILL_DIR/scripts/transkrybuj.py" mowa.wav --srt mowa.srt
head -n 2 mowa.srt | tail -n 1
# oczekiwane: Dzień dobry, tu biuro obsługi klienta.
# oczekiwane: jezyk=pl
# oczekiwane: 00:00:00,000 -->
```

`--model dokladny` przełącza na large-v3-turbo, `--vad` włącza filtr ciszy, `--prompt` podaje słownictwo,
`--prog` ustala próg pewności. Pomiar 10.10.2026 (obciążenie serwera ok. 70, 4 wątki): small 3,2 s,
turbo 10 s na zdanie 3,9 s; zdanie „W czym mogę pomóc?” oba modele zapisały jako „Czy mogę pomóc?” — dlatego
kontrola z wzorcem.

### Konwersja modelu Transformers do CTranslate2

```bash przepis
# limit: 300
python-mowa -c "
from tokenizers import Tokenizer, models, pre_tokenizers
from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast
t = Tokenizer(models.WordLevel({f't{i}': i for i in range(100)}, unk_token='t0')); t.pre_tokenizer = pre_tokenizers.Whitespace()
PreTrainedTokenizerFast(tokenizer_object=t, unk_token='t0', eos_token='t1', bos_token='t1').save_pretrained('maly')
GPT2LMHeadModel(GPT2Config(n_layer=2, n_head=2, n_embd=32, vocab_size=100, n_positions=64)).save_pretrained('maly')" 2>/dev/null
ct2-transformers-converter --model maly --output_dir maly-ct2 --quantization int8 > /dev/null 2>&1
ls maly-ct2
# oczekiwane: model.bin
# oczekiwane: vocabulary.json
```

Model źródłowy musi mieć tokenizer (bez niego `Vocabulary has size 1 but the model expected …`). Konwertery
czytają modele z dysku; serwer ma `HF_HUB_OFFLINE=1`, więc identyfikator z Hugging Face zadziała tylko po
pobraniu modelu do katalogu.

### Porównanie nastaw z wzorcem tekstu

```bash przepis-bez-uruchomienia
# powód: dziewięć przebiegów modelu na nagraniu klienta; przy obciążonym serwerze trwa kilka minut
WZORZEC=tekst.txt python-mowa "$SKILL_DIR/scripts/porownaj_nastawy.py" /danaco-nexus/danaco-programs/modele/whisper-large-v3-turbo nagranie1.wav nagranie2.wav
```

Pomiar 02.10.2026 (tekst 94 słów, ok. 41 s, 8 wątków, wolny serwer):

| Model | Nastawy | lektor czysty: czas / WER | lektor z szumem: czas / WER |
|---|---|---|---|
| small | beam 1 | 4,4 s / 7,4% | 2,7 s / 6,4% |
| small | beam 5 | 4,6 s / 9,6% | 3,9 s / 6,4% |
| large-v3-turbo | beam 1 | 7,3 s / 6,4% | 5,9 s / 4,3% |
| large-v3-turbo | beam 5 | 8,4 s / 6,4% | 6,4 s / 4,3% |

Do produkcji (napisy, protokół) — turbo; do przeglądu wielu godzin i szukania słów kluczowych — small.

## Tablica numpy i PyAV

`transcribe()` przyjmuje tablicę numpy, ale nie sprawdza częstotliwości: dane 22 050 Hz podane wprost dały
wyraźnie gorszy tekst bez żadnego błędu. Zawsze resampluj do 16 kHz mono float32:

```python
import av, numpy as np
with av.open('nagranie.mp4') as c:
    r = av.AudioResampler(format='s16', layout='mono', rate=16000)
    ramki = [f.to_ndarray() for ramka in c.decode(audio=0) for f in r.resample(ramka)]
audio = np.concatenate(ramki, axis=1).flatten().astype(np.float32) / 32768.0
segmenty, info = model.transcribe(audio, language='pl')
```

Plik (WAV, MKA, MP4) można podać bezpośrednio — faster-whisper dekoduje go sam.

## Pułapki

- Small myli trudne słowa po polsku („Zażółć” jako „Mając”); do jakości bierz turbo.
- `task="translate"` tłumaczy tylko na angielski i dziedziczy błędy transkrypcji.
- Niska `probability` to sygnał do sprawdzenia, nie wyrok — przy krytycznym materiale porównaj wynik obu modeli.
- `BatchedInferencePipeline` przyspiesza dopiero nagrania liczone w minutach.
- Przy obciążonym serwerze ogranicz `cpu_threads` (skrypt: `--watki`), inaczej procesy dławią się nawzajem.

## Aliasy

Polecenia pakietu `ctranslate2` w tym środowisku: `ct2-transformers-converter`, `ct2-marian-converter`,
`ct2-opus-mt-converter`, `ct2-opennmt-py-converter`, `ct2-openai-gpt2-converter`, `ct2-fairseq-converter`,
`ct2-opennmt-tf-converter` (każde ma `--help`; transformers sprawdzony konwersją, fairseq i opennmt-tf wymagają
pakietów źródłowych, których w środowisku nie ma).

## Pliki paczki

- `scripts/transkrybuj.py` — transkrypcja z `--model szybki|dokladny|KATALOG`, `--jezyk`, `--beam`, `--vad`, `--prompt`, `--srt`, `--prog`, `--watki`; wypisuje tekst, czas i niepewne słowa.
- `scripts/porownaj_nastawy.py` — czas i WER względem pliku `WZORZEC` dla beam 1, beam 5 i beam 5 z VAD; sięgnij przed dużą serią nagrań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-mowa` · danaco-id-0527 · plik `SKILL.md`
