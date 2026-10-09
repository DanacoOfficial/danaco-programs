---
name: latentsync
description: "LatentSync 1.6 na serwerze Danaco (polecenie `python-awatar-latentsync`) — najdokładniejsza synchronizacja ruchu ust z nagraniem głosu metodą dyfuzyjną, na CPU. Sięgaj po ten skill, gdy trzeba dopasować ruch ust na filmie z twarzą do nowej ścieżki dźwiękowej (dubbing, lektor pod istniejące nagranie, poprawka źle zgranego dźwięku) i liczy się DOKŁADNOŚĆ bardziej niż czas — LatentSync jest znacznie wolniejszy niż MuseTalk, ale daje wyraźnie lepszą jakość okolic ust. Wyzwalacze: „synchronizacja ust\", „dubbing wideo\", „lip-sync\", „podłóż głos pod film z twarzą\". TYLKO krótkie ujęcia (1–3 s) — ~6–7 min na 1 s filmu na CPU; dłuższe → `python-awatar-musetalk`."
---

# LatentSync — synchronizacja ust metodą dyfuzyjną (CPU)

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

LatentSync 1.6 to model dyfuzyjny (Stable-Diffusion-style latent UNet) do synchronizacji ruchu ust z
dźwiękiem: wejściem jest film z twarzą + osobne nagranie głosu, wyjściem ten sam film z ustami
poruszającymi się zgodnie z nowym dźwiękiem. W przeciwieństwie do metod jednoprzebiegowych (MuseTalk) LatentSync ITERACYJNIE odszumia obszar ust przez kilka–kilkanaście kroków dyfuzji na klatkę —
stąd ostrzejsze, mniej rozmyte usta, ale kosztem rzędu wielkości dłuższego czasu. Polecenie:
`python-awatar-latentsync` (uruchamiacz środowiska Python 3.10).

**Sięgaj po LatentSync, gdy:**
- krótkie ujęcie (reklama, fragment szkolenia, cytat) wymaga NAJLEPSZEJ jakości okolic ust — materiał
  na duży ekran/zbliżenie, gdzie rozmycie MuseTalk byłoby widoczne,
- podkładasz inny język/głos pod istniejące nagranie i twarz jest blisko kamery (duże usta w kadrze),
- czas przetwarzania nie jest krytyczny (produkcja z wyprzedzeniem, nie na żywo).

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Materiały > kilka sekund albo praca pod deadline** — czas na CPU to ~4,7 min NA SEKUNDĘ filmu
  (5 kroków + deepcache, pomiar 02.10.2026); użyj `python-awatar-musetalk` (znacznie szybszy, dobra
  jakość). Wav2Lip: `python-awatar-wav2lip` (skill `awatary-portretowe`).
- **Pełna zamiana twarzy (nie tylko ust)** — `facefusion`; LatentSync zmienia TYLKO obszar ust.
- **Ożywienie statycznego zdjęcia (portret → mówiąca głowa)** — `python-awatar-fasterlp`
  (LivePortrait na ONNX; SadTalker wycofany 02.10.2026); LatentSync wymaga filmu z JUŻ poruszającą się twarzą.
- **Wsad wielu ujęć** — na CPU nieopłacalny czasowo; jeśli klient akceptuje niższą jakość ust,
  `musetalk` przetworzy serię wielokrotnie szybciej.

## 2. Ścieżki i środowisko

| Element | Ścieżka |
|---|---|
| Polecenie | `python-awatar-latentsync` → `/danaco-nexus/danaco-programs/bin/...` (uruchamiacz `sh`) → `/danaco-nexus/danaco-programs/wideo/awatary/latentsync/srodowisko/bin/python` |
| Program (kod, konfiguracje) | `/danaco-nexus/danaco-programs/wideo/awatary/latentsync/program/` (tylko do odczytu!) |
| Punkt kontrolny UNet | `.../program/checkpoints/latentsync_unet.pt` (~5,07 GB) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`, dział `wideo` |

Uruchamiacz to skrypt `sh` (`exec .../srodowisko/bin/python "$@"`), nie dowiązanie — bo Python szuka
`pyvenv.cfg` obok wywołanego pliku. Wołaj `python-awatar-latentsync`, nie twórz dowiązania do
interpretera.

## 3. Środowisko Python — pakiety i weryfikacja importów (ZWERYFIKOWANE)

Interpreter: `/danaco-nexus/danaco-programs/wideo/awatary/latentsync/srodowisko/bin/python`. Zweryfikowane
bezpośrednim importem:

| Pakiet | Wersja | Rola |
|---|---|---|
| Python | **3.10.21** | interpreter środowiska |
| `torch` | **2.5.1+cpu** | rdzeń — wersja CPU (biblioteki CUDA usunięte 09.10.2026, serwer nie ma GPU) |
| `diffusers` | **0.32.2** | pętla dyfuzji (odszumianie UNet) |

Test (zweryfikowany): `python-awatar-latentsync -c 'import torch, diffusers'` przechodzi, a punkt
kontrolny `latentsync_unet.pt` (~5 GB) istnieje — to sonda z rejestru potwierdzająca gotowość.
**Uwaga:** torch to wersja CPU (`+cpu`, torchvision 0.20.1+cpu); serwer nie ma GPU,
więc liczy wolno; nie oczekuj przyspieszenia GPU. Model AI, CPU-only: zawsze `nice -n 19 ionice -c3 timeout`
z DUŻYM zapasem (sekcja 7).

## 4. Przegląd wywołania (skrypt inferencji)

Program uruchamia się jako moduł: `python-awatar-latentsync -m scripts.inference` z argumentami:
`--unet_config_path configs/unet/stage2_512.yaml` (konfiguracja UNet, wariant 512),
`--inference_ckpt_path checkpoints/latentsync_unet.pt` (punkt kontrolny),
`--inference_steps N` (liczba kroków dyfuzji — więcej = lepsza jakość, wolniej; 5 to rozsądne minimum),
`--video_path f.mp4` (film wejściowy z twarzą), `--audio_path g.wav` (nowy głos),
`--video_out_path w.mp4` (wynik), `--enable_deepcache` (przyspieszenie kosztem drobnej jakości).
Ścieżki argumentów są WZGLĘDNE wobec katalogu roboczego — dlatego pracuje się w katalogu z dowiązaniami
do programu (sekcja 5a), nie w katalogu programu.

## 5. Przepisy krok po kroku

Przed pracą: `. /etc/profile.d/51-danaco-cache.sh; . /danaco-nexus/danaco-programs/katalog/sciezki.sh;
export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`. Praca w PUSTYM katalogu roboczym w `$TMPDIR`.

### Przepis 1 — weryfikacja gotowości środowiska — ZWERYFIKOWANE
```bash
python-awatar-latentsync -c 'import torch, diffusers; print(torch.__version__, diffusers.__version__)'
test -s /danaco-nexus/danaco-programs/wideo/awatary/latentsync/program/checkpoints/latentsync_unet.pt && echo "checkpoint OK"
```
Zweryfikowano: `2.5.1+cpu 0.32.2` (09.10.2026, po przejściu na torch CPU wczytanie UNet 1267 M parametrów OK) i checkpoint ~5 GB obecny. To pierwszy krok — potwierdza, że
środowisko i model są gotowe, zanim uruchomisz kosztowną inferencję. Jeśli import pada, problem jest w
środowisku, nie w danych wejściowych.

### Przepis 2 — przygotowanie katalogu roboczego (`cp -rs`) — WG REJESTRU (KLUCZOWE)
```bash
mkdir -p "$TMPDIR/ls-praca" && cd "$TMPDIR/ls-praca"
cp -rs /danaco-nexus/danaco-programs/wideo/awatary/latentsync/program/. .
```
`cp -rs` tworzy w bieżącym katalogu DOWIĄZANIA do plików programu (kod, konfiguracje, checkpoints) — nie
kopiuje 5 GB, tylko linkuje. Dzięki temu skrypt widzi `configs/`, `checkpoints/` względnie, a zapisy
tymczasowe idą do TWOJEGO katalogu (zapisywalnego), nie do programu (tylko do odczytu). Bez tego kroku
inferencja pada `PermissionError` przy próbie zapisu do `temp/` w katalogu programu (sekcja 5a).

### Przepis 3 — inferencja (synchronizacja ust) — WG REJESTRU
```bash
# w katalogu roboczym z przepisu 2:
nice -n 19 ionice -c3 timeout 3000 python-awatar-latentsync -m scripts.inference \
  --unet_config_path configs/unet/stage2_512.yaml \
  --inference_ckpt_path checkpoints/latentsync_unet.pt \
  --inference_steps 5 \
  --video_path f.mp4 --audio_path g.wav --video_out_path w.mp4
```
Sprawdzone 02.10.2026 (pomiar przekazany przez grupę 13 jakości skilli): klip demo1 2 s (540×960,
50 klatek), `--inference_steps 5 --guidance_scale 1.0 --enable_deepcache`, `OMP_NUM_THREADS=8` — **565 s**
(≈ 4,7 min na 1 s filmu, CPU 2969 s), szczyt RAM **22 GB** (przed startem `free -h`). `--guidance_scale`
> 1 (w `inference.sh` jest 1.5) wydłuża czas ok. 2× — na CPU podawaj jawnie `1.0`. `--inference_steps 5` to minimum dające sensowną jakość; `timeout 3000` (50 min) z dużym
zapasem dla kilkusekundowego ujęcia. Wynik `w.mp4` — film z ustami zsynchronizowanymi z `g.wav`.

### Przepis 4 — przyspieszenie (`--enable_deepcache`) — WG REJESTRU
```bash
... --inference_steps 5 --enable_deepcache ...
```
`--enable_deepcache` buforuje część obliczeń UNet między krokami — istotnie skraca czas kosztem drobnej
utraty jakości. Rejestr wprost zaleca go dla akceptowalnego czasu. Dla materiału na duży ekran, gdzie
liczy się maksymalna jakość, rozważ pominięcie; dla szybszego wyniku — włącz.

### Przepis 5 — kompromis jakość↔czas (`--inference_steps`) — WZORZEC
```bash
... --inference_steps 5 ...     # szybciej, akceptowalna jakość
... --inference_steps 20 ...    # lepsza jakość, ~4x wolniej
```
Liczba kroków dyfuzji to główny regulator jakość↔czas. Czas rośnie ~liniowo z krokami, więc `--inference_steps
20` przy 6–7 min/s za 5 kroków dałoby ~25–30 min/s — realne tylko dla ujęcia 1–2 s. Zacznij od 5,
podnoś tylko, gdy zbliżenie ujawnia niedostatki.

### Przepis 6 — przygotowanie wejścia (`sox`/`ffmpeg`) — WZORZEC
```bash
# audio do WAV mono o częstotliwości, jakiej oczekuje model:
sox glos.mp3 -r 16000 -c 1 g.wav
# przytnij film do krótkiego ujęcia (tylko kilka sekund!):
ffmpeg -i dlugi.mp4 -ss 0 -t 3 -c:v libx264 f.mp4
```
LatentSync działa na tym, co dostanie — zadbaj o wejście: audio jako WAV (przepis SoX), film
przycięty do KILKU sekund (`ffmpeg -t`). Długość wejścia wprost przekłada się na czas (i sensowność) —
przytnij PRZED inferencją, nie generuj minut materiału na CPU.

### Przepis 7 — planowanie czasu i praca w tle — WZORZEC
```bash
nice -n 19 ionice -c3 nohup python-awatar-latentsync -m scripts.inference ... >log.txt 2>&1 &
```
Przy 6–7 min/s inferencja to zadanie w tle — `nohup`/`&` i śledzenie `log.txt`. Zawsze `nice`/`ionice`
(model CPU-only na współdzielonym serwerze) i `timeout` z zapasem. Nie blokuj sesji na kilkanaście minut
liczenia; puść w tle i sprawdzaj postęp.

### Przepis 8 — weryfikacja wyniku (`ffprobe`) — WZORZEC
```bash
ffprobe -v error -show_entries format=duration -show_entries stream=codec_type w.mp4
```
Sprawdź, że wynik ma oczekiwaną długość i strumienie (wideo + audio). Ostateczna ocena jakości ust jest
WIZUALNA (obejrzyj zbliżenie) — metryki jej nie zastąpią, ale ją uzupełniają.

**Metryka synchronizacji SyncNet** (pomiar 02.10.2026, grupa 13): program `/danaco-nexus/danaco-programs/wideo/awatary/syncnet/program`
(brak w rejestrze) uruchamiany środowiskiem LatentSync — `cp -rs` programu do katalogu roboczego,
`run_pipeline.py --min_track 25`, potem `run_syncnet.py`. Wyniki (przesunięcie AV / dist / conf):
oryginał 1 / 10,33 / 2,95; ten sam film z obcym dźwiękiem 13 / 11,88 / 2,34; po LatentSync **0 / 9,47 / 3,98**.
Dobry wynik: przesunięcie |AV| ≤ 1 klatka, conf wyższa niż oryginału z obcym dźwiękiem (tu +1,6), dist
niższa. Ostrość ust (wariancja Laplasjanu wycinka ust): 22,6 wobec 28,4 oryginału (80%) — spadek
> 30% widać na zbliżeniu. Wbudowany `eval/eval_sync_conf.py` LatentSync nie ma `syncnet_v2.model` —
plik leży w `syncnet/program/data/syncnet_v2.model`.

### Przepis 9 — wybór narzędzia (decyzja) — WZORZEC
```
dłuższe ujęcie / pośpiech        -> python-awatar-musetalk (szybszy)
zdjęcie + ruch z nagrania aktora -> python-awatar-fasterlp
zamiana całej twarzy             -> facefusion
statyczne zdjęcie -> mówiąca głowa -> python-awatar-musetalk (zdjęcie + głos)
krótkie ujęcie, MAKS. jakość ust -> LatentSync (ten skill)
```
LatentSync ma jedną, wąską niszę: krótkie ujęcia, gdzie jakość okolic ust jest krytyczna. Do wszystkiego
innego są szybsze/właściwsze narzędzia — wybierz świadomie PRZED uruchomieniem kosztownej inferencji.

## 5a. Dlaczego katalog roboczy z `cp -rs` (a nie katalog programu)

To najważniejszy szczegół operacyjny. Katalog programu `/danaco-nexus/danaco-programs/wideo/awatary/latentsync/program/`
jest TYLKO DO ODCZYTU (należy do programów serwera). Skrypt inferencji zapisuje pliki tymczasowe (np. do
`temp/`) obok siebie — a więc próbowałby pisać do katalogu programu i dostałby `PermissionError`.
Rozwiązanie: uruchamiaj z WŁASNEGO, pustego katalogu roboczego w `$TMPDIR`, do którego `cp -rs` tworzy
DOWIĄZANIA symboliczne do plików programu. Wtedy skrypt widzi `configs/`, `checkpoints/` (przez linki, bez
kopiowania 5 GB), a zapisy tymczasowe i wynik lądują w Twoim, zapisywalnym katalogu.

Konsekwencje praktyczne: (1) argumenty ścieżek (`configs/...`, `checkpoints/...`) są WZGLĘDNE wobec
katalogu roboczego — działają dzięki dowiązaniom. (2) Pliki wejściowe (`f.mp4`, `g.wav`) i wyjściowy
(`w.mp4`) kładź w tym samym katalogu roboczym (albo podaj ścieżki absolutne). (3) Po zadaniu sprzątaj
katalog roboczy — dowiązania są lekkie, ale wynik/pliki tymczasowe zajmują miejsce (dysk 91–92%).
(4) NIGDY nie próbuj uruchamiać z katalogu programu ani „naprawiać" jego uprawnień — to celowa ochrona,
a obejściem jest właśnie katalog roboczy z linkami. Ten wzorzec (`cp -rs` + praca w `$TMPDIR`) powtarza
się w innych skillach awatarów na serwerze — warto go opanować raz.

## 5b. Model dyfuzyjny a czas na CPU (jak myśleć o kosztach)

LatentSync odszumia obszar ust ITERACYJNIE: dla każdej klatki wykonuje `--inference_steps` przejść przez
UNet, stopniowo „doprecyzowując" piksele ust z szumu w kierunku kształtu pasującego do dźwięku. To
tłumaczy zarówno jakość (wiele kroków = ostrzejszy, dokładniejszy wynik niż jeden przebieg MuseTalk), jak
i koszt (każdy krok to pełne przejście sieci na klatkę, a klatek jest ~25 na sekundę filmu). Stąd
mnożnik: czas ≈ liczba_klatek × kroki × koszt_jednego_przejścia_UNet_na_CPU. Przy 5 krokach z deepcache wychodzi
~4,7 min na SEKUNDĘ filmu (pomiar 02.10.2026) — więc 3-sekundowe ujęcie to ~15 minut, a 10-sekundowe ~¾ godziny. To NIE jest
narzędzie do minut materiału na CPU.

Dwa regulatory kosztu: `--inference_steps` (mniej = szybciej, mniejsza jakość) i `--enable_deepcache`
(buforuje część obliczeń między krokami, przyspiesza przy drobnej utracie jakości). Praktyka: dla
typowego zadania zacznij od `--inference_steps 5 --enable_deepcache`, obejrzyj wynik na zbliżeniu, i
tylko jeśli jakość ust nie wystarcza, podnieś kroki albo wyłącz deepcache — ZANIM to zrobisz, policz
czas (kroki × sekundy filmu × ~0,95 min; z `--guidance_scale` > 1 razy 2), bo łatwo nieświadomie zlecić godziny liczenia. Skoro to CPU, GPU nie
przyspieszy (torch jest w wersji CPU, a serwer nie ma GPU) — jedyna droga do
krótszego czasu to krótszy materiał, mniej kroków i deepcache, nie „mocniejszy sprzęt".

## 5c. Kompletny potok produkcji (od tekstu do zsynchronizowanego ujęcia)

Typowe zadanie „podłóż polski lektor pod to krótkie ujęcie z twarzą" łączy kilka narzędzi serwera w
łańcuch, w którym LatentSync jest ostatnim, najkosztowniejszym ogniwem — dlatego wszystko przed nim ma
być gotowe i sprawdzone, zanim ruszysz inferencję. Kolejność:

```bash
cd "$TMPDIR/ls-praca"                     # katalog roboczy (po cp -rs, przepis 2)

# 1) GŁOS: wygeneruj mowę (TTS) albo weź istniejące nagranie
#    (np. chatterbox/lekkie; F5 jest na razie niesprawny — patrz skill python-lektor-f5)
#    -> otrzymujesz glos.wav

# 2) AUDIO: ujednolić do formatu oczekiwanego przez model (WAV mono)
sox glos.wav -r 16000 -c 1 g.wav
soxi -D g.wav                              # sprawdź długość — to ONA wyznacza czas inferencji

# 3) WIDEO: przytnij ujęcie do długości audio (krótko!) i dopasuj klatki twarzy
ffmpeg -i zrodlo.mp4 -ss 0 -t "$(soxi -D g.wav)" -c:v libx264 f.mp4

# 4) INFERENCJA: dopiero teraz, gdy wejścia gotowe i czas policzony
nice -n 19 ionice -c3 nohup python-awatar-latentsync -m scripts.inference \
  --unet_config_path configs/unet/stage2_512.yaml \
  --inference_ckpt_path checkpoints/latentsync_unet.pt \
  --inference_steps 5 --enable_deepcache \
  --video_path f.mp4 --audio_path g.wav --video_out_path w.mp4 >log.txt 2>&1 &

# 5) WERYFIKACJA po zakończeniu
ffprobe -v error -show_entries format=duration w.mp4        # długość zgodna z audio?
```

Trzy zasady tego potoku. Po pierwsze, DŁUGOŚĆ AUDIO rządzi wszystkim — to ona mnoży się przez ~6–7 min,
więc przytnij i audio, i wideo do naprawdę krótkiego ujęcia; krok 2 (`soxi -D`) daje liczbę, z której
liczysz budżet czasu w kroku 4. Po drugie, wideo i audio powinny mieć zbliżoną długość (krok 3 tnie
wideo do długości audio) — nadmiarowe klatki wideo bez dźwięku to zmarnowany czas inferencji. Po
trzecie, wszystko przed krokiem 4 jest TANIE (SoX/ffmpeg to sekundy) i sprawdzalne — więc sprawdź jakość
głosu (odsłuch `g.wav`) i kadr twarzy (`ffplay`/klatka z `f.mp4`) ZANIM zainwestujesz kwadranse w
inferencję. Najczęstszy zmarnowany czas to odkrycie po 20 minutach liczenia, że głos był zły albo twarz
poza kadrem — czego tani podgląd wejść w krokach 1–3 by uniknął.

Wariant „poprawka źle zgranego dźwięku" pomija TTS (krok 1): bierzesz istniejący `glos.wav` z materiału
i tylko re-synchronizujesz usta. Wariant „inny język" łączy tłumaczenie + TTS w kroku 1. W obu wynik i
tak przechodzi przez te same kroki 2–5, bo LatentSync interesuje tylko para (twarz w ruchu, dźwięk),
niezależnie od tego, skąd dźwięk pochodzi.

## 6. Łączenie z innymi programami serwera

- **`python-awatar-musetalk`** — szybsza synchronizacja ust dla dłuższych ujęć/pośpiechu (główna
  alternatywa).
- **`facefusion`** — zamiana całej twarzy; **`python-awatar-fasterlp`** (ruch z nagrania aktora) i
  `python-awatar-musetalk` (zdjęcie + głos) — mówiąca głowa ze statycznego zdjęcia (LatentSync tego nie robi).
- **`sox`** — przygotowanie audio (WAV, mono, częstotliwość modelu); **`ffmpeg`** — przycięcie filmu do
  krótkiego ujęcia, złożenie wyniku, konwersje.
- **Silniki TTS** (`lekkie`, `chatterbox`, `python-lektor-f5`) — generują GŁOS (`g.wav`), który
  LatentSync synchronizuje z ustami; typowy potok: TTS → SoX (WAV) → LatentSync.
- **`ffprobe`** — weryfikacja wyniku (długość, strumienie).
- **`bramka`** — LatentSync to model/skrypt inferencji; ewentualny kod automatyzujący (Python/shell)
  przechodzi przez `bramka` jak każdy kod; model i checkpoint to dane.
- **Weryfikacja:** import (przepis 1), obecność checkpointu, `ffprobe` wyniku, ocena WIZUALNA ust.

## 7. Wydajność

- **~6–7 min NA SEKUNDĘ filmu** przy 5 krokach na CPU (rejestr). Czas ≈ klatki × kroki. Tylko ujęcia
  1–3 s są realne; dłuższe → `musetalk`.
- **CPU-only** — torch `+cpu`, serwer bez GPU; nie oczekuj przyspieszenia sprzętowego. Zawsze
  `nice -n 19 ionice -c3` i `timeout` z zapasem; puszczaj w tle (`nohup &`).
- **Regulatory:** `--inference_steps` (liniowo na czas), `--enable_deepcache` (skraca kosztem jakości).
- **Wejście:** przytnij film PRZED inferencją (`ffmpeg -t`); każda dodatkowa sekunda to ~6–7 min pracy.
- **Pamięć/dysk:** checkpoint ~5 GB (dowiązany, nie kopiowany); wynik i pliki tymczasowe w `$TMPDIR` —
  sprzątaj (dysk 91–92%).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError` przy `temp/` | uruchomiono z katalogu programu (tylko do odczytu) | pracuj w `$TMPDIR` z `cp -rs` (przepis 2, sekcja 5a) |
| „nie znajduje configs/checkpoints" | katalog roboczy bez dowiązań do programu | `cp -rs /danaco-nexus/danaco-programs/wideo/awatary/latentsync/program/. .` |
| inferencja trwa godziny | za długi film albo za dużo kroków | przytnij film (`ffmpeg -t`), `--inference_steps 5`, `--enable_deepcache` |
| import torch/diffusers pada | uruchomiono bazowy Python (dowiązanie) zamiast uruchamiacza | wołaj `python-awatar-latentsync` (uruchamiacz środowiska) |
| brak przyspieszenia sprzętowego | serwer bez GPU, torch w wersji CPU | to normalne; skróć materiał/kroki, nie licz na GPU |
| usta rozmyte/niedokładne | za mało kroków | zwiększ `--inference_steps` (kosztem czasu); wyłącz deepcache |
| wynik bez dźwięku/zła długość | złe wejście (audio/wideo) | sprawdź `ffprobe` wejść; audio jako WAV (`sox`), film przycięty |
| zajęty dysk po serii | pliki tymczasowe/wyniki w `$TMPDIR` | sprzątaj katalog roboczy po zadaniu |

## 9. Checklista

1. Środowisko: `. /etc/profile.d/51-danaco-cache.sh; . /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=...`.
2. Gotowość: import `torch`/`diffusers` OK + checkpoint obecny (przepis 1).
3. **Katalog roboczy w `$TMPDIR` z `cp -rs`** programu (NIE katalog programu).
4. Wejście krótkie: film przycięty do 1–3 s (`ffmpeg -t`), audio WAV (`sox`).
5. Policz czas: kroki × sekundy × ~0,95 min (RAM do 22 GB); `--inference_steps 5` + `--enable_deepcache` na start.
6. `nice -n 19 ionice -c3 timeout` z zapasem; praca w tle (`nohup &`).
7. Dłuższe/pośpiech → `musetalk`; zamiana twarzy → `facefusion`; zdjęcie→głowa → `python-awatar-fasterlp`/`musetalk`.
8. Weryfikacja: `ffprobe` (długość/strumienie) + ocena WIZUALNA ust na zbliżeniu.
9. Sprzątanie katalogu roboczego po zadaniu (dysk 91–92%).
10. Nie „naprawiaj" uprawnień katalogu programu — obejściem jest katalog roboczy z linkami.

## 10. Ścieżka nauki

1. **Gotowość i katalog roboczy.** Przepisy 1–2 + sekcja 5a: import/checkpoint, `cp -rs`, dlaczego nie
   katalog programu. To warunek jakiegokolwiek uruchomienia.
2. **Koszt na CPU.** Sekcja 5b: model dyfuzyjny = kroki × klatki; policz czas ZANIM uruchomisz.
3. **Inferencja.** Przepisy 3–5: argumenty, `--inference_steps`, `--enable_deepcache`; kompromis jakość↔czas.
4. **Wejście i wyjście.** Przepisy 6, 8: przygotowanie audio/wideo (`sox`/`ffmpeg`), weryfikacja `ffprobe`
   + ocena wizualna.
5. **Praca w tle.** Przepis 7: `nohup`/`nice`/`ionice`/`timeout` — bo to minuty–godziny liczenia.
6. **Wybór narzędzia.** Przepis 9: wąska nisza LatentSync vs `musetalk`/`facefusion`/`python-awatar-fasterlp`.
7. **Potok produkcji.** Sekcja 6: TTS → SoX → LatentSync → ffmpeg; miejsce w łańcuchu awatarów Danaco.

## Licencja

LatentSync: kod na licencji otwartej (Apache-2.0 w projekcie referencyjnym); wagi modelu mają
własną licencję. Osobno rozważ zgodę osoby, której twarz jest w kadrze — synchronizacja ust to modyfikacja wizerunku, więc dla
materiału publikowanego potrzebna jest zgoda na takie użycie, niezależnie od licencji oprogramowania.
