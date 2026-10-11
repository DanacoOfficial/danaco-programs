---
name: kokoro
description: "Kokoro 0.9.4 (model 82M, CPU, offline): szybki lektor do WAV 24 kHz po angielsku (USA i UK), hiszpańsku, francusku, włosku, portugalsku, hindi, japońsku i chińsku, 54 gotowe głosy, BEZ polskiego. Polecenie kokoro (głos, język, tempo, tekst z pliku) i API Pythona KPipeline: akapity z pauzami, napisy SRT z czasów słów, mieszanie głosów w barwę marki, poprawa wymowy nazw zapisem fonemów IPA przy słowie, przegląd wymowy bez syntezy, dialog kilku głosów, wsad w jednym procesie. Używaj zawsze, gdy potrzebny jest lektor albo voice-over po angielsku lub w innym obsługiwanym języku, napisy zsynchronizowane z lektorem, próbki głosu do wyboru albo wymowa nazwy firmy po angielsku. Lektor po polsku: piper, python-lektor-lekkie, python-lektor-voxcpm, python-lektor-chatterbox."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0502
  program: kokoro
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "0.9.4"
---

# kokoro

Kokoro to mały model syntezy mowy: tekst → fonemy (misaki, dla języków innych niż angielski przez
espeak-ng) → dźwięk 24 kHz mono. Po angielsku brzmi naturalnie i liczy kilka razy szybciej niż czas
rzeczywisty na CPU. Polskiego nie ma: polski tekst przeczyta z angielską wymową — takiego wyniku
nie oddawaj.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kokoro` → `bin/kokoro` → `dzwiek/glos/srodowisko/bin/kokoro` |
| Python z biblioteką | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (w paczce: `PY`) |
| wersja | kokoro 0.9.4 |
| model i głosy | `modele/lektor/kokoro-82m` (`kokoro-v1_0.pth`, 54 pliki `voices/*.pt`), w pamięci HF jako `hexgrad/Kokoro-82M`, offline |
| wynik | WAV 24 kHz mono; ok. 2,5 słowa na sekundę przy tempie 1,0 |
| pamięć | ok. 1,3 GB na proces — wiele tekstów w jednym procesie (`scripts/lektor.py`), nie równoległe polecenia |

Kiedy co innego: lektor po polsku — `piper` (najszybszy), `python-lektor-lekkie`; polski wysokiej
jakości i ekspresja — `python-lektor-voxcpm`, `python-lektor-chatterbox` (klon głosu za zgodą);
zmiana barwy nagrania — `python-glos-konwersja`; transkrypcja — `whisperx`.

## Polecenie

```
kokoro -m GŁOS [-l JĘZYK] (-t TEKST | -i PLIK | stdin) -o WYJŚCIE.wav [-s TEMPO]
```

Głos: pierwsza litera to język (`a` USA, `b` UK, `e` es, `f` fr, `h` hi, `i` it, `j` ja, `p` pt-BR,
`z` zh), druga — płeć (`f`, `m`). Na start `af_heart`, `am_michael`, `bf_emma`, `bm_george`. Pełna
lista i dobór: `references/glosy-i-jezyki.md`.

## Przepisy

### Zdanie po angielsku z polecenia

```bash przepis
# limit: 240
OMP_NUM_THREADS=8 kokoro -m af_heart -t 'Welcome to our studio. We design fast websites.' -o lektor.wav 2> log.txt
python3 -c "import wave; w = wave.open('lektor.wav'); print(w.getframerate(), 'Hz', w.getnchannels(), 'kanał', round(w.getnframes() / w.getframerate(), 1) > 2)"
# oczekiwane: 24000 Hz 1 kanał True
```

Pojedyncze polecenie trwa kilka sekund, głównie na import torch i wczytanie modelu. Ostrzeżenia
`weight_norm is deprecated` i `Defaulting repo_id` na stderr są nieszkodliwe.

### Akapity z pauzami i napisy SRT w jednym procesie

```bash przepis
# limit: 300
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
printf 'Welcome to Danaco. We design fast websites and clear brands.\n\nCall us today and get a free project review.\n' > skrypt.txt
OMP_NUM_THREADS=8 "$PY" "$SKILL_DIR/scripts/lektor.py" skrypt.txt lektor.wav --srt lektor.srt 2> log.txt
head -3 lektor.srt
# oczekiwane: zapisano lektor.wav
# oczekiwane: akapity 2
# oczekiwane: 00:00:00
# oczekiwane: Welcome to Danaco
```

Skrypt dzieli tekst po pustych wierszach, wstawia pauzę (`--pauza`, domyślnie 0,4 s) i z czasów słów
buduje napisy po najwyżej `--slow` słów. Model wczytuje się raz — wiele akapitów i komunikatów rób
w jednym wywołaniu, nie pętlą po `kokoro`.

### Przegląd wymowy bez syntezy

```bash przepis
# limit: 240
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
printf 'Our PostgreSQL cluster ships SKU X9-42 to Łódź.\n' > nazwy.txt
"$PY" "$SKILL_DIR/scripts/przeglad-wymowy.py" nazwy.txt --podejrzane 2> log.txt
# oczekiwane: SKU
# oczekiwane: X9-42
# oczekiwane: Łódź
# oczekiwane: słów: 3
```

Sam G2P (bez modelu dźwięku) działa w ułamku sekundy. Skróty są literowane, kody czytane jako liczby,
polskie nazwy zniekształcone — popraw je w tekście: słowo w nawiasie kwadratowym, a zaraz za nim fonemy IPA
między ukośnikami w nawiasie okrągłym (przepis niżej), albo zapisz słownie, zanim nagrasz całość.

### Poprawa wymowy nazwy

```bash przepis
# limit: 240
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
printf 'Welcome to [Danaco]%s.\n' '(/dənˈɑːkoʊ/)' > nazwa.txt
"$PY" "$SKILL_DIR/scripts/przeglad-wymowy.py" nazwa.txt 2> log.txt
# oczekiwane: dənˈɑːkoʊ
```

### Polski tekst: czego się spodziewać

```bash przepis-bez-uruchomienia
# powód: wynik trzeba ocenić słuchem — model nie zgłasza błędu, tylko czyta po angielsku
kokoro -m af_heart -t 'Dzień dobry, zapraszamy do naszego studia.' -o pl.wav
```

Plik powstaje (ok. 3,6 s), ale wymowa jest angielska i niezrozumiała. Polski lektor: `piper` albo
`python-lektor-*`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polski tekst niezrozumiały | brak polskiego w modelu | `piper`, `python-lektor-*` |
| głos „po angielsku” w innym języku | `-l` niezgodny z prefiksem głosu | `-l` = pierwsza litera głosu |
| głosy `bf_`/`bm_` brzmią amerykańsko | potok `lang_code='a'` w API | osobny `KPipeline(lang_code='b')` |
| nazwa, skrót, kod źle czytane | domyślna fonemizacja | `scripts/przeglad-wymowy.py`, fonemy IPA przy słowie, zapis słowny |
| `LocalEntryNotFoundError` | inny `HF_HOME` albo brak trybu offline | `HF_HOME=/danaco-nexus/danaco-cache/models/huggingface`, `HF_HUB_OFFLINE=1` |
| 1,3 GB × N procesów | równoległe polecenia `kokoro` | jeden proces API (`scripts/lektor.py`) |
| lektor i film rozjeżdżają się | 24 kHz mono vs 48 kHz | `ffmpeg -ar 48000 -ac 2`, tempo `-s` zamiast rozciągania |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/lektor.py` | nagranie z pliku tekstowego: akapity z pauzami, głos, tempo, napisy SRT |
| `scripts/przeglad-wymowy.py` | przed nagraniem: jak model przeczyta nazwy, skróty i liczby (`--podejrzane`) |
| `references/glosy-i-jezyki.md` | wybór głosu i języka: 54 głosy, dobór do zastosowania, jakość nieangielskich |
| `references/api-kpipeline.md` | kod Pythona: mieszanie głosów, dialog, wsad, wersje A/B, znaczniki czasu |
| `references/publikacja-i-kontrola.md` | głośność, formaty, lektor pod film, kontrola whisperx, planowanie długości, pisanie tekstu pod lektora |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kokoro` · danaco-id-0502 · plik `SKILL.md`
