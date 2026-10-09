---
name: frei0r
description: "Ponad 100 efektów i przejść wideo frei0r (glow, cartoon, vignette, pixelizacja, kluczowanie, korekcje kolorów, przejścia miksujące dwa obrazy) w /usr/lib/frei0r-1, wywoływanych przez filtr `frei0r` w ffmpeg9 (nie w domyślnym ffmpeg 7) albo przez `melt`/Kdenlive/Shotcut jako usługi `frei0r.<nazwa>`. Sięgaj po ten skill, gdy potrzebny jest gotowy efekt/przejście wideo bez pisania własnego filtra shader/GLSL — pojedynczy efekt (blur, glow, winieta, pixelizacja, detekcja krawędzi) na jednym klipie albo przejście/blend między dwoma klipami w projekcie MLT."
---

# frei0r — biblioteka efektów i przejść wideo (ffmpeg9, melt)

## 1. Czym jest i kiedy po nią sięgać

frei0r to standard wtyczek wideo (pliki `.so` z API `f0r_*`), niezależny od programu. Na serwerze:
pakiet `frei0r-plugins` **2.5.5-1ubuntu1**, **160 plików** w `/usr/lib/frei0r-1/`; `melt` widzi
z nich **112 filtrów** (`frei0r.<nazwa>`) i **49 przejść/mikserów** dwuobrazowych (sprawdzone
02.10.2026: `melt -query filters | grep -c frei0r.`). To nie jest polecenie — zawsze przez gospodarza:

| Gospodarz | Kiedy | Parametry |
|---|---|---|
| `ffmpeg9` (filtr `frei0r`) | potok wsadowy, jeden plik → jeden plik, jedno wejście | pozycyjne, `filter_params=a\|b\|c`; zmiana w czasie przez `sendcmd` |
| `melt` (MLT 7.41) | przejścia między klipami, animacja klatek kluczowych, projekt `.mlt` do dalszej edycji w Kdenlive/Shotcut | nazwane lub indeksowe, animowalne `0=wartość;24=wartość` |

Filtr `frei0r` mają wszystkie ffmpeg na serwerze: `ffmpeg`/`ffmpeg9` (od 02.10.2026 to ten sam
ffmpeg 9.0.2) i systemowy `/usr/bin/ffmpeg` 8.0.1 (sprawdzone 02.10.2026: `vignette` przechodzi w obu).
Błąd „No such filter: 'frei0r'” oznacza obcy program spoza PATH Danaco, nie literówkę w nazwie efektu.

**Kiedy NIE używać:**
- Jest natywny filtr ffmpeg (`gblur`, `vignette`, `eq`, `curves`, `lut3d`, `chromakey`, `xfade`) —
  jest szybszy, pracuje w YUV i ma pełną dokumentację. Sięgaj po frei0r, gdy efektu nie ma natywnie
  (`cartoon`, `glow`, `baltan`, `distort0r`, `3dflippo`, tryby mieszania `softlight`/`grain_merge`
  w melt) albo gdy wynik ma trafić do projektu Kdenlive/Shotcut.
- Gradacja całej produkcji marki → LUT (`lutgen`, `lut3d` w ffmpeg9): powtarzalny i przenośny.
- Kluczowanie green screenu → natywne `chromakey` + `despill` w ffmpeg9; osoba bez green screenu →
  `rvm`. Wtyczki `bluescreen0r`/`select0r` dają twardszą krawędź.

## 2. Wiedza dziedzinowa: co decyduje o jakości efektu

1. **Przestrzeń barw.** Każda wtyczka frei0r pracuje w 8-bitowym RGBA (`melt -query
   filter=frei0r.glow` → `image_formats: rgba`). ffmpeg sam wstawia konwersję YUV→RGBA→YUV. Koszt
   jednej pętli konwersji zmierzony 02.10.2026 na klipie 1080p: **PSNR 51,4 dB** wobec źródła — tyle
   samo co gołe `format=rgba,format=yuv420p`, czyli niewidoczne. Ale materiał 10-bit (HDR, log)
   zostanie obcięty do 8 bit → pasmowanie w gradientach nieba. Dla 10-bit gradacji wybierz natywne
   filtry albo LUT.
2. **Parametry są względne.** Liczby zmiennoprzecinkowe mają konwencję 0–1 (np. `pixeliz0r`
   `Block width` = ułamek szerokości obrazu PODANEGO do filtra, nie piksele). Ten sam zapis daje
   inny wygląd po `crop` czy na innej rozdzielczości — przy zmianie rozdzielczości sprawdź ponownie.
3. **Efekty diagnostyczne domyślnie rysują po obrazie.** `levels` (`Show histogram`=1) i `curves`
   (`Show curves`=1) wypalają histogram/wykres w prawym dolnym rogu kadru. Zmierzone: `levels` z
   parametrami domyślnymi → PSNR 22,4 dB (zniszczony kadr), z `…|n` na pozycji „Show histogram” →
   51,4 dB (tożsamość). Zawsze wyłączaj nakładkę.
4. **Efekt ≠ semantyka.** `cartoon`, `sobel`, `glow` operują na gradientach jasności, nie na
   rozpoznaniu treści — nie wiedzą, gdzie jest twarz. Efekt ograniczony do fragmentu robisz przez
   `crop` + `overlay` (przepis 4).
5. **Dobry wynik** = efekt służy treści: winieta prowadzi oko do osoby, ale nie robi czarnych rogów;
   glow nie przepala skóry (sprawdź `signalstats` YMAX i odsetek pikseli 235+); pikselizacja
   anonimizuje naprawdę (twarz nie do rozpoznania), a nie dekoracyjnie.

## 3. Odczyt parametrów wtyczki — najpierw `melt -query`

```bash
melt -query filter=frei0r.vignette          # filtry
melt -query transition=frei0r.xfade0r       # przejścia
```
Daje YAML: indeks (`identifier: "0"`), tytuł, typ (`float`, `boolean`, `color`, `position`,
`string`), zakres, wartość domyślną i `animation: yes`. To kolejność dla `filter_params` w ffmpeg.
(`strings plik.so` też pokazuje nazwy, ale bez typów i wartości domyślnych.)

Parametry sprawdzone 02.10.2026 (kolejność = pozycja w `filter_params`):

| Wtyczka | Parametry (domyślne) | Uwagi |
|---|---|---|
| `glow` | Blur (0) | silnie rozjaśnia już przy 0: YAVG 108 → 158 na portrecie; parametr zmienia niewiele |
| `vignette` | aspect (0,5), clearCenter (0), soft (0,6) | clearCenter 0 → mocna winieta (YAVG 108 → 68); 0,8 → delikatna (107) |
| `pixeliz0r` | Block width (0,019), Block height (0,024), Pass-through alpha (n) | ułamek szerokości wejścia filtra |
| `letterb0xed` | Border Width (0,4), Transparency (n) | |
| `cartoon` | triplevel (1), diffspace (0,0039) | |
| `distort0r` | Amplitude (1), Frequency (0,005), Use Velocity (n), Velocity (0,5) | |
| `colgate` | Neutral Color (#7f7f7f), Color Temperature (0,433) | balans bieli wskazaniem neutralnej szarości |
| `balanc0r` | Neutral Color (#ffffff), Green Tint (0,133) | |
| `levels` | Channel, Input black/white, Gamma (0,25), Black/White output, **Show histogram (y)**, Histogram position | wyłącz histogram |
| `curves` | Channel, **Show curves (y)**, Graph position, … punkty | wyłącz wykres |
| `sharpness` | Amount (0,3), Size (0) | |
| `3dflippo` | 11 parametrów (obroty, tempo obrotu, środek, flagi) | |
| `nois0r`, `sobel`, `bw0r`, `baltan` | brak parametrów | |

Typy w zapisie ffmpeg (`filter_params`): liczba `0.5`; boolean `y`/`n`; kolor `R/G/B` w 0–1
(`0.6/0.5/0.4`) albo nazwa (`orange`) — oba sprawdzone na `colgate`; pozycja `X/Y`. Można podać
mniej wartości niż parametrów — reszta zostaje domyślna.

## 4. Przepisy

Materiał próbny we wszystkich pomiarach: portret 1920×1080, 25 kl./s, 75 klatek (zdjęcie z
`/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite`, powolny najazd `zoompan`), kodowanie
`libx264 -crf 18 -threads 8`.

### Przepis 1 — efekt w ffmpeg9 i porównanie z natywnym odpowiednikiem

```bash
ffmpeg9 -i we.mp4 -vf "frei0r=filter_name=vignette:filter_params=0.5|0.8|0.6" \
  -c:v libx264 -crf 18 wy.mp4
```
Czas całego przebiegu (dekodowanie + efekt + x264), 75 klatek 1080p, 02.10.2026:

| Wariant | Czas |
|---|---|
| bez efektu | 1,07 s |
| `vignette` natywny | 1,19 s |
| `frei0r` vignette | 1,48 s |
| `gblur=sigma=20` natywny | 0,92 s |
| `frei0r` glow 0,5 | 2,53 s |
| `frei0r` cartoon | 2,62 s |

Wniosek: frei0r kosztuje 0,4–1,5 s na 75 klatek 1080p (konwersja RGBA + pojedynczy wątek wtyczki);
przy kilku efektach w łańcuchu na długim materiale to już minuty — wtedy wybierz natywne odpowiedniki.

### Przepis 2 — efekt włączany w czasie i zmiana parametrów w trakcie (ffmpeg9)

```bash
# efekt tylko od 0,4 s
ffmpeg9 -i we.mp4 -vf "frei0r=filter_name=vignette:filter_params=0.5|0.8|0.6:enable='gte(t,0.4)'" wy.mp4
# zmiana parametrów w 0,4 s (filter_params ma flagę T = polecenie w czasie pracy)
ffmpeg9 -i we.mp4 -vf "sendcmd=c='0.4 frei0r filter_params 0.5|0.8|0.6',\
frei0r=filter_name=vignette:filter_params=0.5|0|0.6" wy.mp4
```
Sprawdzone: przy `sendcmd` klatka 5 ma YAVG 68 (mocna winieta), klatka 20 — 107 (delikatna).
`sendcmd` przełącza skokowo; płynna animacja parametru → `melt` (przepis 5).

### Przepis 3 — korekcja `levels`/`curves` bez wypalonego histogramu

```bash
# Channel|In black|In white|Gamma|Out black|Out white|Show histogram
ffmpeg9 -i we.mp4 -vf "frei0r=filter_name=levels:filter_params=0.3|0.05|0.95|0.25|0|1|n" wy.mp4
```
Kontrola: `ffmpeg9 -i wy.mp4 -vf "select=eq(n\,30)" -vframes 1 k.png` — prawy dolny róg nie może
zawierać wykresu. Prostsza i 10-bitowa alternatywa: natywne `colorlevels`/`curves`.

### Przepis 4 — efekt na fragmencie kadru (anonimizacja twarzy, tablicy rejestracyjnej)

```bash
ffmpeg9 -i we.mp4 -filter_complex \
  "[0:v]split[a][b];[b]crop=360:360:1140:20,frei0r=filter_name=pixeliz0r:filter_params=0.15|0.15[p];\
[a][p]overlay=1140:20" -c:v libx264 -crf 18 anon.mp4
```
Decyzja o sile: sprawdzone 02.10.2026 — blok 0,05 wycinka 360 px (≈ 18 px, ~8 bloków na szerokość
twarzy) zostawia twarz rozpoznawalną; 0,15 (≈ 54 px, 2–3 bloki) — nierozpoznawalną. Do anonimizacji
celuj w ≤ 3 bloki na szerokość twarzy i obejrzyj wynik w pełnej rozdzielczości. Obiekt ruchomy:
pozycję `crop`/`overlay` animuj wyrażeniem `t` albo wyznacz trajektorię (`sam3` daje maskę).

### Przepis 5 — `melt`: parametry, animacja i PUŁAPKA przecinka dziesiętnego

```bash
LC_NUMERIC=C melt we.mp4 -filter frei0r.vignette clearCenter=0.8 \
  -consumer avformat:wy.mp4 vcodec=libx264 crf=18
LC_NUMERIC=C melt we.mp4 out=24 -filter frei0r.vignette "clearCenter=0=0.1;24=0.9" \
  -consumer avformat:anim.mp4 vcodec=libx264 crf=18
```
**Pułapka potwierdzona 02.10.2026:** sesje na serwerze mają `LC_NUMERIC=pl_PL.UTF-8`. MLT czyta
liczby zgodnie z locale, więc `clearCenter=0.8` zostaje po cichu odczytane jako 0 — wynik
identyczny jak bez parametru (YAVG 74,76 dla 0, 0.1, 0.5, 0.8), żadnego ostrzeżenia. Działa
`LC_NUMERIC=C` z kropką (YAVG 108,7) albo przecinek `0,8` w locale polskim. Animacja `0=0.1;24=0.9`
bez `LC_NUMERIC=C` także nie działała (stała jasność 74,6), z nim — 82,8 → 108,5.
Od 02.10.2026 nakładka `/danaco-nexus/danaco-programs/bin/melt` sama ustawia `LC_NUMERIC=C` (i zdejmuje `LC_ALL`) —
sprawdzone: przy `LC_NUMERIC=pl_PL.UTF-8` w sesji `clearCenter=0.8` daje YAVG 125,0, a `0` — 88,1.
`LC_NUMERIC=C` przed `melt` zostaw w przepisach: chroni przy wywołaniu binarki MLT z pominięciem nakładki. Parametr można podać tytułem (`clearCenter`,
`Blur`) albo indeksem (`1=0.8`).

### Przepis 6 — przejście dwuobrazowe w melt (frei0r nie działa jako mikser w ffmpeg)

```bash
LC_NUMERIC=C melt a.mp4 out=49 b.mp4 -mix 25 -mixer frei0r.xfade0r "fader=0=0;24=1" \
  -consumer avformat:przejscie.mp4 vcodec=libx264 crf=18
```
Sprawdzone: 50 + 50 − 25 = 75 klatek; YAVG w klatkach 26/37/48 = 105,7 / 82,9 / 59,7 (płynne
przenikanie). **Bez animacji `fader` przejście frei0r nie postępuje** — dostaniesz cięcie na końcu
nakładki (klatka 37 = 107,5, czyli nadal pierwszy klip). Natywny mikser `luma` animuje się sam:
`-mix 25 -mixer luma` → 105,9 / 83,6 / 60,9. Do zwykłego przenikania używaj `luma`; frei0r — dla
trybów mieszania (`softlight`, `screen`, `multiply`, `grain_merge`, `sleid0r_wipe` itd.; lista
`melt -query transitions | grep frei0r`). W ffmpeg dwuwejściowe frei0r kończą się błędem
`More input link labels specified for filter 'frei0r' than it has inputs: 2 > 1` — tam przenikanie
robi natywne `xfade`, tryby mieszania — `blend=all_mode=softlight`.

### Przepis 7 — projekt do dalszej edycji w Kdenlive/Shotcut

```bash
LC_NUMERIC=C melt we.mp4 -filter frei0r.vignette clearCenter=0.8 -consumer xml:projekt.mlt
```
Plik `.mlt` zawiera filtr z parametrami; Kdenlive/Shotcut otworzą go z edytowalnym efektem. Render
później: `LC_NUMERIC=C melt projekt.mlt -consumer avformat:wy.mp4`.

### Przepis 8 — błędy i komunikaty

- `Could not find module 'nazwa'.` + `Error initializing filters` (ffmpeg9) — literówka albo brak `.so`.
- `No such filter: 'frei0r'` — wywołano `ffmpeg` zamiast `ffmpeg9`.
- `melt`: ostrzeżenia o module Qt i opcji libx264 `dc` — nieszkodliwe; nakładka `melt` ustawia
  `QT_QPA_PLATFORM=offscreen`.
- Parametr w melt „nie działa” — locale (przepis 5).

## 5. Typowe błędy i jak je rozpoznać

| Objaw w wyniku | Przyczyna | Naprawa |
|---|---|---|
| wykres/histogram w rogu kadru | `levels`/`curves` z nakładką domyślnie włączoną | `…\|n` na pozycji Show histogram/curves |
| zmiana parametru w melt nic nie zmienia | `LC_NUMERIC=pl_PL`, „0.8” → 0 | `LC_NUMERIC=C melt …` |
| przejście frei0r w melt jest twardym cięciem | nieanimowany `fader` | `fader=0=0;N=1` albo mikser `luma` |
| inny wygląd po zmianie rozdzielczości | parametry względne | dobierz ponownie na docelowym kadrze |
| pasmowanie na niebie po efekcie | 10-bit → 8-bit RGBA | natywne filtry / LUT w 10 bit |
| przepalona skóra po `glow` | glow rozjaśnia już przy 0 | `signalstats` (YMAX, YAVG), osłabienie `blend` z oryginałem |
| zamiana dwóch wartości daje dziwny efekt | parametry pozycyjne | kolejność z `melt -query filter=…` |

## 6. Weryfikacja wyniku

```bash
# parametry strumienia: frei0r nie zmienia rozmiaru ani klatkażu
ffprobe9 -v error -show_entries stream=width,height,nb_frames,r_frame_rate -of csv=p=0 wy.mp4
# jasność wybranej klatki (porównaj ze źródłem)
ffmpeg9 -v error -i wy.mp4 -vf "select=eq(n\,30),signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" -f null -
# straty względem źródła (efekt „tożsamościowy” ≈ 51 dB, wyraźny efekt ≪ 30 dB)
ffmpeg9 -i wy.mp4 -i we.mp4 -lavfi psnr -f null - 2>&1 | grep average
```
Uwaga: `metadata=print` wypisuje na poziomie info — przy `-v error` dodaj `:file=-`, inaczej nic nie
zobaczysz. Ostateczna bramka to podgląd klatki ze środka ujęcia w pełnej rozdzielczości.

## 7. Łączenie z innymi programami katalogu

- `ffmpeg9` (skill `ffmpeg-9`) — gospodarz filtrów, `sendcmd`, `crop`/`overlay`, natywne alternatywy.
- `melt` (program w katalogu, opis w skillu `shotcut`) — przejścia, animacja, projekty `.mlt` dla Kdenlive/Shotcut.
- `rvm`, `sam3` — maski osoby/obiektu, gdy efekt ma dotyczyć tylko tła albo tylko postaci
  (`alphamerge` + efekt frei0r na tle).
- `lutgen` (program) — gradacja kolorystyczna produkcji zamiast łańcucha korekt frei0r.
- `ffmpeg-quality-metrics` (program) — VMAF/SSIM po efekcie, gdy wynik idzie do finalnego kodowania.

## 8. Licencja

`frei0r-plugins`: w większości GPL-2.0-or-later (pojedyncze wtyczki MIT/LGPL). Licencja dotyczy
kodu wtyczek, nie wyprodukowanego wideo — użycie w materiałach klienckich jest bezpieczne.
`ffmpeg9` i MLT: GPL-2.0-or-later.
