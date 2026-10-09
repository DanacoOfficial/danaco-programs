---
name: ffmpeg-9
description: "FFmpeg 9.0 (ffmpeg9/ffprobe9) na serwerze Danaco — od 02.10.2026 także domyślny ffmpeg/ffprobe w PATH (FFmpeg 7 usunięto), do tekstu wypalonego w obraz (drawtext z fontfile=), kodera AV1 SVT-AV1, VVC, JPEG XL i libplacebo. Skill uczy pracy dostawczej: wyboru kodeka i CRF na podstawie VMAF (zmierzone na 1080p: H.264 CRF 23 = VMAF 95 przy 1,7 Mb/s, AV1 preset 6 CRF 30 = VMAF 95,7 przy 1,1 Mb/s), parametrów pod platformy (yuv420p, faststart, 48 kHz), typografii drawtext (rozmiar względem wysokości, cień/tło, płynne wejście, plik tekstu zamiast cytowania), napisów SRT (FontSize względem 288 linii – w pionie 1,8× większe), formatów 9:16 i 1:1 (rozmyte tło zamiast ucinania), dwuprzebiegowego loudnorm i diagnostyki. Sięgaj przy „wypal napis”, „przygotuj wersję na Reels/TikTok”, „zakoduj do AV1/H.264 dla web”, „jaki CRF”, „porównaj jakość”. Same metadane kontenera → mkvtoolnix/MP4Box; automatyczne szukanie CRF → ab-av1; GIF → gifski."
---

# FFmpeg 9.0 — kodowanie dostawcze, tekst i formaty społecznościowe

## 1. Która instalacja

Od 02.10.2026 `ffmpeg`/`ffprobe` z PATH (`/danaco-nexus/danaco-programs/bin`) i `ffmpeg9`/`ffprobe9` to **ten sam**
FFmpeg n9.0.2 (BtbN, `wideo/ffmpeg-9/program/bin`); dawny 7.0.2 static (bez `drawtext` i SVT-AV1) usunięto,
`qt-faststart` jest nakładką na `ffmpeg -movflags +faststart`. Trzecia kopia to systemowy `/usr/bin/ffmpeg`
8.0.1 — wywoływana tylko pełną ścieżką.

| | `ffmpeg` = `ffmpeg9` (n9.0.2) | `/usr/bin/ffmpeg` (8.0.1, Ubuntu) |
|---|---|---|
| `drawtext` (tekst w obrazie) | jest, **wymaga `fontfile=`** (bez niego: „impossible to find font information”) | jest |
| `libsvtav1`, `libaom-av1`, `libjxl`, `libplacebo`, `xpsnr` | są | są |
| `libvvenc` (H.266), `libvmaf` | są | **brak** |
| `subtitles`/`ass`, `loudnorm`, `zscale`, `frei0r` | są | są |
| filtr `whisper` | **brak** (`--disable-whisper`) — transkrypcja: `whisperx` | brak |

Sprawdzone 02.10.2026 (`-encoders`, `-filters`). Zasada: używaj `ffmpeg9` albo `ffmpeg` z PATH — to samo;
w przepisach zostaje `ffmpeg9`, bo działa także w sesjach ze starym PATH. Gdy przepis z internetu nie
działa, sprawdź filtr: `ffmpeg9 -filters | grep NAZWA`.
Szczegółowa konfiguracja budowy: `references/filtry-i-porownanie.md`.

Wszystkie liczby sprawdzono 01–02.10.2026 na danaco-nexus na 10 s fragmencie zwiastuna „Big Buck
Bunny” 1080p25 (Blender Foundation, CC BY 3.0, Wikimedia Commons), przekodowanym bezstratnie do FFV1
jako wzorzec. W skryptach zawsze `-nostdin` (bez niego ffmpeg w pętli `while read` zjada
wejście pętli).

## 2. Kodowanie do dostawy — wybór kodeka i jakości

### Pomiar: ten sam materiał, różne ustawienia

| Ustawienia | Czas (10 s 1080p) | Przepływność | VMAF |
|---|---|---|---|
| x264 medium CRF 18 | 3,3 s | 2872 kb/s | 96,7 |
| **x264 medium CRF 23** | 2,9 s | 1695 kb/s | 95,1 |
| x264 slow CRF 23 | 3,9 s | 1641 kb/s | 95,2 |
| x264 medium CRF 28 | 2,8 s | 1006 kb/s | 92,0 |
| x265 medium CRF 26 | 4,7 s | 946 kb/s | 93,7 |
| **SVT-AV1 preset 6 CRF 30** (10 bit) | 3,6 s | 1080 kb/s | 95,7 |
| SVT-AV1 preset 8 CRF 30 | 3,8 s | 1152 kb/s | 95,3 |
| SVT-AV1 preset 8 CRF 35 | 3,9 s | 865 kb/s | 94,3 |

Jak czytać VMAF (0–100, model domyślny dla ekranu HD z odległości ok. 3 wysokości obrazu):
**≥ 95** — praktycznie nieodróżnialne od wzorca (dostawa dla klienta, reklama); **93–95** — dobre
do sieci i mediów społecznościowych; **90–93** — widoczne przy uważnym oglądaniu; **< 90** —
artefakty (pasma, „klocki” w ruchu). Różnica 1 punktu jest na granicy zauważalności. Średnia to nie wszystko: AV1 p6 CRF 30 ma najgorszą
klatkę 82,8 (ciemne wyciemnienie), x264 CRF 23 — 89,6; decyzję opieraj na 5% najgorszych klatek
(skill `wideo-metryki-i-pakowanie`, „Jak czytać wyniki”).

Wnioski i decyzje:
- **H.264 CRF 23 to bezpieczne „domyślne”** dla MP4 uniwersalnego (każdy odtwarzacz, każda
  platforma). CRF 18 kosztuje +70% bitów za +1,6 VMAF — tylko do archiwum/dalszej obróbki.
- **AV1 daje tę samą jakość przy ok. 35% mniejszym pliku** (95,7 przy 1,08 Mb/s wobec 95,1 przy
  1,70 Mb/s). Używaj, gdy odtwarzacz jest znany i nowoczesny (strona WWW z `<video>` + zapas H.264,
  YouTube przyjmie każde). Kodowanie w 10 bitach (`yuv420p10le`) zmniejsza pasma na gradientach.
- Na tym procesorze SVT-AV1 preset 6 nie jest wolniejszy niż 8 przy 1080p — wybieraj 6.
- `preset slow` w x264 daje 3% bitów mniej za 35% czasu — opłaca się tylko przy masowym ruchu.
- To są wyniki dla animacji; materiał z kamery (szum, ziarno) potrzebuje ok. 1,5–2× więcej bitów
  przy tym samym CRF. Dla każdego nowego typu materiału zmierz 10 s fragment (przepis 2).

### Przepis 1. Uniwersalny MP4 (H.264 + AAC) do sieci i dla klienta

```bash
ffmpeg9 -nostdin -i wejscie.mov -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p \
  -profile:v high -g 50 -c:a aac -b:a 192k -ar 48000 -movflags +faststart wynik.mp4
```

- `-pix_fmt yuv420p` — bez tego materiał 4:2:2/4:4:4 albo RGB daje plik, którego nie odtworzy
  przeglądarka ani telefon.
- `-movflags +faststart` — indeks na początku pliku; odtwarzanie w przeglądarce zaczyna się przed
  pobraniem całości.
- `-g 50` przy 25 kl/s = klatka kluczowa co 2 s (przewijanie, platformy streamingowe).
- Dźwięk 48 kHz (standard wideo), AAC 160–192 kb/s stereo; głośność wcześniej (przepis 9).

### Przepis 2. Zmierz jakość zamiast zgadywać

```bash
ffmpeg9 -nostdin -hide_banner -nostats -i wynik.mp4 -i wzorzec.mkv -lavfi \
 "[0:v]format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]libvmaf=n_threads=8" \
 -f null - 2>&1 | grep 'VMAF score'
```

- Pierwsze wejście — badany plik, drugie — wzorzec; ta sama rozdzielczość (inaczej przeskaluj
  badany `scale=1920:1080:flags=bicubic` przed porównaniem).
- `format=yuv420p` po obu stronach jest konieczne przy porównaniu 10-bitowego AV1 z 8-bitowym
  wzorcem (bez tego libvmaf nie zwraca wyniku).
- Wzorzec: oryginał albo jego bezstratna kopia (`-c:v ffv1`). Porównanie dwóch plików stratnych
  mówi tylko, jak bardzo się różnią.
- Gotowe narzędzie do serii: `ffmpeg-quality-metrics` (skill `wideo-metryki-i-pakowanie`);
  automatyczny dobór CRF do progu VMAF: `ab-av1` (skill `ab-av1`).

### Przepis 3. AV1 do strony WWW (z zapasem H.264)

```bash
ffmpeg9 -nostdin -i wejscie.mp4 -c:v libsvtav1 -preset 6 -crf 30 -pix_fmt yuv420p10le \
  -svtav1-params lp=6 -g 250 -c:a libopus -b:a 128k -ar 48000 film.webm
```

```html
<video controls preload="metadata"><source src="film.webm" type='video/webm; codecs="av01.0.08M.10, opus"'>
<source src="film.mp4" type="video/mp4"></video>
```

`-svtav1-params lp=6` ogranicza równoległość (maks. 6 poziomów; więcej wątków niż ok. 8 nie
przyspiesza i blokuje współdzielony serwer). Strumieniowanie wielu jakości (HLS/DASH):
`shaka-packager`.

## 3. Tekst w obrazie (drawtext)

### Przepis 4. Napis na dole z cieniem, tłem i płynnym wejściem

```bash
F="/danaco-nexus/danaco-programs/zasoby/kroje/Figtree[wght].ttf"
ffmpeg9 -nostdin -i wejscie.mp4 -vf "drawtext=fontfile='$F':textfile=napis.txt:expansion=none:\
fontsize=h*0.06:fontcolor=white:x=(w-text_w)/2:y=h*0.80:\
shadowcolor=black@0.6:shadowx=2:shadowy=2:box=1:boxcolor=black@0.35:boxborderw=20:\
alpha='if(lt(t,0.5),t/0.5,1)':enable='between(t,0,4)'" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy wynik.mp4
```

Zasady dobrego napisu:
- **Rozmiar względem wysokości obrazu** (`h*0.05`–`h*0.07` dla napisu, `h*0.08`–`h*0.12` dla
  tytułu) — ten sam filtr zadziała w 720p, 1080p i 4K.
- **Czytelność na każdym tle**: cień albo półprzezroczyste tło (`box`, `black@0.35`); sam biały tekst
  znika na jasnych kadrach (sprawdzone na białym kadrze zwiastuna).
- **Margines bezpieczny**: tekst nie bliżej niż 5% wysokości od krawędzi; w pionie 9:16 dolne 20%
  i górne 10% zasłania interfejs aplikacji.
- **Wejście i wyjście**: `alpha` 0→1 w 0,3–0,5 s i `enable='between(t,START,KONIEC)'`; twarde
  pojawienie się wygląda amatorsko.
- **Tekst z pliku** (`textfile=…:expansion=none`) — dwukropki, procenty, apostrofy i cudzysłowy
  w treści nie wymagają cytowania. Sprawdzone: „50% taniej: tylko dziś! „Cudzysłów” i 'apostrof'”
  z pliku wyrenderował się poprawnie; ten sam tekst w `text='…'` kończy się
  `No option name near ' dziś:fontsize=40'`.
- **Krój z polskimi znakami**, ścieżka do pliku (`fontfile=`). Kroje zmienne (`[wght]`) renderują
  się w domyślnej grubości (Figtree — cienki); na pogrubienie użyj osobnego pliku statycznego
  (np. `IBMPlexSans`… lub z `/danaco-nexus/danaco-programs/zasoby/kroje/fontsource`) albo grubszego kroju.
  Sprawdź „Zażółć gęślą jaźń” na klatce (przepis 10) przed renderem całości.

## 4. Napisy z pliku SRT

### Przepis 5. Wypalenie napisów (libass)

```bash
ffmpeg9 -nostdin -i film.mp4 -vf "subtitles=napisy.srt:fontsdir=/danaco-nexus/danaco-programs/zasoby/kroje:\
force_style='FontName=Inter,FontSize=16,Bold=1,Outline=2,Shadow=0,MarginV=30'" \
  -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a copy film_napisy.mp4
```

- **`FontSize` i `MarginV` są w jednostkach wirtualnej wysokości 288 linii** (domyślne `PlayResY`
  dla SRT), nie w pikselach. Sprawdzone: `FontSize=16` w 1920×1080 daje litery ok. 5% wysokości;
  w pionie 1080×1920 ten sam styl daje napis wyraźnie większy (względem szerokości) i łamany na
  dwie linie. Dla pionu zmniejsz do ok. 11–12 i podnieś `MarginV` do 50–60 (nad interfejs aplikacji).
- `fontsdir=` wskazuje katalog krojów; bez niego libass bierze krój systemowy z fontconfig.
- Długość linii i czas wyświetlania (standard: do 42 znaków w linii, 15–17 znaków na sekundę)
  przygotuj w SRT przed wypaleniem — skill `napisy-srt`; napisy z nagrania: `whisperx`.
- Napisy jako ścieżka do włączania (nie wypalone): `-i napisy.srt -c:s mov_text` w MP4 albo
  `mkvmerge` w MKV.

## 5. Formaty społecznościowe

### Przepis 6. Pion 9:16 z rozmytym tłem (bez ucinania treści)

```bash
ffmpeg9 -nostdin -i poziom.mp4 -filter_complex \
"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=30,eq=brightness=-0.08[tlo];\
[b]scale=1080:-2[fg];[tlo][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" \
  -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart pion.mp4
```

4 s 1080p → 2,2 s. Wybór metody:
- **Rozmyte tło** — gdy w kadrze ważne są boki (tekst, produkt, kilka osób).
- **Przycięcie do środka** `crop=ih*9/16:ih,scale=1080:1920` — gdy główny obiekt jest w centrum
  i wypełnia kadr; zawsze obejrzyj klatki z ruchem (przepis 10), czy obiekt nie ucieka z kadru.
- Przycięcie śledzące obiekt: maski z `sam3`, kadrowanie programowe w `python-wideo`.

Kwadrat 1:1: `crop=ih:ih,scale=1080:1080` albo ta sama technika z tłem (`1080:1080`).
Zawsze `setsar=1` — inaczej niektóre platformy pokażą obraz rozciągnięty.

## 6. Dźwięk, sklejanie, diagnostyka

### Przepis 7. Sklejenie klipów

```bash
printf "file '%s'\n" klip1.mp4 klip2.mp4 > lista.txt
ffmpeg9 -nostdin -f concat -safe 0 -i lista.txt -c copy sklejone.mp4        # te same parametry kodowania
```

Klipy z różnych źródeł (rozdzielczość, kl/s, kodek, częstotliwość dźwięku) sklejaj filtrem
`concat` z ponownym kodowaniem albo najpierw ujednolić każdy przepisem 1. Przejścia: `xfade`
(gotowe w `/danaco-nexus/danaco-programs/zasoby/media/przejscia`), montaż złożony: `melt` (skill `shotcut`).

### Przepis 8. Klatka podglądu i miniatura

```bash
ffmpeg9 -nostdin -ss 2 -i film.mp4 -frames:v 1 -update 1 -vf scale=960:-1 klatka.png
ffmpeg9 -nostdin -i film.mp4 -vf "thumbnail=100,scale=640:-1" -frames:v 1 -update 1 miniatura.jpg   # najbardziej „typowa” z 100 klatek
```

Bez `-update 1` zapis jednej klatki pod stałą nazwą kończy się ostrzeżeniem o wzorcu `%03d`.
`-ss` przed `-i` przewija szybko (do klatki kluczowej, potem dokładnie).

### Przepis 9. Głośność ścieżki dźwiękowej (EBU R128, dwa przebiegi)

```bash
ffmpeg9 -nostdin -i film.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | tail -12
# wpisz zmierzone input_i, input_tp, input_lra, input_thresh, target_offset:
ffmpeg9 -nostdin -i film.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-21.79:measured_TP=-17.65:\
measured_LRA=0.00:measured_thresh=-31.79:offset=0.01:linear=true,aresample=48000" -c:v copy -c:a aac -b:a 192k wynik.mp4
```

Wygodniej i z tymi samymi zabezpieczeniami: `ffmpeg-normalize film.mp4 -o wynik.mp4 -t -16 -tp -1.5
-ar 48000 -c:a aac -b:a 192k` (skill `airwindows`). Bez `aresample`/`-ar` loudnorm w trybie
dynamicznym zwraca 192 kHz.

### Przepis 10. Kontrola klatek i obrazu

```bash
# siatka 3×3 klatek z całego filmu
ffmpeg9 -nostdin -i film.mp4 -vf "select='not(mod(n,25))',scale=480:-1,tile=3x3" -frames:v 1 -update 1 siatka.png
# monitory: waveform (ekspozycja) + vectorscope (kolory) w jednym obrazie
ffmpeg9 -nostdin -i film.mp4 -filter_complex "[0:v]split=2[a][b];[a]waveform=mode=column:mirror=1[wf];\
[b]vectorscope=mode=color3,scale=640:256[vs];[wf]scale=640:256[wf2];[wf2][vs]vstack" -frames:v 1 -update 1 diag.png
```

Siatkę obejrzyj (narzędzie Read wyświetla PNG): ucięty tekst, czarne klatki, napis na jasnym tle.
`waveform` i `vectorscope` mają różne domyślne wymiary — bez wyrównania `vstack` kończy się
`error code: -22 (Invalid argument)`.

GIF: lepiej i mniejszy przez `gifski` (skill `gifski`) niż `palettegen`/`paletteuse`.

## 7. Wydajność i zasoby

Krótkie testy 1080p trwają sekundy; 30-minutowy materiał to minuty–dziesiątki minut. Dłuższe
kodowania: `nice -n 19 ionice -c3 timeout …`, wątki ograniczone (`-threads 8`, x265
`-x265-params pools=8`, SVT `lp=6`). Zawsze najpierw 10 s próby (`-t 10`), pomiar (przepis 2),
dopiero potem całość.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No such filter: 'drawtext'` | sesja ze starym PATH uruchomiła usunięty ffmpeg 7 | `ffmpeg9` albo `/danaco-nexus/danaco-programs/bin/ffmpeg` |
| `impossible to find font information` | `drawtext` bez `fontfile=` w ffmpeg 9 | `fontfile=` z `/danaco-nexus/danaco-programs/zasoby/kroje` |
| `Unknown encoder 'libsvtav1'` | jw. | `ffmpeg9` |
| `No option name near …` w drawtext | `:`/`'`/`%` w treści | `textfile=…:expansion=none` |
| brak polskich liter / prostokąty | krój bez glifów, brak `fontfile` | krój z `/danaco-nexus/danaco-programs/zasoby/kroje`, test na klatce |
| plik nie gra w przeglądarce/telefonie | 4:2:2/4:4:4, brak `yuv420p`, kontener | przepis 1 |
| odtwarzanie startuje po pobraniu całości | brak `+faststart` | `-movflags +faststart` |
| napisy SRT ogromne w pionie | `FontSize` względem 288 linii | mniejszy `FontSize`, większy `MarginV` |
| `libvmaf` bez wyniku | różne formaty pikseli/rozdzielczości | `format=yuv420p`, `scale` (przepis 2) |
| pętla `while read` z ffmpeg kończy się po 1 pliku | ffmpeg czyta stdin | `-nostdin` |
| obraz rozciągnięty na platformie | SAR ≠ 1 | `setsar=1` |
| dźwięk 192 kHz po loudnorm | tryb dynamiczny | `aresample=48000` / `-ar 48000` |
| filtr `whisper` nie istnieje | build bez whisper | `whisperx` |

## 9. Łączenie z innymi programami

`mkvtoolnix`/`MP4Box` (kontenery, ścieżki, rozdziały) · `ab-av1` (CRF do progu VMAF) ·
`wideo-metryki-i-pakowanie` (VMAF/SSIM serii) · `shaka-packager` (HLS/DASH) · `gifski` (GIF) ·
`napisy-srt`, `whisperx`, `pycaps` (napisy) · `ffmpeg-normalize` (głośność) · `melt`/`shotcut`
(montaż) · `c2patool` (oznaczenie treści AI, gdy wymagane).

## 10. Licencja

Build BtbN n9.0.2 z `--enable-gpl --enable-version3` (bez `nonfree`): GPLv3 jako całość
(x264, x265 — GPL; SVT-AV1 — BSD-2-Clause-Patent; dav1d, opus — BSD). Kodowanie materiałów
klientów nie nakłada licencji na wynik. Materiał testowy „Big Buck Bunny” — CC BY 3.0, © Blender
Foundation (przy publikacji wymaga atrybucji).
