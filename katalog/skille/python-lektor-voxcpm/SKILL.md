---
name: python-lektor-voxcpm
description: "VoxCPM2 — lektor 48 kHz studyjnej jakości w 30 językach (w tym polskim), z trzema trybami głosu: generowanie NOWEGO głosu z opisu tekstowego (bez próbki), klonowanie sterowalne z krótkiej próbki (z opcjonalną kontrolą emocji/tempa) oraz klonowanie „ultimate\" z próbką + jej transkryptem dla maksymalnej wierności. Środowisko `/danaco-nexus/danaco-programs/dzwiek/lektor/voxcpm/srodowisko/bin/python`, model lokalny w `/danaco-nexus/danaco-programs/modele/lektor/voxcpm2/`. Licencja Apache-2.0 — w pełni wolny do użytku komercyjnego. Użyj jako PIERWSZY wybór do lektora PL bez konieczności dostarczania próbki głosu (voice design) albo gdy potrzebna kontrola stylu wypowiedzi (tempo, emocja) opisem w nawiasie. Nie do konwersji istniejącego nagrania na inny głos (od tego `seed-vc`), nie gdy priorytetem jest maksymalna wierność klonu konkretnego, trudnego głosu bez transkryptu próbki (rozważ też `python-lektor-chatterbox`/`python-lektor-f5` do porównania)."
---

# python-lektor-voxcpm (VoxCPM2) — lektor 48 kHz, głos z opisu lub z klonu

## 1. Do czego służy i mocne strony

VoxCPM2 (OpenBMB, model 2B parametrów, diffusion autoregressive TTS) to najnowszy i najbardziej
wszechstronny silnik lektorski na serwerze — jedyny w pełni **wolny licencyjnie (Apache-2.0)** wśród
silników klonujących głos, i jedyny oferujący **Voice Design**: generowanie zupełnie nowego głosu z opisu
w języku naturalnym, bez potrzeby jakiejkolwiek próbki referencyjnej.

**Mocne strony:**

- **Voice Design** — opis głosu w nawiasie na początku tekstu („starszy mężczyzna, spokojny głos") tworzy
  nowy, spójny głos bez próbki audio — unikalne wśród silników na tym serwerze.
- **Controllable Cloning** — klonowanie z krótkiej próbki z dodatkową kontrolą stylu (tempo, emocja) przez
  opis w nawiasie, przy zachowaniu barwy głosu z próbki.
- **Ultimate Cloning** — próbka + jej dokładny transkrypt (ten sam plik jako `reference_wav_path` i
  `prompt_wav_path` + `prompt_text`) dla najwyższej wierności odwzorowania niuansów głosu.
- **48 kHz wyjście studyjnej jakości** — wyższa częstotliwość próbkowania niż `python-lektor-chatterbox` i `python-lektor-f5` (24 kHz)
  czy większość innych silników na serwerze; model ma wbudowaną super-rozdzielczość audio (AudioVAE V2),
  akceptuje nawet próbki referencyjne 16 kHz i i tak generuje pełne 48 kHz.
- **30 języków bez potrzeby podawania kodu języka** — model sam rozpoznaje język z treści tekstu (w
  przeciwieństwie do `python-lektor-chatterbox`, gdzie trzeba jawnie podać `language_id='pl'`).
- **Licencja Apache-2.0** — jedyny lektor na serwerze w pełni wolny do użytku komercyjnego bez progów
  przychodowych czy dodatkowych warunków (Chatterbox i F5 „Marek” — MIT; wycofany 02.10.2026 XTTS miał niekomercyjną CPML).
- Szybki na CPU jak na model 2B parametrów — testy poniżej: ładowanie modelu 7–23 s (zależnie od stanu
  bufora dysku), synteza krótkiego zdania 4–9 s.

### Kiedy NIE używać i czym zastąpić

- **Konwersja istniejącego nagrania na inny głos (bez zmiany treści)** — `seed-vc` przez
  `python-glos-konwersja`, nie VoxCPM (VoxCPM generuje mowę z tekstu, nie transformuje istniejące audio).
- **Trzeci silnik do porównania jakości polskiego dostrojenia** — `python-lektor-f5` ma dedykowane
  dostrojenie polskie (`f5tts-pl-marek`), warto porównać na tej samej frazie przed wyborem finalnego
  silnika do dużego projektu.
- **Bardzo szybkie szkice robocze (szybciej niż czas rzeczywisty)** — `python-lektor-lekkie` (silniki
  ONNX: Supertonic, sherpa-onnx, Piper).
- **Klonowanie głosu z bardzo krótką/zaszumioną próbką bez transkryptu, gdzie liczy się maksymalna
  odporność na słabą jakość źródła** — porównaj z `python-lektor-chatterbox` (klon z 6 s, w próbie
  02.10.2026 WER 0,00 i Audiobox PQ 7,96 wobec 7,45 VoxCPM) na konkretnym materiale; próbkę najpierw
  oczyść `deep-filter`.

## 2. Uruchamianie na serwerze Nexusa

- Interpreter środowiska: `/danaco-nexus/danaco-programs/dzwiek/lektor/voxcpm/srodowisko/bin/python` (moduł `voxcpm`).
- **Model lokalny (nowy układ katalogów)**: `/danaco-nexus/danaco-programs/modele/lektor/voxcpm2/` — zawiera
  `model.safetensors`, `config.json`, `tokenizer.json`, `audiovae.pth` (dekoder audio z super-rozdzielczością).
- **Ładowanie modelu z lokalnych plików**:
  ```python
  from voxcpm import VoxCPM
  model = VoxCPM.from_pretrained(
      "/danaco-nexus/danaco-programs/modele/lektor/voxcpm2",   # sciezka lokalna zamiast "openbmb/VoxCPM2"
      load_denoiser=False,      # denoiser wymaga osobnego modelu ModelScope - pomiń, jeśli nieużywany
      local_files_only=True,    # NIE probuj laczyc sie z internetem
      device="cpu",             # brak GPU na tym serwerze
      optimize=False,           # torch.compile bywa niepotrzebny/wolniejszy przy jednorazowych wywołaniach
  )
  ```
  `hf_model_id` (pierwszy argument) przyjmuje zarówno identyfikator HuggingFace, jak i **ścieżkę lokalną** —
  potwierdzone działające w testach z `local_files_only=True`, bez żadnego zapytania sieciowego.
- **`load_denoiser=False`** — denoiser (redukcja szumu próbki referencyjnej) wymaga dodatkowego modelu
  ModelScope (`zipenhancer_model_id`), który nie jest domyślnie potrzebny do podstawowej syntezy/klonowania
  z czystej próbki; włącz go tylko jeśli praca odbywa się na zaszumionych nagraniach referencyjnych i model
  ModelScope jest dostępny lokalnie (nie testowane w tej partii).
- **CPU, bez GPU** — `device="cpu"` jawnie, model działa w precyzji `bfloat16` na CPU (potwierdzone w logu:
  `Running on device: cpu, dtype: bfloat16`).
- **Zasoby**: model 2B parametrów — w testach zużycie czasu ładowania 7–23 s (zależnie od cache
  systemowego pliku), synteza kilkusekundowego zdania 4–9 s. **Zawsze `nice -n 19 ionice -c3 timeout 600`**
  — to program „ciężki" w rozumieniu zlecenia; sprawdź `free -h` przed uruchomieniem równolegle z innym
  ciężkim zadaniem.
- Praca bez okna, w pełni lokalna po wczytaniu modelu.

## 3. Przegląd API istotnych w praktyce

**Ładowanie:**

```python
from voxcpm import VoxCPM
model = VoxCPM.from_pretrained("/danaco-nexus/danaco-programs/modele/lektor/voxcpm2",
    load_denoiser=False, local_files_only=True, device="cpu", optimize=False)
```

**Generowanie (`model.generate(...)`):**

| Parametr | Znaczenie |
|---|---|
| `text` | tekst do syntezy; opis głosu w nawiasie na początku = Voice Design (patrz przepis 2) |
| `cfg_value` | siła sterowania warunkiem (classifier-free guidance) — wyższa = ściślejsze trzymanie się opisu/próbki, `2.0` sprawdzone w testach |
| `inference_timesteps` | liczba kroków dyfuzji — więcej = wyższa jakość kosztem czasu, `10` dobry kompromis w testach |
| `reference_wav_path` | próbka głosu do klonowania (Controllable Cloning) |
| `prompt_wav_path` + `prompt_text` | próbka + jej dokładny transkrypt (Ultimate Cloning, najwyższa wierność) |

**Zapis wyniku:**

```python
import soundfile as sf
sf.write("wynik.wav", wav, model.tts_model.sample_rate)   # sample_rate = 48000
```

**Streaming** (generowanie fragmentami, do zastosowań czasu rzeczywistego):

```python
import numpy as np
fragmenty = [chunk for chunk in model.generate_streaming(text="...")]
wav = np.concatenate(fragmenty)
```

## 4. Przepisy krok po kroku

Przepisy 1–6 pochodzą z etapu przed przeprowadzką serwera (ścieżki zaktualizowane 28.09.2026); 01.10.2026 ponownie uruchomiono syntezę, Voice Design, strumień i długi tekst na CPU tego serwera z kontrolą transkrypcją whisperx (przepisy 7–11).

### Przepis 1 — podstawowa synteza polskiego tekstu

```python
from voxcpm import VoxCPM
import soundfile as sf

model = VoxCPM.from_pretrained("/danaco-nexus/danaco-programs/modele/lektor/voxcpm2",
    load_denoiser=False, local_files_only=True, device="cpu", optimize=False)

wav = model.generate(
    text="Dzień dobry, to jest test polskiego lektora VoxCPM na serwerze Nexus.",
    cfg_value=2.0, inference_timesteps=10,
)
sf.write("wynik.wav", wav, model.tts_model.sample_rate)
```

**Wynik próby**: model załadowany w **23,4 s** (pierwsze uruchomienie, zimny cache dysku), synteza w
**8,7 s**, wynik `wynik_voxcpm.wav`: mono, **48000 Hz**, 16-bit, 4,0 s audio z poprawną polską wymową
(potwierdzone przez `soxi`). Log potwierdził `Running on device: cpu, dtype: bfloat16` i poprawne wczytanie
`VoxCPM2Model`.

### Przepis 2 — Voice Design: nowy głos z opisu, bez żadnej próbki referencyjnej

```python
wav = model.generate(
    text="(Starszy mężczyzna, spokojny i ciepły głos)Witamy w serwisie Danaco Nexus.",
    cfg_value=2.0, inference_timesteps=10,
)
sf.write("voice_design.wav", wav, model.tts_model.sample_rate)
```

**Wynik próby**: 3,8 s (przy już załadowanym modelu w tej samej sesji), wynik 1,76 s audio. Opis głosu w
nawiasie na SAMYM POCZĄTKU tekstu (`(cechy głosu)Właściwa treść`) — składnia rozpoznawana automatycznie
przez model, nie osobny parametr funkcji. Można opisywać płeć, wiek, barwę, ton, emocję, tempo — dowolna
kombinacja w języku naturalnym.

### Przepis 3 — klonowanie głosu z próbki referencyjnej (Controllable Cloning)

```python
wav = model.generate(
    text="To jest głos sklonowany z próbki referencyjnej.",
    reference_wav_path="/sciezka/do/probka_6s.wav",
    cfg_value=2.0, inference_timesteps=10,
)
sf.write("clone.wav", wav, model.tts_model.sample_rate)
```

**Wynik próby**: 7,2 s, wynik 2,72 s audio — potwierdzone działające klonowanie z próbki spoza własnego
zestawu modelu (użyto zewnętrznej próbki z biblioteki wycofanego 02.10.2026 lektora XTTS). Model akceptuje próbki referencyjne
o niższej częstotliwości (16 kHz) i i tak generuje pełne 48 kHz wyjście dzięki wbudowanej
super-rozdzielczości AudioVAE V2 — nie trzeba samodzielnie podnosić częstotliwości próbki referencyjnej
przed użyciem.

### Przepis 4 — klonowanie ze stylem (Controllable Cloning + opis stylu)

```python
wav = model.generate(
    text="(nieco szybciej, radosny ton)To jest klon głosu z kontrolą stylu.",
    reference_wav_path="/sciezka/do/probka.wav",
    cfg_value=2.0, inference_timesteps=10,
)
```

Łączy klonowanie barwy głosu z próbki z jednoczesną kontrolą stylu wypowiedzi (tempo, emocja) przez opis w
nawiasie — zachowuje tożsamość głosu, zmienia sposób wypowiedzi.

### Przepis 5 — Ultimate Cloning: próbka + transkrypt dla maksymalnej wierności

```python
wav = model.generate(
    text="To jest demonstracja klonowania najwyższej wierności VoxCPM2.",
    prompt_wav_path="/sciezka/do/probka_referencyjna.wav",
    prompt_text="Dokładny transkrypt tego, co mówi próbka referencyjna.",
    reference_wav_path="/sciezka/do/probka_referencyjna.wav",   # ten sam plik co prompt_wav_path
)
```

Gdy dostępny jest dokładny transkrypt próbki referencyjnej, ten tryb daje najwierniejsze odwzorowanie
niuansów głosu (intonacja, charakterystyczne cechy artykulacji) — zalecany, gdy jakość klonu jest
priorytetem i transkrypt jest łatwo dostępny/możliwy do przygotowania.

### Przepis 6 — jedna sesja modelu, wiele wywołań (unikanie powtórnego ładowania)

```python
model = VoxCPM.from_pretrained(...)   # zaladuj RAZ
for fraza in lista_fraz:
    wav = model.generate(text=fraza, cfg_value=2.0, inference_timesteps=10)
    sf.write(f"wyjscie_{fraza[:10]}.wav", wav, model.tts_model.sample_rate)
```

**Wynik próby**: w jednej sesji Pythona z już załadowanym modelem, druga i trzecia synteza (voice design +
clone) zajęły łącznie 11 s zamiast dwukrotnego ładowania modelu (2×~20 s) — zawsze ładuj model raz na
proces i wywołuj `generate()` wielokrotnie w pętli, nie uruchamiaj osobnego procesu Pythona per fraza.

### Przepis 7 — pomiar na serwerze 01.10.2026 (CPU, 16 wątków torch)

Ponowny przebieg na obecnym serwerze (`nice -n 19`, model z ciepłej pamięci podręcznej):

| Wywołanie | Synteza | Audio | RTF |
|---|---|---|---|
| ładowanie modelu | 7,9 s | – | – |
| zdanie 6 słów, `inference_timesteps=10` | 5,8 s | 2,72 s | 2,1 |
| to samo, `inference_timesteps=20` | 7,6 s | 2,08 s | 3,7 |
| Voice Design „(Młoda kobieta, energiczny i radosny głos)…” | 6,4 s | 2,72 s | 2,3 |
| zdanie z liczbami (cyfry) | 17,6 s | 7,2 s | 2,4 |
| strumieniowo (`generate_streaming`), 28 fragmentów | 13,5 s | 4,48 s | 3,0 |

Wnioski: na tym CPU VoxCPM2 działa ok. **2–2,5× wolniej niż czas rzeczywisty** (godzina lektora ≈
2–2,5 h liczenia); 20 kroków nie poprawiło zrozumiałości (ASR identyczny), a wydłużyło czas o ~30%.
Strumień daje pierwszy fragment po 0,5 s, ale całość jest wolniejsza – sens ma tylko przy
odtwarzaniu na żywo. Szczytowe zużycie pamięci procesu: **ok. 11 GB RSS** (`/usr/bin/time -f %M`) –
nie uruchamiaj kilku procesów VoxCPM równolegle bez sprawdzenia `free -h`.

### Przepis 8 — liczby: zawsze słownie, NIGDY `normalize=True`

Sprawdzone transkrypcją `whisperx` (model medium, PL) trzech syntez tego samego zdania
„W 2026 roku biuro rozliczyło 1234 faktury na kwotę 56,78 zł.”:

- przebieg 1: „W **1936** roku … 1234 faktury …”,
- przebieg 2: „… **1034** faktury na kwotę 56,**68** zł”,
- przebieg 3: „… **1024** faktury …”.

Ten sam tekst ze słownie zapisanymi liczbami („W dwa tysiące dwudziestym szóstym roku biuro rozliczyło
tysiąc dwieście trzydzieści cztery faktury.”) – transkrypcja bezbłędna. Wbudowany
`normalize=True` jest dla polskiego **szkodliwy**: `TextNormalizer` zamienia liczby na angielskie
(„W twenty twenty six roku twelve thirty four faktury na fifty six,seventy eight zł.”).

Zamiana liczb przed syntezą – `num2words` jest w środowisku `python-lektor-chatterbox` (w VoxCPM nie;
sprawdzone 02.10.2026, wynik poniżej):

```bash
python-lektor-chatterbox -c "from num2words import num2words as n
print(n(1234, lang='pl')); print(n(2026, lang='pl', to='ordinal'))
print(n(56.78, lang='pl', to='currency', currency='PLN'))"
# tysiąc dwieście trzydzieści cztery
# dwa tysiące dwudziesty szósty
# pięćdziesiąt sześć złotych, siedemdziesiąt osiem groszy
```
`num2words` zwraca mianownik – odmianę („w dwa tysiące dwudziestym szóstym roku”, „o tysiącu
złotych”) popraw ręcznie lub poproś model językowy o przepisanie liczb słownie w poprawnym
przypadku. Skróty („zł”, „ul.”, „nr”, „VAT”) też rozwijaj („złotych”, „ulica”, „numer”, „wat”).

### Przepis 9 — powtarzalność: ziarno losowe

Bez ziarna każde wywołanie daje inną wersję (długość tego samego zdania: 7,2 s / 9,4 s / 8,2 s,
głośność szczytowa 0,19 / 0,60 / 0,87). Z `torch.manual_seed(7)` przed `generate()` wynik jest
identyczny bit w bit (sprawdzone `np.allclose` → `True`). W projektach ustawiaj ziarno przed KAŻDYM
zdaniem – poprawka jednego zdania nie zmienia wtedy pozostałych, a przy Voice Design barwa głosu
nie dryfuje między zdaniami. Gdy zdanie wyszło źle, zmień tylko jego ziarno.

### Przepis 10 — długi tekst do jednego pliku: `references/lektor_voxcpm.py`

```bash
nice -n 19 timeout 3600 python-lektor-voxcpm \
  /danaco-nexus/danaco-programs/katalog/skille/python-lektor-voxcpm/references/lektor_voxcpm.py \
  tekst.txt dlugi.wav --opis "(Kobieta w średnim wieku, spokojny, ciepły głos)" --seed 7
```
Skrypt dzieli tekst na zdania (pusta linia = nowy akapit, dłuższa pauza), dokleja opis głosu do
każdego zdania, ustawia ziarno, skleja z pauzami (0,35 s, między akapitami 0,875 s), ostrzega o
cyfrach i zapisuje obok `dlugi.segmenty.tsv` (nr, początek, koniec, tekst) – do kontroli i
poprawiania pojedynczych zdań. Próba: 5 zdań w 2 akapitach → 12,7 s audio 48 kHz w 31,5 s
(z ładowaniem modelu); transkrypcja whisperx zgodna z tekstem co do słowa.

### Przepis 11 — kontrola jakości ASR i głośność do publikacji

```bash
HF_HOME=/danaco-nexus/danaco-programs/modele/muzyka/hf timeout 300 whisperx dlugi.wav --model medium \
  --language pl --compute_type int8 --device cpu --threads 8 --output_dir asr \
  --output_format txt --model_cache_only True --no_align
slowa() { python3 -c 'import re,sys;print("\n".join(re.findall(r"\w+", open(sys.argv[1],encoding="utf-8").read().lower())))' "$1"; }
diff <(slowa tekst.txt) <(slowa asr/dlugi.txt) && echo "transkrypcja zgodna"   # tr psuje znaki UTF-8 – stąd Python
ffmpeg -y -i dlugi.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 dlugi-16lufs.wav
```
Surowe wyjście VoxCPM ma zmienną głośność (zmierzone: −25,2 LUFS); po `loudnorm` −16,5 LUFS –
poziom dla podcastu/wideo w sieci (dla emisji TV −23 LUFS). Każda różnica w `diff` to zdanie do
ponownej syntezy z innym ziarnem (numer i czasy w `.segmenty.tsv`).

## 5. Jakość studyjna, wydajność, limity i pułapki

- **Zawsze `local_files_only=True` i lokalna ścieżka jako `hf_model_id`** — bez tego `from_pretrained`
  może próbować zweryfikować/pobrać model przez sieć (opóźnienie, zależność od pośrednika sieciowego
  piaskownicy).
- **`load_denoiser=False` domyślnie** — włączenie wymaga dodatkowego modelu ModelScope niepotwierdzonego
  jako dostępny lokalnie w tej partii testów; jeśli zadanie wymaga odszumienia zaszumionej próbki
  referencyjnej PRZED klonowaniem, rozważ zamiast tego `deep-filter` jako osobny krok przed VoxCPM.
- **`optimize=False`** upraszcza/przyspiesza pojedyncze wywołania (unika narzutu `torch.compile` przy
  jednorazowym użyciu) — dla bardzo dużej liczby wywołań w jednym długo działającym procesie serwisowym
  `optimize=True` może się opłacić (kompilacja raz, przyspieszenie przy wielu kolejnych syntezach), ale nie
  testowano tego wariantu w tej partii.
- **Czas ładowania modelu jest zmienny** (23,4 s przy zimnym cache dysku vs. 6,6 s przy cache ciepłym w
  tej samej sesji testowej) — pierwsze uruchomienie po restarcie serwera/dłuższej przerwie będzie wolniejsze
  niż kolejne w krótkim odstępie czasu.
- **Opis Voice Design w nawiasie musi być na samym początku tekstu** — model rozpoznaje go pozycyjnie, nie
  przez osobny parametr; umieszczenie opisu w środku/na końcu tekstu może nie zadziałać jak oczekiwano
  (nie testowane explicite, ale zgodne ze wzorcem w oficjalnej dokumentacji modelu).
- **Wydajność na CPU**: zmierzone RTF 2,1–2,4 przy 10 krokach inferencji (przepis 7) — dla
  bardzo długich tekstów dziel na zdania/akapity (analogicznie do przepisu 8 w skillu `chatterbox`: wiele zdań w jednym procesie).

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `python-lektor-voxcpm` (Voice Design — nowy głos bez próbki) → `rubberband-r3 -D` (dopasowanie długości
   do slotu wideo) → finalny miks — najszybsza ścieżka, gdy nie ma dostępnej/potrzebnej konkretnej próbki
   głosu klienta.
2. Nagranie referencyjne klienta (za zgodą) → `deep-filter` (odszumienie) → `python-lektor-voxcpm`
   (Ultimate Cloning z transkryptem, przepis 5) → najwyższa wierność klonu dostępna na serwerze.
3. `python-lektor-voxcpm` vs. `python-lektor-chatterbox` vs. `python-lektor-f5` — wygeneruj tę samą frazę
   wszystkimi trzema i porównaj przed wyborem finalnego silnika projektu (odsłuch + kontrola metryk).
4. `python-lektor-voxcpm` (synteza wielu segmentów) → `sox`/`ffmpeg` (złożenie w jedną ścieżkę z
   kontrolowanymi pauzami) → dalszy montaż wideo/podcastu.

**Weryfikacja wyniku:**

- **`soxi wynik.wav`** — kontrola: 48000 Hz (charakterystyczne dla VoxCPM, wyższe niż większość innych
  silników na serwerze), długość sensowna względem długości tekstu.
- **Odsłuch** — szczególnie ważny przy Voice Design (subiektywna ocena, czy wygenerowany głos pasuje do
  opisu) i przy klonowaniu (rozpoznawalność barwy oryginału).
- **Kontrola ciszy/obcięcia**: `sox wynik.wav -n stat 2>&1 | grep "Maximum amplitude"`.
- **Porównanie `inference_timesteps`**: przy wątpliwościach co do jakości, wygeneruj tę samą frazę z wyższą
  wartością (np. 20–30 zamiast 10) i porównaj — wyższa wartość zwykle poprawia gładkość brzmienia kosztem
  proporcjonalnie dłuższego czasu syntezy.

## Checklista

- [ ] Liczby, daty, kwoty i skróty zapisane słownie w poprawnym przypadku (przepis 8); `normalize` wyłączone.
- [ ] Ziarno ustawione przed każdym zdaniem; opis głosu doklejony do każdego zdania (Voice Design).
- [ ] Model ładowany raz na proces; `nice -n 19`, `timeout`, wolne ~11 GB RAM na proces.
- [ ] Kontrola: `soxi` (48 kHz), transkrypcja whisperx porównana z tekstem, odsłuch próbek.
- [ ] Głośność wyrównana `loudnorm` do docelowego poziomu (−16 LUFS sieć, −23 LUFS emisja).
- [ ] Klon głosu konkretnej osoby – pisemna zgoda tej osoby w dokumentacji projektu.

## Ścieżka nauki

1. Przepisy 1–2 – synteza i Voice Design.
2. Przepisy 3–5 – trzy tryby klonowania.
3. Przepisy 7–9 – czasy, liczby, powtarzalność.
4. Przepisy 10–11 – długi tekst, kontrola ASR, głośność.

## 7. Licencja

VoxCPM2 jest wydawany na licencji **Apache License 2.0** — w pełni wolne oprogramowanie i wagi modelu,
**bezpłatne do użytku komercyjnego bez żadnych progów przychodowych ani dodatkowych warunków** (tak jak
Chatterbox — MIT). To najbezpieczniejszy licencyjnie z silników lektorskich klonujących głos
na tym serwerze do użycia w materiałach komercyjnych klientów Danaco na dowolną skalę. Niezależnie od
licencji modelu, **klonowanie głosu konkretnej osoby zawsze wymaga jej zgody** — to wymóg etyczny/prawny
niezależny od licencji oprogramowania.
