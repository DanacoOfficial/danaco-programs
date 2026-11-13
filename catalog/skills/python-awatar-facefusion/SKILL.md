---
name: python-awatar-facefusion
description: "Przetwarza twarz na zdjęciu i filmie przez FaceFusion 3.9 na CPU (facefusion.py headless-run): poprawa jakości twarzy GFPGAN 1.4, synchronizacja ust z nowym nagraniem Wav2Lip GAN, usuwanie tła MODNet do PNG z przezroczystością, zamiana twarzy hyperswap i diagnostyka wykrycia twarzy. Używaj zawsze, gdy zadanie brzmi: popraw twarz na starym nagraniu, dopasuj usta do lektora w krótkim ujęciu, wytnij osobę z tła, zamień twarz w materiale reklamowym, sprawdź, czy program widzi twarz — i wyłącznie wtedy, gdy zgoda osoby z wizerunku jest potwierdzona. Dłuższy dubbing lepiej zrobi python-awatar-musetalk, najdokładniejsze usta python-awatar-latentsync, ożywienie zdjęcia ruchem z nagrania python-awatar-fasterlp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1156
  program: python-awatar-facefusion
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "FaceFusion 3.9.0, onnxruntime 1.29.0"
---

# python-awatar-facefusion

`python-awatar-facefusion` to interpreter Pythona środowiska FaceFusion 3.9.0 (ONNX Runtime na CPU).
Program steruje się skryptem `facefusion.py` z podkomendą `headless-run`: jedno wywołanie to jedno
zadanie, w którym procesory (`--processors`) działają kolejno na tych samych klatkach.

## 1. Zgoda i oznaczanie — zanim cokolwiek uruchomisz

FaceFusion zmienia wizerunek konkretnej osoby, więc odpowiedzialność za wynik jest większa niż przy
zwykłej obróbce wideo.

- Procesory zmieniające tożsamość, mimikę albo wypowiedź (`face_swapper`, `lip_syncer`, `deep_swapper`,
  `face_editor`, `age_modifier`, `expression_restorer`) uruchamiaj tylko wtedy, gdy zadanie potwierdza
  pisemną zgodę osoby z wizerunku na ten materiał i cel. Gdy kontekst tego nie potwierdza, zapytaj.
- Modeli `deep_swapper` z nazwiskami realnych osób (`druuzil/…`, `iperov/…` w pomocy) nie używaj: służą
  podszywaniu się pod znane osoby.
- Materiał ze zmienioną twarzą albo ustami oznaczaj jako zmodyfikowany przez AI (napis i metadane,
  przepis 8); wymaga tego art. 50 unijnego AI Act.
- Filtra treści (`nsfw_1/2/3`) nie obchodź.
- Procesory bez zmiany tożsamości (`face_debugger`, `face_enhancer`, `background_remover`) też
  przetwarzają dane osobowe: materiał klienta trzymaj w katalogu projektu, próby usuwaj.

Przepisy tej paczki pracują na portrecie „Mona Lisa” (obraz w domenie publicznej, `assets/portret.jpg`)
i na głosie syntezatora `espeak-ng`, więc nie dotykają wizerunku żyjącej osoby.

## 2. Kiedy ten program, a kiedy inny

| Zadanie | Wybór |
|---|---|
| poprawa twarzy na zdjęciu lub starym filmie | `face_enhancer` (`gfpgan_1.4`) tutaj; same zdjęcia hurtem — `danaco-faces` |
| usta krótkiego ujęcia pod nowe nagranie | `lip_syncer` (`wav2lip_gan_96`) tutaj — szybki, usta liczone w 96 px |
| dubbing dłuższego nagrania prezentera | `python-awatar-musetalk` (MuseTalk 1.5, lepsze usta w zbliżeniu) |
| najdokładniejsze usta w kilkusekundowym ujęciu | `python-awatar-latentsync` (dyfuzja, minuty na sekundę) |
| mówiąca głowa z samego zdjęcia i dźwięku | `python-awatar-ditto` |
| ruch głowy i mimika z nagrania wzorcowego na zdjęcie | `python-awatar-fasterlp` |
| osoba bez tła na zdjęciu (portret) | `background_remover` (`modnet`) tutaj albo `rembg`; dowolny obiekt wskazany punktem — `sam3` |
| zamiana twarzy (za zgodą) | `face_swapper` (`hyperswap_1a_256`) tutaj — jedyny taki program na serwerze |
| awatar rysunkowy bez realnej osoby | `awatar` |

## 3. Ścieżki i stałe zasady uruchamiania

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/python-awatar-facefusion` (skrypt `sh`, `exec …/facefusion/srodowisko/bin/python "$@"`) |
| Program | `/danaco-nexus/danaco-programs/video/awatary/facefusion/program/facefusion.py`, wersja w `facefusion/metadata.py` |
| Modele | `/danaco-nexus/danaco-programs/models/wideo/facefusion` (tylko do odczytu, lista: `references/models-and-download.md`) |

Trzy zasady, bez których przebieg się nie uda:

1. Uruchamiaj z katalogu programu (`cd …/facefusion/program`), bo program szuka modeli ścieżką względną
   `.assets/models`. Ścieżki wejścia i wyjścia podawaj więc bezwzględnie.
2. Zawsze podawaj `--jobs-path` i `--temp-path` w swoim katalogu. Bez nich program zapisuje do `.jobs/`
   w katalogu programu (`root`) i kończy się `PermissionError`.
3. Wynik musi mieć to samo rozszerzenie co cel (`-t`). PNG z przezroczystością dostaniesz tylko z celu PNG;
   `-t x.jpg -o y.png` kończy się komunikatem `match the target and output extension!`.

Na serwerze dodawaj `--execution-providers cpu --execution-thread-count 4` (do 8) i `nice -n 10`
z `timeout`, bo przy obciążeniu jedna klatka kosztuje sekundy.

## 4. Modele dostępne od ręki

| Procesor | Model lokalny | Uwagi |
|---|---|---|
| `face_debugger` | — (detektory) | ramka i punkty twarzy, bez zmiany obrazu twarzy |
| `face_enhancer` | `gfpgan_1.4` (domyślny) | `--face-enhancer-blend 0–100` (domyślnie 80) |
| `lip_syncer` | `wav2lip_gan_96` (domyślny) | źródło `-s` to nagranie WAV; głos wydziela `kim_vocal_2` |
| `background_remover` | `modnet` (domyślny) | `--background-remover-fill-color R G B A`, domyślnie przezroczyste |
| `face_swapper` | `hyperswap_1a_256` | domyślny w FaceFusion `inswapper_128` nie jest na dysku — podawaj model jawnie |

Model spoza tej tabeli kończy przebieg po kilku sekundach komunikatem `validating hash for <model> failed`
i kodem 1 (przepis 7). Jak dołożyć model offline — `references/models-and-download.md`.

## 5. Przepisy

Przepisy uruchamiaj w pustym katalogu; `SKILL_DIR` wskazuje katalog paczki. Każdy przepis sam tworzy
wejście skryptem `scripts/przygotuj-wejscie.sh` (portret 288×384, `glos.wav` 1 s, `film.mp4` 1 s, 10 kl./s).
Czasy zmierzono 10.10.2026 przy obciążeniu serwera 230–260 (load average); przy spokojnym serwerze są
kilkakrotnie krótsze.

### Przepis 1. Wersja, podkomendy i modele lokalne

```bash przepis
F=/danaco-nexus/danaco-programs/video/awatary/facefusion/program
cd $F && python-awatar-facefusion facefusion.py --version
python-awatar-facefusion facefusion.py --help | grep -c 'headless-run'
ls /danaco-nexus/danaco-programs/models/wideo/facefusion | grep -E '^(gfpgan_1.4|wav2lip_gan_96|modnet|hyperswap_1a_256)\.onnx$'
# oczekiwane: 3.9.0
# oczekiwane: wav2lip_gan_96.onnx
```

Pełna lista modeli każdego procesora: `python-awatar-facefusion facefusion.py headless-run --help`.
Działają tylko te, których pliki leżą w katalogu modeli.

### Przepis 2. Czy program widzi twarz (face_debugger)

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
nice -n 10 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/portret.png" -t "$W/portret.png" -o "$W/debug.png" --processors face_debugger \
  --face-debugger-items bounding-box face-landmark-68 --execution-providers cpu --execution-thread-count 4
# oczekiwane: processing to image succeeded
# limit: 300
```

Wynik: obraz z czerwoną ramką i 68 punktami na twarzy; 23 s przy obciążeniu 230 (3 s przy spokojnym
serwerze), 1,5 GB RAM. Zacznij od tego kroku przy każdym nowym materiale: twarz bez ramki zostanie
pominięta przez wszystkie procesory twarzy, a wynik będzie identyczny z wejściem.

### Przepis 3. Poprawa twarzy (face_enhancer, gfpgan_1.4)

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
nice -n 10 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/portret.png" -t "$W/portret.png" -o "$W/poprawiony.png" --processors face_enhancer \
  --face-enhancer-model gfpgan_1.4 --face-enhancer-blend 80 --execution-providers cpu --execution-thread-count 4
# oczekiwane: processing to image succeeded
# limit: 600
```

Wynik: 25 s, 2,3 GB RAM; twarz wyostrzona, reszta kadru bez zmian. `--face-enhancer-blend 50` daje
łagodniejszy efekt, gdy poprawiona twarz odstaje od ziarna reszty zdjęcia.

### Przepis 4. Osoba bez tła (background_remover, modnet)

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
nice -n 10 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/portret.png" -t "$W/portret.png" -o "$W/bez-tla.png" --processors background_remover \
  --background-remover-model modnet --execution-providers cpu --execution-thread-count 4
ffprobe -v error -show_entries stream=pix_fmt -of csv=p=0 "$W/bez-tla.png"
# oczekiwane: rgba
# limit: 300
```

Wynik: PNG RGBA z przezroczystym tłem w 12 s. Cel JPG daje czarne tło zamiast przezroczystości;
kolor wypełnienia ustawisz `--background-remover-fill-color 0 255 0 255` (zielone tło do kluczowania).

### Przepis 5. Usta pod nowe nagranie (lip_syncer, wav2lip_gan_96) — tylko za zgodą

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
nice -n 10 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/glos.wav" -t "$W/film.mp4" -o "$W/usta.mp4" --processors lip_syncer \
  --lip-syncer-model wav2lip_gan_96 --execution-providers cpu --execution-thread-count 4
ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$W/usta.mp4"
# oczekiwane: processing to video succeeded
# oczekiwane: audio
# limit: 900
```

Wynik: 10 klatek w 84 s (pierwsza klatka ok. 50 s to ładowanie modeli, potem 1–3 s na klatkę), 5,1 GB
RAM; wynik ma ścieżkę dźwiękową z `-s`. Na materiale z kamery 576×768 i 10 klatkach: 77 s. Film
dłuższy niż kilka sekund licz z `--trim-frame-start/--trim-frame-end` najpierw na próbce.

### Przepis 6. Zamiana twarzy (face_swapper, hyperswap_1a_256) — tylko za zgodą

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
nice -n 10 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/portret.png" -t "$W/portret.png" -o "$W/zamiana.png" --processors face_swapper \
  --face-swapper-model hyperswap_1a_256 --execution-providers cpu --execution-thread-count 4
# oczekiwane: processing to image succeeded
# limit: 600
```

Przepis podaje tę samą twarz jako źródło i cel: sprawdza potok bez tworzenia cudzego wizerunku. Wynik:
40 s przy obciążeniu 250 (3,6 s przy spokojnym serwerze), 2,9 GB RAM. Na filmie 25 klatek 576×768
przy 8 wątkach: 17,8 s. Przy kilku osobach w kadrze wskaż jedną: `--face-selector-mode reference
--reference-face-position 0` i sprawdź wybór przepisem 2.

### Przepis 7. Model spoza dysku kończy się błędem, nie wisi

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
W=$PWD
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
timeout 120 python-awatar-facefusion facefusion.py headless-run --jobs-path "$W/zadania" --temp-path "$W/zadania" \
  -s "$W/portret.png" -t "$W/portret.png" -o "$W/x.png" --processors face_enhancer \
  --face-enhancer-model codeformer --execution-providers cpu > "$W/wynik.txt" 2>&1 || echo "kod=$?"
tail -1 "$W/wynik.txt"
# oczekiwane: validating hash for codeformer failed
# oczekiwane: kod=1
# limit: 180
```

Wynik: koniec po 3,2 s. Kod 1 i ten komunikat znaczą „brak modelu na dysku”, nie błąd danych — wybierz
model z sekcji „Modele dostępne od ręki” albo dołóż brakujący (`references/models-and-download.md`).

### Przepis 8. Oznaczenie wyniku jako zmodyfikowanego przez AI

```bash przepis
sh "$SKILL_DIR/scripts/przygotuj-wejscie.sh"
ffmpeg -v error -y -i film.mp4 -vf "drawtext=text='Materiał zmodyfikowany przez AI':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:fontsize=14:fontcolor=white:box=1:boxcolor=black@0.5:x=6:y=h-th-6" \
  -metadata comment='Twarz zmieniona programem FaceFusion 3.9 za zgodą osoby, zgoda nr 1/2026' -c:v libx264 -c:a copy oznaczony.mp4
ffprobe -v error -show_entries format_tags=comment -of csv=p=0 oznaczony.mp4
# oczekiwane: za zgodą osoby
```

Numer zgody w metadanych wiąże plik z dokumentem zgody klienta; napis w kadrze widzi odbiorca.

### Przepis 9. Dziennik zadań

```bash
cd /danaco-nexus/danaco-programs/video/awatary/facefusion/program
python-awatar-facefusion facefusion.py job-list completed --jobs-path "$W/zadania"
```

Status podaje się argumentem pozycyjnym (`completed`, `queued`, `failed`, `drafted`); opcja `--job-status`
nie istnieje. Zadania przerwane `timeout`em zostają w `queued/` — po pracy usuń cały katalog `--jobs-path`.

## 6. Najważniejsze opcje `headless-run`

| Opcja | Działanie |
|---|---|
| `-s` / `-t` / `-o` | źródło (twarz albo nagranie dla `lip_syncer`), cel (obraz albo film), wynik |
| `--processors A B …` | procesory w kolejności działania, np. `face_swapper face_enhancer` |
| `--face-selector-mode one\|many\|reference` | jedna twarz, wszystkie, wskazana pozycją na klatce `--reference-frame-number` |
| `--face-mask-types box occlusion area region` | maska wklejania; `occlusion` omija dłonie i włosy przed twarzą |
| `--trim-frame-start N --trim-frame-end M` | tylko fragment filmu (próbka przed pełnym przebiegiem) |
| `--output-video-encoder libx264 --output-video-quality 0–100` | koder i jakość wyniku wideo |
| `--execution-thread-count 1–32` | wątki ONNX Runtime; na współdzielonym serwerze 4–8 |
| `--video-memory-strategy strict\|moderate\|tolerant` | ile modeli trzymać w pamięci między klatkami |
| `--log-level error\|warn\|info\|debug` | przy `warn` znikają komunikaty `succeeded`, na których opierają się kontrole |

## 7. Pułapki odkryte w próbach

- Uruchomienie spoza katalogu programu kończy się brakiem modeli, a bez `--jobs-path` — `PermissionError`.
- Każdy start pyta serwery GitHub i Hugging Face o adresy modeli (limit 5 s na zapytanie); pierwszy
  przebieg jest przez to o kilka sekund dłuższy także przy modelach lokalnych.
- `lip_syncer` liczy usta w 96×96 px: przy zbliżeniu twarzy usta wychodzą miękkie. Do zbliżeń wybierz
  `python-awatar-musetalk` albo `python-awatar-latentsync`.
- Film bez dźwięku daje w dzienniku `restoring audio skipped` — to nie błąd.
- Pamięć rośnie z liczbą procesorów i długością filmu (do 5 GB przy `lip_syncer`); uruchamiaj jedno
  zadanie naraz.

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/przygotuj-wejscie.sh` | gdy potrzebujesz materiału próbnego (portret, głos, 1 s filmu) bez wizerunku żyjącej osoby |
| `assets/portret.jpg` | portret wejściowy skryptu: „Mona Lisa”, domena publiczna, 288×384 |
| `references/models-and-download.md` | gdy potrzebny jest model spoza sekcji „Modele dostępne od ręki”, przebieg kończy się `validating hash … failed` albo trzeba dołożyć model offline |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-facefusion` · danaco-id-1156 · plik `SKILL.md`
