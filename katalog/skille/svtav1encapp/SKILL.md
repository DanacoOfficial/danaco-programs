---
name: svtav1encapp
description: "Samodzielny koder AV1 SVT-AV1 2.3 (SvtAv1EncApp): koduje surowe wideo Y4M lub YUV (plik albo potok stdin) do gołego strumienia AV1 w pliku IVF, z presetami 0–13, CRF, capped CRF, VBR i CBR w dwóch przebiegach, stałym GOP, 10 bitami, ziarnem filmowym i wbudowanym raportem PSNR i SSIM. Używaj, gdy trzeba przetestować parametry kodera AV1 bez FFmpeg, porównać presety na surowym materiale, zakodować strumień AV1 do własnego kontenera albo potoku, zrobić kodowanie dwuprzebiegowe z docelowym bitrate. Zwykły film MP4 lub MKV z dźwiękiem koduje ffmpeg z libsvtav1 (nowsza biblioteka 4.2), CRF do progu VMAF dobiera ab-av1, długi film po scenach koduje av1an."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1124
  program: SvtAv1EncApp
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "SVT-AV1 v2.3.0"
---

# SvtAv1EncApp

Samodzielna aplikacja kodera SVT-AV1. Przyjmuje wyłącznie surowe wideo (Y4M albo YUV) i oddaje sam
strumień obrazu AV1 w kontenerze IVF — bez dźwięku, bez MP4. Dlatego na co dzień film koduje się
przez `ffmpeg -c:v libsvtav1`, a tę aplikację wybiera się do eksperymentów z parametrami kodera,
do potoków z surowym obrazem i do kodowania dwuprzebiegowego z docelowym bitrate.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `SvtAv1EncApp` → `/danaco-nexus/danaco-programs/bin/SvtAv1EncApp` → `/usr/bin/SvtAv1EncApp` (pakiet `svt-av1`) |
| wersja | `SVT-AV1 v2.3.0 (release)` — starsza niż biblioteka 4.2 w `ffmpeg`; presetów i CRF obu nie porównuj 1:1 |
| wejście | `-i plik.y4m`, `-i plik.yuv` z `-w -h --fps`, `-i stdin` (potok Y4M) |
| wyjście | `-b plik.ivf` albo `-b stdout` |
| czas | 2 s 320×240, preset 10, `--lp 4`: ok. 0,8 s kodowania |

Kiedy inny program: film z dźwiękiem do MP4/MKV/WebM — `ffmpeg -c:v libsvtav1`; najmniejszy CRF
spełniający próg VMAF — `ab-av1`; długi film dzielony na sceny i kodowany równolegle — `av1an`;
złożenie IVF z dźwiękiem w MKV — `mkvmerge` albo `ffmpeg -c copy`.

## Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `--preset 0…13` | niżej = wolniej i mniejszy plik; 8 do dostawy, 10–12 do prób; w 10 bitach preset 12 działa jak 11 |
| `--crf 1…63` | jakość stała (domyślnie 35); niżej = lepiej |
| `--input-depth 10` | 10 bitów (dla YUV); z Y4M głębię odczytuje z nagłówka |
| `--tune 0/1/2` | 0 VQ (percepcyjnie), 1 PSNR, 2 SSIM — **domyślnie 1 (PSNR)**, do oglądania ustaw 0 |
| `--keyint N` | odstęp klatek kluczowych w klatkach (domyślnie ok. 5 s) |
| `--mbr KBPS` | capped CRF — górny limit bitrate przy CRF |
| `--rc 1 --tbr KBPS --passes 2 --stats PLIK` | VBR dwuprzebiegowy; `--rc 2` = CBR |
| `--film-grain N --film-grain-denoise 1` | ziarno: odszumienie przed kodowaniem i synteza w dekoderze |
| `--enable-stat-report 1` | raport PSNR i SSIM na końcu (blok `SUMMARY`) |
| `--lp N` | liczba rdzeni logicznych; na współdzielonym serwerze najwyżej 4 |
| `--progress 0` | bez paska postępu (skrypty) |
| `--n N`, `--skip N` | zakoduj N klatek, pomiń N pierwszych |

## Przepisy

### Y4M do IVF i kontrola wyniku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -pix_fmt yuv420p zrodlo.y4m
SVT_LOG=1 SvtAv1EncApp -i zrodlo.y4m -b wynik.ivf --preset 10 --crf 40 --tune 0 --lp 4 --progress 0 2>/dev/null
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames -of csv=p=0 wynik.ivf
# oczekiwane: av1,320,240,50
```

`SVT_LOG=1` wycisza kilkanaście wierszy `Svt[info]` biblioteki; zostają tylko błędy.

### Potok z FFmpeg w 10 bitach i stały GOP

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -pix_fmt yuv420p10le -strict -1 -f yuv4mpegpipe - \
  | SVT_LOG=1 SvtAv1EncApp -i stdin -b gop.ivf --preset 10 --crf 35 --keyint 25 --lp 4 --progress 0 2>/dev/null
ffprobe -v error -show_entries stream=pix_fmt -of csv=p=0 gop.ivf
ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 gop.ivf
# oczekiwane: yuv420p10le
# oczekiwane: 1.000000
```

Potok oszczędza miejsce: 4 s surowego 720p w 10 bitach to ok. 276 MB. `-strict -1` jest potrzebne,
bo Y4M w 10 bitach to rozszerzenie formatu. `--keyint 25` przy 25 kl./s daje klatkę kluczową co 1 s.

### Raport PSNR i SSIM bez osobnego pomiaru

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -pix_fmt yuv420p z.y4m
SVT_LOG=1 SvtAv1EncApp -i z.y4m -b r.ivf --preset 10 --crf 35 --lp 4 --enable-stat-report 1 --progress 0 2>&1 | sed -n '/SUMMARY/,/^$/p;/Y-SSIM/{n;p}'
# oczekiwane: SUMMARY
# oczekiwane: dB
```

Raport podaje średni QP, Y/U/V-PSNR i SSIM (zmierzone: QP 31,8, Y-PSNR 43,8 dB, Y-SSIM 0,991). To
metryki względem wejścia kodera; ocenę percepcyjną (VMAF) robi `ffmpeg` z filtrem `libvmaf`.

### VBR w dwóch przebiegach z docelowym bitrate

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -pix_fmt yuv420p z.y4m
SVT_LOG=1 SvtAv1EncApp -i z.y4m -b vbr.ivf --preset 10 --rc 1 --tbr 300 --passes 2 --stats "$PWD/przebieg.log" --lp 4 --progress 0 2>&1 | tail -2
test -s przebieg.log && echo "statystyki pierwszego przebiegu zapisane"
# oczekiwane: kbps
# oczekiwane: statystyki pierwszego przebiegu zapisane
```

Na 2-sekundowym klipie wynik odbiega od celu (zmierzone: cel 300, wynik 229 kb/s) — kontrola
bitrate stabilizuje się dopiero na dłuższym materiale. `--stats` podawaj ze ścieżką bezwzględną;
plik statystyk usuń po zakończeniu.

### Złożenie strumienia z dźwiękiem

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -pix_fmt yuv420p z.y4m
SVT_LOG=1 SvtAv1EncApp -i z.y4m -b obraz.ivf --preset 12 --crf 40 --lp 4 --progress 0 2>/dev/null
ffmpeg -nostdin -v error -f lavfi -i sine=f=440:d=2 -c:a libopus dzwiek.opus
ffmpeg -nostdin -v error -i obraz.ivf -i dzwiek.opus -map 0:v -map 1:a -c copy film.mkv
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 film.mkv
# oczekiwane: av1
# oczekiwane: opus
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Input yuv does not contain enough frames` przy MP4 | aplikacja czyta tylko Y4M/YUV i bierze MP4 za surowy YUV | dekoduj `ffmpeg … -f yuv4mpegpipe - \| SvtAv1EncApp -i stdin` |
| obraz pocięty, przesunięte kolory z `.yuv` | surowy YUV bez nagłówka | podaj `-w`, `-h`, `--fps`, `--input-depth`, albo użyj Y4M |
| wynik ostrzejszy w PSNR, ale gorszy dla oka | domyślne `--tune 1` (PSNR) | `--tune 0` do materiału do oglądania |
| preset 12 w dzienniku pokazany jako 11 | ograniczenie przy 10 bitach | świadomie albo 8 bitów |
| plik IVF nie gra w przeglądarce | IVF to goły strumień | złóż w MKV/MP4/WebM (`ffmpeg -c copy`, `mkvmerge`) |
| inne rozmiary niż z `ffmpeg -c:v libsvtav1` przy tym samym CRF | biblioteka 2.3 kontra 4.2 | porównuj wynikami pomiaru, nie numerem CRF |
| serwer przeciążony | domyślnie `--lp 0` = wszystkie rdzenie | `--lp 4` i `nice -n 10` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svtav1encapp` · danaco-id-1124 · plik `SKILL.md`
