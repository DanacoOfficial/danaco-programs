---
name: deepfilternet
description: DeepFilterNet 0.5.6 (`deep-filter`) na serwerze Danaco — odszumianie nagrań mowy siecią neuronową (nie prosty filtr pasmowy), z modelem WBUDOWANYM w plik wykonywalny (nie trzeba wskazywać `-m`), bardzo szybkie na CPU (real-time factor rzędu 0,05–0,1). Sięgaj po ten skill, gdy nagranie głosu ma stały szum tła (wentylator, ulica, pomieszczenie, syczenie mikrofonu) do usunięcia przed publikacją albo przed dalszą obróbką (transkrypcja, lektor, podkład), albo gdy pada „odszum nagranie", „usuń szum z głosu", „oczyść próbkę głosu przed klonowaniem", „deep-filter", „DeepFilterNet".
license: DeepFilterNet — MIT lub Apache-2.0 (do wyboru) — bez ograniczeń użycia komercyjnego.
---

# DeepFilterNet — neuronowe odszumianie mowy

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`deep-filter` to odszumianie mowy siecią neuronową (Deep Filtering, DeepFilterNet). W odróżnieniu od
klasycznych filtrów szumu (bramka szumowa, filtr pasmowy w `sox`) sieć **rozpoznaje mowę i tłumi
wszystko, co nią nie jest**, zamiast wycinać z góry zadane pasmo częstotliwości. Efekt: nagranie z
szumem wentylatora, ulicy albo pomieszczenia zostaje wyczyszczone bez typowego dla starszych metod
„metalicznego" posmaku i bez utraty wysokich formantów mowy.

Sięgaj po nie, gdy zadanie to:
- czyszczenie nagrania głosu przed publikacją (podcast, wywiad, lektor nagrany nieprofesjonalnie),
- przygotowanie sygnału pod transkrypcję (`whisperx`) — czystsze wejście zwykle daje trafniejszy zapis,
- oczyszczenie próbki głosu przed klonowaniem (`python-lektor-chatterbox`, `python-lektor-voxcpm`),
- czyszczenie ścieżki dźwiękowej przed dalszą obróbką (miks, wyrównanie głośności `pyloudnorm`).

### Kiedy NIE używać i czym zastąpić na serwerze

- **Rozdzielenie muzyki na wokal/instrumenty** → `demucs` (w środowisku `whisperx`). DeepFilterNet jest
  wyspecjalizowany pod parę mowa+szum tła, nie pod separację źródeł muzycznych, i na muzyce zniszczy
  materiał (potraktuje instrumenty jak szum).
- **Delikatna korekta głośności/EQ bez usuwania szumu** → `sox` albo `pedalboard` (w `python-dzwiek`).
- **Nagranie już czyste** — odszumianie czystego sygnału bywa lekko szkodliwe: sieć potrafi stłumić
  ciche, wysokoczęstotliwościowe elementy mowy, które pomyli z szumem. Najpierw sprawdź, czy nagranie
  faktycznie ma problem z szumem tła, zanim wpiszesz ten krok na sztywno do potoku.
- **Bardzo silny, niestacjonarny hałas** (trzask, brzęk, nagłe uderzenie) — model jest trenowany pod
  stacjonarny szum tła (wentylator, szum pomieszczenia, syk), nie pod pojedyncze zdarzenia dźwiękowe.
- **Materiał wielojęzyczny z muzyką w tle jako elementem treści** — sieć potraktuje muzykę jak szum;
  jeśli podkład ma zostać, nie odszumiaj całości.

## 2. Ścieżki na serwerze

```
deep-filter --version
# deep_filter 0.5.6
command -v deep-filter
# /danaco-nexus/danaco-programs/bin/deep-filter  (dowiązanie do program/deep-filter)
```

- Polecenie jest na PATH przez dowiązanie `/danaco-nexus/danaco-programs/bin/deep-filter` →
  `/danaco-nexus/danaco-programs/dzwiek/deepfilternet/program/deep-filter`. Wołaj po prostu `deep-filter` —
  pełna ścieżka nie jest potrzebna (starsze notatki mówiące „wołaj pełną ścieżką, bo nie ma wpisu w
  bin" są nieaktualne od 28.09.2026, gdy dowiązanie założono).
- Binarka to jeden plik Rust ~36 MB. **Model jest wkompilowany do środka pliku wykonywalnego** —
  katalog `/danaco-nexus/danaco-programs/modele/audio/deepfilternet/`, gdzie intuicyjnie szukałoby się wag, jest
  **pusty**, i to nie jest błąd instalacji. Flaga `-m/--model` jest opcjonalna; program odszumia
  poprawnie bez jej podawania. `-m plik.tar.gz` zostaw na wypadek podmiany na dostrojony model.
- Licencje `LICENSE-MIT` i `LICENSE-APACHE` leżą obok binarki w katalogu `program/`.
- Praca w pełni lokalna na plikach WAV, zero sieci, wyłącznie CPU.

## 3. Pliki tymczasowe i cache

- `deep-filter` nie trzyma cache modelu (model jest w binarce) ani plików tymczasowych poza katalogiem
  wyjściowym.
- **`-o` domyślnie to `out` względem bieżącego katalogu.** Uruchomienie `deep-filter nagranie.wav` bez
  `-o` z katalogu projektu **utworzy `out/` w projekcie** — to zaśmieca repozytorium. Zawsze podawaj
  `-o` wskazujący na `$TMPDIR` albo katalog roboczy projektu, nie korzeń.
- Wszystkie próby i pliki pośrednie trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nigdy w
  katalogu projektu ani w `~`. Przykład sesji roboczej: `mkdir -p "$TMPDIR/df" && cd "$TMPDIR/df"`.
- Pliki wynikowe dostają **tę samą nazwę co wejściowe**, tyle że w katalogu `-o` — przy przetwarzaniu
  wielu plików uważaj na kolizje nazw z różnych katalogów źródłowych.

## 4. Przegląd opcji

| Flaga | Działanie |
|---|---|
| `<FILES>...` | jeden lub więcej plików WAV (argumenty pozycyjne, bez flagi) |
| `-o, --output-dir DIR` | katalog wyjściowy (domyślnie `out` w CWD); nazwy plików zachowane |
| `-a, --atten-lim-db N` | limit tłumienia w dB: `0` = brak redukcji (kopia wejścia), `100` (domyślnie) = pełna redukcja; wartości pośrednie mieszają sygnał odszumiony z oryginałem |
| `--pf` | włącza post-filter (dodatkowe, delikatne tłumienie rezydualnego szumu po głównej sieci) |
| `--pf-beta N` | siła post-filtra (domyślnie 0,02); wyższa = mocniejsze tłumienie |
| `-D, --compensate-delay` | kompensuje opóźnienie STFT i lookahead modelu — konieczne przy synchronizacji z wideo |
| `--reduce-mask N` | dla wielu kanałów: redukcja maski przez `max` (1, domyślnie) albo `mean` (2) |
| `--min-db-thresh N` | próg SNR uruchamiający dekoder DNN (domyślnie −15) |
| `--max-db-erb-thresh N` / `--max-db-df-thresh N` | progi SNR dekodera ERB/DF (domyślnie 35) — strojenie zaawansowane |
| `-m, --model PLIK` | ścieżka do własnego modelu `.tar.gz` (opcjonalna, patrz sekcja 2) |
| `-v`, `-vv` | zwiększa gadatliwość logów |
| `-V, --version` / `-h, --help` | wersja / pomoc |

**Wymóg formatu (zweryfikowany 29.09.2026):** wejście musi być WAV 16-bit PCM albo 32-bit float.
Pliki **24-bit i 32-bit signed-integer** kończą się paniką Rust `TooWide`
(`libDF/src/wav_utils.rs:87`). Zawsze konwertuj wejście do 16-bit przed podaniem (sekcja 5, przepis 2).

### Jak działa (dla świadomego strojenia progów)

DeepFilterNet pracuje dwustopniowo. Najpierw dekoder **ERB** (skala pasm słuchowych) tłumi szum
szerokopasmowy w dziedzinie obwiedni, potem stopień **DF** (deep filtering) rekonstruuje drobną
strukturę widma tam, gdzie mowa jest silniejsza od szumu. Progi z sekcji opcji sterują, kiedy każdy
stopień w ogóle się uruchamia:

- `--min-db-thresh` (−15) — poniżej tego lokalnego SNR sieć DNN nie liczy nowej maski, tylko podtrzymuje
  poprzednią; obniżenie każe pracować także przy bardzo słabym sygnale (więcej tłumienia, wolniej).
- `--max-db-erb-thresh` i `--max-db-df-thresh` (oba 35) — powyżej tego SNR dany dekoder przestaje
  ingerować, bo sygnał i tak jest czysty. Podniesienie każe dłużej „poprawiać" nawet dobry sygnał.

W praktyce zostaw je domyślne. Ruszaj dopiero, gdy `-a`, `--pf` i `--pf-beta` nie dają rady, i zawsze
sprawdzaj efekt słuchowo — to strojenie zaawansowane, nie codzienne pokrętła.

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Pliki próbne (wygenerowane i przetworzone 29.09.2026): ton 440 Hz zmieszany z szumem białym (`sox …
synth`, 16-bit, 48 kHz, mono) o RMS wejścia **0,363692** — używany do porównań ilościowych RMS
(przepisy 1, 4, 5); oraz realne nagranie mowy z Pipera (`pl_PL-gosia-medium`, polskie zdanie, 22,05 kHz)
z dodaną ciszą wiodącą i szumem białym — używane do przepisów mowy (3, 11). Liczby w obrębie jednego
przepisu pochodzą z tej samej mieszanki, więc są porównywalne.

### Przepis 1. Podstawowe odszumianie (bez podawania modelu)
```bash
deep-filter -o "$TMPDIR/df/out" "$TMPDIR/df/mieszanka.wav"
```
Wynik próby: **0,33 s** dla pliku 3-sekundowego (RTF ≈ 0,11). RMS spadł z **0,363692 → 0,001714**
(na sygnale ton+szum, gdzie ton też nie jest mową, więc tłumiony jest niemal cały sygnał). Potwierdza,
że wbudowany model działa bez żadnej konfiguracji.

### Przepis 2. Konwersja do wymaganego formatu 16-bit
```bash
sox oryginal.wav -b 16 "$TMPDIR/df/wejscie16.wav"
```
Pierwszy krok zawsze, gdy źródło może mieć inną głębię bitową (24-bit i 32-bit int → panika `TooWide`,
patrz sekcja 8). Koszt konwersji pomijalny. 32-bit float `deep-filter` przyjmuje, ale wypisuje
ostrzeżenia `Possible clipping detected` — bezpieczniej normalizować do 16-bit.

### Przepis 3. Odszumianie realnego nagrania mowy
```bash
deep-filter -o "$TMPDIR/df/out" "$TMPDIR/df/mowa2.wav"
```
Na 7,1 s nagraniu mowy (Piper + cisza wiodąca + szum): **0,55 s** (RTF ≈ 0,077), długość i
częstotliwość próbkowania zachowane. **Uwaga metodyczna, potwierdzona pomiarem:** globalny RMS całego
pliku zmienił się tylko z **0,080 → 0,074** (ok. 7%), bo większość energii to mowa, nie szum. Do oceny
skuteczności na mowie **słuchaj nagrania** albo mierz RMS *fragmentu ciszy* (przepis 11) — nie polegaj
na jednej liczbie RMS całego pliku, bo maskuje ona efekt.

### Przepis 4. Regulacja siły odszumiania (`-a`)
```bash
deep-filter -a 20 -o "$TMPDIR/df/lekko" "$TMPDIR/df/mieszanka.wav"   # delikatnie
deep-filter -a 60 -o "$TMPDIR/df/srednio" "$TMPDIR/df/mieszanka.wav"
deep-filter -a 100 -o "$TMPDIR/df/pelne" "$TMPDIR/df/mieszanka.wav"  # domyślne
```
Wynik próby (ta sama mieszanka, RMS wejścia 0,363692): RMS wyjścia rośnie monotonicznie wraz z
obniżeniem limitu — **`a=0` → 0,363692** (brak redukcji, kopia wejścia), **`a=20` → 0,036444**,
**`a=60` → 0,001802**, **`a=100` → 0,001714** (domyślne). Widać, że powyżej ~60 dB krzywa się wypłaszcza.
Wartości pośrednie (40–80 dB) stosuj, gdy pełna redukcja brzmi zbyt „sucho"/sztucznie na konkretnym głosie.

### Przepis 5. Post-filter i jego siła (`--pf`, `--pf-beta`)
```bash
deep-filter --pf --pf-beta 0.05 -o "$TMPDIR/df/pf" "$TMPDIR/df/mieszanka.wav"
```
Wynik próby: RMS **0,001007** — post-filter z `beta=0,05` tłumi rezydualny szum mocniej niż samo
`a=100` (0,001714). Domyślne `--pf-beta` to 0,02; podnoś je ostrożnie, bo zbyt mocny post-filter
wprowadza „pompowanie" tła. Testuj na docelowym materiale — efekt zależy od charakteru szumu.

### Przepis 6. Kompensacja opóźnienia do synchronizacji z wideo (`-D`)
```bash
deep-filter -D -o "$TMPDIR/df/sync" "$TMPDIR/df/mieszanka.wav"
```
Wynik próby: długość wyjścia **2,97 s** wobec **3,00 s** wejścia — `-D` przycina opóźnienie STFT i
lookahead modelu (rząd dziesiątek ms). **Zawsze używaj `-D`, gdy odszumiona ścieżka wróci do montażu
wideo** — bez tej flagi dźwięk będzie przesunięty względem obrazu o czas lookahead.

### Przepis 7. Praca wsadowa — wiele plików w jednym wywołaniu
```bash
deep-filter -o "$TMPDIR/df/out" plik1.wav plik2.wav plik3.wav
```
Wynik próby: plik 3 s + plik 60 s przetworzone **łącznie w 3,33 s** (model ładowany raz, nie per plik).
Każdy plik trafia do `-o` pod swoją oryginalną nazwą. Naturalny sposób odszumienia całej serii nagrań
z jednej sesji bez pętli powłoki.

### Przepis 8. Materiał wielokanałowy (`--reduce-mask`)
```bash
deep-filter --reduce-mask 2 -o "$TMPDIR/df/stereo" "$TMPDIR/df/stereo16.wav"
```
Wynik próby: wejście 2-kanałowe daje wyjście 2-kanałowe; `--reduce-mask 2` (mean) uśrednia maskę
tłumienia między kanałami zamiast brać maksimum (`1`, domyślnie). `mean` daje spójniejszą przestrzeń
stereo, `max` jest agresywniejszy w tłumieniu. Dla mowy stereo z jednego źródła `mean` zwykle brzmi lepiej.

### Przepis 9. Pełny obieg z wideo: wyodrębnij → odszum → złóż z powrotem
```bash
ffmpeg -i wejscie.mp4 -vn -ar 48000 -ac 1 -c:a pcm_s16le "$TMPDIR/df/audio.wav"
deep-filter -D -o "$TMPDIR/df/clean" "$TMPDIR/df/audio.wav"
ffmpeg -i wejscie.mp4 -i "$TMPDIR/df/clean/audio.wav" -map 0:v -map 1:a -c:v copy -shortest wynik.mp4
```
`ffmpeg` wyciąga ścieżkę od razu w 16-bit PCM 48 kHz (spełnia wymóg formatu), `-D` kompensuje opóźnienie,
a końcowe złożenie kopiuje obraz bez rekompresji (`-c:v copy`). Bez `-D` dźwięk „ucieknie" obrazowi.

### Przepis 10. Wizualna weryfikacja przez spektrogram (przed/po)
```bash
sox "$TMPDIR/df/mieszanka.wav" -n spectrogram -o "$TMPDIR/df/przed.png"
deep-filter -o "$TMPDIR/df/out" "$TMPDIR/df/mieszanka.wav"
sox "$TMPDIR/df/out/mieszanka.wav" -n spectrogram -o "$TMPDIR/df/po.png"
```
Gdy sama liczba RMS nie przekonuje (na mowie mówi niewiele, przepis 3), porównanie spektrogramów obok
siebie jest najszybszym dowodem dla człowieka akceptującego materiał: widać, czy szerokopasmowa „mgła"
szumu zniknęła, a poziome pasma harmoniczne mowy zostały.

### Przepis 11. Test skuteczności na fragmencie ciszy
```bash
sox "$TMPDIR/df/mowa2.wav"          "$TMPDIR/df/cp.wav"  trim 0 0.45   # cisza wiodąca
sox "$TMPDIR/df/out/mowa2.wav"      "$TMPDIR/df/cpo.wav" trim 0 0.45
sox "$TMPDIR/df/cp.wav"  -n stat 2>&1 | grep RMS
sox "$TMPDIR/df/cpo.wav" -n stat 2>&1 | grep RMS
```
Wynik próby: RMS ciszy wiodącej spadł z **0,022959 → 0,000070**, czyli o **~99,7%** — podczas gdy RMS
całego pliku zmienił się tylko o 7% (przepis 3). To jest rzetelny ilościowy pomiar na mowie: porównuj
RMS *ciszy* przed i po, bo tam efekt jest widoczny, a nie jest zaburzony energią mowy. Najlepiej mierz
fragment ciszy między zdaniami albo przed pierwszym słowem.

### Przepis 12. Pomiar RTF na dłuższym materiale
```bash
/usr/bin/time -v deep-filter -o "$TMPDIR/df/out" "$TMPDIR/df/long_mix.wav" 2>&1 | grep Elapsed
```
Wynik próby: **3,10 s** dla pliku **60 s** (RTF ≈ 0,052 — na dłuższych plikach RTF jest jeszcze lepszy
niż na krótkich, bo koszt startu binarki amortyzuje się). Godzina nagrania to rząd 3 minut CPU.

### Przepis 13. Nagranie o innej częstotliwości próbkowania (16/44,1 kHz)
```bash
deep-filter -o "$TMPDIR/df/out" "$TMPDIR/df/mix16k.wav"   # wejście 16 kHz
sox --i -r "$TMPDIR/df/out/mix16k.wav"                     # 16000
```
Wynik próby: wejście 16 kHz daje wyjście **16 kHz**, wejście 44,1 kHz → **44,1 kHz** — `deep-filter`
**zachowuje częstotliwość próbkowania wejścia**. Model działa wewnętrznie na 48 kHz i przepróbkowuje
przezroczyście w obie strony, więc nie musisz ręcznie konwertować telefonicznego nagrania 16 kHz do
48 kHz przed odszumianiem ani z powrotem po. Konwertuj tylko głębię bitową (do 16-bit), nie SR.

### Przepis 14. Protokół decyzji o sile odszumiania
```bash
for a in 40 60 80 100; do deep-filter -a $a -o "$TMPDIR/df/a$a" "$TMPDIR/df/mowa.wav"; done
# odsłuchaj kolejno; wybierz najniższe -a, przy którym szum tła znika, a mowa brzmi naturalnie
```
Wygeneruj kilka wariantów `-a`, odsłuchaj je po kolei i wybierz **najniższą** wartość, przy której szum
znika — niższe `-a` mniej ryzykuje „suchym", przetworzonym brzmieniem mowy. Domyślne 100 dB to
maksimum, nie „wartość zalecana". Dla lektora/wywiadu punkt wyjścia to 60–80 dB; przy silnym szumie
podnoś, przy delikatnym obniżaj. Decyzję podejmij uchem, nie liczbą RMS (przepisy 3, 11).

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `ffmpeg`/`ffprobe` | wyodrębnienie ścieżki z wideo w 16-bit (`-c:a pcm_s16le`) i złożenie z powrotem (przepis 9) |
| `sox` | konwersja głębi bitowej przed odszumianiem (przepis 2), pomiar RMS/spektrogram do weryfikacji |
| `whisperx` | transkrypcja po odszumianiu — czystszy sygnał zwykle daje trafniejszy zapis |
| `demucs` | separacja muzyki — zadanie ROZŁĄCZNE z DeepFilterNet; nie myl (sekcja 1) |
| `python-lektor-chatterbox`, `python-lektor-voxcpm` | oczyszczenie próbki głosu PRZED klonowaniem |
| `pyloudnorm` (w `python-dzwiek`) | wyrównanie głośności — zawsze PO odszumieniu, nie przed |
| `piper` | generowanie syntetycznego materiału testowego/roboczego bez nagrywania |

Przykładowy potok „nagranie → czysty transkrypt": wyodrębnij dźwięk, odszum, wyrównaj głośność,
przepisz:
```bash
ffmpeg -i wywiad.mp4 -vn -ar 48000 -ac 1 -c:a pcm_s16le "$TMPDIR/df/a.wav"
deep-filter -a 80 -o "$TMPDIR/df/clean" "$TMPDIR/df/a.wav"          # odszum PRZED normalizacją
# pyloudnorm (python-dzwiek) do −16 LUFS, potem:
whisperx "$TMPDIR/df/clean/a.wav" --language pl --output_dir "$TMPDIR/df/txt"
```
Kolejność jest istotna: odszumianie przed normalizacją i przed transkrypcją. `whisperx` na czystszym
sygnale rzadziej myli słowa w miejscach, gdzie szum tła maskował końcówki wyrazów.

`bramka` nie dotyczy tego narzędzia — DeepFilterNet nie jest narzędziem do kodu, tylko do dźwięku.

## 7. Wydajność

| Materiał | Czas | RTF |
|---|---|---|
| plik 3 s | 0,33 s | ≈ 0,11 |
| plik 60 s | 3,10 s | ≈ 0,052 |
| wsad 3 s + 60 s (jeden przebieg) | 3,33 s | model ładowany raz |

- RTF poprawia się na dłuższych plikach — koszt startu binarki i załadowania modelu jest stały,
  więc amortyzuje się na materiale liczonym w minutach. Odszumianie nie jest wąskim gardłem potoku.
- Praca wsadowa (wiele plików w jednym wywołaniu) jest tańsza niż pętla powłoki, bo model ładuje się raz.
- **Kolejność w potoku:** odszum **przed** wyrównaniem głośności (`pyloudnorm`). Normalizacja po
  odszumieniu unika wzmacniania szumu, który wpłynąłby na pomiar głośności, gdyby normalizować pierwszy.
- Standard produkcyjny: nie zostawiaj bezrefleksyjnie domyślnych 100 dB — kompromis 60–80 dB często
  brzmi naturalniej, a różnica w RMS powyżej 60 dB jest już niewielka (przepis 4).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `panicked … 'TooWide', libDF/src/wav_utils.rs:87` | wejście 24-bit lub 32-bit signed-integer | `sox wejscie.wav -b 16 wyjscie.wav`, potem odszumiaj (przepis 2) |
| `WARN df::tract Possible clipping detected (1.000)` | wejście 32-bit float na granicy zakresu | działa, ale znormalizuj do 16-bit dla pewności |
| `No such file or directory (os error 2)` | zła ścieżka do pliku wejściowego | sprawdź ścieżkę; argumenty pozycyjne, bez flagi |
| katalog `out/` pojawił się w projekcie | brak `-o`, domyślny katalog to `out` w CWD | zawsze podawaj `-o "$TMPDIR/…"` (sekcja 3) |
| odszumiony dźwięk przesunięty względem wideo | brak `-D` (opóźnienie STFT/lookahead) | dodaj `-D` przy materiale do montażu (przepis 6) |
| nagranie brzmi „sucho"/nienaturalnie po odszumieniu | domyślne pełne tłumienie 100 dB za agresywne | obniż `-a` do 40–80 (przepis 4) |
| mowa straciła ciche detale, choć była w miarę czysta | odszumianie już czystego sygnału | pomiń krok albo użyj niskiego `-a`; sprawdzaj potrzebę (sekcja 1) |
| muzyka/instrumenty zniszczone | użyto DeepFilterNet do materiału muzycznego | to `demucs`, nie DeepFilterNet (sekcja 1) |

## 9. Checklista

- [ ] Wejście to WAV 16-bit PCM (sprawdź `sox --i plik.wav`; 24-bit/32-bit-int → panika `TooWide`).
- [ ] `-o` wskazuje `$TMPDIR` lub katalog roboczy, nie korzeń/projekt (inaczej `out/` ląduje w projekcie).
- [ ] Nagranie faktycznie ma szum tła (nie odszumiaj czystego sygnału rutynowo).
- [ ] Materiał do wideo → `-D` (kompensacja opóźnienia).
- [ ] Siła `-a` dobrana słuchowo (domyślne 100 dB bywa zbyt agresywne; 60–80 dB dla naturalności).
- [ ] Ocena skuteczności na mowie: odsłuch albo RMS ciszy między zdaniami, nie RMS całego pliku.
- [ ] Kolejność potoku: odszum → normalizacja głośności (`pyloudnorm`), nigdy odwrotnie.
- [ ] Wiele plików → jeden przebieg wsadowy, nie pętla (model ładuje się raz).
- [ ] Częstotliwość próbkowania jest zachowana — konwertuj tylko głębię bitową (do 16-bit), nie SR.
- [ ] Progi `--min-db-thresh`/`--max-db-*-thresh` domyślne, chyba że `-a`/`--pf` zawiodły i słychać potrzebę.
- [ ] Próby w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–3: podstawowe odszumianie bez modelu, konwersja do 16-bit,
   różnica między pomiarem RMS na tonie a na mowie.
2. **Strojenie brzmienia.** Przepisy 4–5: krzywa `-a` (gdzie się wypłaszcza), post-filter i `--pf-beta`;
   naucz się słyszeć „suchość" nadmiernego tłumienia.
3. **Weryfikacja.** Przepisy 10–11: spektrogram przed/po i RMS ciszy jako dwa niezależne dowody efektu.
4. **Decyzja o sile.** Przepis 14: protokół odsłuchu wariantów `-a` i wybór najniższej skutecznej
   wartości; dlaczego 100 dB to maksimum, a nie zalecenie.
5. **Wideo, wsad, częstotliwość.** Przepisy 6–7, 9, 13: `-D`, praca wsadowa, pełny obieg
   wyodrębnij→odszum→złóż z `ffmpeg`, zachowanie częstotliwości próbkowania (16/44,1/48 kHz).
6. **Przypadki brzegowe.** Przepis 8, sekcja 8: wielokanałowość i `--reduce-mask`, panika `TooWide`
   (24-bit/32-bit int), domyślny katalog `out/`.
7. **Potok produkcyjny.** Ustal miejsce DeepFilterNet w łańcuchu audio serwera: przed `whisperx`,
   przed klonowaniem głosu (`python-lektor-chatterbox`), przed `pyloudnorm`; rozgraniczenie z `demucs`.
   Zaawansowane strojenie progów ERB/DF (sekcja „Jak działa") tylko gdy `-a`/`--pf` nie wystarczają.

## 11. Licencja

DeepFilterNet — do wyboru **MIT** albo **Apache-2.0** (pliki `LICENSE-MIT` i `LICENSE-APACHE` w katalogu
programu). Wolne, użycie komercyjne bez ograniczeń, modyfikacja i redystrybucja pod warunkiem zachowania
noty. Model wkompilowany w binarkę podlega tej samej licencji.
