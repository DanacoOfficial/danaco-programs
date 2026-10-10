---
skill: python-wideo
danaco-id: danaco-id-1164
program: python-wideo
plik: references/rife-i-rvm.md
temat: "RIFE (interpolacja klatek, zwolnione tempo) i RVM (usuwanie tła z filmu z osobą) na CPU: wywołania, pomiary, pułapki"
---

# RIFE i RVM

## Kiedy czytać ten plik

Czytaj, gdy film ma być płynniejszy (50 kl./s) albo zwolniony bez szarpania, albo gdy trzeba wyciąć osobę z tła bez
zielonego ekranu. Oba programy działają tym samym interpreterem co `python-wideo`, na CPU (torch 2.14 bez GPU).
Pomiary z 10.10.2026 na obciążonym serwerze; na wolnym serwerze są kilka razy krótsze.

## 1. RIFE: interpolacja klatek

```bash
bash $SKILL_DIR/scripts/rife.sh film.mp4 wynik-50fps.mp4 2          # 25 -> 50 kl./s
bash $SKILL_DIR/scripts/rife.sh film.mp4 slow.mp4 4 25              # zwolnienie 4 razy przy 25 kl./s
```

Skrypt ustawia model (`/danaco-nexus/danaco-programs/modele/wideo/rife/v4.25/train_log`), niski priorytet i sprawdza
liczbę klatek wyniku. Opcje programu (`inference_video.py --help`): `--multi` (mnożnik klatek), `--fps` (fps wyniku),
`--exp`, `--scale` (0,5 dla 4K), `--UHD`, `--skip` (pomija klatki statyczne), `--png`, `--montage`, `--fp16` (tylko karty z Tensor Cores).

- `--model` musi wskazywać katalog z `flownet.pkl` (`…/v4.25/train_log`); katalog `…/v4.25` daje `FileNotFoundError`.
- Wynik ma `2n−1` klatek dla mnożnika 2 (25 klatek wejścia dało 49, 4× dało 97); dźwięk jest dołączany po interpolacji.
- Płynność: `--multi 2` bez `--fps` podwaja fps. Zwolnione tempo: ten sam fps co wejście przy większym mnożniku
  (`--multi 4 --fps 25` daje spowolnienie 4 razy).
- Czas: 1 s materiału 320x180 (25 klatek) trwa kilkanaście sekund; 3 s materiału 640x360 trwało 88 s przy dużym
  obciążeniu serwera. Rośnie z liczbą klatek i rozdzielczością: dłuższy materiał najpierw na wycinku
  (`ffmpeg -t 3`), jeden RIFE naraz.
- RIFE zawodzi na cięciach scen (miesza dwie sceny w klatkach pośrednich): dziel film na sceny
  (`references/moviepy-sceny-os-czasu.md`, rozdz. 3), interpoluj sceny osobno i sklej.

## 2. RVM: usuwanie tła z filmu z osobą

```bash
bash $SKILL_DIR/scripts/rvm.sh osoba.mp4 wynik video       # alfa.mp4 + kompozycja.mp4
bash $SKILL_DIR/scripts/rvm.sh osoba.mp4 wynik png         # alfa/*.png + kompozycja/*.png
```

RobustVideoMatting (wariant `mobilenetv3`) wycina człowieka z tła na każdej klatce, z pamięcią czasową (mniej
migotania niż klatka po klatce). Opcje programu (`inference.py --help`): `--variant mobilenetv3|resnet50`
(dostępne wagi tylko `mobilenetv3`), `--downsample-ratio` (mniejszy = szybciej, grubsza maska; dla 4K 0,25),
`--output-foreground` (osoba bez kompozycji), `--seq-chunk`, `--input-resize`.

- Film MP4 nie niesie przezroczystości: `kompozycja.mp4` ma osobę na zielonym tle (RGB 120,255,155), a maską jest
  `alfa.mp4`. Do dalszej kompozycji weź sekwencje PNG (`png`) albo nałóż osobę na nowe tło w `ffmpeg` przez maskę
  (`alphamerge`).
- Czas: 25 klatek 320x180 trwało 18–27 s (CPU, obciążony serwer), czyli ok. 0,7–1 s na klatkę; długi materiał
  najpierw na wycinku.
- Kontrola jakości: obejrzyj maskę `alfa.mp4` (osoba biała, tło czarne, brak dziur w postaci i mgły w tle) oraz wynik na
  tle o kontrastowym kolorze; krawędzie włosów sprawdź w powiększeniu. Przy zielonym ekranie i szczegółowych
  włosach lepszy bywa keying w `NatronRenderer`; RVM wygrywa, gdy tło jest zwykłe.
- Do pojedynczych zdjęć służą `rembg` i `transparent-background`, nie RVM.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-wideo` · danaco-id-1164 · plik `references/rife-i-rvm.md`
