---
name: python-awatar-latentsync
description: "python-awatar-latentsync: LatentSync 1.6 synchronizuje ruch ust na filmie z nowym nagraniem głosu metodą dyfuzji (CPU, torch 2.5.1), ostrzejsze usta niż MuseTalk kosztem czasu: ok. 4 minuty na 1 sekundę filmu przy 5 krokach. Używaj do krótkich ujęć (1-5 s), w których liczy się jakość ust: dubbing zbliżenia, nowy lektor pod gotowe nagranie, poprawka źle zgranego dźwięku. Dłuższy materiał to python-awatar-musetalk, mówiąca głowa ze zdjęcia to python-awatar-ditto. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-latentsync (środowisko Python 3.10, torch CPU); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1158
  program: python-awatar-latentsync
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.6"
---

# python-awatar-latentsync — dokładna synchronizacja ust (dyfuzja, CPU)

LatentSync przerysowuje okolice ust na filmie tak, by ruch odpowiadał nowemu nagraniu głosu. Model dyfuzyjny
odszumia obszar ust w kilku krokach na klatkę, dlatego usta są ostrzejsze i dokładniejsze niż w MuseTalku, ale
czas liczy się w minutach na sekundę materiału. Opłaca się tylko przy krótkich, ważnych ujęciach.

**Zgoda.** Zmieniasz sposób, w jaki osoba mówi na filmie. Pracuj wyłącznie na materiale, do którego osoba z
wizerunku wyraziła zgodę, także na zmianę treści jej wypowiedzi.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-latentsync` = interpreter Pythona 3.10 środowiska LatentSync (torch 2.5.1+cpu, diffusers 0.32.2) |
| program | `/danaco-nexus/danaco-programs/video/awatary/latentsync/program` (tylko do odczytu) |
| model | `checkpoints/latentsync_unet.pt` (ok. 5 GB), konfiguracja `configs/unet/stage2_512.yaml` |
| opcje | `--video_path`, `--audio_path`, `--video_out_path`, `--inference_steps`, `--guidance_scale`, `--enable_deepcache`, `--seed`, `--temp_dir` |
| pamięć | szczyt ok. 22 GB RAM podczas przebiegu |
| ffmpeg | program wywołuje `ffmpeg` z PATH |

Skrypt programu pisze plik tymczasowy i czyta konfigurację ścieżkami względnymi, a katalog programu jest tylko
do odczytu. Dlatego pracujesz we własnym pustym katalogu, do którego `cp -rs` robi dowiązania do całego
programu; `scripts/latentsync.sh` robi to za Ciebie.

## Koncepcja przed wykonaniem

1. **Po co to ujęcie.** Synchronizacja ust jest warta kilku minut liczenia na sekundę tylko tam, gdzie widz
   patrzy na usta: zbliżenie, wypowiedź kluczowa, ujęcie otwierające. Reszta materiału ma iść szybszym programem.
2. **Dźwięk najpierw.** Głos, tempo i pauzy zatwierdź przed animacją: zmiana nagrania po przebiegu to kolejne
   minuty. Odsłuchaj nagranie na tle ujęcia, ucinając film do jego długości.
3. **Kadr.** Twarz większa niż 1/4 wysokości kadru, en face lub lekki skos, bez zasłon dłonią i mikrofonem.
4. **Test koncepcji.** Jedna sekunda ujęcia z 2 krokami (ok. 4 minuty): czy ruch ust pasuje do stylu twarzy
   i emocji głosu? Dopiero potem właściwy przebieg z 5 krokami.

Banały do ominięcia: dubbing całego filmu tym samym programem bez wyboru ujęć; głos o innej energii niż
mimika twarzy; ujęcia dłuższe niż 5 s, które zmuszają do godzin liczenia.

## Szybki start

```bash
bash $SKILL_DIR/scripts/latentsync.sh film.mp4 glos.wav wynik.mp4
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 glos.wav
```

`latentsync.sh` przyjmuje opcjonalnie `KROKI` (domyślnie 5) i `LIMIT_S` (domyślnie 3600) jako zmienne
środowiska, zawsze włącza `--enable_deepcache` i `--guidance_scale 1.0`, uruchamia przebieg z `nice -n 10` i
usuwa swój katalog roboczy po sukcesie.

## Koszt i planowanie

| Pomiar | Wejście | Kroki | Czas |
|---|---|---|---|
| 10.10.2026 (obciążony serwer) | 0,8 s, 20 klatek, 1080×1920 | 2, deepcache | 236 s |
| 02.10.2026 | 2 s, 50 klatek, 540×960 | 5, deepcache, 8 wątków | 565 s |

Przybliżenie: czas ≈ klatki × kroki × ok. 3 s. Podwójna wartość `--guidance_scale` powyżej 1,0 mniej więcej
dwukrotnie wydłuża pracę. Więcej w `references/cost-and-quality.md`.

## Pułapki

- Uruchomienie z katalogu programu: `PermissionError` przy zapisie pliku tymczasowego; pracuj w katalogu
  utworzonym przez `latentsync.sh`.
- `cp -rs` robi drzewo dowiązań w bieżącym katalogu: nie rób tego w katalogu projektu klienta.
- Film musi mieć wyraźną twarz (większą niż ok. 100 px) w każdej klatce; zbyt silne zmniejszenie kończy się „Face not detected”; ujęcie z cięciem montażowym lub zasłoniętą twarzą kończy się
  błędem albo zniekształceniem.
- Wynik ma rozdzielczość wejścia; film 4K liczy się wielokrotnie dłużej, więc zmniejsz wejście do 1080 px.
- Powielone przebiegi blokują serwer: jeden przebieg naraz, szczyt 22 GB RAM.
- Po przerwanym przebiegu zostaje katalog roboczy; usuń go przez `rm` (przez kosz).

## Kiedy inny program

| Zadanie | Program |
|---|---|
| ujęcia dłuższe niż kilka sekund, wsad wielu zadań | `python-awatar-musetalk` |
| usta ze zdjęcia mówiącego głosem | `python-awatar-ditto`, `python-awatar-sadtalker` |
| szybka synchronizacja bez ruchu głowy | `python-awatar-wav2lip` |
| ruch głowy z nagrania wzorcowego | `python-awatar-liveportrait` |
| głos | `piper`, `python-lektor-chatterbox`, `python-lektor-voxcpm` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/cost-and-quality.md` | liczenie czasu, dobór kroków, kompromis jakość-czas, praca w tle |
| `references/synchronization-metrics.md` | ocena wyniku liczbą (SyncNet) i wzrokiem, kryteria przyjęcia |
| `scripts/latentsync.sh` | uruchomienie przebiegu we własnym katalogu roboczym |
| `scripts/kontrola-wyniku.sh` | sprawdzenie długości i ścieżek wyniku względem nagrania |

## Przepisy

### Środowisko i model na miejscu

```bash przepis
python-awatar-latentsync -c 'import torch, diffusers; print(torch.__version__, diffusers.__version__)'
test -s /danaco-nexus/danaco-programs/video/awatary/latentsync/program/checkpoints/latentsync_unet.pt && echo model-ok
# oczekiwane: 2.5.1
# oczekiwane: model-ok
```

### Katalog roboczy z dowiązaniami i opcje programu

```bash przepis
cp -rs /danaco-nexus/danaco-programs/video/awatary/latentsync/program/. .
python-awatar-latentsync -m scripts.inference --help | grep -E 'enable_deepcache|inference_steps'
# oczekiwane: --enable_deepcache
# oczekiwane: --inference_steps
```

### Synchronizacja krótkiego ujęcia (0,64 s, 2 kroki)

```bash przepis
P=/danaco-nexus/danaco-programs/video/awatary/latentsync/program/assets
ffmpeg -v error -y -i $P/demo1_video.mp4 -t 0.64 -c:v libx264 -an film.mp4
ffmpeg -v error -y -i $P/demo1_audio.wav -t 0.64 -ar 16000 -ac 1 glos.wav
KROKI=2 bash $SKILL_DIR/scripts/latentsync.sh film.mp4 glos.wav wynik.mp4 >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wynik.mp4 glos.wav
# oczekiwane: zgodne
# limit: 900
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-latentsync` · danaco-id-1158 · plik `SKILL.md`
