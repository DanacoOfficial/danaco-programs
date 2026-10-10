---
name: ffmpeg
description: "Koduje, tnie, skaluje, filtruje i łączy wideo oraz dźwięk na serwerze Danaco (FFmpeg 9.0.2: H.264, H.265, AV1 przez SVT-AV1 4.2, VVC, VP9, Opus, AAC, VMAF, drawtext, napisy libass, loudnorm). Używaj zawsze, gdy zadanie dotyczy konwersji formatu, kompresji filmu na stronę albo do sieci społecznościowych, wycięcia fragmentu, zmiany rozdzielczości, wersji pionowej 9:16, wypalenia napisu lub tekstu w obraz, wyciągnięcia dźwięku, normalizacji głośności, sklejenia klipów, klatki podglądu albo pomiaru jakości VMAF — także gdy użytkownik nie wymienia FFmpeg, tylko mówi o filmie, nagraniu, MP4 czy webm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1130
  program: ffmpeg
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "n9.0.2-3-ga5923073bf-20260923"
---

# ffmpeg

FFmpeg to podstawowe narzędzie serwera do każdej pracy na treści wideo i audio: dekoduje prawie
każdy format, przepuszcza obraz i dźwięk przez graf filtrów i koduje wynik wybranym koderem. Ten
plik jest rdzeniem paczki; szczegóły kodeków i filtrów leżą w `references/` (sekcja „Pliki paczki”).

## 1. Kiedy ffmpeg, a kiedy inny program

| Zadanie | Program | Dlaczego |
|---|---|---|
| konwersja, kompresja, cięcie z dokładnością do klatki, skalowanie, filtry, tekst w obrazie | `ffmpeg` | jedyny program, który dekoduje i koduje próbki |
| odczyt parametrów pliku (kodek, czas, ścieżki) | `ffprobe` | szybszy i daje JSON |
| najmniejszy plik AV1 przy zadanym VMAF | `ab-av1` | sam szuka CRF na próbkach |
| długi film AV1 kodowany po scenach na wielu rdzeniach | `av1an` | dzieli na sceny i koduje równolegle |
| liczby VMAF/PSNR/SSIM klatka po klatce do JSON/CSV | `ffmpeg-quality-metrics` | gotowe statystyki i percentyle |
| ścieżki, flagi, rozdziały w MKV bez przekodowania | `mkvmerge`, `mkvpropedit` | bezstratnie, poprawne flagi |
| napisy jako ścieżka w MP4, DASH z MP4 | `MP4Box` | pełna kontrola kontenera ISOBMFF |
| HLS/DASH z wieloma jakościami i szyfrowaniem | `shaka-packager` | pakowanie, manifesty, CENC |
| przesunięcie, scalanie, czyszczenie plików SRT | `srt` | operacje na tekście napisów |
| głośność wielu plików jednym poleceniem | `ffmpeg-normalize` | dwuprzebiegowy loudnorm wsadowo |
| transkrypcja mowy | `whisperx` | filtr `whisper` jest w tym buildzie wyłączony |

## 2. Instalacja i wersja

| Element | Wartość |
|---|---|
| polecenie | `ffmpeg` → `/danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin/ffmpeg` |
| alias | `ffmpeg9` (ten sam plik, nazwa z czasów dwóch wersji) |
| wersja | `n9.0.2-3-ga5923073bf-20260923` (build BtbN) |
| kodery wideo | `libx264`, `libx265`, `libsvtav1` (SVT-AV1 4.2), `libaom-av1`, `librav1e`, `libvpx-vp9`, `libvvenc` (H.266) |
| kodery audio | `aac`, `libopus`, `libmp3lame`, `flac`, `libvorbis` |
| filtry ważne w praktyce | `libvmaf`, `xpsnr`, `drawtext`, `subtitles`/`ass`, `loudnorm`, `zscale`, `libplacebo`, `vidstab`, `frei0r` |
| brak | filtr `whisper` (`--disable-whisper`) |
| druga kopia | `/usr/bin/ffmpeg` 8.0.1 (Ubuntu) bez `libvmaf` i `libvvenc` — wywoływana tylko pełną ścieżką |

Dostępność filtra lub kodera sprawdzaj zawsze na serwerze, nie w dokumentacji ogólnej:
`ffmpeg -hide_banner -filters | grep NAZWA`, `ffmpeg -hide_banner -encoders | grep NAZWA`.

## 3. Zasady pracy, które oszczędzają błędów

1. W skryptach zawsze `-nostdin` — bez tego ffmpeg w pętli `while read` zjada wejście pętli.
2. `-v error` (albo `-loglevel error`) i `-y` w automatyzacji; baner i postęp tylko przy pracy ręcznej.
3. Najpierw 5–10 s próby (`-t 10`) i pomiar, potem całość — liczby z tabel są punktem startu.
4. Długie kodowania: `nice -n 10`, ograniczone wątki (`-threads 8`, SVT `-svtav1-params lp=6`,
   x265 `-x265-params pools=8`), bo serwer jest współdzielony przez wielu agentów.
5. Film na stronę i telefon: `-pix_fmt yuv420p` (AV1: `yuv420p10le`), `-movflags +faststart`,
   dźwięk 48 kHz. Bez `yuv420p` materiał 4:2:2/4:4:4 nie odtworzy się w przeglądarce.
6. Plik wynikowy zawsze sprawdź `ffprobe` (kodek, czas, liczba ścieżek), a obraz — klatką PNG
   (przepis 7), bo kod wyjścia 0 nie gwarantuje poprawnej treści.

## 4. Przepisy

Każdy przepis tworzy sobie materiał generatorem `lavfi` i działa w pustym katalogu.

### Przepis 1. Uniwersalny MP4 (H.264 + AAC) na stronę i dla klienta

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=3 -f lavfi -i sine=f=440:d=3 \
  -c:v libx264 -preset medium -crf 23 -pix_fmt yuv420p -profile:v high -g 50 \
  -c:a aac -b:a 160k -ar 48000 -movflags +faststart wynik.mp4
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 wynik.mp4
# oczekiwane: h264,yuv420p
# oczekiwane: aac
```

`-g 50` przy 25 kl./s daje klatkę kluczową co 2 s (przewijanie, platformy). CRF 23 to bezpieczne
ustawienie domyślne; CRF 18 kosztuje ok. 70% więcej bitów za 1,6 pkt VMAF (references/kodeki-i-jakosc.md).

### Przepis 2. AV1 (SVT-AV1) do MP4 z dźwiękiem Opus

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=3 -f lavfi -i sine=f=440:d=3 \
  -c:v libsvtav1 -preset 8 -crf 35 -pix_fmt yuv420p10le -svtav1-params lp=4 \
  -c:a libopus -b:a 96k -movflags +faststart av1.mp4 2>/dev/null
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 av1.mp4
# oczekiwane: av1,yuv420p10le
# oczekiwane: opus
```

Biblioteka SVT-AV1 4.2 wypisuje kilkanaście wierszy `Svt[info]` mimo `-v error` — wycisza je
zmienna `SVT_LOG=1`. Preset 8 to rozsądny kompromis; 10 i więcej tylko do podglądów.

### Przepis 3. Pomiar jakości VMAF względem wzorca

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v ffv1 wzorzec.mkv
ffmpeg -nostdin -v error -y -i wzorzec.mkv -c:v libx264 -crf 30 -pix_fmt yuv420p proba.mp4
ffmpeg -nostdin -hide_banner -nostats -i proba.mp4 -i wzorzec.mkv -lavfi \
 "[0:v]format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]libvmaf=n_threads=4" \
 -f null - 2>&1 | grep 'VMAF score'
# oczekiwane: VMAF score:
```

Pierwsze wejście to plik badany, drugie wzorzec; rozdzielczość i liczba klatek muszą się zgadzać
(inaczej najpierw `scale`). `format=yuv420p` po obu stronach jest konieczne przy porównaniu AV1
10-bit z 8-bitowym wzorcem. Statystyki klatek i percentyle daje `ffmpeg-quality-metrics`.

### Przepis 4. Tekst w obrazie z polskimi znakami (drawtext z pliku)

```bash przepis
F=/danaco-nexus/danaco-programs/zasoby/kroje/IBMPlexMono-Bold.ttf
printf 'Zażółć gęślą jaźń: 50%% taniej!' > napis.txt
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=2 -vf \
 "drawtext=fontfile=$F:textfile=napis.txt:expansion=none:fontsize=h*0.06:fontcolor=white:x=(w-text_w)/2:y=h*0.8:box=1:boxcolor=black@0.4:boxborderw=10:alpha='if(lt(t,0.4),t/0.4,1)'" \
 -c:v libx264 -pix_fmt yuv420p tekst.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 tekst.mp4
# oczekiwane: 2.0
```

Treść z pliku (`textfile=…:expansion=none`) nie wymaga cytowania dwukropków, procentów
i apostrofów. Rozmiar podawaj względem wysokości (`h*0.06`), żeby filtr działał w każdej
rozdzielczości. Bez `fontfile=` filtr bierze domyślny krój z fontconfig — zawsze wskazuj krój
z polskimi znakami z `/danaco-nexus/danaco-programs/zasoby/kroje`.

### Przepis 5. Wypalenie napisów SRT (libass)

```bash przepis
printf '1\n00:00:00,200 --> 00:00:01,800\nZażółć gęślą jaźń\n' > napisy.srt
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=2 \
 -vf "subtitles=napisy.srt:fontsdir=/danaco-nexus/danaco-programs/zasoby/kroje:force_style='FontName=IBM Plex Mono,FontSize=18,Outline=2'" \
 -c:v libx264 -pix_fmt yuv420p z-napisami.mp4
ffprobe -v error -select_streams v -show_entries stream=codec_name -of csv=p=0 z-napisami.mp4
# oczekiwane: h264
```

`FontSize` i `MarginV` są w jednostkach wysokości wirtualnej 288 linii, nie w pikselach — w pionie
9:16 ten sam styl daje napis znacznie większy względem szerokości. Napisy jako ścieżkę (bez
wypalania) dodaje `mkvmerge` albo `MP4Box`.

### Przepis 6. Pion 9:16 z rozmytym tłem (bez ucinania treści)

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=2 -filter_complex \
 "[0:v]split[a][b];[a]scale=360:640:force_original_aspect_ratio=increase,crop=360:640,gblur=sigma=20[tlo];[b]scale=360:-2[fg];[tlo][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" \
 -c:v libx264 -crf 21 -pix_fmt yuv420p pion.mp4
ffprobe -v error -show_entries stream=width,height -of csv=p=0 pion.mp4
# oczekiwane: 360,640
```

Docelowo 1080×1920. Przycięcie do środka (`crop=ih*9/16:ih`) tylko wtedy, gdy obiekt jest w centrum
kadru przez cały czas; `setsar=1` zapobiega rozciągnięciu obrazu na platformach.

### Przepis 7. Klatka podglądu i siatka klatek do kontroli

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=640x360:r=25:d=4 -c:v libx264 -pix_fmt yuv420p film.mp4
ffmpeg -nostdin -v error -y -ss 1.5 -i film.mp4 -frames:v 1 -update 1 klatka.png
ffmpeg -nostdin -v error -y -i film.mp4 -vf "select='not(mod(n,10))',scale=213:-1,tile=3x3" -frames:v 1 -update 1 siatka.png
ffprobe -v error -show_entries stream=width,height -of csv=p=0 siatka.png
# oczekiwane: 639,360
```

Obejrzyj PNG narzędziem Read: ucięty tekst, czarne klatki, napis na jasnym tle. `-ss` przed `-i`
przewija szybko do najbliższej klatki kluczowej, a potem dekoduje do żądanego czasu.

### Przepis 8. Sklejenie klipów o tych samych parametrach

```bash przepis
for n in 1 2; do ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p klip$n.mp4; done
printf "file '%s'\n" klip1.mp4 klip2.mp4 > lista.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i lista.txt -c copy sklejone.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 sklejone.mp4
# oczekiwane: 4.0
```

`concat` z `-c copy` działa tylko dla identycznych parametrów (kodek, rozdzielczość, kl./s,
częstotliwość dźwięku). Klipy z różnych źródeł łącz filtrem `concat` z ponownym kodowaniem.

### Przepis 9. Głośność EBU R128 w dwóch przebiegach

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i "sine=f=440:d=3,volume=0.1" -f lavfi -i testsrc2=s=320x240:r=25:d=3 \
  -c:v libx264 -pix_fmt yuv420p -c:a aac cichy.mp4
"$SKILL_DIR/scripts/loudnorm-dwuprzebiegowy.sh" cichy.mp4 glosny.mp4 -16 -1.5 11
ffmpeg -nostdin -hide_banner -i glosny.mp4 -af ebur128 -f null - 2>&1 | grep -A1 'Integrated loudness' | tail -1
# oczekiwane: -16.0 LUFS
```

Zmierzone: ton −41,8 LUFS → −16,0 LUFS w 0,9 s. Bez `aresample=48000` loudnorm w trybie
dynamicznym oddaje 192 kHz. Wsadowo wygodniej `ffmpeg-normalize`.

### Przepis 10. Wycięcie dokładnego fragmentu z dźwiękiem

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=320x240:r=25:d=6 -f lavfi -i sine=d=6 -c:v libx264 -g 100 -pix_fmt yuv420p -c:a aac dlugi.mp4
ffmpeg -nostdin -v error -y -ss 1.5 -i dlugi.mp4 -t 2 -c:v libx264 -pix_fmt yuv420p -c:a aac fragment.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 fragment.mp4
# oczekiwane: 2.0
```

Cięcie z `-c copy` jest natychmiastowe, ale zaczyna się od poprzedniej klatki kluczowej (przy GOP
4 s fragment zaczyna się nawet 4 s wcześniej). Dokładny początek wymaga ponownego kodowania.

## 5. Zmierzone czasy (danaco-nexus, 10.10.2026, obciążenie serwera 60–250)

Materiał: 10 s `testsrc2` 1280×720 25 kl./s, wzorzec FFV1 (14 MB).

| Ustawienia | Czas | Rozmiar | VMAF |
|---|---:|---:|---:|
| x264 medium CRF 23 | 8,4 s | 3,67 MB | 98,1 |
| SVT-AV1 preset 8 CRF 35, 10 bit, `lp=8` | 7,6 s | 3,31 MB | 97,1 |
| x265 medium CRF 26, 10 bit | 16,5 s | 3,13 MB | 96,8 |
| VMAF jednego wariantu (`n_threads=8`) | 4,8–14,8 s | — | — |

Na bezczynnym serwerze te same operacje są 2–4 razy szybsze. Materiał z kamery (szum, ziarno)
potrzebuje przy tym samym CRF ok. 1,5–2 razy więcej bitów niż obraz syntetyczny.

## 6. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pętla `while read` kończy się po pierwszym pliku | ffmpeg czyta stdin | `-nostdin` |
| plik nie gra w przeglądarce lub telefonie | 4:2:2/4:4:4 albo RGB | `-pix_fmt yuv420p` |
| odtwarzanie startuje dopiero po pobraniu całości | indeks `moov` na końcu | `-movflags +faststart` |
| `No option name near …` w drawtext | `:` `'` `%` w treści `text=` | `textfile=…:expansion=none` (przepis 4) |
| prostokąty zamiast polskich liter | krój bez glifów | `fontfile=` z `zasoby/kroje`, kontrola klatką |
| `libvmaf` bez wyniku | różne formaty pikseli lub rozdzielczości | `format=yuv420p`, `scale` (przepis 3) |
| `error code: -22` przy `vstack`/`hstack` | różne wymiary łączonych strumieni | wyrównaj `scale=W:H` |
| dźwięk 192 kHz po loudnorm | tryb dynamiczny | `aresample=48000` |
| obraz rozciągnięty na platformie | SAR różny od 1 | `setsar=1` |
| `No such filter: 'whisper'` | build z `--disable-whisper` | `whisperx` |
| dziesiątki wierszy `Svt[info]` | dziennik biblioteki SVT-AV1 | `SVT_LOG=1` |
| fragment zaczyna się za wcześnie po `-c copy` | cięcie na klatce kluczowej | ponowne kodowanie (przepis 10) |

## 7. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kodeki-i-jakosc.md` | wybór kodeka, CRF, presetu i progu VMAF; porównanie H.264, H.265 i AV1; ciąg `codecs` do HTML; kodowanie w tle z postępem |
| `references/filtry-i-formaty.md` | zasady dobrego napisu, formaty platform społecznościowych, monitory obrazu (waveform, vectorscope), napisy jako ścieżka w MP4, diagnostyka komunikatów |
| `scripts/loudnorm-dwuprzebiegowy.sh` | normalizacja głośności pojedynczego pliku do zadanego LUFS i szczytu (przepis 9) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `SKILL.md`
