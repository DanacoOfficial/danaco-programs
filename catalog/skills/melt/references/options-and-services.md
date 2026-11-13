---
skill: melt
danaco-id: danaco-id-1145
program: melt
plik: references/options-and-services.md
temat: "Opcje wiersza poleceń, producenci, konsument avformat, presety, zmienne środowiska, wydajność"
---

# melt — opcje i usługi

Kiedy czytać ten plik: gdy potrzebna jest opcja spoza przepisów `SKILL.md`, właściwość konsumenta
`avformat`, preset eksportu, gdy render zajmuje za dużo zasobów albo gdy trzeba znaleźć filtr lub
przejście w katalogu usług.

## Opcje wiersza poleceń

| Opcja | Działanie |
|---|---|
| `-profile NAZWA` albo `-profile ./plik` | wymiary, kl./s, proporcje, przeplot; własny plik profilu `klucz=wartość` |
| `-consumer avformat:PLIK [klucz=wartość]…` | wyjście przez FFmpeg; `xml:PLIK.mlt` zapisuje oś czasu; `null` tylko przetwarza |
| `-filter USŁUGA[:arg]` | filtr na bieżącej ścieżce |
| `-attach-clip USŁUGA[:arg]` | filtr na ostatnim klipie — kilka takich działa obok siebie |
| `-attach USŁUGA` | filtr na wyjściu; kolejny `-attach` zagnieżdża się w poprzednim |
| `-mix N` + `-mixer USŁUGA` | przejście N klatek między dwoma ostatnimi cięciami |
| `-track`, `-audio-track`, `-video-track`, `-null-track` | nowa ścieżka: zwykła, tylko dźwięk, tylko obraz, ukryta |
| `-transition USŁUGA a_track=… b_track=…` | przejście między ścieżkami (`mix` dla dźwięku) |
| `-blank N`, `-repeat N`, `-split N`, `-swap`, `-remove`, `-join N` | edycja listy cięć |
| `-group klucz=wartość…`, `-chain`, `-link` | wspólne właściwości; łańcuch z linkami (`timeremap`, `crop`) |
| `-query [consumers\|producers\|filters\|transitions\|links\|profiles\|presets]` | katalog usług; `-query filter=NAZWA` — parametry w YAML |
| `-serialise [PLIK]` | zapis argumentów do pliku `.melt` bez renderu |
| `-progress2` | postęp w osobnych liniach (dziennik) |
| `-quiet`, `-silent`, `-verbose`, `-loglevel` | poziom komunikatów |

## Producenci w argumentach

| Zapis | Znaczenie |
|---|---|
| `plik.mp4 in=N out=M` | cięcie w klatkach, `out` włączne |
| `color:red`, `color:#1a1a2e` | plansza |
| `projekt.mlt`, `projekt.kdenlive` | projekt; `in=`/`out=` za nazwą renderuje fragment |
| `plik.melt` | plik z `-serialise` |
| `plik.png` | obraz (producent `qimage`; nakładka ustawia platformę offscreen) |
| `timewarp:2.0:plik.mp4` | zmiana tempa; `warp_pitch=1` zachowuje wysokość dźwięku |
| `glaxnimate:anim.json` | animacja Lottie |

## Konsument avformat

| Właściwość | Działanie |
|---|---|
| `vcodec=libx264 crf=20 preset=veryfast` | koder obrazu i jakość |
| `acodec=aac ab=192k`, `vb=4M` | osobne przepływności |
| `threads=2` | wątki kodera; domyślnie kilka rdzeni i ok. 1,3 GB RAM przy 1080p |
| `real_time=-2` | 2 wątki przetwarzania bez gubienia klatek; dodatnia wartość gubi klatki |
| `properties=YouTube` | preset z `share/mlt-7/presets/consumer/avformat` (np. `YouTube`, `x264-medium`, `webm`, `AV1`, `SVT-AV1`, `GIF`, `stills/PNG`, `ten_bit/ProRes HQ`) |
| `an=1`, `vn=1` | bez dźwięku, bez obrazu |
| `vcodec=png update=1` | jedna klatka PNG; sekwencja: `klatki/k%04d.png` (numeracja od 1) |
| `movflags=+faststart`, `g=`, `bf=`, `pix_fmt=` | opcje FFmpeg |

Właściwość podana po `properties=` nadpisuje preset (np. `threads=2`).

## Zmienne środowiska

| Zmienna | Działanie |
|---|---|
| `QT_QPA_PLATFORM=offscreen` | ustawia nakładka; moduł Qt (tekst, PNG, Lottie) działa bez ekranu |
| `LC_NUMERIC=C` | ustawia nakładka; przy polskim locale `0.5` było czytane jako 0 |
| `MLT_PROFILE=vertical_hd_30` | profil domyślny |
| `MLT_REPOSITORY`, `MLT_DATA`, `MLT_PROFILES_PATH`, `FREI0R_PATH`, `LADSPA_PATH` | ustawia skrypt paczki — nie nadpisuj |

## Wydajność (1080p25, 10 s, `libx264 preset=veryfast crf=20`)

| Wariant | Czas | CPU | Pamięć |
|---|---|---|---|
| wątki domyślne | 2,91 s | 359% | 1,30 GB |
| `threads=2` | 3,45 s | 284% | 675 MB |
| `threads=2` + `dynamictext` + `watermark` | 5,64 s | 199% | 629 MB |
| preset `YouTube` | 3,15 s | 424% | 1,42 GB |
| preset `YouTube` + `threads=2` | 4,89 s | 253% | 700 MB |

Start melt to 1,7–3,4 s — wiele krótkich renderów łącz w jedną oś czasu. Długi projekt najpierw
renderuj na próbce `in=0 out=249`, potem całość z `-progress2` i `timeout`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `melt` · danaco-id-1145 · plik `references/options-and-services.md`
