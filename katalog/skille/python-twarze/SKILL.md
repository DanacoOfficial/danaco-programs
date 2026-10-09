---
name: python-twarze
description: "Interpreter Pythona 3.13 środowiska „twarze” (polecenia python-twarze i danaco-twarze; drugie ustawia ścieżki modeli twarzy i cache numby) — to samo środowisko co GFPGAN i facexlib ze skilla twarze. Ma torch CPU, OpenCV 5 bez GUI, scikit-image, scipy, numba, matplotlib, timm i filterpy. Sięgaj po ten skill przy własnym skrypcie poza samą restauracją twarzy — wykrywanie i wycinanie twarzy RetinaFace z lokalnymi wagami, anonimizacja, wykres do PNG, klip MP4 z klatek, śledzenie filtrem Kalmana, przyspieszenie numbą — oraz gdy cv2.imshow lub CascadeClassifier nie działa albo pobieranie wag kończy się błędem uprawnień."
---

# python-twarze — środowisko Pythona pod GFPGAN (torch CPU, OpenCV, scikit-image, numba)

## 1. Do czego i kiedy

To interpreter **Python 3.13.15** w środowisku `/danaco-nexus/danaco-programs/obraz/twarze/srodowisko` (1,7 GB).
To **to samo** środowisko, którego biblioteki `gfpgan` 1.3.8, `facexlib` 0.3.0, `basicsr` 1.4.2 i
`realesrgan` 0.3.0 opisuje z przepisami restauracji twarzy skill **`twarze`**. Ten skill nie powtarza
tamtych przepisów — opisuje **resztę** środowiska (66 pakietów) i jak jej używać we własnym kodzie.

Sięgaj po to środowisko, gdy:
- potrzebujesz **wykrycia twarzy** (ramki, punkty charakterystyczne, wycinki) z wagami już leżącymi
  na dysku — RetinaFace z `facexlib`;
- piszesz obróbkę obrazu łączącą OpenCV, scikit-image i scipy, a przy okazji potrzebujesz torcha;
- chcesz zapisać wykres (matplotlib) lub klip MP4 z klatek generowanych w Pythonie;
- potrzebujesz śledzenia obiektu w kolejnych klatkach (filtr Kalmana z `filterpy`);
- szybka pętla numeryczna w czystym Pythonie jest za wolna — `numba`;
- budujesz/sprawdzasz architekturę sieci (`timm`, `torchvision`) bez pobierania wag.

### Kiedy NIE (alternatywy na serwerze)

| Potrzeba | Użyj | Powód |
|---|---|---|
| Naprawa, wyostrzenie, powiększenie twarzy | skill `twarze` (`danaco-twarze`) | gotowe przepisy GFPGAN + RealESRGAN |
| Powiększenie całego zdjęcia | `realesrgan` (skill) | osobny program, wagi w `/danaco-nexus/danaco-programs/modele/esrgan` |
| Segmentacja obiektu maską | `sam3` (skill) | ma model na dysku; `segment_anything` tutaj — bez wag |
| Usunięcie tła | `rembg` | gotowe polecenie |
| Ocena jakości obrazu (metryki) | skill `ocena` | osobne środowisko z metrykami |
| Proste przekształcenia plików (skala, format, przycięcie) | `magick`, `vips` | szybciej, bez Pythona |
| Montaż wideo, kodowanie H.264 z dźwiękiem | `ffmpeg` (skill `ffmpeg-9`) | `cv2.VideoWriter` robi tylko prosty obraz bez dźwięku |
| Ogólna praca z obrazem bez torcha | `python-obrazy` | lżejsze środowisko obrazowe |
| Animowane awatary, synchronizacja ust | `python-awatar-*` | osobne środowiska z własnymi modelami |

## 2. Instalacja, ścieżki, dwa uruchamiacze

| Element | Wartość |
|---|---|
| Interpreter | `/danaco-nexus/danaco-programs/obraz/twarze/srodowisko/bin/python` (`pyvenv.cfg`: `include-system-site-packages = false`, bazowy CPython z `uv` 0.12.13) |
| `python-twarze` | `/danaco-nexus/danaco-programs/bin/python-twarze` — samo `exec` interpretera |
| `danaco-twarze` | `/danaco-nexus/danaco-programs/bin/danaco-twarze` — przed `exec` ustawia `TORCH_HOME=/danaco-nexus/danaco-programs/modele/twarze`, `FACEXLIB_CACHE_DIR=/danaco-nexus/danaco-programs/modele/twarze`, `NUMBA_CACHE_DIR=${TMPDIR:-/tmp}/numba` (i tworzy ten katalog) |
| Wagi twarzy | `/danaco-nexus/danaco-programs/modele/twarze` (964 MB, tylko do odczytu): `GFPGANv1.4.pth`, `codeformer.pth`, `detection_Resnet50_Final.pth`, `parsing_parsenet.pth`, kopie w `gfpgan/weights/` i `hub/checkpoints/` (tam też `s3fd-619a316812.pth`) |
| Wagi RealESRGAN | `/danaco-nexus/danaco-programs/modele/esrgan`: `RealESRGAN_x4plus.pth`, `RealESRGAN_x2plus.pth`, `realesr-general-x4v3.pth` |
| Rejestr | `narzedzia-danaco.json` („python (twarze)”), `srodowisko-twarze.json` (`yapf`) |
| README | `/danaco-nexus/danaco-programs/obraz/twarze/README.md` |

**Który uruchamiacz?** Do skryptów z facexlib/GFPGAN/numbą — `danaco-twarze` (cache numby trafia do
`$TMPDIR/numba`, a nie do `__pycache__` obok skryptu). Do reszty oba działają tak samo. Nie twórz
dowiązań do interpretera: Python szuka `pyvenv.cfg` obok wywołanego pliku, więc dowiązanie uruchamia
bazowy interpreter bez pakietów (stąd nakładki `sh` z `exec`).

Uwaga na `TORCH_HOME`: globalnie (profile.d) wynosi `/danaco-nexus/danaco-cache/torch` (zapisywalne), ale
`danaco-twarze` przestawia go na `/danaco-nexus/danaco-programs/modele/twarze`, który jest **tylko do odczytu**
(sprawdzone `test -w`). Pod `danaco-twarze` każde `torch.hub`/`torchvision` z `weights=…`, które
chce **pobrać** nowe wagi, skończy się błędem zapisu. Do pobierania innych wag używaj `python-twarze`
(wtedy `TORCH_HOME=/danaco-nexus/danaco-cache/torch`), o ile w ogóle trzeba coś pobierać.

Poza `PATH` leżą polecenia z `srodowisko/bin`: `hf` (Hugging Face CLI 1.31.0), `tensorboard`,
`torchrun`, `numba`, `f2py`, `tifffile`, `fonttools`, `imageio_download_bin`, `yapf` — wywołuj je pełną
ścieżką. Do formatowania kodu używaj `ruff`, nie `yapf` (README przewiduje usunięcie tego wpisu).

## 3. Zawartość środowiska (66 pakietów, stan z 29.09.2026)

| Grupa | Pakiety (wersje) | Uwagi |
|---|---|---|
| Rdzeń twarzy | `gfpgan` 1.3.8, `facexlib` 0.3.0, `basicsr` 1.4.2, `realesrgan` 0.3.0 | skill `twarze`; `gfpgan/utils.py` jest poprawiony, by brał wagi z `/danaco-nexus/danaco-programs/modele/twarze` |
| Sieci | `torch` 2.14.0+cpu, `torchvision` 0.29.0+cpu, `timm` 1.0.29, `safetensors` 0.8.0 | bez CUDA; `torch.get_num_threads()` = 16 |
| Segmentacja | `segment-anything` 1.0, `mobile_sam` 1.0 | importują się, **brak wag** SAM v1/MobileSAM |
| Obraz | `opencv-python` i `opencv-python-headless` 5.0.0.93, `scikit-image` 0.26.0, `pillow` 12.3.0, `ImageIO` 2.37.4, `tifffile`, `lmdb` | OpenCV: `GUI: NONE`, `FFMPEG: YES`, OpenCL YES |
| Obliczenia | `numpy` 2.5.3, `scipy` 1.18.1, `numba` 0.67.0 (`llvmlite` 0.49.0), `sympy` 1.14.0, `networkx` 3.6.1, `filterpy` 1.4.5 | |
| Wykresy | `matplotlib` 3.11.2 (+ `contourpy`, `kiwisolver`, `cycler`, `fonttools`) | bez ekranu backend `agg` |
| Sieć, modele zdalne | `huggingface_hub` 1.31.0, `hf-xet`, `requests` 2.34.2, `httpx` 0.28.1 | `HF_HOME=/danaco-nexus/danaco-cache/huggingface` |
| Trening (zależności `basicsr`) | `tb-nightly`, `tensorboard-data-server`, `grpcio`, `protobuf`, `absl-py`, `addict` | w inferencji nieużywane |
| Pomocnicze | `PyYAML`, `Jinja2`, `Markdown`, `Werkzeug`, `click`, `tqdm`, `packaging`, `yapf` 0.43.0 | |

Pełna lista: `python-twarze -c "import importlib.metadata as m; print(sorted((d.metadata['Name'], d.version) for d in m.distributions()))"`.
`pip` nie jest zainstalowany, a środowisko należy do `root` — dodatkowe pakiety instaluj we własnym
środowisku `uv` (jak w skillu `python-narzedzia`, przepis 11).

## 4. Pliki tymczasowe i cache

- Robocze obrazy, klatki, wycinki: `$TMPDIR` = `/danaco-nexus/danaco-cache/konta/$USER/tmp` (np.
  `mkdir -p "$TMPDIR/twarze-zadanie"`); wyniki dla klienta — w katalogu projektu; nigdy w `~`.
- **numba** z `cache=True`: pod `python-twarze` zapisuje skompilowany kod do `__pycache__` obok
  skryptu (sprawdzone), pod `danaco-twarze` — do `$TMPDIR/numba` (sprawdzone). Uruchamiaj skrypty z
  numbą przez `danaco-twarze` albo ustaw `NUMBA_CACHE_DIR` sam.
- **matplotlib:** katalog konfiguracji `~/.config/matplotlib` (istniejący `~/.config` jest
  zapisywalny), cache czcionek w `$XDG_CACHE_HOME/matplotlib` = `/danaco-nexus/danaco-cache/konta/$USER/xdg/matplotlib`.
- **Hugging Face:** `HF_HOME=/danaco-nexus/danaco-cache/huggingface` (wspólny cache serwera). **torch.hub:**
  `/danaco-nexus/danaco-cache/torch` pod `python-twarze`; pod `danaco-twarze` katalog modeli tylko do odczytu.
- Zmienne cache pochodzą z `/etc/profile.d/51-danaco-cache.sh`; gdy sesja ich nie ma, wczytaj plik:
  `. /etc/profile.d/51-danaco-cache.sh && python-twarze skrypt.py`.

## 5. Przegląd API w praktyce (poza GFPGAN)

| Zadanie | Wywołanie | Uwagi |
|---|---|---|
| Detektor twarzy | `facexlib.detection.init_detection_model("retinaface_resnet50", half=False, device="cpu", model_rootpath="/danaco-nexus/danaco-programs/modele/twarze")` | `model_rootpath` obowiązkowy (sekcja 8) |
| Wykrycie | `det.detect_faces(img_bgr, 0.97)` | wiersze `[x1, y1, x2, y2, score, 10 × współrzędne punktów]` |
| Parsowanie twarzy | `facexlib.parsing.init_parsing_model("parsenet", device="cpu", model_rootpath=…)` | maska regionów (skóra, oczy, usta…) |
| Wideo z klatek | `cv2.VideoWriter(plik, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))` | klatki BGR uint8 o rozmiarze `(w, h)` |
| Odczyt wideo | `cv2.VideoCapture(plik)` | backend FFmpeg wbudowany |
| Architektury | `timm.list_models("*vit*")`, `timm.create_model(nazwa, pretrained=False)` | 1317 modeli, 383 „vit” |
| Filtr Kalmana | `filterpy.kalman.KalmanFilter(dim_x, dim_z)` | śledzenie ramek między klatkami |
| JIT | `numba.njit(parallel=True, cache=True)` + `prange` | pierwsze wywołanie kompiluje |
| Obrazy testowe offline | `skimage.data.astronaut()`, `data.camera()` | wbudowane, bez sieci |

## 6. Przepisy krok po kroku (sprawdzone na serwerze)

Przygotowanie: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; mkdir -p "$TMPDIR/tw" && cd "$TMPDIR/tw"`.
Ostrzeżenia `FutureWarning`/`UserWarning` z `timm`, `mobile_sam` i `basicsr` przy imporcie są
nieszkodliwe; w logach filtruj je `2>&1 | grep -vi warn`.

### Przepis 1. Wykrycie twarzy i zapis ramek (RetinaFace, wagi lokalne)
```python
import cv2, torch
from skimage import data
from facexlib.detection import init_detection_model
img = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)   # obraz testowy z twarzą, bez sieci
det = init_detection_model("retinaface_resnet50", half=False, device="cpu",
                           model_rootpath="/danaco-nexus/danaco-programs/modele/twarze")
with torch.no_grad():
    boxes = det.detect_faces(img, 0.97)
for x1, y1, x2, y2, score, *punkty in boxes:
    cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
cv2.imwrite("wykryte.png", img)
```
Wynik z serwera (`danaco-twarze det.py`): 1 twarz, ramka `[179, 57, 269, 177]`, pewność 1,0;
ładowanie modelu 0,19 s, detekcja 0,12 s, cały proces 2,06 s i ~680 MB RAM. Próg 0,97 odrzuca
fałszywe trafienia; przy małych twarzach na zdjęciach grupowych obniż do ~0,8 i sprawdź wynik.

### Przepis 2. Wycinki twarzy z marginesem (np. do miniatur lub dalszej obróbki)
```python
h, w = img.shape[:2]
for i, (x1, y1, x2, y2, score, *_) in enumerate(boxes):
    m = 0.3 * max(x2 - x1, y2 - y1)                       # 30% marginesu
    a, b = max(int(x1 - m), 0), max(int(y1 - m), 0)
    c, d = min(int(x2 + m), w), min(int(y2 + m), h)
    cv2.imwrite(f"twarz_{i}.png", img[b:d, a:c])
```
Indeksowanie `img[y, x]` — najpierw wiersze (y), potem kolumny (x). Przycinanie do granic obrazu
jest konieczne: ujemny indeks w numpy nie zgłasza błędu, tylko tnie od końca.

### Przepis 3. Anonimizacja — rozmycie twarzy przed publikacją
```python
for x1, y1, x2, y2, *_ in boxes:
    a, b, c, d = map(int, (x1, y1, x2, y2))
    img[b:d, a:c] = cv2.GaussianBlur(img[b:d, a:c], (0, 0), sigmaX=25)
cv2.imwrite("zanonimizowane.png", img)
```
Przy materiałach RODO sprawdź wynik wzrokowo — detektor może pominąć twarz z profilu lub zasłoniętą.

### Przepis 4. Wykres do PNG bez ekranu (matplotlib)
```python
import matplotlib
matplotlib.use("Agg")            # jawnie, żeby nie zależeć od zmiennej DISPLAY
import matplotlib.pyplot as plt, numpy as np
x = np.linspace(0, 10, 100)
plt.figure(figsize=(4, 3)); plt.plot(x, np.sin(x)); plt.title("Test wykresu")
plt.savefig("wykres.png", dpi=80)
```
Na serwerze bez `DISPLAY` matplotlib i tak wybiera `agg` (sprawdzone: `get_backend()` → `agg`), ale
jawne `use("Agg")` chroni przed próbą użycia GUI w sesji z przekierowanym X. Import `pyplot` kosztuje
~0,5 s.

### Przepis 5. Krawędzie i konwersje między scikit-image a OpenCV
```python
import numpy as np, cv2
from skimage import filters, data, img_as_ubyte
img = data.camera()                             # 512×512, uint8, skala szarości
krawedzie = filters.sobel(img)                  # float64, zakres 0…~0,64
cv2.imwrite("krawedzie.png", img_as_ubyte(krawedzie / krawedzie.max()))
kolor_bgr = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)
```
scikit-image i PIL pracują w RGB (często float 0–1), OpenCV — w BGR uint8 0–255. Pomieszanie nie
zgłasza błędu, daje tylko zamienione kolory albo czarny obraz; zawsze konwertuj jawnie
(`cv2.cvtColor`, `img_as_ubyte`, `img_as_float`).

### Przepis 6. Klip MP4 z klatek generowanych w Pythonie
```python
import numpy as np, cv2
w = cv2.VideoWriter("klip.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 25, (320, 240))
for i in range(50):
    f = np.zeros((240, 320, 3), np.uint8)
    cv2.circle(f, (i * 6, 120), 20, (0, 0, 255), -1)
    w.write(f)
w.release()
print(int(cv2.VideoCapture("klip.mp4").get(cv2.CAP_PROP_FRAME_COUNT)))   # 50
```
Kodek `mp4v` (MPEG-4 Part 2) nie odtworzy się w każdej przeglądarce. Do publikacji przekoduj:
`ffmpeg -i klip.mp4 -c:v libx264 -pix_fmt yuv420p -movflags +faststart klip-web.mp4`. Rozmiar klatki
musi dokładnie odpowiadać `(szerokość, wysokość)` z konstruktora, inaczej plik wyjdzie pusty bez błędu.
`imageio.v3.imwrite("x.mp4", klatki)` i animowany GIF (`duration=100, loop=0`) też działają.

### Przepis 7. Śledzenie ramki twarzy w wideo — wygładzenie filtrem Kalmana
```python
import numpy as np
from filterpy.kalman import KalmanFilter
kf = KalmanFilter(dim_x=2, dim_z=1)            # stan: pozycja i prędkość
kf.x = np.array([0., 0.]); kf.F = np.array([[1, 1], [0, 1.]]); kf.H = np.array([[1, 0.]])
kf.P *= 100; kf.R = 4; kf.Q = np.eye(2) * 0.01
for z in [1, 2.2, 2.9, 4.1, 5.0]:              # np. środek ramki z kolejnych klatek
    kf.predict(); kf.update(z)
print(kf.x.round(2))                            # [5.01 0.99]
```
W praktyce osobny filtr (albo `dim_x=4`) na współrzędne x i y środka ramki z przepisu 1; gdy detektor
zgubi twarz na kilka klatek, samo `predict()` daje przewidywaną pozycję.

### Przepis 8. Szybka pętla numbą z cache poza projektem
```python
from numba import njit, prange
import numpy as np
@njit(parallel=True, cache=True)
def jasnosc(a):
    s = 0.0
    for i in prange(a.shape[0]):
        for j in range(a.shape[1]):
            s += a[i, j]
    return s / a.size
```
Pomiar na serwerze (4000×4000): pierwsze wywołanie 1,5–1,9 s (kompilacja), drugie 0,012 s, a
`numpy.mean` 0,011–0,026 s. Numba opłaca się tylko dla logiki, której nie da się zapisać operacjami
numpy (warunki, zależności między elementami); prostą redukcję zostaw numpy. Uruchamiaj przez
`danaco-twarze` — cache trafi do `$TMPDIR/numba`.

### Przepis 9. Architektura sieci bez pobierania wag
```python
import timm, torchvision
print(len(timm.list_models()), len(timm.list_models("*vit*")))    # 1317 383
m = timm.create_model("resnet18", pretrained=False, num_classes=3)
print(sum(p.numel() for p in m.parameters()))                      # 11178051
r = torchvision.models.resnet18(weights=None)                      # bez sieci
```
`pretrained=True`/`weights="DEFAULT"` pobiera wagi z internetu — pod `danaco-twarze` zakończy się
błędem zapisu (katalog modeli tylko do odczytu), pod `python-twarze` pobierze do `/danaco-nexus/danaco-cache/torch`
lub `/danaco-nexus/danaco-cache/huggingface`. Duże pobrania wykonuj tylko, gdy zadanie tego wymaga.

### Przepis 10. Sprawdzenie środowiska przed pisaniem kodu
```bash
python-twarze -c "import cv2; print(cv2.__version__, [l.strip() for l in cv2.getBuildInformation().splitlines() if 'GUI' in l or 'FFMPEG' in l])"
# 5.0.0 ['GUI:                           NONE', 'FFMPEG:                      YES']
python-twarze -c "import torch; print(torch.__version__, torch.get_num_threads(), torch.cuda.is_available())"
# 2.14.0+cpu 16 False
python-twarze -c "import cv2; print(hasattr(cv2, 'CascadeClassifier'), hasattr(cv2, 'FaceDetectorYN'))"
# False True
```
W OpenCV 5.0 **nie ma** `cv2.CascadeClassifier` ani plików `haarcascade_*.xml` (katalog `cv2/data/`
zawiera tylko `__init__.py`). Stare przykłady z Haarem nie zadziałają — twarze wykrywaj RetinaFace
(przepis 1). `cv2.FaceDetectorYN` (YuNet) istnieje, ale model `.onnx` nie leży na serwerze.

### Przepis 11. Kontrola wagi i czasu zadania
```bash
/usr/bin/time -f "%e s %M KB" danaco-twarze det.py 2>&1 | grep -vi warn | tail -3
```
Do porównania wariantów (próg, rozmiar obrazu, liczba wątków) używaj `hyperfine`:
`hyperfine -w 1 'danaco-twarze det.py'`.

## 7. Integracja z innymi programami serwera

- **`twarze` (skill główny):** GFPGAN i RealESRGAN (tło) — po wykryciu twarzy przepisem 1 można
  przekazać tylko wybrane zdjęcia do restauracji.
- **`realesrgan`:** osobne polecenie do powiększania całych zdjęć; wagi w `/danaco-nexus/danaco-programs/modele/esrgan`.
- **`sam3`:** segmentacja z gotowym modelem na dysku (SAM 2.1 w `/danaco-nexus/danaco-programs/modele/obraz/sam2.1-hiera-large`,
  SAM 3 w `/danaco-nexus/danaco-programs/modele/wideo/sam3`). Tych wag nie wczytasz przez `segment_anything` (to API
  SAM v1) — używaj `sam3`.
- **`ffmpeg`:** rozbicie wideo na klatki (`ffmpeg -i we.mp4 "$TMPDIR/kl/%05d.png"`), składanie i
  kodowanie H.264 po obróbce w Pythonie.
- **`magick`/`vips`:** przygotowanie wsadu (skalowanie, format) przed detekcją.
- **`ocena`:** ilościowa ocena jakości po obróbce.
- **`parallel`:** wsad wielu zdjęć — pamiętaj, że każdy proces torcha bierze 16 wątków (sekcja 9).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `cv2.error: … The function is not implemented. Rebuild the library with Windows, GTK+ 2.x or Cocoa support` przy `imshow` | OpenCV bez GUI (`GUI: NONE`) | zapisuj `cv2.imwrite` i oglądaj plik |
| `AttributeError: module 'cv2' has no attribute 'CascadeClassifier'` | OpenCV 5.0 usunął klasyfikatory Haara | RetinaFace z `facexlib` (przepis 1) |
| `PermissionError` lub próba pobierania `detection_Resnet50_Final.pth` | `init_detection_model` bez `model_rootpath` zapisuje do `site-packages/facexlib/weights` (root) | `model_rootpath="/danaco-nexus/danaco-programs/modele/twarze"` |
| Błąd zapisu przy `pretrained=True` pod `danaco-twarze` | `TORCH_HOME` wskazuje katalog tylko do odczytu | `python-twarze` albo `weights=None` |
| `__pycache__/*.nbi`, `*.nbc` w projekcie | numba z `cache=True` pod `python-twarze` | `danaco-twarze` lub `NUMBA_CACHE_DIR="$TMPDIR/numba"` |
| Niebieska skóra, zamienione kolory | RGB ↔ BGR | `cv2.cvtColor(…, cv2.COLOR_RGB2BGR)` |
| Czarny obraz po zapisie | float 0–1 zapisany jako uint8 | `img_as_ubyte` albo `(x*255).astype(np.uint8)` |
| Pusty/0-bajtowy MP4 | rozmiar klatki ≠ rozmiar w `VideoWriter` albo brak `release()` | zgodne `(w, h)`, zawsze `release()` |
| `ModuleNotFoundError: huggingface_hub.commands` | stary sposób wołania CLI | `/danaco-nexus/danaco-programs/obraz/twarze/srodowisko/bin/hf` |
| `segment_anything` — brak pliku checkpointu | wag SAM v1/MobileSAM nie ma na serwerze | `sam3` |
| Serwer zwalnia przy wsadzie | kilka procesów torcha × 16 wątków | `OMP_NUM_THREADS`, `torch.set_num_threads`, mniej procesów |
| `ModuleNotFoundError: No module named 'pip'` | środowisko bez pip | własne środowisko `uv` |

## 9. Wydajność

- CPU: 32 wątki, RAM 125 GiB. Torch domyślnie używa 16 wątków na proces. Przy wsadzie z `parallel`
  ustaw `OMP_NUM_THREADS=4` (lub `torch.set_num_threads(4)`) i uruchamiaj 4–6 procesów, zamiast wielu
  procesów po 16 wątków, które walczą o rdzenie.
- Detekcja RetinaFace ResNet50 na obrazie 512×512: ~0,12 s + ładowanie modelu ~0,2 s + start
  interpretera z importami ~1,5 s. Przy wielu zdjęciach ładuj model **raz** i przetwarzaj pętlą, a nie
  jednym procesem na zdjęcie.
- Duże zdjęcia (np. 6000×4000) zmniejsz przed detekcją (np. dłuższy bok 1600 px) i przeskaluj ramki
  z powrotem — czas rośnie z liczbą pikseli.
- `torch.no_grad()` przy inferencji zmniejsza zużycie pamięci.
- Importy: `matplotlib.pyplot` ~0,5 s, `torch` ~1 s — w krótkich skryptach importuj tylko to, czego
  używasz.
- Ciężkie zadania (GFPGAN na setkach zdjęć) uruchamiaj z `nice -n 10`, żeby nie blokować innych sesji.

## 10. Checklista

- [ ] Wybrany uruchamiacz: `danaco-twarze` (modele twarzy, numba) albo `python-twarze` (pobieranie wag, reszta).
- [ ] Każde `init_*_model` z `facexlib` ma `model_rootpath="/danaco-nexus/danaco-programs/modele/twarze"`.
- [ ] Nie używam `cv2.imshow` ani `CascadeClassifier`.
- [ ] Konwersje RGB/BGR i float/uint8 są jawne.
- [ ] Pliki pośrednie w `$TMPDIR`, wyniki w projekcie, nic w `~`.
- [ ] Wsad: model ładowany raz, liczba wątków ograniczona.
- [ ] Wideo do publikacji przekodowane `ffmpeg` do H.264.
- [ ] Nie obiecuję segmentacji przez `segment_anything` — do tego `sam3`.

## 11. Ścieżka nauki

1. **Orientacja:** sekcja 2 (dwa uruchamiacze, `TORCH_HOME`) i przepis 10 (co potrafi OpenCV i torch).
2. **Obraz w numpy:** przepis 5 — konwencje kolorów i typów; to źródło większości cichych błędów.
3. **Wykresy i wideo:** przepisy 4 i 6.
4. **Twarze:** przepis 1 (detekcja), 2 (wycinki), 3 (anonimizacja); potem skill `twarze` (restauracja).
5. **Czas i ruch:** przepis 7 (Kalman) w połączeniu z `ffmpeg` do rozbicia wideo na klatki.
6. **Wydajność:** przepis 8 (numba), przepis 11 i sekcja 9 (wątki, wsady).
7. **Zaawansowane:** przepis 9 — architektury `timm`/`torchvision`, własne warstwy na bazie torch,
   parsowanie twarzy `init_parsing_model("parsenet", …)` do masek regionów.

## 12. Licencje

`torch`/`torchvision` (BSD-3-Clause), `opencv-python` (Apache-2.0), `scikit-image` (BSD-3-Clause),
`matplotlib` (licencja PSF-podobna, bez ograniczeń komercyjnych), `numpy`/`scipy` (BSD-3-Clause),
`numba` (BSD-2-Clause), `timm` (Apache-2.0), `filterpy` (MIT), `huggingface_hub` (Apache-2.0),
`segment_anything`, `mobile_sam` (Apache-2.0; modele mają własne licencje). GFPGAN, facexlib,
basicsr, realesrgan — jak w skillu `twarze`. Wagi `codeformer.pth` — NTU S-Lab. Wagi RetinaFace
(`detection_Resnet50_Final.pth`) pochodzą z wydań `facexlib` (MIT).
