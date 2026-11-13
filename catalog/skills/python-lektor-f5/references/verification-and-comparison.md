---
skill: python-lektor-f5
danaco-id: danaco-id-0523
program: python-lektor-f5
plik: references/verification-and-comparison.md
temat: "Kontrola wyniku lektora F5 i porównanie silników"
---

# Kontrola wyniku lektora F5 i porównanie silników

## Kiedy czytać ten plik

Czytaj go po każdym wyrenderowanym lektorze przeznaczonym do oddania oraz gdy wybierasz silnik głosu
na podstawie pomiarów. Syntezator nie zgłasza błędów treści: gubi słowa, zmyśla zdania i brzmi czysto,
więc jedyną obroną jest kontrola ASR i pomiar barwy.

## Kontrola ASR i barwy

```bash
HF_HOME=/danaco-nexus/danaco-programs/models/muzyka/hf OMP_NUM_THREADS=8 timeout 600 \
  whisperx wynik.wav --model turbo --language pl --compute_type int8 --no_align --output_dir asr --output_format txt
python3 -c "import re; s=lambda f: re.findall(r'\w+', open(f).read().lower()); \
  a,b=s('tekst.txt'),s('asr/wynik.txt'); print('brak w ASR:', [w for w in a if w not in b])"
python-dzwiek -c "import librosa,numpy as np; y,sr=librosa.load('wynik.wav',sr=24000); \
  f0,_,_=librosa.pyin(y,fmin=60,fmax=400,sr=sr); print('F0', np.nanmedian(f0))"
```

Porównanie tekstu z transkrypcją ma gotowy skrypt. ASR zapisuje liczby cyframi, więc najpierw rozwiń je tym samym
skryptem, który przygotował tekst, potem porównaj:

```bash
python3 $SKILL_DIR/scripts/przygotuj-tekst.py asr/wynik.txt asr-slownie.txt
python3 -I $SKILL_DIR/scripts/kontrola-asr.py tekst.txt asr-slownie.txt 0.10
```

Skrypt wypisuje słowa brakujące i nadmiarowe oraz WER; kod 1 oznacza przekroczenie progu. Próba z 12.10.2026: zdanie
„Dzień dobry, zamówienie numer sto dwadzieścia trzy zostało wysłane dwudziestego września.” przy `--nfe 8` powstało w
32,5 s (audio 4,99 s, model wczytany w 4,7 s), `whisperx --model turbo` rozpoznał „Dzień dobry. Zamówienie numer 123
zostało wysłane 20 września.”, a po rozwinięciu liczb WER wyniósł 0,000. Do `whisperx` dodaj `--model_cache_only True`
i `--threads 4`, żeby nie sięgał do sieci i nie zajmował całego procesora.

Co sprawdzać:

- Kompletność treści. Brak pierwszego lub ostatniego słowa oznacza za niskie `--speed` (obniż do 0,8);
  bełkot to liczby i skróty zapisane cyframi, za krótki akapit albo zła konfiguracja modelu. Różnica
  „123” kontra „sto dwadzieścia trzy” to normalizacja ASR, nie błąd.
- Długość: około 2,2–2,8 słowa na sekundę przy `--speed 0,85`; wyraźnie szybciej znaczy, że model połyka słowa.
- Głośność: surowy wynik ma około -18…-19 LUFS; przed publikacją zmaster do -16 LUFS stereo albo -19 mono
  z sufitem -1,5 dBTP (`ffmpeg-normalize`, `sox`).
- Odsłuch sklejeń akapitów: równa głośność, brak kliknięć, naturalne pauzy.
- Klon obcego głosu: mediana F0 wyniku w granicach ±15% próbki; dostrojenie na jeden głos przesuwa każdy
  klon w stronę „Marka” (próba z kobiecą próbką dała 143 Hz przy 211 Hz próbki, a „Marek” z próbką domyślną 134 Hz).
  Gdy kryterium nie przechodzi, użyj `python-lektor-chatterbox` albo `python-lektor-voxcpm`.

## Jakość a liczba kroków

| `--nfe` | generacja 5,46 s audio | RTF | PQ / CE / CU |
|---|---|---|---|
| 16 (domyślnie w skrypcie) | 32,7 s | 6,0 | 8,04 / 6,23 / 7,00 |
| 32 (domyślnie w bibliotece) | 73,9 s | 13,5 | 8,05 / 6,24 / 7,01 |

Różnica jakości jest pomijalna, czas dwukrotny; 32 kroki tylko dla finalnej wersji krótkiego, eksponowanego
zdania, gdy w odsłuchu słychać szum lub metaliczność. Do szkiców wystarcza `--nfe 8`.

## Porównanie silników na jednym tekście

Wygeneruj to samo zdanie (12–20 słów, z liczbą słownie i nazwą własną) w `python-lektor-f5`,
`python-lektor-voxcpm`, `python-lektor-chatterbox` i `piper`. Dla każdego zapisz czas generacji, zgodność
treści z ASR, oceny PQ i CE (`ocena_aes.py` z programu `python-dzwiek`) oraz medianę F0. Klientowi pokaż dwie najlepsze
wersje do odsłuchu: liczby rozstrzygają o poprawności, ucho o charakterze głosu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-lektor-f5` · danaco-id-0523 · plik `references/verification-and-comparison.md`
