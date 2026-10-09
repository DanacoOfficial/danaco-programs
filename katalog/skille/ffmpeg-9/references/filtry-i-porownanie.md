# ffmpeg9 — filtry różnicujące i porównanie z systemowym ffmpeg 8.0.1

Materiał uzupełniający do `SKILL.md`. Wersja: n9.0.2-3-ga5923073bf-20260923. Od 02.10.2026 `ffmpeg` z
`/danaco-nexus/danaco-programs/bin` to ten sam program co `ffmpeg9`; dawny ffmpeg 7.0.2 (bez `drawtext`) usunięto.

## Co jest w ffmpeg9, a czego nie ma w `/usr/bin/ffmpeg` (8.0.1)

Sprawdzone 02.10.2026 przez `-filters`/`-encoders` obu programów:

| Funkcja | `/usr/bin/ffmpeg` 8.0.1 | ffmpeg9 | Uwaga |
|---|---|---|---|
| `drawtext` (tekst na obrazie) | jest | jest | w ffmpeg9 zawsze podawaj `fontfile=` |
| `libsvtav1` (koder AV1) | jest | jest | SVT-AV1 szybszy niż `libaom-av1` przy porównywalnej jakości |
| `libplacebo` (filtry GPU/Vulkan) | jest | jest, działa nawet bez GPU (llvmpipe) | wolniej niż realtime na softwarowym Vulkan |
| `libjxl` (JPEG XL) | jest | jest | kodowanie/dekodowanie JPEG XL |
| `libvvenc` (H.266/VVC) | **brak** | jest | bardzo nowy kodek, ograniczone wsparcie odtwarzaczy |
| `libvmaf` | **brak** | jest | ocena jakości kodowania |
| filtr `whisper` (transkrypcja) | brak | **brak (`--disable-whisper`)** | użyj `whisperx` |

Do sprawdzenia dowolnej innej funkcji przed założeniem, że jest/nie jest dostępna: `ffmpeg9 -filters | grep -i NAZWA`, `ffmpeg9 -encoders | grep -i NAZWA`, `ffmpeg9 -version | grep -o "enable-NAZWA"`.

## Pełna konfiguracja budowy ffmpeg9 (skrócona do istotnych flag)

```
--enable-gpl --enable-version3          # licencja GPLv3 (komponenty GPL włączone)
--enable-libx264 --enable-libx265       # H.264/H.265
--enable-libsvtav1 --enable-libaom      # AV1 (SVT-AV1 szybszy, libaom wolniejszy/dokładniejszy)
--enable-librav1e                       # trzeci koder AV1 (Rust)
--enable-libvpx                         # VP8/VP9
--enable-libvvenc                       # H.266/VVC
--enable-libplacebo --enable-vulkan     # filtry GPU
--enable-libfreetype --enable-libharfbuzz --enable-libfribidi --enable-fontconfig
                                         # drawtext + kształtowanie tekstu (arabski, hebrajski, itd.)
--enable-libass                         # napisy ASS/SRT (subtitles filter)
--enable-libopus --enable-libmp3lame --enable-libtwolame --enable-libvorbis
                                         # kodeki audio
--enable-librubberband --enable-libsoxr # zmiana tempa/wysokości, resampling wysokiej jakości
--enable-libwebp --enable-libjxl --enable-libopenjpeg
                                         # formaty obrazu (WebP, JPEG XL, JPEG 2000)
--disable-whisper                       # transkrypcja WYŁĄCZONA mimo wzmianek w dokumentacji ogólnej
--enable-chromaprint                    # odcisk akustyczny (jak fpcalc)
--enable-libvidstab                     # stabilizacja obrazu (filtr deshake/vidstab) — do prostych przypadków; do realnej stabilizacji z danymi żyroskopu użyj gyroflow
```

## Wzorzec: dwuprzebiegowy loudnorm w skrypcie

```bash
#!/usr/bin/env bash
set -euo pipefail
FF=/danaco-nexus/danaco-programs/bin/ffmpeg9
IN="$1"; OUT="$2"

# Przebieg 1: pomiar
MEASURED=$("$FF" -y -i "$IN" -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 \
  | sed -n '/^{/,/^}/p')

I=$(echo "$MEASURED" | python3 -c "import json,sys; print(json.load(sys.stdin)['input_i'])")
TP=$(echo "$MEASURED" | python3 -c "import json,sys; print(json.load(sys.stdin)['input_tp'])")
LRA=$(echo "$MEASURED" | python3 -c "import json,sys; print(json.load(sys.stdin)['input_lra'])")
THRESH=$(echo "$MEASURED" | python3 -c "import json,sys; print(json.load(sys.stdin)['input_thresh'])")
OFFSET=$(echo "$MEASURED" | python3 -c "import json,sys; print(json.load(sys.stdin)['target_offset'])")

# Przebieg 2: zastosowanie (liniowe, dokładne)
"$FF" -y -i "$IN" -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$THRESH:offset=$OFFSET:linear=true" \
  -c:v copy -c:a aac "$OUT"
```

## Tabela formatów wyjścia pod social media (zebrane wymiary i ustawienia)

| Platforma/format | Proporcje | Rozdzielczość | Filtr `-vf` |
|---|---|---|---|
| Instagram/TikTok Reels, Stories | 9:16 | 1080×1920 | `crop=ih*9/16:ih,scale=1080:1920` |
| Instagram feed (kwadrat) | 1:1 | 1080×1080 | `crop=ih:ih,scale=1080:1080` |
| Instagram feed (pionowy) | 4:5 | 1080×1350 | `crop=ih*4/5:ih,scale=1080:1350` |
| YouTube/Facebook standard | 16:9 | 1920×1080 | `scale=1920:1080` (bez crop, jeśli źródło już 16:9) |
| Twitter/X | 16:9 lub 1:1 | 1200×675 / 1200×1200 | jak wyżej, niższa rozdzielczość dopuszczalna |

Wszystkie warianty renderuj z tego samego montażu źródłowego jednym przebiegiem `ffmpeg9` na wariant (przepisy 2–3 w SKILL.md), nie transkoduj wariantu z wariantu (kumulacja strat kompresji).

## Diagnostyka błędów — ściągawka

| Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| `Task finished with error code: -22 (Invalid argument)` przy `vstack`/`hstack` | niezgodne wymiary łączonych strumieni wideo | dodaj `scale=W:H` do wyrównania przed łączeniem |
| `Use a pattern such as %03d...` | eksport pojedynczego obrazu bez `-update 1` | dodaj `-update 1` |
| `Unknown encoder 'libsvtav1'` (nie wystąpiło w tej instalacji, ale możliwe na innych buildach) | build bez `--enable-libsvtav1` | użyj `ffmpeg9` (ma SVT-AV1), sprawdź `-encoders \| grep av1` |
| Brak filtra mimo dokumentacji ogólnej (np. `whisper`) | build wyłączył go jawnie (`--disable-X`) | zawsze weryfikuj `-filters`/`-version` zamiast polegać wyłącznie na opisie |
| `Auto-inserting h264_mp4toannexb bitstream filter` (informacyjne, nie błąd) | `concat` demuxer na plikach H.264 w MP4 | normalne zachowanie, nie wymaga akcji |
