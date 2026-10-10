---
name: av1an
description: "Koduje długi film do AV1 po scenach: wykrywa cięcia, dzieli materiał na fragmenty, koduje je równolegle kilkoma procesami SvtAv1EncApp i skleja wynik przez mkvmerge z dźwiękiem, opcjonalnie z docelową jakością VMAF, SSIMULACRA2 albo XPSNR dobieraną osobno dla każdej sceny (Av1an 0.5.2, rewizja master z FFmpeg 9). Używaj, gdy trzeba zakodować do AV1 film dłuższy niż kilka minut szybciej niż jednym procesem, utrzymać stałą jakość percepcyjną w scenach o różnej trudności, wznowić przerwane kodowanie albo kodować wsadowo archiwum. Krótki klip prościej koduje ffmpeg z libsvtav1, jeden CRF dla całego filmu dobiera ab-av1."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1243
  program: av1an
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "0.5.2-unstable (rev 6487fa5)"
---

# av1an

Av1an nie jest koderem, tylko organizatorem kodowania: dzieli film na sceny, uruchamia kilka
procesów kodera naraz (każdy na swoim fragmencie) i skleja wynik. Na długim materiale daje to
wielokrotnie krótszy czas niż jeden proces SVT-AV1, a tryb `--target-quality` dobiera CRF każdej
sceny tak, by trzymała zadany przedział VMAF.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `av1an` → nakładka `/danaco-nexus/danaco-programs/bin/av1an` |
| program | `/danaco-nexus/danaco-programs/wideo/av1an/program/av1an` — `av1an 0.5.2-unstable (rev 6487fa5)`, zbudowany z gałęzi `master`, bo wydanie 0.5.2 używa usuniętej w FFmpeg 9 opcji `-vsync` |
| koder | `SvtAv1EncApp` 2.3 (`-e svt-av1`) |
| FFmpeg | nakładka stawia FFmpeg 9.0.2 (z `libvmaf`) na początku PATH |
| sklejanie | `mkvmerge` (domyślnie, wynik MKV) |
| podział | metoda `hybrid` (FFmpeg); wtyczek VapourSynth lsmash, ffms2 i bestsource brak |
| konfiguracja VapourSynth | nakładka tworzy ją w `$XDG_CACHE_HOME/av1an-vapoursynth` |
| czas | 8 s 320×240, 2 sceny, 2 procesy: 0,9 s; z `--target-quality` (3 próby): 6 s |

Kiedy inny program: krótki klip — `ffmpeg -c:v libsvtav1`; jeden CRF dla całego filmu na
podstawie próbek — `ab-av1`; parametry kodera na surowym Y4M — `SvtAv1EncApp`.

## Zasady na współdzielonym serwerze

- Liczba rdzeni = `-w` (procesy) × `--lp` (wątki kodera). Trzymaj iloczyn ≤ 4–8:
  `-w 2 -v "--preset 8 --crf 30 --lp 2"`; zawsze `nice -n 10`.
- `-v` **zastępuje** domyślne parametry kodera — podawaj w nim wszystko: preset, CRF, `--lp`.
  Av1an sam dokłada `--keyint 0 --scd 0 --rc 0`, bo klatki kluczowe stawia na cięciach scen.
- Dziennik idzie domyślnie do `./logs/av1an.log.<data>`, a fragmenty do katalogu `.<hash>` obok —
  uruchamiaj w katalogu projektu albo podaj `-l` i `--temp`.
- Dźwięk domyślnie jest kopiowany (`-c:a copy`); zmiana: `-a="-c:a libopus -b:a 128k"` (ze znakiem `=`).

## Przepisy

### Kodowanie po scenach ze stałym CRF

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -f lavfi -i testsrc=s=320x240:r=25:d=4 \
  -filter_complex "[0:v][1:v]concat=n=2:v=1[v]" -map "[v]" -c:v libx264 -crf 16 -pix_fmt yuv420p film.mp4
nice -n 10 av1an -i film.mp4 -o film-av1.mkv -e svt-av1 -v "--preset 10 --crf 35 --lp 2" -w 2 \
  -l av1an.log --temp fragmenty -y 2>&1 | sed -n 's/.*scenecut: //p'
ffprobe -v error -show_entries stream=codec_name:format=duration -of csv=p=0 film-av1.mkv
# oczekiwane: found 2 scene(s)
# oczekiwane: av1
# oczekiwane: 8.000000
```

Dwa ujęcia z różnych generatorów dały dwie sceny, kodowane równolegle przez dwa procesy.

### Docelowa jakość VMAF dla każdej sceny

```bash przepis
# limit: 300
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v ffv1 wzorzec.mkv
nice -n 10 av1an -i wzorzec.mkv -o tq.mkv -e svt-av1 -v "--preset 10 --lp 2" -w 2 --target-quality 90-94 \
  --vmaf-res 320x240 --vmaf-threads 2 --probes 3 -l av1an.log --temp fragmenty -y >/dev/null 2>&1
grep -o 'Final Q=[0-9.]*, Final Score=[0-9.]*' av1an.log | tail -1
# oczekiwane: Final Score=9
```

Zmierzone: CRF 33, VMAF 93,09. Domyślne `--vmaf-res 1920x1080` skaluje mały obraz do 1080p — pomiar
trwa wtedy kilka razy dłużej, a wynik jest zaniżony (86,7 przy CRF 15, przedział nieosiągalny).
Podawaj rozdzielczość materiału.

### Dźwięk przekodowany do Opus

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=3 -f lavfi -i sine=d=3 -c:v ffv1 -c:a flac wzorzec.mkv
nice -n 10 av1an -i wzorzec.mkv -o z-dzwiekiem.mkv -e svt-av1 -v "--preset 12 --crf 40 --lp 2" -w 2 \
  -a="-c:a libopus -b:a 64k" -l av1an.log --temp fragmenty -y >/dev/null 2>&1
ffprobe -v error -show_entries stream=codec_name,pix_fmt -of csv=p=0 z-dzwiekiem.mkv
# oczekiwane: av1,yuv420p10le
# oczekiwane: opus
```

Wynik jest 10-bitowy (domyślne `--pix-format yuv420p10le`); 8 bitów: `--pix-format yuv420p`.

### Sam podział na sceny do pliku

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -f lavfi -i testsrc=s=320x240:r=25:d=4 \
  -filter_complex "[0:v][1:v]concat=n=2:v=1[v]" -map "[v]" -c:v libx264 -pix_fmt yuv420p film.mp4
av1an -i film.mp4 --sc-only -s sceny.json -l av1an.log --temp fragmenty -y >/dev/null 2>&1
jq -c '[.scenes[] | [.start_frame, .end_frame]]' sceny.json
# oczekiwane: [[0,100],[100,200]]
```

Plik scen (`-s sceny.json`) podany przy kolejnym kodowaniu pomija ponowne wykrywanie — przydatne
przy próbach różnych ustawień tego samego filmu.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer przeciążony | domyślnie tyle procesów, ile rdzeni, a każdy SVT bierze wiele wątków | `-w 2`, `--lp 2` w `-v`, `nice -n 10` |
| `--target-quality` nie trafia w przedział | pomiar w 1080p na małym obrazie | `--vmaf-res` = rozdzielczość materiału |
| po przerwaniu zostaje katalog `.<hash>` | fragmenty do wznowienia | `-r` wznawia; usuń katalog, gdy niepotrzebny |
| katalog `logs/` w projekcie | domyślne miejsce dziennika | `-l plik.log` |
| zmienione parametry nie działają | `-v` bez presetu i CRF | podaj w `-v` cały zestaw parametrów |
| `-a` traktowane jako następna opcja | brak `=` | `-a="-c:a libopus -b:a 128k"` |
| wynik MKV, potrzebny MP4 | sklejanie przez mkvmerge | `ffmpeg -i x.mkv -c copy -movflags +faststart x.mp4` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `av1an` · danaco-id-1243 · plik `SKILL.md`
