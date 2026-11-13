---
skill: auto-editor
danaco-id: danaco-id-1127
program: auto-editor
plik: references/flags-and-patterns.md
temat: "Pełna lista opcji auto-editor 31.6.0, podkomendy, porównanie z innymi programami i kontrola jakości przed renderem"
---

# auto-editor — opcje, podkomendy i wzorce

## Kiedy czytać ten plik

Gdy `SKILL.md` nie wystarcza: potrzebujesz opcji osi czasu, kontenera albo kodowania wyniku, pełnej
listy podkomend albo wzorca, który zatrzymuje render przy podejrzanych statystykach cięć. Wszystkie
opcje pochodzą z `auto-editor --help` w wersji 31.6.0.

## Opcje edycji

| Opcja | Domyślnie | Znaczenie |
|---|---|---|
| `-e`, `--edit` | `audio` | `audio[:threshold=N]`, `motion[:threshold=N]`, `none`; wyrażenia łączące metody opisuje dokumentacja auto-editor.com |
| `-m`, `--margin` | `0.2s` | bufor wokół aktywnych fragmentów; `PRZED,PO` asymetrycznie |
| `-s`, `--smooth` | `0.2s,0.1s` | minimalne cięcie, minimalny klip; `0` wyłącza wygładzanie |
| `--transition dissolve:CZAS[:MIN-CUT]` | — | przenikanie na cięciach i wyciszenie końców; cięcia krótsze niż MIN-CUT (domyślnie 1 s) bez przenikania |
| `-w:0`, `--when-silent` | `cut` | akcja dla ciszy: `cut`, `nil`, `speed:N`, `varispeed:N` |
| `-w:1`, `--when-normal` | `nil` | akcja dla fragmentów aktywnych |
| `--cut-out`, `--cut` | — | `START,STOP` — wymuszone wycięcie |
| `--add-in`, `--keep` | — | `START,STOP` — wymuszone zachowanie |
| `--set-speed` | — | `PRĘDKOŚĆ,START,STOP` |
| `--set-action` | — | `AKCJA,START,END`, np. `--set-action nil,0,5sec` |

## Opcje osi czasu i wyjścia

| Opcja | Znaczenie |
|---|---|
| `-ex`, `--export` | `kdenlive`, `shotcut`, `resolve`, `premiere`, `v3`; brak = render pliku |
| `-tb`, `-r`, `--frame-rate` | liczba klatek na sekundę osi czasu |
| `-ar`, `--sample-rate` | częstotliwość dźwięku osi czasu |
| `-res`, `--resolution` | `SZEROKOŚĆ,WYSOKOŚĆ` |
| `-b`, `--background` | kolor tła |
| `-o`, `--output` | plik wyniku (przy `--export` tylko rdzeń nazwy) |
| `-vn`, `-an`, `-sn`, `-dn` | bez strumieni obrazu, dźwięku, napisów, danych |
| `--faststart` / `--no-faststart` | `movflags +faststart` (domyślnie włączone) |
| `-c:v`, `-b:v`, `-crf`, `-preset`, `-pix_fmt`, `--scale` | kodowanie obrazu |
| `-c:a`, `-b:a`, `-layout`, `--mix-audio-streams`, `-anorm ebu\|peak` | kodowanie i normalizacja dźwięku |
| `--progress none`, `-q`, `--debug` | komunikaty |
| `--no-cache` | bez pamięci podręcznej analizy (`auto-editor cache` pokazuje wpisy) |

## Podkomendy

Zawsze przed nazwą pliku.

| Podkomenda | Do czego |
|---|---|
| `levels --edit METODA plik` | poziomy 0–1 klatka po klatce |
| `info plik`, `desc plik` | parametry i opis pliku |
| `subdump plik` | napisy zapisane w pliku |
| `waveform plik` | obraz przebiegu |
| `whisper plik MODEL` | transkrypcja wbudowanym Whisperem (`-f srt`, `-l pl`); wymaga pliku modelu — na serwerze do transkrypcji używaj `whisperx` |
| `cache` | wpisy pamięci podręcznej analizy |

## Kontrola jakości przed renderem

Procent długości wyniku czytaj ze `--stats` i zatrzymuj render, gdy wypada poza zakres:

```bash
proc=$(auto-editor nagranie.mp4 --progress none --stats | awk '/- output:/ {gsub("%","",$4); print $4}')
awk -v p="$proc" 'BEGIN { exit !(p >= 60 && p <= 95) }' && auto-editor nagranie.mp4 --progress none -o ciete.mp4
```

Poniżej 60% zostaje przy zwykłej mowie rzadko — sprawdź, czy próg nie wycina słów. Powyżej 95% materiał
nie ma wyraźnych przerw albo próg leży poniżej szumu tła (`scripts/prog.py`).

## Porównanie z innymi programami

| Zadanie | Program | Dlaczego nie auto-editor |
|---|---|---|
| cięcie co do klatki według decyzji montażysty | `kdenlive`, `shotcut` | auto-editor decyduje po głośności |
| cięcie po timecode bez kodowania | `ffmpeg -ss -t -c copy`, `mkvmerge --split` | auto-editor zawsze analizuje cały plik |
| stabilizacja obrazu | `gyroflow` | inny problem (ruch kamery) |
| cięcie po treści wypowiedzi | `whisperx` + `--cut-out` | auto-editor nie rozumie mowy |
| render z efektami i przejściami | `melt`, `kdenlive` | auto-editor daje zgrubny montaż |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `auto-editor` · danaco-id-1127 · plik `references/flags-and-patterns.md`
