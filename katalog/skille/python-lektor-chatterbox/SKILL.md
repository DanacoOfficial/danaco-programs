---
name: python-lektor-chatterbox
description: "Lektor po polsku i w 22 innych językach modelem Chatterbox Multilingual (chatterbox-tts 0.1.7) na CPU: klon głosu z kilkusekundowej próbki, sterowanie ekspresją (exaggeration), wiernością (cfg_weight) i temperaturą, wynik 24 kHz mono ze znakiem wodnym Perth; skrypt paczki wczytuje model raz i czyta wiele akapitów z pliku. Używaj zawsze, gdy pada: lektor po polsku z emocją, zapowiedź reklamowa bardziej ekspresyjnie, przeczytaj tekst głosem z tej próbki (za zgodą), finalne nagranie lektorskie, ten sam głos w kilku językach, sprawdź, czy nagranie jest syntetyczne. Szybki szkic daje piper albo python-lektor-lekkie, lżejsze lektory z klonem lektor-audio8 i lektor-moss-nano, zmianę barwy gotowego nagrania python-glos-konwersja."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka ustawia PKUSEG_HOME); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0522
  program: python-lektor-chatterbox
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "chatterbox-tts 0.1.7"
---

# python-lektor-chatterbox

Środowisko Pythona z modelem Chatterbox Multilingual: model tokenów mowy T3, dekoder S3Gen i koder głosu.
Klonuje barwę z kilkusekundowej próbki bez trenowania, ma parametr ekspresji i działa lokalnie na CPU.
Każde nagranie dostaje niesłyszalny znak wodny Perth. Głos osoby trzeciej klonujesz wyłącznie za jej zgodą.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-lektor-chatterbox` → nakładka → `/danaco-nexus/danaco-programs/dzwiek/lektor/chatterbox/srodowisko/bin/python` (Python 3.11) |
| pakiety | `chatterbox-tts` 0.1.7, `perth` (znak wodny), `spacy_pkuseg`, `num2words`, torch CPU |
| modele | `/danaco-nexus/danaco-programs/modele/lektor/chatterbox` (13 GB; `conds.pt` to głos domyślny) |
| nakładka | ustawia `PKUSEG_HOME=/danaco-nexus/danaco-cache/models/pkuseg` — bez tego `spacy_pkuseg` pisze do zamkniętego `~/.pkuseg` i kończy się `PermissionError` |
| języki | `ar da de el en es fi fr he hi it ja ko ms nl no pl pt ru sv sw tr zh` |
| wynik | WAV 24 kHz mono, ok. −19 dB średnio |

## Kiedy co innego

| Zadanie | Program |
|---|---|
| szybki szkic, komunikaty systemowe (ułamek sekundy na zdanie) | `piper`, `python-lektor-lekkie` |
| lektor z klonem, lżejszy i szybszy na CPU | `lektor-audio8`, `lektor-moss-nano` |
| głos opisany słowami, bez próbki | `python-lektor-voxcpm`, `lektor-omnivoice` |
| czeski, słowacki, ukraiński i inne języki spoza listy | `lektor-omnivoice`, `espeak-ng` |
| zmiana barwy gotowego nagrania | `python-glos-konwersja` |
| usta awatara zsynchronizowane z nagraniem | `python-awatar-musetalk` |
| kontrola treści nagrania | `whisperx` |

## API

```python
from chatterbox import ChatterboxMultilingualTTS
m = ChatterboxMultilingualTTS.from_local('/danaco-nexus/danaco-programs/modele/lektor/chatterbox', 'cpu')
m.prepare_conditionals('probka.wav', exaggeration=0.5)   # próbka raz na wiele zdań
wav = m.generate(tekst, language_id='pl', exaggeration=0.5, cfg_weight=0.5, temperature=0.8)   # tensor [1, N], m.sr = 24000
```

| Parametr | Znaczenie |
|---|---|
| `language_id` | wymagany; spoza listy → `ValueError: Unsupported language_id` |
| `audio_prompt_path` / `prepare_conditionals` | próbka głosu (5–15 s czystej mowy); bez niej głos domyślny |
| `exaggeration` | ekspresja: 0,3 spokojnie, 0,5 domyślnie, 0,7–0,8 wyraziście |
| `cfg_weight` | trzymanie się tekstu i próbki; wyżej = wierniej, wolniej |
| `temperature`, `top_p`, `min_p`, `repetition_penalty` | próbkowanie; niższa temperatura = stabilniej |

Ładuj zawsze `from_local` — `from_pretrained` sięga do Hugging Face.

## Przepisy

### Środowisko, dane pkuseg i lista języków

```bash przepis
python-lektor-chatterbox -c "import importlib.metadata as m; print('chatterbox-tts', m.version('chatterbox-tts'))"
test -s "${PKUSEG_HOME:-/danaco-nexus/danaco-cache/models/pkuseg}/spacy_ontonotes.zip" && echo pkuseg-gotowy
python-lektor-chatterbox -c "from chatterbox.mtl_tts import SUPPORTED_LANGUAGES as L; print('pl' in L, len(L))" 2>/dev/null
# oczekiwane: chatterbox-tts 0.1.7
# oczekiwane: pkuseg-gotowy
# oczekiwane: True 23
```

### Lektor z pliku tekstu, znak wodny i format

`scripts/lektor.py` wczytuje model raz, czyta każdy niepusty wiersz pliku jako fragment i łączy fragmenty ciszą.

```bash przepis
# limit: 900
# opcja-spoza-pomocy: --tekst — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --jezyk — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --plik — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --probka — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --ekspresja — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --cfg — pomoc skryptu scripts/lektor.py (argparse)
printf 'Dzień dobry, witamy w sklepie. Zapraszamy do zakupów.\n' > tekst.txt
OMP_NUM_THREADS=4 python-lektor-chatterbox "$SKILL_DIR/scripts/lektor.py" lektor.wav --plik tekst.txt --ekspresja 0.6 2>/dev/null
echo "czestotliwosc=$(soxi -r lektor.wav) kanaly=$(soxi -c lektor.wav)"
sox -n -r 24000 ton.wav synth 1 sine 300
python-lektor-chatterbox "$SKILL_DIR/scripts/znak-wodny.py" lektor.wav ton.wav 2>/dev/null
# oczekiwane: generacja:
# oczekiwane: czestotliwosc=24000 kanaly=1
# oczekiwane: lektor.wav 1.0
# oczekiwane: ton.wav 0.0
```

Pomiar 10.10.2026 przy obciążeniu serwera ok. 40–70 i 4 wątkach: model 12 s, zdanie 2,9 s audio w 36 s.
Przy spokojnym serwerze RTF ok. 5.

### Nieobsługiwany język

```bash przepis
k=0; python-lektor-chatterbox "$SKILL_DIR/scripts/lektor.py" x.wav --tekst "Dobrý den." --jezyk cs 2> blad.txt || k=$?
echo "kod=$k"; cat blad.txt
# oczekiwane: kod=1
# oczekiwane: Nieobsługiwany język cs
```

Skrypt sprawdza język przed wczytaniem modelu, więc błąd przychodzi od razu.

### Klon głosu z próbki

```bash przepis-bez-uruchomienia
# powód: wymaga próbki głosu osoby, która zgodziła się na klon
# opcja-spoza-pomocy: --tekst — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --jezyk — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --plik — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --probka — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --ekspresja — pomoc skryptu scripts/lektor.py (argparse)
# opcja-spoza-pomocy: --cfg — pomoc skryptu scripts/lektor.py (argparse)
OMP_NUM_THREADS=8 timeout 900 python-lektor-chatterbox "$SKILL_DIR/scripts/lektor.py" klon.wav \
  --plik tekst.txt --probka probka.wav --ekspresja 0.5 --cfg 0.5
```

Próba 29.09.2026 z próbką syntetyczną: „Zamówienie numer sto dwadzieścia trzy zostało wysłane.” przy `exaggeration`
0,3 i 0,8 — 5,6 s i 5,2 s audio w ok. 20 s każde, treść rozpoznana poprawnie przez `whisperx`.

## Procedura dla zlecenia

1. Tekst: liczby i kwoty słownie, skróty rozwinięte (`references/przygotowanie-i-publikacja.md`).
2. Próbka (za zgodą): 5–15 s czystej mowy, jeden kanał, bez muzyki i pogłosu.
3. Sprawdź `cat /proc/loadavg`; jeden proces naraz, `timeout`, krótkie zdania łącz w dłuższe fragmenty.
4. Synteza `scripts/lektor.py` z dobranym `--ekspresja`; dla trudnego tekstu `--cfg 0.7 --temperatura 0.6`.
5. Kontrola: `soxi`, transkrypcja `whisperx --no_align`, odsłuch, znak wodny na pliku końcowym.
6. Głośność i format docelowy (`ffmpeg-normalize`, Opus, MP3).

## Pułapki

- Bardzo krótki fragment (samo „Dzień dobry.”) na obciążonym serwerze generuje się minutami — łącz go z kolejnym zdaniem.
- Wczytanie modelu kosztuje 10–130 s — przetwarzaj wiele zdań w jednym procesie.
- Zapisany WAV nie ma rozszerzonego nagłówka fmt (`soxi` ostrzega); przy problemach w innych narzędziach przekoduj do `pcm_s16le`.
- Pasek postępu `Sampling` zalewa stderr — w skryptach przekieruj go.
- Silna kompresja i obróbka mogą osłabić znak wodny — sprawdzaj go na pliku końcowym.

## Pliki paczki

- `scripts/lektor.py` — synteza z `--tekst` albo `--plik`, opcjonalna `--probka`, `--jezyk`, `--ekspresja`, `--cfg`, `--temperatura`, `--pauza`; wypisuje czasy i RTF.
- `scripts/znak-wodny.py` — wartość detektora znaku wodnego Perth dla podanych plików (1.0 — nagranie z Chatterbox).
- `references/przygotowanie-i-publikacja.md` — sięgnij przy liczbach i skrótach w tekście, przygotowaniu próbki z nagrania, kontroli treści, głośności i formatach oraz przy planowaniu czasu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-chatterbox` · danaco-id-0522 · plik `SKILL.md`
