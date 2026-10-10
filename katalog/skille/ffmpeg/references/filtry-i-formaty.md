---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/filtry-i-formaty.md
temat: "Tekst i napisy w obrazie, formaty platform, monitory obrazu, napisy jako ścieżka, diagnostyka komunikatów"
---

# Filtry i formaty

## Kiedy czytać ten plik

Sięgnij tu przy pracy nad wyglądem wyniku: tekst i napisy w obrazie, wersje na platformy
społecznościowe, kontrola ekspozycji i kolorów, napisy włączane w odtwarzaczu oraz przy
nieoczywistym komunikacie błędu ffmpeg.

## Dobry napis w obrazie (drawtext)

- Rozmiar względem wysokości: `h*0.05`–`h*0.07` dla napisu, `h*0.08`–`h*0.12` dla tytułu.
- Czytelność na każdym tle: cień (`shadowcolor=black@0.6:shadowx=2:shadowy=2`) albo
  półprzezroczyste tło (`box=1:boxcolor=black@0.35:boxborderw=20`). Sam biały tekst znika na jasnych kadrach.
- Margines bezpieczny: co najmniej 5% wysokości od krawędzi; w pionie 9:16 dolne 20% i górne 10%
  zasłania interfejs aplikacji.
- Wejście i wyjście: `alpha='if(lt(t,0.4),t/0.4,1)'` i `enable='between(t,START,KONIEC)'`.
- Krój zmienny (`Figtree[wght].ttf`) renderuje się w grubości domyślnej; pogrubienie daje osobny
  plik statyczny (np. `IBMPlexMono-Bold.ttf`).

## Napisy SRT w obrazie i jako ścieżka

- Wypalenie: filtr `subtitles=plik.srt:fontsdir=…:force_style='FontName=…,FontSize=16,Outline=2,MarginV=30'`.
  Jednostki stylu odnoszą się do 288 linii wirtualnych; w pionie zmniejsz `FontSize` do ok. 11–12,
  a `MarginV` podnieś do 50–60.
- Ścieżka w MP4: `ffmpeg -i film.mp4 -i napisy.srt -map 0 -map 1 -c copy -c:s mov_text film-napisy.mp4`.
  Muxer MP4 nadaje napisom `default=1` i nie da się tego cofnąć opcją `-disposition`; gdy napisy
  mają być opcjonalne, oddaj osobny plik `.srt`/`.vtt` albo użyj `MP4Box`.
- ASS w MP4 traci style, a napisów obrazkowych PGS MP4 nie przyjmuje — zostaw MKV albo wypal napisy.
- Jakość napisów (długość linii, znaki na sekundę) przygotuj w pliku SRT przed wypaleniem.

## Formaty platform społecznościowych

| Format | Proporcje | Rozdzielczość | Filtr |
|---|---|---|---|
| Reels, TikTok, Stories | 9:16 | 1080×1920 | rozmyte tło (przepis 6) albo `crop=ih*9/16:ih,scale=1080:1920` |
| kwadrat | 1:1 | 1080×1080 | `crop=ih:ih,scale=1080:1080` |
| pion w feedzie | 4:5 | 1080×1350 | `crop=ih*4/5:ih,scale=1080:1350` |
| poziom | 16:9 | 1920×1080 | `scale=1920:1080` |

Każdy wariant renderuj z materiału źródłowego, nie z innego wariantu (straty się sumują).
Zawsze `setsar=1`, dźwięk AAC 48 kHz, `-movflags +faststart`.

## Monitory obrazu

```bash
ffmpeg -nostdin -i film.mp4 -filter_complex "[0:v]split=2[a][b];[a]waveform=mode=column:mirror=1,scale=640:256[wf];\
[b]vectorscope=mode=color3,scale=640:256[vs];[wf][vs]vstack" -frames:v 1 -update 1 diag.png
```

`waveform` pokazuje ekspozycję (przepalenia przy górnej krawędzi), `vectorscope` nasycenie
i odcień. Oba mają różne domyślne wymiary — bez `scale` `vstack` kończy się błędem −22.

## Najgorsza klatka obok wzorca

```bash
N=250
ffmpeg -nostdin -v error -i zakodowany.mp4 -i wzorzec.mkv -filter_complex \
 "[0:v]select=eq(n\,$((N-1))),crop=640:360:640:360[a];[1:v]select=eq(n\,$((N-1))),crop=640:360:640:360[b];[b][a]hstack" \
 -frames:v 1 -update 1 porownanie.png
```

Przy ciemnych scenach rozjaśnij podgląd (`eq=brightness=0.2:gamma=1.6`) — artefakty w czerni widać
na zwykłym monitorze dopiero po rozjaśnieniu.

## Diagnostyka komunikatów

| Komunikat | Przyczyna | Naprawa |
|---|---|---|
| `Task finished with error code: -22 (Invalid argument)` przy `vstack`/`hstack` | różne wymiary | `scale` przed łączeniem |
| `Unrecognized option 'vsync'` | opcja usunięta w FFmpeg 9 (skrypty i programy pisane pod starsze wersje) | `-fps_mode passthrough` |
| `Unknown encoder 'libsvtav1'` | wywołany inny build ffmpeg niż ten z `bin` | sprawdź `command -v ffmpeg` |
| `Auto-inserting h264_mp4toannexb bitstream filter` | demuxer `concat` na H.264 w MP4 | informacja, nie błąd |
| `Svt[warn]: Non-RTC M10+ are meant for automation tooling usage` | preset ≥ 10 | do dostawy preset ≤ 8–9 |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/filtry-i-formaty.md`
