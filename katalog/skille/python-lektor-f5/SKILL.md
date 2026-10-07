---
name: python-lektor-f5
description: "Lektor po polsku modelem F5-TTS „Marek” (głos męski, dostrojenie F5-TTS v1 na 60 min polskiej mowy) na CPU: synteza z próbki referencyjnej i jej transkrypcji, wsad akapitów z jednym wczytaniem modelu (references/lektor_f5.py). Działa offline (sprawdzone 01.10.2026, RTF 5–6 przy nfe 16). Wymaga obejścia torchaudio.load (soundfile), konfiguracji F5TTS_v1_Base, speed 0.85 (inaczej gubi pierwsze słowa), liczb i skrótów zapisanych słownie oraz zdań dłuższych niż kilka słów. Klonuje słabo obce głosy (barwa zostaje męska). Sięgaj po „lektor F5”, „głos Marek”, „trzeci silnik TTS do porównania”. Szybki szkic → piper; klon głosu klienta → chatterbox (python-lektor-xtts wycofany 02.10.2026); głos z opisu → python-lektor-voxcpm."
---

# python-lektor-f5 — lektor „Marek” (F5-TTS) na CPU

F5-TTS syntezuje mowę metodą dopasowania przepływu (flow matching): z próbki głosu, **jej
transkrypcji** i tekstu do przeczytania tworzy spektrogram mel, a wokoder Vocos zamienia go na falę
24 kHz. Na serwerze jest model „Marek” — dostrojenie angielskiego F5-TTS na ok. 60 min polskiej
mowy (1845 nagrań, karta modelu). Działa lokalnie, na CPU, bez sieci.

Wszystkie wyniki w tym skillu sprawdzono 01.10.2026 na danaco-nexus (obciążenie 7–25), z kontrolą
treści przez `whisperx` (turbo, `--no_align`) i oceną `ocena_aes.py` ze skilla `python-dzwiek`.

## 1. Kiedy sięgać, a kiedy nie

Sięgaj, gdy potrzebny jest **męski polski głos lektorski o spokojnej, „czytającej” prozodii**
(narracja, zapowiedź, e-learning) albo trzeci silnik do porównania barwy z `chatterbox`
i `python-lektor-voxcpm`. Jakość dźwięku jest wysoka: Audiobox PQ 8,04–8,06 (czysta synteza Pipera
miała 7,44).

| Zamiast F5, gdy… | Narzędzie | Dlaczego |
|---|---|---|
| szybki szkic, komunikaty, długie teksty pod presją czasu | `piper` | RTF 0,07 wobec 5–6 |
| głos konkretnej osoby (za zgodą) | `chatterbox` (MIT); `python-lektor-voxcpm` (Apache-2.0) | „Marek” nie przenosi obcej barwy (przepis 5) |
| głos kobiecy | `piper` (gosia), `chatterbox`, `python-lektor-voxcpm` | jw. |
| emocja, ekspresja | `chatterbox` (`exaggeration`) | F5 przenosi tylko styl próbki |
| głos opisany słowami | `python-lektor-voxcpm` | — |
| audiobook, dialog wielu głosów | `moss-tts` (skill `llama-cpp`) | — |

## 2. Środowisko i ścieżki

| Element | Wartość |
|---|---|
| Polecenie | `python-lektor-f5` → `exec /danaco/programy/dzwiek/lektor/f5/srodowisko/bin/python "$@"` (Python 3.12) |
| Pakiety | `f5-tts` 1.1.22, `vocos` 0.1.0, torch 2.14.0+cpu, torchaudio 2.11.0+cpu |
| Model | `/danaco/programy/modele/lektor/f5tts-pl-marek/model_205500.pt` (3,38 GB), `vocab.txt` (alfabet polski) |
| Próbki modelu | `…/samples/sample_{lokomotywa,pan_tadeusz,szymborska,deszcz,mickiewicz2}.wav` (24 kHz, ~7 s) — same są wygenerowane przez model |
| Wokoder | `charactr/vocos-mel-24khz` w `/danaco/cache/huggingface/hub` (`HF_HOME`) — od 30.09.2026 jest, działa offline |
| Skrypt | `references/lektor_f5.py` (ten skill) |

Uruchamiaj zawsze `OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout …` — proces zajmuje ok. 8 rdzeni
(11 min CPU na 94 s pracy).

## 3. Pięć warunków poprawnego wyniku (każdy sprawdzony)

1. **`torchaudio.load` podmienione na `soundfile`.** W tym środowisku `torchaudio.load` idzie przez
   `torchcodec`, który nie działa; F5 wczytuje nim próbkę. Podmiana (w skrypcie z `references/`):
   ```python
   import torch, soundfile as sf, torchaudio
   def _load(p, *a, **k):
       x, sr = sf.read(str(p), dtype='float32', always_2d=True)
       return torch.from_numpy(x.T.copy()), sr
   torchaudio.load = _load          # przed importem f5_tts.api
   ```
2. **Konfiguracja `F5TTS_v1_Base`.** Karta modelu podaje stare `model_type="F5TTS"`, a obecne API
   ma parametr `model`. Sprawdzone: `model='F5TTS_Base'` wczytuje się bez błędu, ale daje bełkot
   (whisperx: „Dzięki za oglądanie!”, PQ 6,29, CE 1,98); `F5TTS_v1_Base` daje poprawną mowę (PQ 7,96).
   Brak błędu przy wczytaniu nie oznacza zgodności architektury — zawsze kontroluj wynik ASR.
3. **`speed=0.85`.** F5 szacuje długość wyniku ze stosunku liter tekstu do długości próbki. Przy
   `speed=1.0` zdanie „Dzień dobry, zapraszamy do sklepu Danaco. Promocja trwa do końca miesiąca.”
   miało 3,43 s i **zgubiło „Dzień dobry”**; przy 0,85 — 4,04 s i komplet słów. Gdy whisperx nie
   słyszy początku lub końca, obniż `speed` do 0,8.
4. **Liczby, skróty i symbole słownie.** Słownik modelu to litery. „Ul. Kwiatowa 12, tel. 600 100 200,
   cena 49,99 zł.” → whisperx: „Ol kwiatoła tu onru, cena funantna nanzła.” Ta sama treść zapisana
   słownie → „Ulica Kwiatowa 12, telefon 600-120, cena 49 zł, 99 gr.” (whisperx sam zamienia słowa na
   cyfry). Do rozwinięcia: `num2words` (`/danaco/programy/dzwiek/glos/srodowisko/bin/python`, skill
   `chatterbox`, przepis 7) albo podgląd wymowy `espeak-ng -v pl -q --ipa`.
5. **Akapit dłuższy niż kilka słów.** „Witamy w Danaco.” (3 słowa) dał 0,83 s nieczytelnego dźwięku
   (whisperx zmyślił „Dziękuję za uwagę.”). Zdania 10–20 słów wychodzą poprawnie. Krótkie hasła łącz
   z sąsiednim zdaniem albo dopisz do nich kontekst i wytnij go później.

Do tego **dokładna transkrypcja próbki** (`ref_text`): model wyrównuje ją z dźwiękiem. Próbki modelu
same zawierają błędy (whisperx na `sample_lokomotywa.wav`: „żaz rozarzonego jebrzuka bucha”); jako
`ref_text` podawaj tekst, który faktycznie brzmi w nagraniu, w razie wątpliwości oryginał wiersza.

## 4. Przepisy

### Przepis 1. Jedno zdanie

```bash
R=/danaco/programy/katalog/skille/python-lektor-f5/references
OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout 900 python-lektor-f5 $R/lektor_f5.py \
  --tekst "Zamówienie numer sto dwadzieścia trzy zostało wysłane dwudziestego września. Dziękujemy za zakupy!" \
  -o zamowienie.wav
```

Wynik: model 2,3 s, generacja 32,7 s, audio 5,46 s (RTF 6,0), whisperx: „Zamówienie numer 123 zostało
wysłane 20 września. Dziękujemy za zakupy.” Plik 24 kHz mono 16 bit, głośność ok. −18,5 LUFS,
true peak ok. −1,9 dBTP, tło −93 dBFS.

### Przepis 2. Liczba kroków (`--nfe`) — jakość a czas

| `nfe_step` | Generacja 5,46 s audio | RTF | PQ / CE / CU |
|---|---|---|---|
| 16 | 32,7 s | 6,0 | 8,04 / 6,23 / 7,00 |
| 32 (domyślne biblioteki) | 73,9 s | 13,5 | 8,05 / 6,24 / 7,01 |

Różnica jakości jest pomijalna, czas — dwukrotny. Skrypt używa 16; 32 tylko do finalnej wersji
krótkiego, eksponowanego zdania, gdy w odsłuchu słychać szum lub „metaliczność”.

### Przepis 3. Wiele akapitów, model wczytany raz

```bash
printf '%s\n' "Pierwszy akapit narracji, kilkanaście słów, liczby słownie." \
              "Drugi akapit, osobny wiersz pliku." > akapity.txt
OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout 3600 python-lektor-f5 $R/lektor_f5.py \
  --plik akapity.txt -o narracja.wav --pauza 0.5
# narracja.wav (całość z pauzami) + narracja_000.wav, narracja_001.wav … (każdy akapit osobno)
```

Akapity zapisują się też osobno — gdy jeden wyjdzie źle (kontrola z przepisu 6), poprawiasz tekst
i generujesz tylko ten wiersz (`--tekst`), potem sklejasz `sox narracja_00*.wav calosc.wav`. Planuj
czas: minuta mowy to 6–7 min pracy przy nfe 16 i spokojnym serwerze; przy obciążeniu > 32 dłużej.

### Przepis 4. Inna próbka modelu — inny styl czytania

```bash
python-lektor-f5 $R/lektor_f5.py --ref /danaco/programy/modele/lektor/f5tts-pl-marek/samples/sample_pan_tadeusz.wav \
  --ref-text "Litwo! Ojczyzno moja! ty jesteś jak zdrowie. Ile cię trzeba cenić, ten tylko się dowie, kto cię stracił." \
  --tekst "…" -o wynik.wav
```

Model przenosi tempo, intonację i „nastrój” próbki: patetyczna próbka daje patetyczną narrację.
Przy innej próbce sprawdź `ref_text` przez whisperx na samej próbce i dopasuj do tego, co słychać.

### Przepis 5. Własna próbka — granice klonowania

```bash
python-lektor-f5 $R/lektor_f5.py --ref gosia.wav \
  --ref-text "Nazywam się Gosia i czytam ten tekst jako próbkę głosu. Mówię spokojnie i wyraźnie." \
  --tekst "Dzień dobry, zapraszamy do sklepu Danaco. Promocja trwa do końca miesiąca." -o klon.wav
```

Próba z kobiecą próbką z Pipera (24 kHz, 5,6 s): treść poprawna, RTF 4,8, ale **mediana F0 143 Hz**
wobec 211 Hz próbki (głos „Marka” z próbką domyślną: 134 Hz). Dostrojenie na 60 min jednego głosu
przesuwa każdy klon w stronę „Marka”. Kryterium przy klonie: mediana F0 wyniku w granicach ±15%
próbki (`librosa.pyin`, przepis 6) i odsłuch barwy; jeśli nie — użyj `chatterbox` (albo `python-lektor-voxcpm`).
Klon cudzego głosu wyłącznie za zgodą jego właściciela.

### Przepis 6. Kontrola wyniku (zawsze)

```bash
HF_HOME=/danaco/programy/modele/muzyka/hf OMP_NUM_THREADS=8 timeout 600 \
  whisperx wynik.wav --model turbo --language pl --compute_type int8 --no_align --output_dir asr --output_format txt
python3 -c "import re,sys; s=lambda f: re.findall(r'\w+', open(f).read().lower()); \
  a,b=s('tekst.txt'),s('asr/wynik.txt'); print('brak w ASR:', [w for w in a if w not in b])"
python-dzwiek /danaco/programy/katalog/skille/python-dzwiek/references/raport_audio.py wynik.wav
python-dzwiek -c "import librosa,numpy as np; y,sr=librosa.load('wynik.wav',sr=24000); \
  f0,_,_=librosa.pyin(y,fmin=60,fmax=400,sr=sr); print('F0', np.nanmedian(f0))"
```

Co sprawdzać:
- **Kompletność treści**: brak pierwszego/ostatniego słowa → `speed` niżej (warunek 3); bełkot →
  liczby/skróty (warunek 4), za krótki akapit (warunek 5), zła konfiguracja (warunek 2). Różnice
  „123” vs „sto dwadzieścia trzy” to normalizacja ASR, nie błąd.
- **Długość**: ok. 2,2–2,8 słowa na sekundę przy `speed` 0,85; wyraźnie szybciej = model „połyka”.
- **Głośność**: −18…−19 LUFS surowo; przed publikacją `mastering.py` ze skilla `python-dzwiek`
  (−16 LUFS stereo / −19 mono, sufit −1,5 dBTP).
- **Odsłuch** sklejeń akapitów: równa głośność, brak kliknięć, naturalne pauzy.

### Przepis 7. Porównanie silników na jednym tekście

Wygeneruj to samo zdanie (12–20 słów, z liczbą słownie i nazwą własną) w `python-lektor-f5`,
`python-lektor-voxcpm`, `chatterbox` i `piper`; dla każdego zapisz: czas generacji, wynik whisperx
(zgodność treści), PQ/CE z `ocena_aes.py`, medianę F0. Klientowi pokaż dwie najlepsze wersje do
odsłuchu. Liczby rozstrzygają o poprawności, ucho — o charakterze głosu.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ImportError: TorchCodec is required…` / `OSError … libtorchcodec` | `torchaudio.load` w F5 | podmiana na `soundfile` (warunek 1) |
| bełkot, whisperx zmyśla zdania („Dzięki za oglądanie!”) | `model='F5TTS_Base'` | `F5TTS_v1_Base` |
| `TypeError` przy `model_type=` | nieaktualna karta modelu | parametr `model=` |
| brak pierwszych słów | długość szacowana za krótko | `speed=0.85` (albo 0,8) |
| fragmenty z cyframi/skrótami niezrozumiałe | słownik bez cyfr i symboli | zapis słowny (warunek 4) |
| krótkie hasło jako szum | za krótki akapit | min. ~10 słów w akapicie |
| klon brzmi jak „Marek” | dostrojenie na jeden głos | inny silnik (przepis 5) |
| `LocalEntryNotFoundError` dla `charactr/vocos-mel-24khz` | brak wokodera w `HF_HOME` (np. inne `HF_HOME` w sesji) | `HF_HOME=/danaco/cache/huggingface` (`. /etc/profile.d/51-danaco-cache.sh`) |
| dowiązanie do interpretera działa bez pakietów | Python szuka `pyvenv.cfg` obok wywołanego pliku | wołaj `python-lektor-f5` |

## 6. Kontrola przed oddaniem

- [ ] Tekst przygotowany: liczby, daty, skróty i symbole słownie; akapity ≥ 10 słów.
- [ ] `F5TTS_v1_Base`, `speed` 0,85, `nfe` 16, stałe `seed` (powtarzalność).
- [ ] whisperx na każdym akapicie — pełna zgodność treści.
- [ ] Mastering do celu i `raport_audio.py` (skill `python-dzwiek`).
- [ ] Odsłuch całości; przy klonie — zgoda właściciela głosu i kontrola F0.
- [ ] Licencja sprawdzona przed użyciem komercyjnym (sekcja 7).

## 7. Licencja

Kod F5-TTS i plik `LICENSE` w katalogu modelu — MIT; karta modelu „Marek” deklaruje MIT. Model
bazowy F5-TTS, z którego „Marek” powstał przez dostrojenie, był publikowany przez autorów na licencji
niekomercyjnej (trenowany na zbiorze Emilia). **Przed użyciem komercyjnym** ustal z właścicielem
serwera, czy deklaracja MIT dostrojenia wystarcza; do materiałów płatnych klientów bezpieczniej użyć
silnika o jasnej licencji (`piper` CC0, `chatterbox` MIT).
