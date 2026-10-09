---
name: lekkie
description: Szybka, lekka synteza mowy (TTS) na CPU przez modele ONNX — środowisko `python-lektor-lekkie` z biblioteką Supertonic 3 (31 języków, w tym polski) i sherpa-onnx. Sięgaj po ten skill, gdy potrzebny jest szkic/próbka lektora znacznie szybciej niż w czasie rzeczywistym (potwierdzony współczynnik RTF ok. 0,13 — 8× szybciej niż długość nagrania), np. do szybkiej iteracji nad tekstem przed finalnym nagraniem droższym silnikiem (`chatterbox`/`python-lektor-f5`/`moss-tts`), do podglądu tempa/brzmienia, albo gdy jakość „szkicowa" (nie studyjna) wystarcza. NIE do finalnego, wysokiej jakości nagrania lektorskiego z klonem głosu z próbki — do tego wolniejsze, ale dokładniejsze silniki tej samej rodziny lektorskiej serwera.
---

# lekkie — szybka synteza mowy ONNX (Supertonic 3 / sherpa-onnx)

## Do czego służy i mocne strony

Środowisko `python-lektor-lekkie` grupuje najszybsze silniki syntezy mowy na serwerze — modele ONNX
zoptymalizowane pod kątem prędkości na CPU, nie pod kątem maksymalnej jakości/klonu głosu. Główny,
przetestowany tu silnik to **Supertonic 3** (31 języków w tym polski, 10 wbudowanych głosów, bez
potrzeby próbki głosu do klonowania).

Mocne strony:
- **Bardzo wysoki współczynnik szybkości (RTF)** — zmierzone przed przeprowadzką serwera, nieponowione
  w tej weryfikacji: **RTF ≈ 0,13**
  (0,44 s generowania dla 3,51 s wynikowego audio) — ok. **8 razy szybciej niż czas rzeczywisty** na
  CPU, bez GPU. To zdecydowanie najszybszy silnik lektorski na serwerze spośród testowanych w tej
  partii (dla porównania: `chatterbox`/`f5`/`moss-tts` w innych skillach tej rodziny są rzędu
  wielokrotności czasu rzeczywistego, nie ułamka).
- **10 gotowych głosów bez próbki** (F1–F5, M1–M5) — nie trzeba nagrania referencyjnego jak przy
  klonowaniu głosu; szybki start.
- **31 języków w jednym modelu** (`supertonic-3`), w tym polski (`--lang pl`) — jeden model, nie
  osobny per język.
- **Sterowanie kompromisem jakość/prędkość** przez `total_steps` (mniej kroków = szybciej, gorsza
  jakość) i `speed` (tempo mowy).

## Kiedy NIE używać i czym zastąpić

- **Finalne nagranie lektorskie do publikacji/produktu** — jakość Supertonic to „szkic", nie poziom
  studyjny; do finalnego nagrania użyj `chatterbox` (klon głosu, sterowanie ekspresją) albo
  `python-lektor-f5` (dostrojony model polski) — wolniejsze, ale wyraźnie lepszej jakości.
- **Klonowanie konkretnego głosu z próbki nagrania** — Supertonic 3 ma tylko 10 stałych, wbudowanych
  głosów, nie przyjmuje próbki referencyjnej. Do klonu głosu: `chatterbox`/`python-lektor-f5`/
  `moss-tts` (`--reference`).
- **Bardzo długie nagrania (audiobook, wielogodzinne dialogi)** — mimo dużej szybkości, do bardzo
  długich, wielogłosowych nagrań lepszy jest `moss-tts` (projektowany pod długie narracje/dialogi
  wielu głosów).
- **Rozpoznawanie mowy (ASR)/wykrywanie aktywności głosowej (VAD)** — `sherpa-onnx` w tym samym
  środowisku obsługuje też te zadania (biblioteka wieloużytkowa), ale to inny przypadek użycia niż
  synteza — jeśli zadanie to transkrypcja, właściwym wyborem na tym serwerze jest `whisperx`.

## Uruchamianie na serwerze Nexusa

**Polecenie `python-lektor-lekkie` działa poprawnie w `/danaco-nexus/danaco-programs/bin`** (stan po naprawie
28.09 — skrypt-uruchamiacz `exec`, nie dowiązanie symboliczne; ten sam mechanizm co w innych
środowiskach domenowych, patrz skill `python-dzwiek`). Pełna, równoważna ścieżka interpretera:
```bash
/danaco-nexus/danaco-programs/dzwiek/lektor/lekkie/srodowisko/bin/python
```
Zweryfikowana wersja: Python 3.12.14. Pakiet `supertonic` w wersji **1.3.1** ma też własny, zainstalowany skrypt
CLI: `.../lektor/lekkie/srodowisko/bin/supertonic`.

**Model na dysku, ważna pułapka z pobieraniem**: pliki modelu `supertonic-3` (ok. 386 MB: pliki
ONNX enkodera/dekodera/wokodera + 10 stylów głosów) leżą już lokalnie w
`/danaco-nexus/danaco-programs/modele/lektor/supertonic-3/` (podkatalogi `onnx/`, `voice_styles/`). **CLI
`supertonic` (polecenia `list-voices`/`info`/`tts`) IGNORUJE ten katalog i domyślnie ściąga własną
kopię modelu do `~/.cache/supertonic3`** — potwierdzone testem: samo `supertonic list-voices` bez
wcześniejszego przygotowania pobrało 386 MB z HuggingFace do katalogu domowego użytkownika, mimo że
identyczny model już istniał w `/danaco-nexus/danaco-programs/modele`. **Na dysku zajętym w 91–92% zawsze używaj
zamiast tego API Pythona z jawnym `model_dir` i `auto_download=False`** (patrz przepis 1) — to
jedyny sprawdzony sposób, żeby uniknąć zdublowanego pobrania.

Praca CPU-only (ONNX Runtime), bez okna, w pełni offline **gdy używasz lokalnego `model_dir`**.

## Przegląd API istotnych w praktyce (moduł Python `supertonic`)

```python
from supertonic import TTS
tts = TTS(
    model='supertonic-3',                                         # albo 'supertonic' (tylko EN), 'supertonic-2' (5 jęz.)
    model_dir='/danaco-nexus/danaco-programs/modele/lektor/supertonic-3',        # ZAWSZE podawaj, żeby uniknąć pobrania
    auto_download=False,                                            # ZAWSZE False przy istniejącym modelu lokalnym
)
style = tts.get_voice_style('F1')   # jeden z: F1-F5 (żeńskie), M1-M5 (męskie)
wav, dur = tts.synthesize(
    text, voice_style=style,
    lang='pl',            # kod języka (patrz lista niżej) albo 'na' dla nieobsługiwanego
    total_steps=8,          # domyślnie 8; mniej = szybciej i gorsza jakość, więcej = wolniej i lepsza
    speed=1.05,              # mnożnik tempa mowy
)
```
- **`wav` ma kształt `(1, N_próbek)`, nie płaski wektor** — przetestowano: bezpośredni zapis
  `soundfile.write('plik.wav', wav, sr)` kończy się błędem `LibsndfileError: Format not recognised`
  (zapisany plik ma 0 bajtów). **Zawsze spłaszcz przed zapisem**:
  ```python
  import numpy as np
  wav = np.asarray(wav, dtype=np.float32).reshape(-1)
  sf.write('plik.wav', wav, int(tts.sample_rate))
  ```
- **`dur` to tablica NumPy jednoelementowa** (`array([3.51])`), nie zwykła liczba — użyj `float(dur[0])`
  przy formatowaniu/logowaniu.
- **Języki (`lang`, model `supertonic-3`)**: `en, ko, ja, ar, bg, cs, da, de, el, es, et, fi, fr, hi,
  hr, hu, id, it, lt, lv, nl, pl, pt, ro, ru, sk, sl, sv, tr, uk, vi`, lub `na` dla nieobsługiwanego
  — **polski (`pl`) jest wprost wspierany**, potwierdzone testem generującym poprawne, słyszalne
  polskie zdanie.
- **Głosy**: `F1`–`F5` (żeńskie), `M1`–`M5` (męskie) — stałe, bez klonowania z próbki.

## Przepisy krok po kroku

Przepisy 1–12 pochodzą z etapu przed przeprowadzką serwera (ścieżki zaktualizowane 28.09.2026); przepisy 13–15
sprawdzono 01.10.2026 na tym serwerze (potwierdzają przepis 1 – API z `model_dir` bez pobierania).

**1. Pierwsza synteza po polsku, bez pobierania (wzorcowy, bezpieczny sposób)**
```python
from supertonic import TTS
import soundfile as sf, numpy as np

tts = TTS(model='supertonic-3', model_dir='/danaco-nexus/danaco-programs/modele/lektor/supertonic-3', auto_download=False)
style = tts.get_voice_style('F1')
wav, dur = tts.synthesize('Witaj, to jest test syntezy mowy po polsku.', voice_style=style, lang='pl', total_steps=8)
wav = np.asarray(wav, dtype=np.float32).reshape(-1)
sf.write('supertonic_pl.wav', wav, int(tts.sample_rate))
```
Wynik próby: **zero pobierania sieciowego** (czas całkowitego wywołania Pythona: 0,7 s), plik WAV
307 244 B, `ffprobe`: `duration=3,48s`, `ffmpeg -af volumedetect`: `mean_volume: -26,2 dB`,
`max_volume: -9,6 dB` — realny, niemilczący sygnał mowy (nie cisza/błąd).

**2. Pomiar współczynnika szybkości (RTF) — ile realnie trwa generowanie**
```python
import time
t0 = time.time()
wav, dur = tts.synthesize(tekst, voice_style=style, lang='pl', total_steps=4, speed=1.2)
t1 = time.time()
print(f'RTF: {(t1-t0)/float(dur[0]):.3f}')
```
Wynik próby: `total_steps=4` (połowa domyślnej wartości), głos `M2`, `speed=1.2` → generowanie
0,44 s dla 3,51 s audio, **RTF = 0,126** — potwierdza, że nawet przy niższej liczbie kroków (szybciej,
nieco niższa jakość) generowanie jest rzędu ułamka sekundy dla kilkusekundowego zdania.

**3. Porównanie liczby kroków (`total_steps`) — kompromis jakość/prędkość**
```python
for steps in (4, 8, 16):
    wav, dur = tts.synthesize(tekst, voice_style=style, lang='pl', total_steps=steps)
    # zapisz i porównaj sluchowo/metrycznie (np. pyiqa z python-ocena, jesli dostepne dla audio)
```
Domyślne `total_steps=8` to rozsądny środek; dla szybkiego podglądu tekstu (nie do publikacji)
`total_steps=4` wystarcza i jest szybsze; do najlepszej jakości tego silnika `total_steps=16`+ kosztem
proporcjonalnie dłuższego czasu generowania.

**4. Wybór różnych głosów na tym samym tekście (szybkie porównanie castingu)**
```python
for glos in ['F1', 'F3', 'M1', 'M4']:
    style = tts.get_voice_style(glos)
    wav, dur = tts.synthesize(tekst, voice_style=style, lang='pl', total_steps=8)
    # zapisz jako proba_{glos}.wav
```
Dzięki RTF≈0,13 porównanie 4 głosów na tym samym zdaniu trwa łącznie ułamki sekund — praktyczne do
szybkiego castingu głosu przed przejściem do wolniejszego, docelowego silnika.

**5. Zmiana tempa mowy bez zmiany wysokości głosu**
```python
wav, dur = tts.synthesize(tekst, voice_style=style, lang='pl', speed=0.85)   # wolniej
wav, dur = tts.synthesize(tekst, voice_style=style, lang='pl', speed=1.3)    # szybciej
```
Parametr `speed` to mnożnik tempa na poziomie samej syntezy (nie post-processing zmiany prędkości
odtwarzania), więc nie zniekształca barwy głosu jak proste przyspieszenie pliku audio.

**6. Wykaz dostępnych głosów bez generowania mowy**
```python
print(tts.voice_style_names)
```
Wynik próby: `['F1', 'F2', 'F3', 'F4', 'F5', 'M1', 'M2', 'M3', 'M4', 'M5']`.

**7. Sprawdzenie częstotliwości próbkowania modelu**
```python
print(tts.sample_rate)
```
Wynik próby: `44100` (Hz) — pełna jakość CD, nie obniżona próbka typowa dla niektórych szybkich
silników TTS.

**8. Diagnostyka: upewnienie się, że NIE doszło do pobrania (kontrola przed uruchomieniem w pętli)**
```bash
du -sh ~/.cache/supertonic3 2>/dev/null || echo "brak katalogu cache - dobry znak przy uzyciu model_dir"
```
Uruchom przed i po pierwszym wywołaniu w nowej sesji/kontenerze — jeśli katalog `~/.cache/supertonic3`
się pojawia/rośnie mimo podania `model_dir`, to sygnał błędu w kodzie wywołującym (literówka w
ścieżce `model_dir` powoduje cichy fallback do pobierania), nie normalne zachowanie.

**9. Synteza dłuższego tekstu (automatyczne dzielenie na fragmenty)**
```python
dlugi_tekst = "Zdanie pierwsze. " * 20
wav, dur = tts.synthesize(dlugi_tekst, voice_style=style, lang='pl', max_chunk_length=200)
```
`synthesize()` sam dzieli długi tekst na fragmenty (`max_chunk_length`) i skleja wynik z ciszą między
fragmentami (`silence_duration`) — nie trzeba ręcznie dzielić tekstu na zdania przed wywołaniem.

**10. Generowanie wielu krótkich próbek w pętli (ten sam model wczytany raz)**
```python
tts = TTS(model='supertonic-3', model_dir='...', auto_download=False)  # wczytaj RAZ
for i, zdanie in enumerate(lista_zdan):
    wav, dur = tts.synthesize(zdanie, voice_style=style, lang='pl')
    # zapisz proba_{i}.wav
```
Wczytanie modelu ONNX raz i ponowne użycie tego samego obiektu `TTS` dla wielu zdań jest znacznie
szybsze niż tworzenie nowej instancji `TTS(...)` (ponowne wczytanie plików ONNX z dysku) przy każdym
zdaniu.

**11. Sprawdzenie, czy tekst zawiera nieobsługiwany język/znaki (fallback `lang='na'`)**
```python
wav, dur = tts.synthesize(tekst_mieszany, voice_style=style, lang='na')
```
Dla tekstu w języku spoza wspieranej listy (albo mieszanego), `lang='na'` używa ogólnego trybu
wielojęzycznego modelu zamiast wymuszać niepasującą fonetykę konkretnego języka.

**12. Weryfikacja wyniku przez pomiar głośności i czasu trwania**
```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 wynik.wav
ffmpeg -i wynik.wav -af volumedetect -f null - 2>&1 | grep volume
```
Standardowa kontrola po generowaniu — potwierdza, że plik nie jest ciszą/błędem (patrz przepis 1,
zmierzone realne wartości głośności mowy).

**13. Ponowna weryfikacja 01.10.2026 – dłuższe zdanie, dwa głosy, kontrola transkrypcją**
```python
import time, numpy as np, soundfile as sf
from supertonic import TTS
tts = TTS(model='supertonic-3', model_dir='/danaco-nexus/danaco-programs/modele/lektor/supertonic-3', auto_download=False)   # 0,38 s
tekst = 'Dzień dobry. Zapraszamy do sklepu Danaco, gdzie znajdziesz kubki, zeszyty i długopisy w promocyjnych cenach.'
for g in ('F1', 'M2'):
    wav, dur = tts.synthesize(tekst, voice_style=tts.get_voice_style(g), lang='pl', total_steps=8)
    sf.write(f'{g}.wav', np.asarray(wav, dtype=np.float32).reshape(-1), int(tts.sample_rate))
```
Wynik: F1 – 8,47 s mowy w 1,81 s (**RTF 0,21**), M2 – 8,30 s w 1,74 s; 44,1 kHz; -25,4 LUFS.
Transkrypcja kontrolna (`whisperx F1.wav --model turbo --language pl …`) zwróciła tekst **bez jednego
błędu**: „Dzień dobry. Zapraszamy do sklepu Danaco, gdzie znajdziesz kubki, zeszyty i długopisy w
promocyjnych cenach.” RTF przy 8 krokach jest wyższy niż 0,13 z przepisu 2 (tam 4 kroki) – i tak 5×
szybciej niż czas rzeczywisty. Katalog `~/.cache/supertonic3` nie powstał (brak pobrania).

**14. sherpa-onnx z polskimi głosami Piper – jeszcze szybciej (sprawdzone)**

`sherpa_onnx` 1.13.8 w tym środowisku czyta modele VITS/Piper, ale wymaga metadanych w pliku ONNX.
Plik Piper prosto z `/danaco-nexus/danaco-programs/modele/piper/` daje błąd `'sample_rate' does not exist in the
metadata`. Kopia z metadanymi (skrypt skilla `references/piper-do-sherpa.py`, wymaga pakietu `onnx`):
```bash
uv run --no-project --quiet --with onnx python /danaco-nexus/danaco-programs/katalog/skille/lekkie/references/piper-do-sherpa.py \
  /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx.json gosia-sherpa.onnx
# {'model_type': 'vits', 'comment': 'piper', 'language': 'Polish', 'voice': 'pl', 'has_espeak': '1', 'n_speakers': '1', 'sample_rate': '22050'}
python3 -c "import json; m=json.load(open('/danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx.json'));
open('tokens.txt','w').writelines(f'{s} {i[0]}\n' for s,i in m['phoneme_id_map'].items())"      # 152 symbole
```
```python
import sherpa_onnx, soundfile as sf
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model='gosia-sherpa.onnx', tokens='tokens.txt',
        data_dir='/usr/lib/x86_64-linux-gnu/espeak-ng-data'),
    num_threads=4, provider='cpu'))
tts = sherpa_onnx.OfflineTts(cfg)                                       # 0,51 s
a = tts.generate('Dzień dobry. Zapraszamy do sklepu Danaco.', sid=0, speed=1.0)   # 0,05 s → 2,48 s mowy
sf.write('sherpa.wav', a.samples, a.sample_rate)                        # 22 050 Hz, -21,6 LUFS
```
**RTF ok. 0,02** (50× szybciej niż czas rzeczywisty), transkrypcja bezbłędna. Kopia modelu (63 MB)
należy do katalogu projektu – nie zapisuj do `/danaco-nexus/danaco-programs/modele`. Dostępne polskie głosy Piper:
`pl_PL-gosia-medium` (żeński), `pl_PL-darkman-medium`, `pl_PL-mc_speech-medium` (męskie). Dla każdego
głosu przygotuj **własny** `tokens.txt` z jego pliku `.onnx.json` i własną kopię z metadanymi – mapy
fonemów i częstotliwości mogą się różnić między modelami.

**15. Wyrównanie głośności przed użyciem**
```bash
ffmpeg -v error -y -i F1.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 F1-16lufs.wav
```
Surowe pliki mają różną głośność (Supertonic -25,4 LUFS, Piper/sherpa -21,6 LUFS) – przed sklejeniem
fragmentów lub publikacją zawsze normalizacja (podcast/wideo -16 LUFS).

## Jakość, wydajność, limity i pułapki

- **Supertonic 3 a Piper w sherpa-onnx (pomiar 01.10.2026)**: Supertonic – 44,1 kHz, RTF ok. 0,21 przy 8
  krokach, 10 głosów (F1–F5, M1–M5) i 31 języków; Piper przez sherpa-onnx – 22,05 kHz, RTF ok. 0,02, trzy
  polskie głosy. Oba dały bezbłędną transkrypcję testowych zdań.
- **Modele Piper nie mają metadanych sherpa-onnx** – bez przepisu 14 błąd `'sample_rate' does not exist in
  the metadata`; `espeak-ng-data` jest w `/usr/lib/x86_64-linux-gnu/espeak-ng-data`.

- **CLI `supertonic` pobiera własną kopię modelu, ignorując lokalny `/danaco-nexus/danaco-programs/modele`** —
  zawsze używaj API Pythona z `model_dir`+`auto_download=False` na tym serwerze, nie CLI, dla
  jakiejkolwiek zautomatyzowanej pracy (patrz sekcja wyżej, potwierdzone 386 MB zbędnego pobrania).
- **`wav` wymaga spłaszczenia przed `soundfile.write`** — inaczej cichy błąd zapisu (plik 0 B), patrz
  przepis 1.
- **Jakość jest „szkicowa", nie studyjna** — do finalnych materiałów klienta użyj wolniejszego,
  dokładniejszego silnika tej samej rodziny lektorskiej (`chatterbox`/`python-lektor-f5`).
- **Tylko 10 stałych głosów, bez klonowania** — jeśli zadanie wymaga konkretnego, rozpoznawalnego
  głosu (klienta, marki), ten silnik nie jest właściwym narzędziem.
- **Wydajność**: RTF≈0,13 potwierdzone empirycznie — dla bardzo dużej liczby krótkich fragmentów
  (setki zdań) całkowity czas nadal będzie rzędu sekund/dziesiątek sekund, nie minut, o ile model
  wczytany jest raz (przepis 10), nie przy każdym zdaniu osobno.

## Łączenie z innymi programami i weryfikacja wyniku

- **Z `chatterbox`/`python-lektor-f5`/`moss-tts`**: użyj `lekkie` do szybkiej iteracji nad treścią
  tekstu/doboru tempa, potem finalne nagranie droższym, wolniejszym silnikiem tej rodziny.
- **Z `ffmpeg`/`ffprobe`**: standardowa weryfikacja parametrów i głośności wygenerowanego pliku
  (przepis 12).
- **Z `python-dzwiek`**: dalsza obróbka (normalizacja LUFS przez `pyloudnorm`, miks) wygenerowanej
  próbki.
- **Z `whisperx`**: transkrypcja wygenerowanej mowy i porównanie z tekstem wejściowym (przepis 13) –
  wykrywa przekręcone słowa, pominięte fragmenty i złe akcenty liczb/skrótów.
- **Z `piper`** (osobny skill i polecenie): te same głosy Piper uruchamiane natywnie; sherpa-onnx (przepis 14)
  przydaje się, gdy potrzebne jest jedno API Pythona dla wielu modeli i wątków.
- **Z `kodeki-dzwieku`**: Opus 24–32 kb/s `--speech` dla komunikatów głosowych na stronie lub w aplikacji.
- **Weryfikacja wyniku**: zawsze `ffprobe`+`volumedetect` (patrz przepis 1/12) — brak wyjątku w
  Pythonie nie gwarantuje niemilczącego, sensownego dźwięku, jeśli np. tekst wejściowy był pusty.

## Checklista

- [ ] Supertonic zawsze przez API Pythona z `model_dir=/danaco-nexus/danaco-programs/modele/lektor/supertonic-3` i
      `auto_download=False` (CLI `supertonic` pobiera 386 MB do `~/.cache`).
- [ ] `wav` spłaszczony (`reshape(-1)`) przed zapisem; `dur` jako `float(dur[0])`.
- [ ] Głos i tempo dobrane na krótkiej próbce (przepisy 4–5), potem cały tekst (dzielenie – przepis 9).
- [ ] Kontrola: transkrypcja `whisperx` porównana z tekstem, `ebur128`, odsłuch przez człowieka.
- [ ] Głośność wyrównana (`loudnorm`), format docelowy (`kodeki-dzwieku`), pliki w katalogu projektu.
- [ ] Liczby, skróty i daty zapisane słownie w tekście wejściowym (model czyta „FV/1/2026” nieprzewidywalnie –
      zapisz „faktura numer jeden na dwa tysiące dwadzieścia sześć”).
- [ ] Do bardzo szybkich, masowych komunikatów: sherpa-onnx + Piper (przepis 14), do jakości lektorskiej –
      cięższe modele (`kokoro`, `voxcpm`, `f5-tts`).

## Ścieżka nauki

1. Przepisy 1, 6–8, 13 – pierwsza synteza bez pobierania, głosy, parametry modelu.
2. Przepisy 2–5 – szybkość, kroki, głosy, tempo.
3. Przepisy 9–12 – dłuższe teksty, pętle, nieobsługiwane znaki, weryfikacja.
4. Przepisy 14–15 – sherpa-onnx z Piperem i przygotowanie do publikacji.

Zasada: lekki TTS służy do szkiców, komunikatów systemowych, powiadomień i podglądów lektora dla klienta – wynik dla klienta zawsze odsłuchuje człowiek, a tekst
weryfikuje transkrypcja.

## Licencja

Supertonic — sprawdź aktualną licencję modelu na karcie HuggingFace repozytorium (modele TTS tego
typu bywają publikowane na licencjach z ograniczeniami użycia komercyjnego lub wymogiem uznania
autorstwa) — przed użyciem w produkcie dostarczanym klientowi zweryfikuj plik `LICENSE` dołączony do
modelu w `/danaco-nexus/danaco-programs/modele/lektor/supertonic-3/`. Sam pakiet Python `supertonic`
(kod klienta) i `sherpa-onnx` — licencje open source (odpowiednio sprawdź `supertonic-1.3.1.dist-info`
i dokumentację sherpa-onnx dla dokładnych warunków).
