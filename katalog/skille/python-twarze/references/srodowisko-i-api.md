---
skill: python-twarze
danaco-id: danaco-id-0987
program: python-twarze
plik: references/srodowisko-i-api.md
temat: "Środowisko twarzy poza GFPGAN: pakiety, pamięci podręczne, OpenCV bez GUI, wideo z klatek, filtr Kalmana, numba, timm, wydajność"
---

# Środowisko i API poza restauracją twarzy

## Kiedy czytać ten plik

Gdy piszesz własny skrypt w tym środowisku: wideo z klatek, wykres, śledzenie ramek, szybka pętla
numbą, architektura sieci bez wag, wsad wielu zdjęć — albo gdy coś z OpenCV, pamięci podręcznej
lub pobierania wag nie działa.

## Zawartość (10.10.2026)

| Grupa | Pakiety |
|---|---|
| twarze | `gfpgan` 1.3.8, `facexlib` 0.3.0, `basicsr`, `realesrgan` |
| sieci | `torch` 2.14.0+cpu, `torchvision`, `timm`, `safetensors` |
| segmentacja | `segment-anything`, `mobile_sam` — importują się, wag na serwerze brak (segmentację robi `sam3`) |
| obraz | OpenCV 5.0.0 (bez GUI, z FFmpeg), `scikit-image`, `pillow`, `imageio`, `tifffile` |
| obliczenia | `numpy`, `scipy`, `numba`, `filterpy`, `sympy`, `networkx` |
| wykresy | `matplotlib` (bez ekranu backend `agg`) |

Pełna lista: `python-twarze -c "import importlib.metadata as m; print(sorted((d.metadata['Name'], d.version) for d in m.distributions()))"`.
Środowisko nie ma `pip` i należy do root — dodatkowe pakiety we własnym środowisku `uv`.

## Dwa uruchamiacze

`python-twarze` wykonuje interpreter bez zmian (`TORCH_HOME=/danaco-nexus/danaco-cache/models/torch`, zapisywalny).
`danaco-twarze` ustawia dodatkowo `TORCH_HOME` i `FACEXLIB_CACHE_DIR` na `/danaco-nexus/danaco-programs/modele/twarze`
(tylko do odczytu) oraz `NUMBA_CACHE_DIR=$TMPDIR/numba`. Pod `danaco-twarze` każde pobieranie wag kończy
się błędem zapisu — do pobierania używaj `python-twarze` albo `weights=None`.

## OpenCV 5 bez GUI

- `cv2.imshow` kończy się `The function is not implemented` — zapisuj `cv2.imwrite` i oglądaj plik.
- Nie ma `cv2.CascadeClassifier` ani plików `haarcascade_*.xml` — twarze wykrywa RetinaFace.
- `cv2.FaceDetectorYN` istnieje, ale model YuNet `.onnx` nie leży na serwerze.
- scikit-image i PIL pracują w RGB (często float 0–1), OpenCV w BGR uint8 — konwertuj jawnie
  (`cv2.cvtColor`, `img_as_ubyte`), inaczej kolory są zamienione albo obraz czarny bez błędu.

## Wideo z klatek

```python
w = cv2.VideoWriter("klip.mp4", cv2.VideoWriter_fourcc(*"mp4v"), 25, (320, 240))
for klatka in klatki:            # BGR uint8 dokładnie 240×320
    w.write(klatka)
w.release()
```

Rozmiar klatki różny od podanego daje pusty plik bez błędu; `mp4v` nie odtworzy się w każdej
przeglądarce — przekoduj `ffmpeg -i klip.mp4 -c:v libx264 -pix_fmt yuv420p -movflags +faststart`.

## Śledzenie ramek (filtr Kalmana)

```python
from filterpy.kalman import KalmanFilter
kf = KalmanFilter(dim_x=2, dim_z=1)
kf.x = np.array([0., 0.]); kf.F = np.array([[1, 1], [0, 1.]]); kf.H = np.array([[1, 0.]])
kf.P *= 100; kf.R = 4; kf.Q = np.eye(2) * 0.01
```

Osobny filtr na współrzędne x i y środka ramki; gdy detektor zgubi twarz, samo `predict()` daje
przewidywaną pozycję.

## numba, timm, wykresy

- `@njit(parallel=True, cache=True)`: pierwsze wywołanie kompiluje (ok. 1,5 s); opłaca się tylko dla
  logiki, której nie zapiszesz operacjami numpy. Pod `python-twarze` cache trafia do `__pycache__` obok
  skryptu — ustaw `NUMBA_CACHE_DIR="$TMPDIR/numba"`.
- `timm.create_model(nazwa, pretrained=False)` i `torchvision.models.resnet18(weights=None)` — architektura
  bez sieci; `pretrained=True` pobiera wagi.
- `matplotlib.use("Agg")` przed `pyplot`, zapis `savefig`.

## Wydajność

Torch bierze domyślnie 16 wątków na proces. Na wspólnym serwerze `OMP_NUM_THREADS=4` i model ładowany
raz na wiele zdjęć (pętla w jednym procesie). Detekcja na 512×512: ok. 0,1 s, cały proces z importami
kilka sekund; GFPGAN na jednej twarzy z ładowaniem ok. 15 s. Duże zdjęcia zmniejsz przed detekcją
(dłuższy bok ok. 1600 px) i przeskaluj ramki z powrotem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-twarze` · danaco-id-0987 · plik `references/srodowisko-i-api.md`
