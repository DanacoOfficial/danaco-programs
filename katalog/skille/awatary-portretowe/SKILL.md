---
name: awatary-portretowe
description: "Awatary z portretu na CPU: mówiąca głowa ze zdjęcia i nagrania głosu (python-awatar-ditto, python-awatar-sadtalker), synchronizacja ust filmu albo zdjęcia z nowym lektorem (python-awatar-wav2lip, tylko niekomercyjnie) oraz mimika i ruch głowy przeniesione z nagrania wzorcowego na zdjęcie (python-awatar-liveportrait). Sięgaj, gdy pada „mówiąca głowa”, „awatar prezentera ze zdjęcia”, „ożyw portret”, „dopasuj usta do lektora”. Wyłącznie za zgodą osoby z wizerunku. Sama synchronizacja ust na gotowym filmie z licencją komercyjną — python-awatar-musetalk, python-awatar-latentsync; szybsza wersja ONNX przeniesienia mimiki — python-awatar-fasterlp."
license: Ditto – Apache-2.0 (Ant Group); SadTalker – Apache-2.0 (Tencent); LivePortrait – MIT (detektory twarzy InsightFace na warunkach badawczych); Wav2Lip – wyłącznie użytek osobisty, badawczy i niekomercyjny.
---

# Awatary z portretu: Ditto, SadTalker, Wav2Lip, LivePortrait

## 1. Który program do czego

| Polecenie | Wejście → wynik | Silnik i środowisko | Sprawdzone 2026-10-02 |
|---|---|---|---|
| `python-awatar-ditto` | zdjęcie albo film twarzy + nagranie głosu → mówiąca głowa (MP4 z dźwiękiem) | ONNX Runtime 1.23.2, środowisko FasterLivePortrait; modele `/danaco/programy/modele/wideo/ditto-onnx` | przykład → MP4 1432×1432 z dźwiękiem |
| `python-awatar-sadtalker` | zdjęcie twarzy + nagranie głosu → mówiąca głowa z ruchem głowy i mimiką | PyTorch 2.2.2+cpu, środowisko MuseTalk; modele `/danaco/programy/modele/wideo/sadtalker` | zdjęcie + 1,5 s → MP4 256×256 z dźwiękiem (ok. 2,3 s na klatkę) |
| `python-awatar-wav2lip` | film albo zdjęcie twarzy + nagranie głosu → usta zsynchronizowane z głosem | PyTorch 2.2.2+cpu, środowisko MuseTalk, librosa 0.9.2; wagi `/danaco/programy/modele/wideo/wav2lip` | twarz + 1,5 s → MP4 1432×1432 z dźwiękiem |
| `python-awatar-liveportrait` | zdjęcie + film wzorcowy (bez dźwięku) → zdjęcie z mimiką i ruchem głowy z filmu | PyTorch 2.14+cpu, środowisko FasterLivePortrait; modele `/danaco/programy/modele/wideo/liveportrait` | portret + 1 s wzorca → MP4 1280×1280 |

Wybór: głos steruje twarzą — `ditto` (najlepsza jakość) albo `sadtalker` (szybszy przy `--size 256`);
nowy lektor na istniejącym filmie — `wav2lip` (niekomercyjnie) albo `python-awatar-musetalk`/`-latentsync`;
ruch z innego nagrania, bez dźwięku — `liveportrait` (wersja ONNX: `python-awatar-fasterlp`).

Nie używaj bez zgody osoby z wizerunku. Krótkie wideo z opisu tekstowego to nie awatar — `fastwan` (skill `sd-cpp`).

## 2. Wywołania

Każde polecenie to interpreter Pythona właściwego środowiska; pierwszym argumentem jest skrypt programu.
Pracuj we własnym katalogu roboczym (katalog programu jest tylko do odczytu).

```bash
# Ditto: --output_path z częścią katalogu, sama nazwa pliku kończy się FileNotFoundError
DR=/danaco/programy/modele/wideo/ditto-onnx
python-awatar-ditto /danaco/programy/wideo/awatary/ditto/program/inference.py \
  --data_root "$DR" --cfg_pkl "$DR/ditto_cfg/v0.4_hubert_cfg_onnx_cpu.pkl" \
  --audio_path lektor.wav --source_path portret.png --output_path "$PWD/wynik.mp4"

# SadTalker: z zapisywalnego katalogu z dowiązaniami checkpoints/src/gfpgan
W=$(pwd); for d in checkpoints src gfpgan; do ln -sfn /danaco/programy/wideo/awatary/sadtalker/program/$d $d; done
python-awatar-sadtalker /danaco/programy/wideo/awatary/sadtalker/program/inference.py --cpu \
  --driven_audio "$W/lektor.wav" --source_image "$W/portret.png" --result_dir "$W/wyniki" --size 256 --preprocess crop

# Wav2Lip: pliki pośrednie idą do ./temp
mkdir -p temp && python-awatar-wav2lip /danaco/programy/wideo/awatary/wav2lip/program/inference.py \
  --checkpoint_path /danaco/programy/modele/wideo/wav2lip/wav2lip_gan.pth \
  --face film.mp4 --audio lektor.wav --outfile wynik.mp4 --nosmooth

# LivePortrait: wynik w katalogu -o
python-awatar-liveportrait /danaco/programy/wideo/awatary/liveportrait/program/inference.py \
  -s portret.jpg -d wzorzec.mp4 -o wyniki --flag-force-cpu --no-flag-use-half-precision
```

Próby działania środowisk (bez liczenia): `python-awatar-ditto -c "import onnxruntime, librosa"`,
`python-awatar-sadtalker -c "import torch, cv2"`, `python-awatar-wav2lip -c "import torch, librosa"`,
`python-awatar-liveportrait -c "import onnxruntime, torch"`.

## 3. Pułapki

- **Ditto** – `--output_path` musi zawierać katalog (`$PWD/wynik.mp4`); rozszerzenie Cython zbudowano przy instalacji.
- **SadTalker** – czyta wagi i konfigurację ścieżkami względnymi i kopiuje wynik do bieżącego katalogu, stąd dowiązania
  i zapisywalny katalog roboczy; `--size 256` jest wyraźnie szybsze niż 512, render twarzy to główny koszt na CPU.
- **Wav2Lip** – licencja wyłącznie niekomercyjna; `--face` bez wykrytej twarzy kończy się „Face not detected” — podawaj
  wyraźne ujęcie twarzy; potrzebny podkatalog `temp` w katalogu roboczym.
- **LivePortrait** – szablon ruchu `<wzorzec>.pkl` powstaje obok filmu wzorcowego, więc wzorzec trzymaj we własnym
  katalogu; detektory InsightFace mają warunki badawcze — sprawdź przed użyciem komercyjnym.
- Czas na CPU rośnie z rozdzielczością i długością nagrania; do prób skracaj audio do 1–2 s.

## 4. Powiązane

`python-awatar-fasterlp` (LivePortrait w ONNX), `python-awatar-musetalk`, `python-awatar-latentsync` (synchronizacja ust),
`lektor-audio8` / `lektor-moss-nano` / `lektor-omnivoice` (skill `lektor-audiocpp`) jako źródło nagrania głosu, `ffmpeg` do montażu.
