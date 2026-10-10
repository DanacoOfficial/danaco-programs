---
name: ab-av1
description: "Koduje wideo do AV1 (SVT-AV1 4.2 przez FFmpeg 9) z automatycznym doborem CRF: koduje krótkie próbki przy kilku CRF, mierzy VMAF albo XPSNR i wybiera najwyższy CRF, który trzyma zadany próg jakości i limit rozmiaru (ab-av1 0.11.7: crf-search, auto-encode, encode, vmaf, xpsnr, wynik JSON). Używaj zawsze, gdy zlecenie brzmi „najmniejszy plik bez widocznej straty”, „skompresuj film promo do AV1”, „jaki CRF wybrać”, „zmierz VMAF dwóch plików”, „przygotuj tło wideo na stronę”, także dla x264 i x265 przez --encoder. Znany CRF wystarczy podać ffmpeg, długi film po scenach koduje av1an, statystyki VMAF klatka po klatce daje ffmpeg-quality-metrics."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1125
  program: ab-av1
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.11.7"
---

# ab-av1

Odpowiada na pytanie „jaki CRF?”: koduje kilka próbek filmu, mierzy ich VMAF i interpolacją szuka
najwyższego CRF (najmniejszego pliku), który nadal spełnia `--min-vmaf` i `--max-encoded-percent`.
Próbki zamiast całego filmu sprawiają, że wyszukiwanie trwa ułamek pełnego kodowania.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `ab-av1` → nakładka `/danaco-nexus/danaco-programs/bin/ab-av1` (skrypt sh) |
| program | `/danaco-nexus/danaco-programs/wideo/ab-av1/program/ab-av1` (wydanie GitHub, musl) |
| wersja | `ab-av1 0.11.7` |
| FFmpeg | nakładka stawia na początku PATH `wideo/ffmpeg-9/program/bin` (FFmpeg 9.0.2 z `libsvtav1` 4.2 i `libvmaf`) |
| czas | 3 s 320×240, preset 10, 1 próbka: `crf-search` 5 s, `auto-encode` 6 s |

Kiedy inny program: CRF znany z góry — `ffmpeg -c:v libsvtav1 -crf N`; długi film kodowany
równolegle po scenach z celem VMAF — `av1an`; percentyle i najgorsze klatki VMAF —
`ffmpeg-quality-metrics`; surowy Y4M do IVF — `SvtAv1EncApp`.

## Podpolecenia

| Podpolecenie | Działanie |
|---|---|
| `crf-search` | szuka CRF, nie tworzy pliku wynikowego |
| `auto-encode` | `crf-search` i pełne kodowanie jednym poleceniem |
| `encode --crf N` | kodowanie z podanym CRF (bez szukania) |
| `sample-encode` | kodowanie i ocena próbek przy jednym CRF |
| `vmaf`, `xpsnr` | pełny pomiar dwóch gotowych plików (`--reference`, `--distorted`) |

Opcje różnią się między podpoleceniami — sprawdzaj `ab-av1 PODPOLECENIE --help`.

## Opcje, które trzeba znać

| Opcja | Domyślnie | Uwagi |
|---|---|---|
| `--min-vmaf` | 95 | próg dotyczy średniej z próbek |
| `--max-encoded-percent` | 80 | wynik większy niż 80% wejścia = porażka; przy wejściu już skompresowanym podnieś albo podaj wzorzec bezstratny |
| `--preset` | 8 | SVT-AV1; 10+ tylko do prób |
| `--samples`, `--sample-duration` | co 12 min, 20 s | krótki film: `--samples 1` |
| `--svt lp=4` | wszystkie rdzenie | ogranicza koder |
| `--vmaf n_threads=4` | wszystkie wątki systemu | ogranicza pomiar; bez tego VMAF zajmuje cały serwer |
| `--vmaf-scale` | `auto` (skaluje mniejsze niż 1728×972 do 1080p) | `none` przyspiesza pomiar małych plików |
| `--acodec` | `copy` | przy zmianie kontenera, gdy kopia niemożliwa, `libopus` |
| `--temp-dir`, `--keep` | bieżący katalog | uruchamiaj w katalogu projektu albo `$TMPDIR` |
| `--stdout-format json` | `human` | JSON Lines na stdout, dziennik na stderr |

## Przepisy

### Szukanie CRF dla progu VMAF

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -c:v ffv1 wzorzec.mkv
nice -n 10 ab-av1 crf-search -i wzorzec.mkv --preset 10 --min-vmaf 93 --samples 1 --sample-duration 2s \
  --svt lp=4 --vmaf n_threads=4 2>/dev/null
# oczekiwane: crf
# oczekiwane: VMAF
```

Wynik wygląda tak: `crf 26.75 VMAF 93.33 predicted video stream size 256.38 KiB (46%)`. Wzorzec
bezstratny (FFV1) zapobiega porażce na `--max-encoded-percent`.

### Pełny cykl: szukanie i kodowanie z zachowaniem dźwięku

```bash przepis
# limit: 300
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=d=3 -c:v ffv1 -c:a flac wzorzec.mkv
nice -n 10 ab-av1 auto-encode -i wzorzec.mkv -o wynik.mkv --preset 10 --min-vmaf 93 --samples 1 \
  --sample-duration 2s --svt lp=4 --vmaf n_threads=4 2>/dev/null
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 wynik.mkv
# oczekiwane: av1
# oczekiwane: flac
```

Dźwięk jest kopiowany (`--acodec copy` domyślnie). Do MP4 z FLAC/PCM podaj `--acodec libopus`.

### Niezależny pomiar VMAF gotowego pliku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v ffv1 wzorzec.mkv
ffmpeg -nostdin -v error -i wzorzec.mkv -c:v libx264 -crf 30 -pix_fmt yuv420p badany.mp4
ab-av1 vmaf --reference wzorzec.mkv --distorted badany.mp4 --vmaf n_threads=4 2>/dev/null | awk '{print ($1 > 50) ? "VMAF w skali 0-100: " $1 : "blad"}'
# oczekiwane: VMAF w skali 0-100:
```

Flagi to `--reference` i `--distorted` (bez skrótów `-r`/`-i`).

### Wynik JSON do skryptu

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -c:v ffv1 wzorzec.mkv
nice -n 10 ab-av1 crf-search -i wzorzec.mkv --preset 10 --min-vmaf 93 --samples 1 --sample-duration 2s \
  --svt lp=4 --vmaf n_threads=4 --stdout-format json 2>/dev/null | jq -r 'select(.type=="crf-search-done") | "CRF \(.crf)"'
# oczekiwane: CRF
```

Każda próba to wiersz `{"type":"sample-encode-done","crf":…,"vmaf":…}`; porażka to
`{"type":"crf-search-error","message":"Failed to find a suitable crf"}` i kod 1.

### Kodowanie ze znanym CRF

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v ffv1 wzorzec.mkv
nice -n 10 ab-av1 encode -i wzorzec.mkv -o znany.mp4 --crf 30 --preset 10 --svt lp=4 2>/dev/null
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 znany.mp4
# oczekiwane: av1,yuv420p10le
```

Domyślny format pikseli SVT-AV1 w ab-av1 to `yuv420p10le` (10 bitów).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Failed to find a suitable crf`, VMAF w normie | wynik większy niż 80% wejścia (wejście już mocno skompresowane, np. H.264 CRF 18) | `--max-encoded-percent 150` albo wzorzec bezstratny |
| `Failed to find a suitable crf`, VMAF za niski | trudny materiał | niższe `--min-vmaf` albo wyższe `--max-crf` |
| serwer przeciążony podczas pomiaru | VMAF bierze wszystkie wątki | `--vmaf n_threads=4`, `--svt lp=4`, `nice -n 10` |
| pliki `.ab-av1-*` w katalogu | próbki w bieżącym katalogu | uruchamiaj w `$TMPDIR` albo `--temp-dir` |
| słaba ciemna scena mimo VMAF 95 | próg dotyczy średniej z próbek | próg 96–97 dla dostawy, potem `ffmpeg-quality-metrics` na całości |
| `unexpected argument '-r'` w `vmaf` | skrótów nie ma | `--reference`, `--distorted` |
| `--min-xpsnr` nie znajduje CRF na `testsrc` | XPSNR nie nadaje się do wzorców syntetycznych | sprawdzaj XPSNR na prawdziwym materiale |
| `Unknown encoder 'libsvtav1'` | wywołano program z pominięciem nakładki | wołaj `ab-av1` z PATH |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ab-av1` · danaco-id-1125 · plik `SKILL.md`
