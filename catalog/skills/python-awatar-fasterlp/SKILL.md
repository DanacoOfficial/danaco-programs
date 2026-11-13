---
name: python-awatar-fasterlp
description: "python-awatar-fasterlp: FasterLivePortrait na ONNX Runtime (CPU, Python 3.10) przenosi mimikę i ruch głowy z nagrania wzorcowego na zdjęcie: ożywiony portret, postać marki poruszająca się jak aktor, ta sama animacja na serii zdjęć. Run.py wymaga obejść CPU, które załatwia skrypt paczki fasterlp.sh. Używaj, gdy zlecenie brzmi: ożyw zdjęcie ruchem z filmu, animowany portret, transfer ekspresji. Usta pod nowy głos to python-awatar-musetalk lub -latentsync, wersja PyTorch to python-awatar-liveportrait. Wyłącznie za zgodą osoby z wizerunku."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie python-awatar-fasterlp (środowisko FasterLivePortrait, ONNX Runtime CPU); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1157
  program: python-awatar-fasterlp
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.0"
---

# python-awatar-fasterlp — ożywianie portretu na ONNX (CPU)

FasterLivePortrait to reimplementacja LivePortrait na ONNX Runtime. Zdjęcie twarzy wykonuje ruch głowy i
mimikę z nagrania wzorcowego; wynik ma długość nagrania wzorcowego. Względem `python-awatar-liveportrait`
daje te same efekty, a dodatkowo zapisuje szablon ruchu `.pkl` do powtórnego użycia i widok porównawczy
wzorca z wynikiem.

**Zgoda.** Animuj wyłącznie twarz osoby, która wyraziła zgodę na takie użycie wizerunku. Przykłady z katalogu
`assets/examples` programu służą tylko do prób.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-awatar-fasterlp` = Python 3.10 środowiska FasterLivePortrait (ONNX Runtime 1.23.2, torch CPU, colorama 0.4.6) |
| program | `/danaco-nexus/danaco-programs/video/awatary/fasterliveportrait/program/run.py` (tylko do odczytu) |
| konfiguracja | tylko `configs/onnx_infer.yaml`; `onnx_mp_infer.yaml` pada na MediaPipe, `trt_*.yaml` wymagają GPU |
| modele | `program/checkpoints` (ONNX), wspólne dowiązanie do `/danaco-nexus/danaco-programs/models/wideo/fasterliveportrait` |
| JoyVASA (ruch z dźwięku) | tylko przez `api.py` jako serwer HTTP, w tej paczce nieobsługiwane |

`run.py` zakłada GPU (`torch.cuda.current_device`) i importuje `sounddevice`, który na serwerze bez dźwięku
zgłasza błąd PortAudio. Skrypt `scripts/uruchom-cpu.py` wyłącza `sounddevice` i podmienia wywołania
`torch.cuda`; `scripts/fasterlp.sh` tworzy katalog roboczy z dowiązaniami `checkpoints`, `configs` i `assets`
(program czyta je ścieżkami względnymi) i uruchamia całość z `nice` i `timeout`.

## Koncepcja przed wykonaniem

1. **Co ma wyrazić ruch** — jeden gest lub emocja (powitanie, zdziwienie, uśmiech); wzorzec to aktor tej emocji.
2. **Seria czy jedno zdjęcie.** Przy serii (zespół, postacie marki) ten sam szablon `.pkl` daje spójny styl ruchu.
3. **Dźwięk osobno.** Wynik jest cichy albo niesie dźwięk wzorca; głos postaci dokładasz w montażu lub
   dopasowujesz usta programem `python-awatar-musetalk`.
4. **Test koncepcji:** 1 s wzorca na jednym zdjęciu (ok. 25–70 s), obejrzane w widoku `-crop.mp4`.

Banały do ominięcia: przerysowana mimika, ta sama animacja dla każdej postaci, brak spójności z charakterem
portretu.

## Szybki start

```bash
bash $SKILL_DIR/scripts/fasterlp.sh portret.jpg wzorzec.mp4 wyniki
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wyniki/portret.jpg-wzorzec.mp4-org.mp4 wzorzec.mp4 --tylko-obraz
```

Pliki wyniku w katalogu: `<zdjęcie>-<wzorzec>-org.mp4` (pełny kadr zdjęcia), `-crop.mp4` (wzorzec i wynik obok
siebie), wersje `-audio.mp4` gdy wzorzec ma dźwięk, `<wzorzec>.pkl` (szablon ruchu).

## Czas

Zmierzone 10.10.2026: 25 klatek w 24–67 s w zależności od obciążenia serwera (ok. 1,6–2,6 s na klatkę).
Szablon `.pkl` oszczędza ok. 10% czasu (bez analizy filmu).

## Pułapki

- `python-awatar-fasterlp run.py` bezpośrednio kończy się błędem CUDA lub PortAudio; zawsze przez
  `uruchom-cpu.py` (czyli `fasterlp.sh`).
- W katalogu roboczym muszą być trzy dowiązania: `checkpoints`, `configs`, `assets`. Brak `assets` daje mylący
  komunikat „no face in …! exit!” (brakuje maski `assets/mask_template.png`, nie twarzy).
- Wyniki program zapisuje w `./results/<data>/` względem katalogu roboczego; skrypt kopiuje je do katalogu
  wskazanego i sprząta katalog roboczy.
- `onnx_mp_infer.yaml` kończy się `AttributeError: module 'mediapipe' has no attribute 'solutions'`.
- Ostrzeżenia `GPU device discovery failed`, `grid_sample` i `MergeShapeInfo` są nieszkodliwe.
- ONNX Runtime zajmuje wszystkie rdzenie niezależnie od `OMP_NUM_THREADS`; jeden przebieg naraz.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| ten sam efekt na PyTorch | `python-awatar-liveportrait` |
| głos steruje twarzą | `python-awatar-ditto`, `python-awatar-sadtalker` |
| usta pod nowy lektor | `python-awatar-musetalk`, `python-awatar-latentsync`, `python-awatar-wav2lip` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/series-and-pipeline.md` | seria zdjęć z jednym szablonem ruchu, potok z lektorem i MuseTalkiem, diagnoza błędów |
| `scripts/fasterlp.sh` | uruchomienie animacji z dowiązaniami i sprzątaniem |
| `scripts/uruchom-cpu.py` | nakładka CPU na `run.py` (wywoływana przez `fasterlp.sh`) |
| `scripts/kontrola-wyniku.sh` | porównanie długości i rozdzielczości wyniku z wzorcem (`--tylko-obraz` dla wyniku bez dźwięku) |

## Przepisy

### Środowisko na miejscu

```bash przepis
python-awatar-fasterlp -c "import colorama, onnxruntime; print('ort', onnxruntime.__version__)"
test -d /danaco-nexus/danaco-programs/video/awatary/fasterliveportrait/program/checkpoints && echo modele-ok
# oczekiwane: ort 1.23.2
# oczekiwane: modele-ok
```

### Diagnoza: bez nakładki program nie startuje na CPU

```bash przepis
F=/danaco-nexus/danaco-programs/video/awatary/fasterliveportrait/program
python-awatar-fasterlp -c "import sounddevice" >/dev/null 2>&1 || echo "sounddevice kod=$?"
python-awatar-fasterlp -c "import torch; print(torch.cuda.is_available())"
# oczekiwane: sounddevice kod=1
# oczekiwane: False
```

### Animacja zdjęcia ruchem z 0,6 s nagrania

```bash przepis
F=/danaco-nexus/danaco-programs/video/awatary
cp $F/ditto/program/example/image.png portret.png
ffmpeg -v error -y -i $F/fasterliveportrait/program/assets/examples/driving/d0.mp4 -t 0.6 wzorzec.mp4
bash $SKILL_DIR/scripts/fasterlp.sh portret.png wzorzec.mp4 wyniki >/dev/null 2>&1
bash $SKILL_DIR/scripts/kontrola-wyniku.sh wyniki/portret.png-wzorzec.mp4-org.mp4 wzorzec.mp4 --tylko-obraz
# oczekiwane: zgodne
# limit: 600
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-awatar-fasterlp` · danaco-id-1157 · plik `SKILL.md`
