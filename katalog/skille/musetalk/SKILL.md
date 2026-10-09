---
name: musetalk
description: "MuseTalk 1.5 na CPU (polecenie python-awatar-musetalk, Python 3.10, torch 2.2.2+cpu) — synchronizacja ust z nowym nagraniem głosu na filmie albo na zdjęciu twarzy: dubbing prezentera, poprawka tekstu bez ponownego nagrania, mówiąca głowa ze zdjęcia czytająca tekst lektora (piper, python-lektor-chatterbox, python-lektor-voxcpm). Zmierzone 29.09.2026: 2 s filmu ok. 105 s, zdjęcie z 3 s mowy 72 s; wsad wielu zadań w jednym YAML, ponowne użycie landmarków (--saved_coord, --use_saved_coord). Użyj, gdy pada „zsynchronizuj usta z lektorem”, „dubbing wideo na inny język”, „niech zdjęcie mówi tym nagraniem”, „awatar prezentera z nowym tekstem”, „musetalk”. Najwyższa jakość krótkiego ujęcia → python-awatar-latentsync; ruch całej głowy wg wzorca → python-awatar-fasterlp; wynik zawsze w $TMPDIR, nie w katalogu programu."
---

# MuseTalk — synchronizacja ust z nagraniem lektora (CPU)

## 1. Do czego służy, kiedy sięgać, a kiedy nie

MuseTalk bierze **film albo zdjęcie z twarzą** i **nagranie audio**, wykrywa twarz na każdej klatce,
a potem model UNet (w przestrzeni utajonej VAE, z cechami dźwięku z Whispera) na nowo rysuje dolną część
twarzy tak, by ruch ust odpowiadał dźwiękowi. Reszta kadru zostaje z oryginału. Długość wyniku = długość
audio: gdy audio jest dłuższe niż film, klatki są odtwarzane „tam i z powrotem” (`frame_list +
frame_list[::-1]` w `scripts/inference.py`).

Kiedy sięgać:
- dubbing nagrania prezentera na inny język lub inny głos (lektor z `piper`, `python-lektor-chatterbox`,
  `python-lektor-voxcpm`);
- poprawka nagrania, w którym zmienił się tekst — bez ponownego kręcenia;
- „mówiąca głowa” ze zdjęcia portretowego czytająca tekst lektora;
- seria krótkich ujęć z tym samym prezenterem (wsad w jednym pliku YAML, przepis 6).

Kiedy NIE — i czym to zrobić na tym serwerze:

| Zadanie | Narzędzie | Uwagi z rejestru |
|---|---|---|
| najdokładniejsze usta w bardzo krótkim ujęciu | `python-awatar-latentsync` (skill `latentsync`) | dyfuzja: ok. 6–7 min na 1 s filmu przy 5 krokach; tylko krótkie ujęcia |
| mimika i ruch całej głowy według nagrania wzorcowego | `python-awatar-fasterlp` (skill `python-awatar-fasterlp`) | `run.py` obecnie nie startuje (brak `colorama`, kod wymusza CUDA) |
| zamiana twarzy, poprawa twarzy, także `lip_syncer` | `python-awatar-facefusion` (skill `facefusion`) | **tylko za pisemną zgodą osoby z wizerunku** |
| sama transkrypcja/napisy do dubbingu | `whisperx` | przed syntezą lektora |
| generowanie głosu | `piper` (szybki, 5 polskich głosów), `python-lektor-chatterbox` (klon z 6 s), `python-lektor-voxcpm` | MuseTalk nie tworzy dźwięku |
| awatar graficzny SVG/PNG (nie wideo) | `awatar` (DiceBear, Boring Avatars) | inne zadanie mimo nazwy |

Wav2Lip działa jako `python-awatar-wav2lip` (wagi `/danaco-nexus/danaco-programs/modele/wideo/wav2lip`, skill `awatary-portretowe`). Drugi silnik ust: `python-awatar-latentsync` (wolniejszy, ostrzejsze usta); `lip_syncer`
`facefusion` używa modeli Wav2Lip, których nie ma lokalnie.

**Wizerunek.** Synteza mowy cudzej twarzy wymaga prawa do materiału i zgody osoby przedstawionej, także
gdy licencja oprogramowania jest wolna. Dane demonstracyjne z `program/data/` wolno używać tylko do
testów (README programu: „available for non-commercial research purposes only”).

## 2. Ścieżki na serwerze

| Element | Wartość (sprawdzone 29.09.2026) |
|---|---|
| Polecenie | `python-awatar-musetalk` → `/danaco-nexus/danaco-programs/bin/python-awatar-musetalk` (skrypt `exec …/musetalk/srodowisko/bin/python "$@"`) |
| Program (tylko do odczytu) | `/danaco-nexus/danaco-programs/wideo/awatary/musetalk/program` (`root:root`, konto nie ma zapisu) |
| Środowisko | `/danaco-nexus/danaco-programs/wideo/awatary/musetalk/srodowisko` — Python 3.10.21, torch 2.2.2+cpu (16 wątków domyślnie), diffusers 0.30.2, transformers 4.39.2, mmpose 1.3.2, mmcv 2.2.0, OpenCV 4.9.0 |
| Modele | `program/models` → `/danaco-nexus/danaco-programs/modele/wideo/musetalk` (7,3 GB): `musetalkV15/unet.pth` (3,17 GB) + `musetalk.json`, `musetalk/pytorch_model.bin` (v1), `sd-vae/diffusion_pytorch_model.bin`, `whisper/`, `dwpose/dw-ll_ucoco_384.pth`, `face-parse-bisent/` |
| Detektor twarzy S3FD | `/danaco-nexus/danaco-cache/torch/hub/checkpoints/s3fd-619a316812.pth` (89,8 MB; `TORCH_HOME=/danaco-nexus/danaco-cache/torch`) — pobierany przy pierwszym użyciu, jeśli go brak |
| Skrypty | `scripts.inference` (używany), `scripts.realtime_inference` (nie działa tu — rozdz. 8), `scripts.preprocess` (trening) |
| ffmpeg | z PATH: `/danaco-nexus/danaco-programs/bin/ffmpeg` → ffmpeg 9.0.2 (od 02.10.2026) — skrypt sam go znajduje, `--ffmpeg_path` zbędne |
| Wpis w rejestrze | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`, `"polecenie": "python-awatar-musetalk"`, skill `musetalk` |
| Próba z rejestru | `python-awatar-musetalk -c 'from mmpose.apis import init_model'` |
| Opis parametru `bbox_shift` | `program/assets/BBOX_SHIFT.md` |

## 3. Pliki tymczasowe i cache

- Katalog programu jest **tylko do odczytu** — `--result_dir wyniki` (względny) kończy się
  `Error occurred during processing: [Errno 13] Permission denied: 'wyniki'` (sprawdzone).
  Wyniki zawsze w `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp`, np. `--result_dir "$TMPDIR/musetalk/wyniki"`.
- Co powstaje (sprawdzone): `WYNIKI/v15/<film>_<audio>.mp4` (albo `result_name`), w trakcie pracy
  `WYNIKI/v15/<film>/` (klatki PNG filmu), `WYNIKI/v15/<film>_<audio>/` (klatki wyniku), `temp_*.mp4` —
  sprzątane po udanym zadaniu. Plik współrzędnych twarzy `<film>.pkl` trafia **katalog wyżej niż
  `--result_dir`** (`os.path.join(result_dir, "../", …)`); bez `--saved_coord` jest usuwany.
  Dlatego `--result_dir` ustawiaj na podkatalog własnego katalogu roboczego (np. `…/praca/wyniki`),
  żeby `.pkl` wylądował w `…/praca`, a nie w katalogu współdzielonym.
- Po błędzie zadania zostają puste katalogi (np. `v15/brak`, `v15/brak_piper`) — usuń je ręcznie.
- Klatki PNG pełnej rozdzielczości zajmują miejsce: film 704×1216 to ok. 0,8 MB na klatkę, czyli
  ok. 20 MB na sekundę materiału w trakcie pracy.
- Cache modeli: `TORCH_HOME=/danaco-nexus/danaco-cache/torch` (S3FD), `HF_HOME=/danaco-nexus/danaco-cache/huggingface`; wszystko
  ustawia `/etc/profile.d/51-danaco-cache.sh`. Katalogi `.cache` przy modelach to dowiązania do
  `/danaco-nexus/danaco-cache/modele-pobieranie/wideo/musetalk/…`.

## 4. Przegląd opcji `scripts.inference`

Uruchamianie: `cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program && python-awatar-musetalk -m scripts.inference …`
(bez `cd`: `No module named 'scripts'`; modele są wskazywane ścieżkami względnymi).

| Opcja | Domyślnie | Uwagi |
|---|---|---|
| `--inference_config PLIK.yaml` | `configs/inference/test_img.yaml` (nie istnieje) | **zawsze podawaj**; zadania `task_N` z `video_path`, `audio_path`, opcjonalnie `result_name`, `bbox_shift` |
| `--result_dir KATALOG` | `./results` (tylko do odczytu!) | **zawsze podawaj** katalog w `$TMPDIR` |
| `--unet_config` | `./models/musetalk/config.json` (nie istnieje) | **zawsze** `models/musetalkV15/musetalk.json` |
| `--unet_model_path` | `./models/musetalkV15/unet.pth` | domyślna wartość jest poprawna dla v15 |
| `--version v15\|v1` | `v15` | v1 wymaga `--unet_model_path models/musetalk/pytorch_model.bin --unet_config models/musetalk/musetalk.json` |
| `--bbox_shift N` | 0 | **działa tylko w v1** — w v15 kod ustawia `bbox_shift = 0` na sztywno |
| `--batch_size N` | 8 | klatek na partię UNet |
| `--fps N` | 25 | tylko dla zdjęcia i katalogu klatek; dla filmu brane z pliku |
| `--extra_margin N` | 10 | dodatkowy margines kadru twarzy (v15) |
| `--parsing_mode jaw\|neck\|raw` | `jaw` | obszar mieszania wygenerowanej twarzy z oryginałem |
| `--left_cheek_width`, `--right_cheek_width` | 90 | szerokość obszaru policzków przy mieszaniu |
| `--audio_padding_length_left/right` | 2 | kontekst audio wokół klatki |
| `--saved_coord` / `--use_saved_coord` | wył. | zachowaj `.pkl` z landmarkami / użyj zachowanego (przepis 7) |
| `--output_vid_name` | brak | nazwa wyniku dla wszystkich zadań (to samo co `result_name`) |
| `--use_float16` | wył. | na CPU nie testowane |
| `--gpu_id`, `--vae_type`, `--whisper_dir`, `--ffmpeg_path` | — | GPU brak (`cuda False`), reszta domyślnie poprawna |

Wejście `video_path`: film (`.mp4 .mov .avi .mkv .flv`), zdjęcie (`.jpg .jpeg .png .bmp .tif .tiff`)
albo katalog klatek nazwanych liczbami (`0.png`, `1.png`…). Audio: dowolny plik czytany przez librosa
(sprawdzone WAV 16 kHz mono i WAV 22 050 Hz z `piper` — przeliczane do 16 kHz wewnętrznie).

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Zawsze w katalogu roboczym `W="$TMPDIR/musetalk"; mkdir -p "$W"`. Ciężkie przebiegi pod
`nice -n 19 ionice -c3 timeout N`. Przebiegi oznaczone „uruchomione” wykonano na tym serwerze przy
obciążeniu 11–16 (32 rdzenie).

### Przepis 1. Sprawdzenie środowiska (kilka sekund)

```bash
python-awatar-musetalk -c "import sys, torch, mmpose; print(sys.version.split()[0], torch.__version__, torch.get_num_threads(), torch.cuda.is_available())"
# 3.10.21 2.2.2+cpu 16 False
ls -la /danaco-nexus/danaco-cache/torch/hub/checkpoints/s3fd-619a316812.pth   # detektor twarzy jest w cache
```

### Przepis 2. Przygotowanie krótkiego materiału testowego

```bash
P=/danaco-nexus/danaco-programs/wideo/awatary/musetalk/program
ffmpeg -v error -y -i "$P/data/video/yongen.mp4" -t 2 -c:v libx264 -an "$W/prezenter.mp4"   # 2 s, 704×1216, 25 kl/s
ffmpeg -v error -y -i "$P/data/audio/eng.wav" -t 2 -ar 16000 -ac 1 "$W/lektor.wav"          # 2 s mowy
ffmpeg -v error -y -ss 0.5 -i "$P/data/video/yongen.mp4" -frames:v 1 "$W/zdjecie.png"      # portret z klatki
```

Pierwszą próbę na nowym materiale zawsze rób na 2–3 s wycinku: koszt rośnie liniowo z długością.
Materiał demonstracyjny tylko do testów.

### Przepis 3. Plik zadania z bezwzględnymi ścieżkami

```bash
cat > "$W/zadanie.yaml" <<EOF
task_0:
 video_path: "$W/prezenter.mp4"
 audio_path: "$W/lektor.wav"
task_1:
 video_path: "$W/zdjecie.png"
 audio_path: "$W/lektor.wav"
EOF
```

Heredoc bez cudzysłowu (`<<EOF`) rozwija `$W`, więc w pliku są ścieżki bezwzględne — względne liczyłyby
się od katalogu programu. Ścieżki **bez spacji**: skrypt składa polecenia `ffmpeg` przez `os.system`
bez cytowania, spacja rozbija polecenie.

### Przepis 4. Dubbing filmu i mówiące zdjęcie w jednym przebiegu (uruchomione)

```bash
cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program && \
nice -n 19 ionice -c3 timeout 900 python-awatar-musetalk -m scripts.inference \
  --inference_config "$W/zadanie.yaml" --result_dir "$W/wyniki" \
  --unet_config models/musetalkV15/musetalk.json --version v15 > "$W/log.txt" 2>&1
echo $?; grep -E 'Results saved|Error occurred' "$W/log.txt"
# Results saved to …/wyniki/v15/prezenter_lektor.mp4
# Results saved to …/wyniki/v15/zdjecie_lektor.mp4
```

Wynik: kod 0, **148 s** łącznie dla obu zadań. Etapy z paska postępu:

| Etap | Film 2 s (50 klatek) | Zdjęcie + 2 s audio |
|---|---|---|
| landmarki (DWPose + S3FD) | 26 s (1,88 kl/s) | 0,5 s (1 klatka) |
| UNet (7 partii po 8 klatek) | 32 s (3,9–4,7 s/partia) | 33 s |
| wklejanie twarzy w pełną klatkę | 3–4 s | 4 s |
| ładowanie modeli (raz na przebieg) | ok. 40 s | — |

### Przepis 5. Mówiąca głowa ze zdjęcia z polskim lektorem Piper (uruchomione)

```bash
echo "Dzień dobry, witamy w sklepie Danaco." | piper -m /danaco-nexus/danaco-programs/modele/piper/pl_PL-gosia-medium.onnx -f "$W/piper.wav" -q
# 2,96 s, 22 050 Hz
printf 'task_0:\n video_path: "%s/zdjecie.png"\n audio_path: "%s/piper.wav"\n result_name: "powitanie.mp4"\n' "$W" "$W" > "$W/zadanie3.yaml"
cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program && nice -n 19 ionice -c3 timeout 600 \
  python-awatar-musetalk -m scripts.inference --inference_config "$W/zadanie3.yaml" \
  --result_dir "$W/wyniki3" --unet_config models/musetalkV15/musetalk.json > "$W/log3.txt" 2>&1
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,sample_rate -of compact=p=0 "$W/wyniki3/v15/powitanie.mp4"
# h264 704×1216, aac 22050 Hz, duration=2.962993
```

Wynik: **72 s** (74 klatki: UNet 10 partii 51 s, wklejanie 6 s). WAV z `piper` (22 050 Hz) działa bez
konwersji. Przy zdjęciu głowa jest nieruchoma — ruszają się tylko usta i żuchwa; do ruchu całej głowy
potrzebny jest inny program (rozdz. 1).

### Przepis 6. Wsad: wiele zadań, jedno ładowanie modeli (uruchomione)

Przepis 4 to już wsad dwóch zadań. Ładowanie modeli (ok. 40 s) płaci się raz na przebieg, więc serię
ujęć tego samego projektu wpisz do jednego YAML (`task_0`, `task_1`, …) zamiast uruchamiać program
wiele razy. Zadania wykonują się po kolei; błąd jednego nie przerywa kolejnych.

### Przepis 7. Ten sam film, nowe audio: ponowne użycie landmarków (uruchomione)

```bash
# 1. przebieg z zachowaniem współrzędnych twarzy
… scripts.inference --inference_config "$W/zadanie.yaml" --result_dir "$W/wyniki" --unet_config models/musetalkV15/musetalk.json --saved_coord
ls "$W"/*.pkl        # prezenter.pkl, zdjecie.pkl — katalog WYŻEJ niż --result_dir
# 2. kolejne wersje audio dla tego samego filmu
… scripts.inference --inference_config "$W/zadanie2.yaml" --result_dir "$W/wyniki2" --unet_config models/musetalkV15/musetalk.json --use_saved_coord
grep 'Using saved coordinates' "$W/log2.txt"
```

Drugi przebieg pominął etap landmarków (26 s na 2 s filmu): 113 s zamiast 148 s dla tej samej pary
zadań. Plik `.pkl` jest przypisany do **nazwy** filmu (`<film>.pkl`) — przy innym filmie o tej samej
nazwie użyłby złych współrzędnych. Bez `--saved_coord` w drugim przebiegu `.pkl` zostanie usunięty
po zadaniu; jeśli planujesz kolejne wersje, podawaj oba przełączniki: `--saved_coord --use_saved_coord`.

### Przepis 8. Nazwy wyników i pułapka `result_name` (uruchomione)

```bash
cat > "$W/zadanie2.yaml" <<EOF
task_0:
 video_path: "$W/prezenter.mp4"
 audio_path: "$W/lektor.wav"
 result_name: "pierwszy.mp4"
task_1:
 video_path: "$W/zdjecie.png"
 audio_path: "$W/lektor.wav"
EOF
# … przebieg jak w przepisie 7
grep 'Results saved' "$W/log2.txt"
# Results saved to …/wyniki2/v15/pierwszy.mp4
# Results saved to …/wyniki2/v15/pierwszy.mp4      ← task_1 NADPISAŁ wynik task_0
```

`result_name` z jednego zadania „przechodzi” na następne (kod ustawia `args.output_vid_name` i nie
zeruje go). Zasada: albo **każde** zadanie ma własne `result_name`, albo żadne (wtedy nazwy
`<film>_<audio>.mp4` są unikalne, o ile pary plików się nie powtarzają).

### Przepis 9. Kontrola wyniku (uruchomione)

```bash
for f in "$W"/wyniki/v15/*.mp4; do
  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact=p=0:nk=1 "$f" | tr '\n' ' '; echo "<- $(basename "$f")"
done
# h264|704|1216 aac 2.000000 <- prezenter_lektor.mp4
# h264|704|1216 aac 2.000000 <- zdjecie_lektor.mp4
ffmpeg -v error -y -ss 1 -i "$W/wyniki/v15/prezenter_lektor.mp4" -frames:v 1 "$W/klatka.png"   # podgląd klatki
```

Sprawdź: długość = długość audio, rozdzielczość = rozdzielczość wejścia, jest strumień `aac`. Potem
obejrzyj cały plik — poprawny technicznie wynik może mieć nienaturalne usta przy szybkiej mowie,
profilu twarzy, zasłoniętych ustach albo dużym ruchu głowy.

### Przepis 10. Wykrycie cichego błędu (uruchomione)

```bash
printf 'task_0:\n video_path: "%s/brak.mp4"\n audio_path: "%s/piper.wav"\n' "$W" "$W" > "$W/zadanie-zle.yaml"
… scripts.inference --inference_config "$W/zadanie-zle.yaml" --result_dir "$W/wyniki-zle" --unet_config models/musetalkV15/musetalk.json > "$W/log4.txt" 2>&1
echo $?                                        # 0  ← mimo błędu!
grep 'Error occurred' "$W/log4.txt"            # Error occurred during processing: division by zero
```

Skrypt łapie wyjątek każdego zadania, wypisuje `Error occurred during processing: …` i kończy się kodem
0 (po 12 s). W automatyzacji sprawdzaj **istnienie pliku wyniku** i `grep -c 'Error occurred'`, a nie
kod wyjścia:

```bash
test -s "$W/wyniki3/v15/powitanie.mp4" && ! grep -q 'Error occurred' "$W/log3.txt" && echo OK
```

### Przepis 11. Dłuższy materiał: szacowanie czasu i podział na odcinki

Z pomiarów (przepisy 4–5): film ok. **31 s pracy na 1 s materiału** (landmarki 13 s + UNet 16 s +
wklejanie 2 s) plus ok. 40 s startu; zdjęcie ok. **19 s na 1 s audio** plus start. Szacunek: 10 s filmu
≈ 5,5–6 min, 60 s filmu ≈ 30–35 min. Dłuższy materiał dziel na odcinki (każdy odcinek to osobne
zadanie w jednym YAML):

```bash
ffmpeg -v error -i film.mp4 -f segment -segment_time 10 -force_key_frames "expr:gte(t,n_forced*10)" \
  -reset_timestamps 1 -c:v libx264 -an "$W/odc_%02d.mp4"
ffmpeg -v error -i lektor.wav -f segment -segment_time 10 -ar 16000 -ac 1 "$W/lek_%02d.wav"
# … YAML: task_N z odc_NN.mp4 + lek_NN.wav i result_name "odc_NN.mp4" dla KAŻDEGO zadania (przepis 8)
printf "file '%s'\n" "$W"/wyniki/v15/odc_*.mp4 > "$W/lista.txt"
ffmpeg -v error -f concat -safe 0 -i "$W/lista.txt" -c copy "$W/calosc.mp4"
```

Bez `-force_key_frames` ffmpeg tnie tylko na klatkach kluczowych (sprawdzone: przy `-segment_time 4` wyszło
10,0 s + 0,72 s zamiast 4 + 4 + 2,72 s). Dzielenie i łączenie sprawdzono na filmie demo (10,72 s po
złączeniu); przebiegu MuseTalk na odcinkach nie mierzono.
Tnij w pauzach mowy, inaczej na granicy odcinków słychać i widać szew. `timeout` ustaw z zapasem
co najmniej 1,5× względem szacunku.

### Przepis 12. Wersja v1 i `bbox_shift` (nie uruchamiano — koszt; fakty z kodu)

```bash
… scripts.inference --version v1 --unet_model_path models/musetalk/pytorch_model.bin \
  --unet_config models/musetalk/musetalk.json --inference_config "$W/zadanie.yaml" --result_dir "$W/wyniki-v1"
```

W v15 wartość `bbox_shift` z YAML i z `--bbox_shift` jest ignorowana (`bbox_shift = 0  # v15 uses fixed
bbox_shift`), mimo że log nadal wypisuje „Manually adjust range : [ -21~23 ]”. Parametr działa tylko
w v1: według `assets/BBOX_SHIFT.md` wartości dodatnie zwykle bardziej otwierają usta, ujemne — mniej;
najpierw przebieg z 0, żeby odczytać zakres z logu, potem wartość z tego zakresu. W v15 zamiast tego
reguluj `--parsing_mode`, `--extra_margin` i szerokość policzków.

## 6. Integracja z innymi programami serwera

| Program | Rola w potoku |
|---|---|
| `whisperx` | transkrypcja oryginału (napisy, tekst do tłumaczenia) — `--model turbo` lub `medium` |
| `piper` / `python-lektor-chatterbox` / `python-lektor-voxcpm` | nowe nagranie głosu (przepis 5); chatterbox wymaga obejścia `~/.pkuseg` (`PKUSEG_HOME`, skill `chatterbox`) |
| `rubberband` | dopasowanie tempa nagrania lektora do długości ujęcia przed MuseTalk (bez zmiany wysokości) |
| `ffmpeg`, `ffprobe` | przycinanie, konwersja audio, podział i łączenie odcinków, kontrola wyniku (przepisy 2, 9, 11) |
| `python-awatar-latentsync` | drugie podejście do najważniejszego krótkiego ujęcia, gdy MuseTalk daje za słabe usta |
| `python-awatar-facefusion` | poprawa twarzy po syntezie — tylko za pisemną zgodą osoby |
| `bramka` | nie dotyczy (to nie narzędzie do kodu); własne skrypty potoku w Pythonie sprawdzaj `ruff` |

Typowy potok dubbingu: `whisperx` (tekst) → tłumaczenie → lektor (`python-lektor-chatterbox` z próbką głosu
prezentera, za zgodą) → `rubberband` (tempo) → MuseTalk (usta) → `ffprobe` + obejrzenie.

## 7. Wydajność

- Koszt dzielą trzy etapy: landmarki (tylko film, ok. 0,53 s/klatkę), UNet (ok. 0,5–0,6 s/klatkę,
  niezależnie od tego, czy wejście to film czy zdjęcie) i wklejanie (ok. 0,08 s/klatkę). Start ok.
  15–40 s (krócej, gdy modele są w pamięci podręcznej systemu plików).
- Zdjęcie jest ok. 40% tańsze od filmu tej samej długości (brak landmarków na każdej klatce).
- `--saved_coord --use_saved_coord` usuwa etap landmarków przy kolejnych wersjach audio dla tego samego
  filmu (przepis 7).
- Wsad w jednym YAML płaci start tylko raz (przepis 6).
- torch używa domyślnie 16 wątków na 32-rdzeniowym, współdzielonym serwerze; zawsze `nice -n 19 ionice -c3`.
  Wpływu `OMP_NUM_THREADS` i `--batch_size` na czas nie mierzono.
- RAM: ładowane są m.in. UNet 3,17 GB i DWPose 0,4 GB; serwer ma 125 GB — pojedynczy przebieg nie
  zagraża pamięci, ale nie uruchamiaj kilku przebiegów równolegle (i tak dzielą te same rdzenie).
- Rozdzielczość: klatki są zapisywane jako PNG w pełnym rozmiarze — materiał 4K warto przed MuseTalk
  zmniejszyć (`ffmpeg -vf scale=-2:1080`), bo koszt wklejania i PNG rośnie z liczbą pikseli.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Error while finding module specification for 'scripts.inference' (ModuleNotFoundError: No module named 'scripts')`, kod 1 | uruchomienie spoza katalogu programu | `cd /danaco-nexus/danaco-programs/wideo/awatary/musetalk/program` przed poleceniem |
| `Error occurred during processing: [Errno 13] Permission denied: 'wyniki'`, kod 0 | `--result_dir` w katalogu programu (tylko do odczytu) lub brak podanego (`./results`) | `--result_dir "$TMPDIR/…/wyniki"` |
| `Error opening input files: No such file or directory` + `Error occurred during processing: division by zero`, kod 0 | zła ścieżka `video_path`/`audio_path` (np. względna) | ścieżki bezwzględne (przepis 3); w automatyzacji sprawdzaj plik wyniku (przepis 10) |
| drugi wynik nadpisał pierwszy | `result_name` z wcześniejszego zadania | `result_name` w każdym zadaniu albo w żadnym (przepis 8) |
| zmiana `bbox_shift` nic nie zmienia | v15 ignoruje `bbox_shift` | `--version v1` z modelem v1 albo `--parsing_mode`/`--extra_margin` (przepis 12) |
| błąd ffmpeg przy ścieżce ze spacją | polecenia składane bez cytowania | katalogi i pliki bez spacji |
| `An error occurred while trying to fetch models/sd-vae: Error no file named diffusion_pytorch_model.safetensors …` | VAE na dysku w formacie `.bin` | nieszkodliwe — dalej `Defaulting to unsafe serialization`, przebieg kończy się poprawnie |
| komunikaty TensorFlow `Could not find cuda drivers`, `TF-TRT Warning` | brak GPU | nieszkodliwe, praca na CPU |
| pierwsze uruchomienie pobiera `s3fd-619a316812.pth` | brak detektora w `TORCH_HOME` | jednorazowe pobranie do `/danaco-nexus/danaco-cache/torch/hub/checkpoints`; bez sieci — skopiuj plik ręcznie |
| usta „pływają” lub są rozmyte | profil twarzy, zasłonięte usta, szybki ruch głowy, niska rozdzielczość twarzy | wybierz ujęcie en face, zbliżenie, `python-awatar-latentsync` dla kluczowego ujęcia |
| `scripts.realtime_inference` nie zapisuje wyników | zapisuje awatary do `./results/…` w katalogu programu (ignoruje `--result_dir`) | używaj `scripts.inference`; tryb „realtime” wymagałby zapisywalnej kopii programu |
| `.pkl` z landmarkami pojawił się w nieoczekiwanym miejscu | zapis do `result_dir/../` | `--result_dir` jako podkatalog własnego katalogu roboczego |
| `timeout` przerwał dłuższy materiał | czas liniowy z długością | szacunek z przepisu 11, podział na odcinki |

## 9. Checklista

- [ ] Prawo do wizerunku i zgoda osoby; materiał demo tylko do testów.
- [ ] Katalog roboczy w `$TMPDIR`, `--result_dir` jako jego podkatalog.
- [ ] `cd` do katalogu programu; `--unet_config models/musetalkV15/musetalk.json`.
- [ ] YAML z bezwzględnymi ścieżkami bez spacji; `result_name` w każdym zadaniu albo w żadnym.
- [ ] Próba na 2–3 s wycinku, potem szacunek czasu (31 s/s filmu, 19 s/s zdjęcia + start).
- [ ] `nice -n 19 ionice -c3 timeout N`, log do pliku.
- [ ] Po przebiegu: plik wyniku istnieje, brak `Error occurred` w logu, `ffprobe` (długość = audio).
- [ ] Obejrzenie całego wyniku; kluczowe ujęcia porównane z `python-awatar-latentsync`.
- [ ] Kolejne wersje audio dla tego samego filmu z `--saved_coord --use_saved_coord`.
- [ ] Posprzątane puste katalogi po błędach i klatki pośrednie.

## 10. Ścieżka nauki

1. **Uruchomienie (30 min).** Przepisy 1–4 na materiale demo: środowisko, wycinki 2 s, YAML, pierwszy
   przebieg; odczytaj etapy z paska postępu w logu.
2. **Własny lektor.** Przepis 5: `piper` → zdjęcie → wynik; potem ten sam tekst z
   `python-lektor-chatterbox` (klon głosu, za zgodą) i porównanie naturalności ust.
3. **Praca seryjna.** Przepisy 6–8: wsad, ponowne użycie landmarków, nazewnictwo wyników.
4. **Niezawodność.** Przepisy 9–10: kontrola wyniku, ciche błędy, kod 0 mimo błędu — napisz skrypt
   potoku, który sprawdza plik i log.
5. **Dłuższe produkcje.** Przepis 11: szacowanie czasu, podział w pauzach, łączenie, `rubberband`
   do dopasowania tempa.
6. **Jakość.** Przepis 12 i opcje mieszania (`--parsing_mode jaw|neck|raw`, `--extra_margin`,
   szerokość policzków) na jednym ujęciu, porównanie klatka po klatce; `assets/BBOX_SHIFT.md` dla v1;
   decyzja, które ujęcia oddać do `python-awatar-latentsync`.

## 11. Licencja

Kod MuseTalk — MIT (`program/LICENSE`, `modele/wideo/musetalk/LICENSE.txt`, Tencent Music Entertainment
Group 2024); wytrenowane modele „available for any purpose, even commercially” (README programu).
Modele pomocnicze (Whisper, ft-mse-VAE, DWPose, S3FD) mają własne licencje; dane testowe z `data/` —
wyłącznie do badań niekomercyjnych. Odpowiedzialność za użycie wizerunku spoczywa na użytkowniku.
