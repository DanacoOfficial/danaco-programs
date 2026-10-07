---
name: facefusion
description: "FaceFusion 3.9.0 na serwerze Danaco (polecenie python-awatar-facefusion, CPU, ONNX) — zamiana twarzy (face_swapper, model lokalny hyperswap_1a_256), diagnostyka wykrycia twarzy (face_debugger), a po pobraniu modeli przez właściciela serwera także synchronizacja ust (lip_syncer), poprawa twarzy (face_enhancer), usuwanie tła, kolorowanie i powiększanie klatek; sterowane `facefusion.py headless-run` z obowiązkowymi `--jobs-path` i `--temp-path` w $TMPDIR. TYLKO ZA PISEMNĄ ZGODĄ osoby, której wizerunek jest przetwarzany — sięgaj po ten skill wyłącznie, gdy taka zgoda została jawnie potwierdzona przez użytkownika/klienta, nigdy domyślnie; wynik oznaczaj jako zmodyfikowany przez AI. Przy potwierdzonej zgodzie: zamiana twarzy w materiale reklamowym, dubbing z synchronizacją ust, poprawa jakości twarzy w starym materiale."
---

# FaceFusion 3.9.0 — przetwarzanie twarzy na CPU (wyłącznie za zgodą)

## Zasada nadrzędna: zgoda, oznaczenie, żadnych cudzych tożsamości

FaceFusion zmienia wizerunek konkretnej osoby. **Nie uruchamiaj procesorów zmieniających tożsamość,
mimikę, wiek ani wypowiedź (face_swapper, deep_swapper, lip_syncer, face_editor, age_modifier,
expression_restorer) bez jawnie potwierdzonej, pisemnej zgody osoby z wizerunku** (albo klienta, który
taką zgodę ma i przedstawił — np. umowa z modelem lub aktorem na konkretny materiał). Jeżeli kontekst
zadania zgody nie potwierdza — zapytaj przed uruchomieniem. Deepfake bez zgody jest nadużyciem niezależnie
od technicznej łatwości.

- **Modele `deep_swapper` z nazwiskami realnych osób** (lista `druuzil/…` w `--help`, np. aktorów
  i piosenkarzy) służą do podszywania się pod konkretne, publicznie znane osoby — **nie używaj ich**.
- **Oznaczaj wynik**: materiał ze zmienioną twarzą lub głosem ma być rozpoznawalny jako zmodyfikowany
  przez AI (napis w kadrze i opis w metadanych — przepis 11); unijny AI Act (art. 50) wymaga ujawniania,
  że treść typu deepfake została wygenerowana lub zmanipulowana.
- **Wbudowany filtr NSFW** (modele `nsfw_1/2/3`, lokalne) — nie próbuj go obchodzić.
- Procesory analityczne (`face_debugger`) i poprawiające jakość bez zmiany tożsamości (`face_enhancer`,
  `frame_enhancer`, `frame_colorizer`, `background_remover`) są mniej wrażliwe, ale nadal przetwarzają dane
  osobowe (wizerunek) — materiał klienta tylko w katalogu projektu, bez publikacji prób.

## 1. Do czego służy i kiedy go używać

- **Zamiana twarzy w materiale z zgodą** (np. modelka w reklamie zamiast aktorki ze zdjęć próbnych, gdy obie
  osoby się zgodziły) — `face_swapper` z lokalnym `hyperswap_1a_256`.
- **Diagnostyka „czy program widzi twarz”** przed dłuższym przetwarzaniem — `face_debugger` rysuje ramki
  i punkty charakterystyczne, bez zmiany tożsamości.
- **Po dostarczeniu modeli przez właściciela serwera** (sekcja 3): synchronizacja ust z nowym nagraniem
  (`lip_syncer`: `wav2lip_96`, `wav2lip_gan_96`, `edtalk_256`), poprawa twarzy (`face_enhancer`: `codeformer`,
  `gfpgan_*`, `gpen_bfr_*`, `restoreformer_plus_plus`), usuwanie tła (`background_remover`), kolorowanie
  (`frame_colorizer`), powiększanie klatek (`frame_enhancer`).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Brak potwierdzonej zgody | nie używaj wcale |
| Synchronizacja ust z lektorem (dubbing, awatar) | `python-awatar-musetalk` (MuseTalk 1.5), `python-awatar-latentsync` (dokładniejszy, wolniejszy) |
| Animacja zdjęcia twarzy (ruch głowy, mimika z nagrania) | `python-awatar-fasterlp` (LivePortrait) |
| Poprawa jakości twarzy na zdjęciach | `danaco-twarze` (GFPGAN 1.4, CodeFormer — modele na dysku) |
| Usuwanie tła | `rembg`, `transparent-background` |
| Powiększanie obrazu bez twarzy | `realesrgan` |
| Awatary rysunkowe (bez realnych osób) | `awatar` (DiceBear, SVG/PNG) |

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `python-awatar-facefusion` → `/danaco/programy/bin/python-awatar-facefusion` (skrypt `sh`: `exec /danaco/programy/wideo/awatary/facefusion/srodowisko/bin/python "$@"` — pełna ścieżka, bo dowiązanie uruchamiało Pythona bez pakietów środowiska) |
| Program | `/danaco/programy/wideo/awatary/facefusion/program/facefusion.py` (wersja 3.9.0 w `facefusion/metadata.py`), `facefusion.ini`, `LICENSE.md` |
| Środowisko | `/danaco/programy/wideo/awatary/facefusion/srodowisko` (onnxruntime na CPU) |
| Modele | `/danaco/programy/modele/wideo/facefusion` (1,4 GB; `program/.assets/models` to dowiązanie tutaj): `yoloface_8n`, `2dfan4`, `fan_68_5`, `arcface_w600k_r50`, `bisenet_resnet_34`, `fairface`, `xseg_1`, `kim_vocal_2`, `nsfw_1/2/3`, `hyperswap_1a_256` — każdy `.onnx` z `.hash` |
| Rejestr | `/danaco/programy/katalog/rejestr/wideo.json`, wpis `python-awatar-facefusion` („Tylko za pisemną zgodą osoby z wizerunku”) |
| Uruchamianie | zawsze `cd /danaco/programy/wideo/awatary/facefusion/program` (zasoby względne), zawsze `--jobs-path` i `--temp-path` w katalogu zadania |

## 3. Pliki tymczasowe i pamięć podręczna

- **`--jobs-path` i `--temp-path` są obowiązkowe** — bez nich program zapisuje zadania do `.jobs/` w katalogu
  programu (`root`, brak zapisu) i kończy się `PermissionError`. Podawaj katalog zadania w `$TMPDIR`
  (`/danaco/cache/konta/$USER/tmp/ff`) albo w projekcie klienta.
- W `--jobs-path` powstają podkatalogi `drafted`, `queued`, `completed`, `failed` z plikiem JSON każdego
  przebiegu (w próbach 56 KB po pięciu przebiegach). Zadanie przerwane `timeout`em zostaje w `queued` —
  usuwaj je (`rm`) albo cały katalog po pracy. Klatki pośrednie trafiają do `--temp-path` i są sprzątane po
  udanym przebiegu.
- **Modele spoza listy lokalnej nie pobiorą się z konta agenta**: katalog modeli należy do `root`, a próba
  użycia np. `face_enhancer codeformer` zawisła na `downloading: 0% … file_name=codeformer.hash` i po 80 s
  przerwał ją `timeout` (kod 124). Pobranie modeli (`facefusion.py force-download` z kontem mającym zapis do
  `/danaco/programy/modele/wideo/facefusion`) należy do właściciela serwera.
- Materiały klienta (zdjęcia, nagrania, wyniki) — tylko w katalogu projektu; próby techniczne w `$TMPDIR`
  i usuwane po sprawdzeniu. Nic w `~`.

## 4. Przegląd opcji i podkomend

Podkomendy (`facefusion.py --help`): `run` (interfejs WWW — nie na serwerze), `headless-run` (jedno zadanie),
`batch-run`, `force-download`, `benchmark`, `job-list STATUS`, `job-create`, `job-submit[-all]`,
`job-delete[-all]`, `job-add-step`, `job-remix-step`, `job-insert-step`, `job-remove-step`,
`job-run[-all]`, `job-retry[-all]`.

| Opcja `headless-run` | Działanie |
|---|---|
| `-s/--source-paths` | twarz źródłowa (obraz) albo nagranie (dla `lip_syncer`) |
| `-t/--target-path`, `-o/--output-path` | obraz/film docelowy, wynik |
| `--processors …` | kolejno: `age_modifier`, `background_remover`, `deep_swapper`, `expression_restorer`, `face_debugger`, `face_editor`, `face_enhancer`, `face_swapper`, `frame_colorizer`, `frame_enhancer`, `lip_syncer` |
| `--face-swapper-model` | `hyperswap_1a_256` (lokalny); pozostałe (`inswapper_128`, `hyperswap_1b/1c_256`, `ghost_*`, `simswap_*`…) wymagają pobrania |
| `--face-swapper-pixel-boost 256x256…1024x1024`, `--face-swapper-weight` | rozdzielczość i siła zamiany |
| `--face-debugger-items` | np. `bounding-box`, `face-landmark-68`, `face-mask` |
| `--face-detector-model`, `--face-landmarker-model`, `--face-occluder-model`, `--face-parser-model` | modele analizy (lokalne: `yolo_face`/`yoloface_8n`, `2dfan4`, `xseg_1`, `bisenet_resnet_34`) |
| `--face-selector-mode one\|many\|reference`, `--face-selector-order`, `--reference-face-position` | która twarz w kadrze (przy kilku osobach) |
| `--face-mask-types` | maski (np. okluzja przez dłonie, włosy) |
| `--trim-frame-start/--trim-frame-end` | fragment filmu (próbka) |
| `--output-video-encoder libx264\|libx265\|libvpx-vp9\|…`, `--output-video-preset`, `--output-video-quality 0–100`, `--output-video-fps`, `--output-image-quality` | parametry wyniku |
| `--execution-providers cpu`, `--execution-thread-count 1–32`, `--video-memory-strategy strict\|moderate\|tolerant` | wykonanie na CPU, wątki, pamięć |
| `--temp-frame-format`, `--log-level error\|warn\|info\|debug` | klatki pośrednie, szczegółowość dziennika |

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 — wyłącznie testy techniczne na materiale demonstracyjnym z repozytorium MuseTalk
(`/danaco/programy/wideo/awatary/musetalk/program/data/video/sun.mp4`), bez publikacji i z usunięciem wyników.
Zamianę twarzy sprawdzono w wariancie **źródło = ta sama osoba co cel** (kontrola działania potoku bez
tworzenia wizerunku innej osoby). W przepisach `F=/danaco/programy/wideo/awatary/facefusion/program`
i `Z=$TMPDIR/ff` (katalog zadań).

### Przepis 1. Środowisko i podkomendy

```bash
cd $F && python-awatar-facefusion facefusion.py --help | head -30
python-awatar-facefusion facefusion.py headless-run --help > "$TMPDIR/ff-help.txt"
grep -oE '\[--[a-z-]+-model \{[^}]*\}\]' "$TMPDIR/ff-help.txt" | cut -c1-120
```

Wynik: 19 podkomend (od `run` do `job-retry-all`) w 0,2 s; pełna pomoc `headless-run` z listą modeli każdego
procesora. Porównaj listę z plikami w `/danaco/programy/modele/wideo/facefusion` — działają tylko modele z tego
katalogu.

### Przepis 2. Diagnostyka wykrycia twarzy (face_debugger)

```bash
cd $F && python-awatar-facefusion facefusion.py headless-run --jobs-path $Z --temp-path $Z \
  -s twarz.jpg -t twarz.jpg -o debug.jpg --processors face_debugger \
  --face-debugger-items bounding-box face-landmark-68 --execution-providers cpu --execution-thread-count 4
```

Wynik: `processing to image succeeded in 1.83 seconds` (3,0 s łącznie, 1,5 GB RAM), obraz 576×768 z ramką
i 68 punktami (60 318 pikseli innych niż w wejściu). Zawsze zaczynaj od tego kroku: jeśli nie ma ramki,
zamiana i poprawa twarzy pominą klatkę.

### Przepis 3. Zamiana twarzy na zdjęciu (tylko za zgodą)

```bash
cd $F && python-awatar-facefusion facefusion.py headless-run --jobs-path $Z --temp-path $Z \
  -s twarz-osoby-ze-zgoda.jpg -t zdjecie.jpg -o wynik.jpg \
  --processors face_swapper --face-swapper-model hyperswap_1a_256 --execution-providers cpu --execution-thread-count 4
```

Test potoku (źródło = cel, ta sama osoba): `processing to image succeeded in 6.39 seconds`, 8,1 s łącznie,
2,9 GB RAM. Zdjęcie źródłowe: twarz dobrze oświetlona, frontalna, bez okularów przeciwsłonecznych —
jakość źródła decyduje o wyniku bardziej niż ustawienia.

### Przepis 4. Zamiana twarzy w filmie (tylko za zgodą)

```bash
cd $F && python-awatar-facefusion facefusion.py headless-run --jobs-path $Z --temp-path $Z \
  -s twarz.jpg -t film.mp4 -o wynik.mp4 --processors face_swapper --face-swapper-model hyperswap_1a_256 \
  --execution-providers cpu --execution-thread-count 8 --output-video-encoder libx264 --output-video-quality 80
ffprobe -v error -show_entries stream=codec_type,width,height -of csv=p=0 wynik.mp4
```

Test potoku na 1 s filmu (25 klatek 576×768, ta sama osoba): `processing to video succeeded in 17.77 seconds`
(ok. 0,7 s na klatkę przy 8 wątkach), 4,7 GB RAM, wynik `video,576,768`. Film bez ścieżki dźwiękowej daje
w dzienniku `restoring audio skipped` — to nie błąd; ścieżka audio celu jest przenoszona do wyniku.
Poprzednia wersja skilla zmierzyła 2 min 9 s dla 38 klatek 704×1216 przy domyślnych wątkach.

### Przepis 5. Najpierw próbka kilku klatek

```bash
cd $F && python-awatar-facefusion facefusion.py headless-run --jobs-path $Z --temp-path $Z \
  -s twarz.jpg -t film.mp4 -o probka.mp4 --processors face_debugger --face-debugger-items bounding-box \
  --trim-frame-start 0 --trim-frame-end 5 --execution-providers cpu --execution-thread-count 4
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 probka.mp4   # 5
```

Wynik: 5 klatek w 4,1 s. Przed całym filmem sprawdź na próbce detekcję (debugger) i wygląd zamiany; potem
szacuj czas: klatki × 0,7–3,3 s.

### Przepis 6. Kilka osób w kadrze

```bash
... --face-selector-mode reference --reference-face-position 0 --reference-frame-number 0 ...
... --face-selector-mode many ...                         # wszystkie wykryte twarze
... --face-selector-order left-right ...                   # kolejność twarzy przy wyborze
```

Domyślny tryb `one` bierze jedną twarz; przy kilku osobach, z których zgodę ma tylko jedna, **musisz** wskazać
ją trybem `reference` (pozycja twarzy na klatce referencyjnej) i sprawdzić na próbce z `face_debugger`, że
pozostałe twarze zostają nietknięte. (Opcje z `--help`; wariantu z kilkoma osobami nie testowano.)

### Przepis 7. Procesory bez lokalnych modeli — objaw i postępowanie

```bash
cd $F && timeout 80 python-awatar-facefusion facefusion.py headless-run --jobs-path $Z --temp-path $Z \
  -s twarz.jpg -t twarz.jpg -o enh.jpg --processors face_enhancer --face-enhancer-model codeformer --execution-providers cpu
echo $?     # 124 — wisiało na „downloading: 0% … codeformer.hash”
```

Program nie zgłasza błędu uprawnień, tylko czeka na pobranie, którego nie może zapisać. Zawsze uruchamiaj
z `timeout`. Plan B: równoważne narzędzie z modelami na dysku (`danaco-twarze` dla poprawy twarzy, `rembg` dla
tła, `realesrgan` dla powiększania, `python-awatar-musetalk` dla ust) albo prośba do właściciela serwera
o `force-download` wybranych modeli.

### Przepis 8. Dziennik zadań

```bash
cd $F && python-awatar-facefusion facefusion.py job-list completed --jobs-path $Z
ls $Z/queued    # zadania przerwane
```

Wynik: tabela zadań `headless-…` z liczbą kroków, czasem utworzenia i stanem `completed`. Status podaje się
argumentem pozycyjnym (`job-list completed`), nie opcją — `--job-status` kończy się `unrecognized arguments`.

### Przepis 9. Łączenie procesorów (po dostarczeniu modeli)

```bash
... --processors face_swapper face_enhancer --face-swapper-model hyperswap_1a_256 --face-enhancer-model codeformer ...
```

Procesory działają w podanej kolejności na tych samych klatkach (najpierw zamiana, potem poprawa); czas to
suma czasów procesorów. Niesprawdzone na serwerze — `codeformer` nie jest lokalny (przepis 7).

### Przepis 10. Synchronizacja ust (po dostarczeniu modeli, tylko za zgodą)

```bash
... -s nagranie-lektora.wav -t film-osoby.mp4 -o dubbing.mp4 --processors lip_syncer --lip-syncer-model wav2lip_gan_96 ...
```

Zmienia to, co osoba „mówi” — wymaga zgody na konkretny tekst. Modele `wav2lip_*`/`edtalk_256` nie są lokalne,
więc na koncie agenta nie zadziała (niesprawdzone); na serwerze ten sam cel realizuje `python-awatar-musetalk`
z modelami na dysku.

### Przepis 11. Oznaczenie wyniku jako zmodyfikowanego przez AI

```bash
ffmpeg9 -v error -y -i wynik.mp4 -vf "drawtext=text='Materiał zmodyfikowany przez AI':fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.5:x=10:y=h-th-10" \
  -metadata comment='Twarz zmodyfikowana narzędziem FaceFusion 3.9 za zgodą osoby (zgoda nr …)' -c:v libx264 -crf 20 oznaczony.mp4
ffprobe -v error -show_entries format_tags=comment -of csv=p=0 oznaczony.mp4
```

Wynik: napis na dole kadru i komentarz w metadanych odczytany przez `ffprobe`. `drawtext` jest w `ffmpeg9`
(9.0.2), nie w domyślnym `ffmpeg` 7. Numer zgody w metadanych wiąże plik z dokumentem zgody klienta.

### Przepis 12. Sprzątanie po próbie

```bash
rm -rf "$TMPDIR/ff" "$TMPDIR/ff-help.txt"      # zadania, pliki pośrednie
rm -f debug.jpg wynik*.jpg wynik*.mp4 probka.mp4 oznaczony.mp4
```

Wyniki prób z wizerunkiem (nawet demonstracyjnym) usuwaj od razu po kontroli; w projekcie klienta przechowuj
tylko materiały objęte zgodą i tylko przez okres, na który zgoda została udzielona.

## 6. Integracja z innymi programami serwera

- **`ffmpeg`/`ffmpeg9`**: wycinanie fragmentu i klatki źródłowej (`-ss … -frames:v 1`), kontrola wyniku
  (`ffprobe`), oznaczanie napisem i metadanymi (przepis 11), przywracanie dźwięku, gdy przetwarzasz osobno.
- **`python-awatar-musetalk`**, **`python-awatar-latentsync`**, **`python-awatar-fasterlp`**: synchronizacja ust
  i animacja twarzy z modelami na dysku — pierwszy wybór zamiast procesorów FaceFusion bez lokalnych modeli.
- **`danaco-twarze`**: poprawa jakości twarzy (GFPGAN 1.4, CodeFormer) po zamianie, jeśli potrzebna.
- **`rembg`**, **`transparent-background`**: tło; **`realesrgan`**: powiększenie.
- **`sam3`**: maska obiektu/osoby w filmie do kompozycji po przetworzeniu.
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, CPU) | Wynik |
|---|---|
| `face_debugger`, zdjęcie 576×768, 4 wątki | 1,8 s przetwarzania, 3,0 s łącznie, 1,5 GB RAM |
| `face_swapper` `hyperswap_1a_256`, zdjęcie, 4 wątki | 6,4 s przetwarzania, 8,1 s łącznie, 2,9 GB RAM |
| `face_swapper`, film 25 klatek 576×768, 8 wątków | 17,8 s (0,7 s/klatkę), 4,7 GB RAM |
| próbka 5 klatek z debuggerem | 4,1 s |
| poprzednia wersja skilla: 38 klatek 704×1216 | 2 min 9 s (ok. 3,3 s/klatkę) |

- Pamięć rośnie z liczbą procesorów i długością filmu — przy kilku zadaniach naraz serwer szybko zużyje
  dziesiątki GB; uruchamiaj jedno zadanie i `--execution-thread-count` 4–8.
- `--video-memory-strategy strict` ogranicza pamięć kosztem czasu (niesprawdzone).
- Zawsze `timeout` dopasowany do liczby klatek.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError` przy `.jobs/drafted/*.json` | brak `--jobs-path`/`--temp-path` | oba w `$TMPDIR` albo projekcie |
| Proces wisi na `downloading: 0% … .hash` | model nielokalny, katalog modeli tylko do odczytu | `timeout`; narzędzie z lokalnymi modelami albo `force-download` przez właściciela |
| Wynik identyczny z wejściem | twarz niewykryta (profil, zasłonięcie, mała twarz) | `face_debugger` na próbce; inne `--face-detector-model` (lokalny tylko `yoloface_8n`) |
| Zamieniona niewłaściwa osoba | tryb `one` przy kilku twarzach | `--face-selector-mode reference` + próbka (przepis 6) |
| `unrecognized arguments: --job-status` | status to argument pozycyjny | `job-list completed` |
| Zadania gromadzą się w `queued` | przebiegi przerwane `timeout`em | usuń katalog zadań po pracy |
| Brak dźwięku w wyniku | cel nie miał ścieżki audio (`restoring audio skipped`) | dołóż dźwięk `ffmpeg -i wynik.mp4 -i audio … -map` |
| `ImportError`/brak pakietów | uruchomiony inny Python niż środowiska | zawsze `python-awatar-facefusion` |

## 9. Checklista

- [ ] Pisemna zgoda osoby z wizerunku potwierdzona w zadaniu (zakres: materiał, cel, czas); bez niej — stop.
- [ ] Żadnych modeli `deep_swapper` z nazwiskami realnych osób.
- [ ] Uruchomienie z katalogu programu, `--jobs-path` i `--temp-path` poza nim, `--execution-providers cpu`.
- [ ] Model procesora jest w `/danaco/programy/modele/wideo/facefusion`; inaczej inne narzędzie.
- [ ] Próbka `--trim-frame-*` z `face_debugger` przed pełnym przebiegiem; właściwa osoba wybrana.
- [ ] `timeout`, 4–8 wątków, jedno zadanie naraz.
- [ ] Wynik oznaczony (napis i metadane z numerem zgody).
- [ ] Próby i pliki pośrednie usunięte; materiały klienta tylko w projekcie.

## 10. Ścieżka nauki

1. **Zasady.** Przeczytaj zasadę nadrzędną i licencję (sekcja 11); ustal z klientem wzór zgody i sposób
   oznaczania wyników.
2. **Uruchomienie.** Przepisy 1 i 8: pomoc, lista modeli lokalnych, katalog zadań, dziennik zadań.
3. **Analiza bez zmiany tożsamości.** Przepisy 2 i 5: debugger na zdjęciu i próbce filmu, ocena warunków
   (światło, kąt, zasłonięcia).
4. **Potok zamiany.** Przepisy 3–4 najpierw w wariancie „ta sama osoba” (kontrola działania), dopiero potem —
   przy potwierdzonej zgodzie — na materiale klienta; wybór osoby w kadrze (przepis 6).
5. **Granice serwera.** Przepis 7: rozpoznanie braku modelu, zamienniki z modelami na dysku.
6. **Odpowiedzialne wydanie.** Przepisy 11–12: oznaczenie, metadane zgody, sprzątanie.

## 11. Licencja

FaceFusion — licencja OpenRAIL-AS (`/danaco/programy/wideo/awatary/facefusion/program/LICENSE.md`, © 2026 Henry Ruhs):
licencja z ograniczeniami użycia (m.in. zakaz wykorzystania do szkodliwych celów); README serwera oznacza program
jako „LICENCJA NIEKOMERCYJNA/WARUNKOWA — przegląd przed wydaniem komercyjnym”. Modele (hyperswap, wav2lip,
codeformer i inne) mają własne licencje, często niekomercyjne — przed użyciem w płatnym materiale sprawdź licencję
konkretnego modelu.
