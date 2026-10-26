---
skill: ffmpeg
danaco-id: danaco-id-1130
program: ffmpeg
plik: references/integracje.md
temat: "Współpraca ffmpeg z hyperframes, fastwan, depthflow, shaka-packager, python-ocena, ab-av1, av1an i innymi programami serwera"
---

# Integracje

## Kiedy czytać ten plik

Gdy film powstaje w kilku programach (kompozycja z kodu, model generatywny, pakowanie do strumieniowania, ocena) i ffmpeg jest ostatnim albo środkowym ogniwem. Zasada: **odsyłaj, nie dubluj** — szczegóły
każdego programu są w jego paczce, tu tylko miejsce ffmpeg w potoku.

| Program | Rola w potoku | Co robi ffmpeg | Gdzie szczegóły |
|---|---|---|---|
| `hyperframes` | kompozycja HTML/GSAP → wideo (tytuły, zwiastun, motion) | końcowe kodowanie (CRF z pomiaru), dźwięk i głośność, wersje 9:16 i 1:1, arkusz klatek do kontroli | paczka `hyperframes` (koncepcja, ruch, ocena ruchu) |
| `fastwan` | wideo generowane modelem (klipy 5–10 s) | sklejenie klipów z `xfade`, kolor (LUT), napisy, podniesienie kl./s (`minterpolate` albo `fps`), kodowanie | paczka `fastwan` |
| `depthflow` | ruch kamery po zdjęciu (efekt głębi) | wyjście zwykle bez dźwięku: dodaj ścieżkę, kodowanie, formaty social | paczka `depthflow` |
| `shaka-packager` | HLS/DASH, szyfrowanie CENC | przygotowanie wejścia: stały GOP, te same klatki kluczowe w każdej jakości, `-sc_threshold 0` | paczka `shaka-packager`; `kodowanie-do-sieci.md` (GOP) |
| `python-ocena` | ocena obrazu (kontrast, estetyka, czytelność) | wyciągnięcie klatek (`arkusz-klatek.sh`, `-vf fps=1`) do oceny | paczka `python-ocena` |
| `ab-av1` | automatyczny dobór CRF AV1 na całym filmie | silnik kodowania pod spodem | `ab-av1 --help`; krótka próbka: `dobierz-crf.sh` |
| `av1an` | AV1 po scenach na wielu rdzeniach | dostarcza ffmpeg do dekodowania i sklejenia | `av1an --help` |
| `ffmpeg-quality-metrics` | VMAF/PSNR/SSIM klatka po klatce | dostarcza wzorzec i plik badany | `ffmpeg-quality-metrics --help` |
| `ffmpeg-normalize` | głośność wielu plików wsadowo | ten sam loudnorm dwuprzebiegowy | `ffmpeg-normalize --help` |
| `mkvmerge`, `MP4Box` | kontenery, ścieżki, napisy miękkie | tworzy strumienie wejściowe | ich paczki |
| `whisperx` | transkrypcja → SRT | wyciągnięcie dźwięku (`-vn -ac 1 -ar 16000`), potem napisy: `napisy.md` | paczka `whisperx` |

## Potok: zwiastun z kompozycji

1. `hyperframes` renderuje kompozycję do MP4 bez dźwięku (lub z dźwiękiem z kompozycji).
2. `ffmpeg`: wyrównanie do 25 kl./s (`fps=25`), dołączenie muzyki (`-i muzyka.wav`), głośność −14 LUFS dwoma przebiegami.
3. `scripts/format-spolecznosciowy.sh` robi 9x16 i 1x1 z wersji poziomej.
4. `scripts/arkusz-klatek.sh` na każdym wariancie; Read na PNG.

## Potok: klipy z modelu

1. `fastwan` (lub inny model) daje klipy 5–10 s; ocenę estetyczną robi paczka modelu.
2. `scripts/zlacz-z-przejsciami.sh wynik.mp4 fade 0.6 k1.mp4 k2.mp4 k3.mp4` — spójny kolor wymaga wspólnego LUT (`generuj-lut.py`).
3. Napisy (`napisy.md`), głośność, końcowe kodowanie z CRF z `dobierz-crf.sh`.

## Potok: strumieniowanie

1. Z wzorca zakoduj kilka jakości z jednakowym GOP (`-g 50 -keyint_min 50 -sc_threshold 0`).
2. `shaka-packager` pakuje do HLS/DASH; segment podzielny przez GOP.
3. Kontrola: ścieżki i klatki kluczowe (`ffprobe -skip_frame nokey`).

## Czego ffmpeg nie robi

Nie transkrybuje (filtr `whisper` wyłączony), nie nadaje ruchu stronie ani tytułowi (to `hyperframes`), nie generuje obrazu
z opisu (modele z dziedziny `ai`), nie ocenia estetyki (`python-ocena`). Ocena techniczna (VMAF, SSIM, LUFS) jest jego mocną stroną.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ffmpeg` · danaco-id-1130 · plik `references/integracje.md`
