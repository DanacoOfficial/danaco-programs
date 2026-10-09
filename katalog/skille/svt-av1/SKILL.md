---
name: svt-av1
description: "Kodowanie wideo do AV1 koderem SVT-AV1 na serwerze Danaco (CPU, AVX-512): samodzielny SvtAv1EncApp 2.3 (Y4M/YUV → IVF) oraz — zalecane — biblioteka SVT-AV1 4.2 w ffmpeg9 (libsvtav1: MP4/MKV/WebM z dźwiękiem Opus/AAC). Dobór presetu (szybkość ↔ rozmiar), CRF i 10 bitów, strojenie VQ/PSNR/SSIM, synteza ziarna filmowego, ograniczony bitrate (capped CRF), VBR/CBR, GOP i klatki kluczowe pod strumieniowanie, szybkie dekodowanie, pomiar jakości VMAF/XPSNR, wsad i archiwizacja. Użyj, gdy pada „zakoduj do AV1”, „najmniejszy plik wideo na stronę”, „AV1 do WebM/MP4”, „archiwum filmów w AV1”, „jakość VMAF”, „który preset”, „film grain”. Dobór CRF automatycznie do progu VMAF — ab-av1; H.264/H.265 dla zgodności — ffmpeg9 (libx264/libx265); obraz AVIF — avifenc; strumień HLS/DASH — shaka-packager."
license: SVT-AV1 — BSD-3-Clause + grant patentowy Alliance for Open Media (AV1 bez opłat licencyjnych); FFmpeg — LGPL/GPL.
---

# SVT-AV1 — kodowanie wideo do AV1

## 1. Do czego służy, kiedy sięgać, a kiedy nie

AV1 to otwarty kodek wideo (Alliance for Open Media) — przy tej samej jakości daje pliki ok. 30–50%
mniejsze niż H.264 i 20–30% mniejsze niż H.265, bez opłat patentowych. SVT-AV1 (Intel/Netflix) to
najszybszy praktyczny koder AV1 na CPU. Na serwerze są dwie drogi:

| Droga | Wersja | Wejście / wyjście | Kiedy |
|---|---|---|---|
| **`ffmpeg9 -c:v libsvtav1`** | biblioteka **SVT-AV1 4.2** | dowolny film → MP4/MKV/WebM z dźwiękiem | **domyślnie** — nowsza wersja, dźwięk, kontenery, filtry |
| `SvtAv1EncApp` | 2.3.0 | surowe Y4M/YUV → IVF (sam obraz) | testy kodera, eksperymenty z parametrami, potoki z surowym wideo |

Zmierzone (01.10.2026, klip testowy 1280×720, 25 kl./s, 4 s, 10 bitów, CRF 35):

| Preset (`SvtAv1EncApp`) | Czas | Rozmiar | VMAF |
|---|---:|---:|---:|
| 12 (w 10 bitach działa jako 11) | 0,33 s | 1 505 KB | — |
| 10 | 0,45 s | 1 262 KB | 96,43 |
| 8 | 0,87 s | 1 043 KB | 96,92 |
| 6 | 2,00 s | 1 006 KB | — |

`ffmpeg9` z libsvtav1, preset 8, CRF 35, 10 bitów, `tune=0`, Opus 96 kb/s: **0,55 s**, 1,3 MB MP4.
Wniosek: preset 8 to dobry kompromis (2× wolniej niż 10, ok. 17% mniejszy plik); preset 6 daje już
niewiele mniej przy 2,3× dłuższym czasie; poniżej 6 — tylko do archiwum, gdy czas nie gra roli.

Kiedy sięgać:
- wideo na stronę WWW (`<video>` z AV1 i zapasowym H.264), tła wideo, prezentacje produktu;
- archiwum nagrań (mniejsze pliki przy tej samej jakości);
- materiały do platform obsługujących AV1 (YouTube przyjmuje AV1, przeglądarki: Chrome, Firefox,
  Edge, Safari od 17 na sprzęcie z dekoderem).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| Maksymalna zgodność (stare telefony, Smart TV, programy biurowe, e-mail) | `ffmpeg9 -c:v libx264` | H.264 odtworzy wszystko |
| Automatyczny dobór CRF do docelowej jakości | `ab-av1` (skill `ab-av1`) | szuka CRF dla zadanego VMAF |
| Montaż, cięcie | `ffmpeg9`, `melt`, `auto-editor` | AV1 tylko jako format dostawy |
| Obraz statyczny | `avifenc` (AVIF) | to obraz, nie wideo |
| HLS/DASH z wieloma jakościami | `ffmpeg9` + `shaka-packager` (skill `shaka-packager`) | pakowanie strumieni |
| Kodowanie sprzętowe | brak GPU na serwerze | — |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| `SvtAv1EncApp` | `/danaco-nexus/danaco-programs/bin/SvtAv1EncApp` (SVT-AV1 v2.3.0) |
| FFmpeg z libsvtav1 4.2 | `/danaco-nexus/danaco-programs/bin/ffmpeg9` → `/danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin/ffmpeg` |
| `ffprobe9` | analiza wyników |
| VMAF, XPSNR, SSIM, PSNR | filtry `ffmpeg9` (`libvmaf`, `xpsnr`, `ssim`, `psnr`) |
| `ab-av1` | automatyczny dobór CRF (skill `ab-av1`) |

Uwaga: od 02.10.2026 `ffmpeg` w `bin/` to ta sama kompilacja 9.0.2 co `ffmpeg9` (z `libsvtav1`); stary 7.0.2 usunięto.

## 3. Pliki tymczasowe i cache

Surowe Y4M są ogromne (4 s 720p 10-bit = 276 MB) — twórz je w `$TMPDIR` albo przekazuj potokiem
(`ffmpeg9 … -f yuv4mpegpipe - | SvtAv1EncApp -i stdin …`). Wyniki w katalogu projektu. Koder nie
używa pamięci podręcznej na dysku.

## 4. Parametry — najważniejsze

| Parametr (`SvtAv1EncApp` / ffmpeg9) | Znaczenie | Typowo |
|---|---|---|
| `--preset` / `-preset` | 0 (najwolniej, najlepiej) … 13 (najszybciej); w 10 bitach maks. 11 | 8 (dostawa), 6 (archiwum), 10–12 (podglądy) |
| `--crf` / `-crf` | 1–63, niżej = lepiej i większy plik | 30–35 WWW, 24–28 archiwum, 38–45 tła i miniatury |
| `--input-depth 10` / `-pix_fmt yuv420p10le` | 10 bitów — mniej pasm w gradientach, zwykle mniejszy plik | zawsze, gdy odbiorca obsługuje AV1 (wszyscy dekodują Main 10) |
| `--tune` / `-svtav1-params tune=` | 0 = VQ (percepcyjnie), 1 = PSNR, 2 = SSIM | 0 do oglądania; 1 do pomiarów |
| `--film-grain` / `film-grain=` | 1–50: usuń ziarno przed kodowaniem i odtwórz je syntetycznie w dekoderze | 8–15 dla materiału filmowego z ziarnem |
| `--keyint` / `-g` | odstęp klatek kluczowych | ok. 2–5 s (`-g 120` przy 24–30 kl./s); streaming: równe segmenty |
| `--scd` | wykrywanie zmiany sceny (klatki kluczowe na cięciach) | 1 dla montowanego materiału |
| `--mbr` / `mbr=` | maksymalny bitrate przy CRF (capped CRF) | strony z limitem łącza |
| `--rc 1/2`, `--tbr` | VBR / CBR z docelowym bitrate | streaming na żywo, limity platform |
| `--fast-decode 1–2` | łatwiejsze dekodowanie (słabsze urządzenia) | telefony z dekodowaniem programowym |
| `--lp` | liczba rdzeni (0 = wszystkie) | ogranicz na współdzielonym serwerze |

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

### Przepis 1. Film do AV1 w MP4 (zalecana droga)

```bash
ffmpeg9 -y -i wejscie.mp4 -c:v libsvtav1 -preset 8 -crf 35 -pix_fmt yuv420p10le \
  -svtav1-params tune=0 -c:a libopus -b:a 96k wynik-av1.mp4
```

Sprawdzone: 4 s 720p → 0,55 s, 1,3 MB, `av1,yuv420p10le` + `opus`. Dziennik biblioteki pokazuje
konfigurację (`SVT-AV1 Encoder Lib v4.2.0`, `preset / tune … : 8 / VQ`, `BRC mode / rate factor : CRF / 35`)
— warto go przejrzeć przy pierwszym kodowaniu, czy parametry dotarły do kodera. MP4 z Opusem odtwarzają
przeglądarki; dla maksymalnej zgodności dźwięku użyj `-c:a aac -b:a 128k`. WebM: `wynik.webm` z Opus.

### Przepis 2. Koder samodzielny na surowym wideo

```bash
ffmpeg9 -y -i zrodlo.mp4 -pix_fmt yuv420p10le -strict -1 zrodlo.y4m
SvtAv1EncApp -i zrodlo.y4m -b wynik.ivf --preset 8 --crf 35 --progress 0
ffmpeg9 -y -i wynik.ivf -i zrodlo.mp4 -map 0:v -map 1:a -c:v copy -c:a libopus -b:a 96k wynik.mkv   # mux z dźwiękiem
```

Potokiem bez pliku pośredniego: `ffmpeg9 -i zrodlo.mp4 -pix_fmt yuv420p10le -strict -1 -f yuv4mpegpipe - |
SvtAv1EncApp -i stdin -b wynik.ivf --preset 8 --crf 35`. W 10 bitach preset 12 jest obniżany do 11
(widać w dzienniku `preset … : 11`).

### Przepis 3. Pomiar jakości VMAF

```bash
ffmpeg9 -i wynik.mp4 -i oryginal.mp4 -lavfi \
  "[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]libvmaf=n_threads=8" -f null - 2>&1 | grep "VMAF score"
```

Pierwsze wejście = kodowany, drugie = wzorzec; rozdzielczość i liczba klatek muszą się zgadzać (inaczej
najpierw `scale`). Wyniki próby: preset 10 → 96,43, preset 8 → 96,92 (CRF 35). Progi: VMAF ≥ 95 —
nieodróżnialne w typowym oglądaniu; 90–95 — dobre; < 85 — widoczne artefakty. Szybsza alternatywa:
`xpsnr` (filtr `xpsnr` w ffmpeg9).

### Przepis 4. Dobór CRF — ręcznie albo ab-av1

Ręcznie: zakoduj 10–20 s reprezentatywnego fragmentu z CRF 30, 35, 40, zmierz VMAF (przepis 3) i rozmiar,
wybierz najwyższe CRF spełniające próg. Automatycznie: `ab-av1 crf-search -i wejscie.mp4 --min-vmaf 95
--preset 8` (skill `ab-av1`) — robi to samo na próbkach i podaje CRF.

### Przepis 5. Wideo na stronę: AV1 + zapasowy H.264

```bash
ffmpeg9 -y -i film.mp4 -an -c:v libsvtav1 -preset 6 -crf 38 -pix_fmt yuv420p10le -g 120 film-av1.mp4
ffmpeg9 -y -i film.mp4 -an -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart film-h264.mp4
```

```html
<video autoplay muted loop playsinline poster="film.jpg">
  <source src="film-av1.mp4" type='video/mp4; codecs="av01.0.05M.10"'>
  <source src="film-h264.mp4" type="video/mp4">
</video>
```

Tło wideo bez dźwięku (`-an`) i z wyższym CRF — nikt nie przygląda się szczegółom. `+faststart` dla H.264
przenosi indeks na początek (odtwarzanie przed pobraniem całości); dla AV1 w MP4 dodaj to samo.

### Przepis 6. Archiwum nagrań (jakość ponad czas)

```bash
ffmpeg9 -y -i nagranie.mov -c:v libsvtav1 -preset 4 -crf 26 -pix_fmt yuv420p10le \
  -svtav1-params tune=0:film-grain=8:film-grain-denoise=1:scd=1 -c:a flac nagranie-archiwum.mkv
```

Preset 4 jest kilka razy wolniejszy od 8 — uruchamiaj w tle z `nice -n 10` i limitem rdzeni
(`-svtav1-params lp=8`). Dźwięk bezstratnie (FLAC) w MKV. Ziarno: `film-grain` z `film-grain-denoise=1` zmniejsza plik materiałów
z szumem (kamera w słabym świetle, taśma), a dekoder dodaje ziarno z powrotem (szczegóły i pomiar —
przepis 17). Oryginał zachowaj, dopóki nie obejrzysz wyniku — AV1 jest formatem dostawy, nie kopią
zapasową materiału źródłowego.

### Przepis 7. Limit bitrate przy stałej jakości (capped CRF)

```bash
ffmpeg9 -y -i in.mp4 -an -c:v libsvtav1 -preset 10 -crf 25 -pix_fmt yuv420p10le -svtav1-params mbr=800 cap.mp4
```

Sprawdzone na trudnym materiale testowym (`testsrc2`, dużo detali): CRF 25 bez limitu → **5,74 Mb/s**,
z `mbr=800` → **0,79 Mb/s** (dziennik: `BRC mode … capped CRF / 25.00 / 800`). Capped CRF trzyma jakość
w łatwych scenach i obcina szczyty w trudnych — dobry wybór dla wideo na stronę, gdy łącze odbiorcy
jest ograniczone.

### Przepis 8. VBR/CBR z docelowym bitrate

```bash
ffmpeg9 -y -i in.mp4 -an -c:v libsvtav1 -preset 10 -b:v 600k -pix_fmt yuv420p10le -svtav1-params rc=1 vbr.mp4   # VBR
# rc=2 — CBR (transmisje na żywo); --tbr w SvtAv1EncApp
```

Sprawdzone: cel 600 kb/s, wynik 1,06 Mb/s na 4-sekundowym klipie — na bardzo krótkich plikach kontrola
bitrate nie zdąży się ustabilizować; na minutach materiału trafia blisko celu. Do plików na stronę
lepszy CRF lub capped CRF (przepis 7); VBR/CBR tam, gdzie platforma wymaga bitrate.

### Przepis 9. Klatki kluczowe pod strumieniowanie i przewijanie

```bash
ffmpeg9 -y -i in.mp4 -c:v libsvtav1 -preset 8 -crf 35 -g 50 -pix_fmt yuv420p10le gop.mp4
ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 gop.mp4   # 0.000000 2.000000
```

`-g` (lub `--keyint`) = odstęp klatek kluczowych w klatkach: 25 kl./s × 2 s = 50 → klatki kluczowe co
2 s (sprawdzone). HLS/DASH: segmenty o stałej długości (np. 4 s) wymagają klatki kluczowej na początku
każdego segmentu — `-g` = kl./s × długość segmentu, `-svtav1-params scd=0` (bez dodatkowych klatek
na cięciach, żeby segmenty były równe). Pakowanie: skill `shaka-packager`.

### Przepis 10. Drabinka rozdzielczości (adaptacyjne strumieniowanie, warianty na stronę)

```bash
for h in 1080 720 480; do
  ffmpeg9 -y -i in.mp4 -vf scale=-2:$h -c:v libsvtav1 -preset 8 -crf 35 -pix_fmt yuv420p10le -g 100 -an v$h.mp4
done
```

Sprawdzone (2 s, materiał testowy): 1080p 1,22 MB, 720p 273 KB, 480p 113 KB. `scale=-2:h` zachowuje
proporcje z parzystą szerokością (856×480). Dla mniejszych rozdzielczości można obniżyć CRF o 2–4
(mniejszy obraz pokazuje artefakty wyraźniej przy powiększeniu w odtwarzaczu).

### Przepis 11. Wsad katalogu z kontrolą i cichym dziennikiem

```bash
export SVT_LOG=1                         # tylko błędy kodera (domyślnie SVT wypisuje kilkanaście wierszy na plik)
mkdir -p av1
for f in we/*.mp4; do
  ffmpeg9 -nostdin -y -loglevel error -i "$f" -c:v libsvtav1 -preset 8 -crf 35 -pix_fmt yuv420p10le \
    -svtav1-params tune=0 -c:a libopus -b:a 96k "av1/$(basename "${f%.*}").mp4" || echo "BŁĄD $f" >> bledy.txt
done
```

Sprawdzone: `SVT_LOG=1` wycisza dziennik biblioteki (0 wierszy); bez tego `-loglevel error` FFmpeg
nie ukrywa komunikatów SVT (`Svt[info]: …`). `-nostdin` chroni pętlę przed „zjadaniem” wejścia.

### Przepis 12. Materiał ekranowy (nagrania pulpitu, prezentacje)

Nagrania ekranu mają ostre krawędzie i tekst. SVT-AV1 ma narzędzia treści ekranowej, ale dla presetów
≥ 9 w trybie random access są wyłączone (dziennik: `Screen-content detection and tools are disabled
for RA mode coding at M9 and above`). Dla nagrań ekranu używaj presetu ≤ 8 i niższego CRF (28–32),
ewentualnie `-svtav1-params scm=1` (wymuszenie trybu ekranowego), a tekst sprawdź na klatce kontrolnej.

### Przepis 13. Porównanie kodeków na własnym materiale — metoda

Zmierzone na serwerze (6 s, 720p, materiał testowy z szumem, wzorzec H.264 CRF 10):

| Kodek | Ustawienia | Czas | Rozmiar | VMAF |
|---|---|---:|---:|---:|
| H.264 (`libx264`) | medium, CRF 23 | 0,82 s | 5,88 MB | 97,08 |
| H.265 (`libx265`) | medium, CRF 26, 10 bit | 1,33 s | 1,70 MB | 95,29 |
| AV1 (`libsvtav1`) | preset 8, CRF 34, 10 bit, tune=0 | 0,88 s | 2,64 MB | 96,61 |

Wniosek metodyczny: porównanie przy „podobnych” CRF nic nie mówi — każdy kodek ma inną skalę CRF,
a wynik zależy od treści (szum, ruch, animacja, ekran). Porównuj **przy tym samym VMAF**: dla każdego
kodeka znajdź CRF dający np. VMAF 95 na reprezentatywnym fragmencie (ab-av1 robi to dla AV1:
`ab-av1 crf-search --min-vmaf 95`; dla x264/x265 — kilka prób z przepisu 3) i dopiero wtedy porównaj
rozmiary. Typowo na prawdziwych nagraniach AV1 wygrywa z H.265 o kilkanaście procent, a z H.264 o
30–50%; na syntetycznym szumie bywa odwrotnie (jak wyżej).

### Przepis 14. Dobór CRF do rodzaju treści — punkty startowe

| Treść | CRF (AV1, 10 bit, preset 8) | Uwagi |
|---|---|---|
| Wideo tła strony (bez dźwięku, ruch kamery) | 38–45 | odbiorca nie skupia się na detalu; liczy się rozmiar |
| Film produktowy, reklama | 30–34 | ostre krawędzie produktu, logo |
| Wywiad, webinar (twarze, mało ruchu) | 32–36 | twarze dobrze znoszą kompresję |
| Nagranie ekranu, prezentacja z tekstem | 26–30, preset ≤ 8 | tekst pierwszy traci czytelność |
| Animacja 2D, motion design | 28–32 | płaskie kolory i krawędzie — sprawdź pasmowanie |
| Sport, szybki ruch, woda, liście | 28–32 | trudne dla każdego kodeka |
| Archiwum oryginałów | 22–26, preset 4–6 | jakość ponad rozmiar |

Zawsze potwierdź pomiarem (przepis 3) na 10–20 s najtrudniejszego fragmentu.

### Przepis 15. Ciąg `codecs` dla HTML i manifestów

```bash
ffprobe -v error -select_streams v -show_entries stream=profile,level,pix_fmt -of csv=p=0 k_av1.mp4
# Main,yuv420p10le,5
```

Ciąg AV1 ma postać `av01.P.LLT.DD`: profil (0 = Main), poziom dwucyfrowo z rzędem (`05M` = indeks
poziomu 5, czyli 3.1, tier Main), głębia (`10`). Dla wyniku powyżej: `av01.0.05M.10` — wpisz go
w `<source type='video/mp4; codecs="av01.0.05M.10"'>`, żeby przeglądarka bez dekodera AV1 od razu
wybrała zapasowy H.264 zamiast pobierać plik, którego nie odtworzy. 1080p zwykle daje poziom 8 (`08M`,
poziom 4.0), 4K — 12 (`12M`, 5.0).

### Przepis 16. Kodowanie w tle i kontrola postępu

```bash
nohup nice -n 10 ffmpeg9 -nostdin -y -i duzy.mov -c:v libsvtav1 -preset 6 -crf 30 -pix_fmt yuv420p10le   -svtav1-params lp=8:tune=0 -c:a libopus -b:a 128k duzy-av1.mkv -progress postep.txt > kodowanie.log 2>&1 &
grep -E 'out_time=|speed=' postep.txt | tail -2      # bieżący czas wyniku i prędkość (np. speed=0.8x)
```

`-progress plik` zapisuje postęp co sekundę (out_time, fps, speed) — można odczytać, ile zostało:
`pozostało ≈ (długość − out_time) / speed`. MKV jest odporny na przerwanie (plik częściowy da się
odtworzyć), MP4 bez zakończenia — nie; dla bardzo długich zadań koduj do MKV, a na końcu
`ffmpeg9 -i x.mkv -c copy -movflags +faststart x.mp4`.

### Przepis 17. Synteza ziarna filmowego — jak naprawdę działa w tej wersji

Zmierzone na materiale z szumem (6 s 720p, preset 8, CRF 34):

| Ustawienia | Rozmiar | VMAF |
|---|---:|---:|
| `film-grain=0` | 2 640 745 B | 96,61 |
| `film-grain=8` | 2 655 370 B | — |
| `film-grain=15` | 2 657 892 B | — |
| `film-grain=8:film-grain-denoise=1` | 2 586 336 B | 96,61 |

W SVT-AV1 4.x samo `film-grain=N` tylko **dodaje** opis ziarna do strumienia (plik nieco rośnie),
a szum nadal jest kodowany; zysk daje dopiero `film-grain-denoise=1` (odszumienie przed kodowaniem,
ziarno odtwarzane przez dekoder) — tu −2,1% przy tym samym VMAF. Na prawdziwym materiale filmowym
z wyraźnym ziarnem zysk jest zwykle większy (10–30%). Uwaga: VMAF „karze” syntetyczne ziarno, więc
ocena oczami jest tu ważniejsza niż metryka; do materiałów bez ziarna (animacja, ekran, czyste
studio) ziarna nie włączaj.

## 6. Integracja z innymi programami serwera

- `ffmpeg9`, `ffprobe9` — kodowanie z dźwiękiem, filtry, pomiary jakości (VMAF, XPSNR, SSIM).
- `ab-av1` — automatyczny dobór CRF do progu VMAF (skill `ab-av1`).
- `shaka-packager` — HLS/DASH z wariantów AV1 (i H.264 dla zgodności).
- `avifenc` — obrazy AVIF z tego samego kodeka (np. plakat `poster` do wideo).
- `wideo-metryki-i-pakowanie` (skill) — szerzej o metrykach i pakowaniu.
- `auto-editor`, `melt` — montaż przed kodowaniem; `verthor` — wersje pionowe.
- `ffmpeg-quality-metrics` — metryki VMAF/SSIM/PSNR klatka po klatce z raportem JSON (wykrywa pojedyncze złe sceny, których średnia nie pokaże).

## 7. Wydajność

- Presety (720p, 4 s): 12→0,33 s, 10→0,45 s, 8→0,87 s, 6→2,00 s; preset 4 i niżej — wielokrotnie dłużej.
- Biblioteka wykorzystuje AVX-512 (`asm level selected : up to avx512icl`) i wiele rdzeni; na
  współdzielonym serwerze ogranicz `lp=8` i uruchamiaj długie zadania z `nice -n 10`.
- Dekodowanie AV1 jest cięższe niż H.264 — dla słabych urządzeń `fast-decode=1`.
- 10 bitów kosztuje niewiele więcej czasu, a zwykle daje mniejszy plik przy tej samej jakości.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unknown encoder 'libsvtav1'` | użyty `ffmpeg` 7.0.2 zamiast `ffmpeg9` | `ffmpeg9` |
| Dziesiątki wierszy `Svt[info]` w wyjściu | dziennik biblioteki | `SVT_LOG=1` |
| `Non-RTC M10+ are meant for automation tooling usage. Visual artifacts may occur` | preset ≥ 10 | do dostawy preset ≤ 8–9; 10+ tylko podglądy i próby |
| Preset 12 działa jak 11 | ograniczenie dla 10 bitów | świadomie; 8 bitów, jeśli koniecznie 12 |
| Pasma w gradientach (niebo, tła) | 8 bitów, za wysokie CRF | `-pix_fmt yuv420p10le`, niższe CRF |
| Plik większy niż H.264 | za niskie CRF, preset 12 | CRF 32–38, preset 6–8 |
| Nie odtwarza się na starym iPhonie/TV | brak dekodera AV1 | zapasowy H.264 (przepis 5) |
| VMAF niemiarodajny | różne rozdzielczości/klatki wzorca i wyniku | `scale`, `setpts=PTS-STARTPTS`, ta sama liczba klatek |
| Segmenty HLS nierówne | klatki kluczowe na cięciach scen | `-g` stały, `scd=0` (przepis 9) |
| `film-grain` nie zmniejsza pliku | bez odszumienia ziarno jest tylko dodawane | `film-grain-denoise=1` (przepis 17) |
| Rozmyty tekst w nagraniu ekranu | narzędzia ekranowe wyłączone w presetach ≥ 9 | preset ≤ 8, CRF niższe (przepis 12) |

## 9. Checklista

- [ ] `ffmpeg9 -c:v libsvtav1` (nie SvtAv1EncApp), 10 bitów, `tune=0` do oglądania.
- [ ] Preset dobrany do celu: 8 dostawa, 6 lepsza kompresja, 4 archiwum; ≥ 10 tylko próby.
- [ ] CRF z pomiaru VMAF na fragmencie (≥ 95 dla materiałów klienta) albo `ab-av1`.
- [ ] Klatki kluczowe co 2–5 s; dla HLS/DASH stały GOP.
- [ ] Zapasowy H.264 dla zgodności (strona), `+faststart`.
- [ ] Wsad: `SVT_LOG=1`, `-nostdin`, kontrola kodu wyjścia, `nice`.
- [ ] Ziarno tylko z `film-grain-denoise=1` i tylko dla materiału z ziarnem; ocena oczami, nie samym VMAF.
- [ ] Ciąg `codecs` w `<source>` zgodny z profilem i poziomem z `ffprobe` (przepis 15).

## 10. Ścieżka nauki

Zasada: decyzje o presecie i CRF podejmuj na podstawie pomiaru (czas, rozmiar, VMAF) na fragmencie
właściwego materiału — liczby z tabel w tym skillu są punktem startu, nie gotową odpowiedzią.

1. Przepis 1 (MP4 z AV1) i 3 (VMAF) — podstawa każdego zlecenia wideo w AV1.
2. Przepis 4 i 7 — dobór jakości i limitu bitrate (oraz 13–14: porównanie kodeków, CRF do treści).
3. Przepisy 5, 9, 10 — strona, strumieniowanie, warianty.
4. Przepisy 6, 11, 12 — archiwum, wsad, nagrania ekranu.

## 11. Licencja

SVT-AV1 — BSD-3-Clause z grantem patentowym AOMedia; kodek AV1 jest wolny od opłat licencyjnych
(w przeciwieństwie do H.265). FFmpeg — LGPL/GPL (zależnie od kompilacji). Treści wideo — prawa autorskie
i wizerunek według materiału klienta.
