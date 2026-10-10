---
skill: danaco-twarze
danaco-id: danaco-id-0098
program: danaco-twarze
plik: references/gfpgan-parametry.md
temat: "API GFPGANer i facexlib w tym środowisku: modele, parametry, zgodność checkpointu, tło Real-ESRGAN, CodeFormer"
---

# GFPGAN i facexlib: parametry i modele

Kiedy czytać ten plik: gdy piszesz własny skrypt zamiast `scripts/przywroc-twarze.py`, zmieniasz model
albo parametry przywracania, dokładasz powiększenie tła albo ktoś prosi o CodeFormer.

## Środowisko (sprawdzone 10.10.2026)

| Element | Wartość |
|---|---|
| interpreter | `danaco-twarze` → `/danaco-nexus/danaco-programs/obraz/twarze/srodowisko/bin/python` |
| pakiety | gfpgan 1.3.8, facexlib 0.3.0, basicsr 1.4.2, realesrgan 0.3.0, torch 2.14.0+cpu, opencv-python 5.0.0.93 |
| zmienne nakładki | `TORCH_HOME` i `FACEXLIB_CACHE_DIR` = `/danaco-nexus/danaco-programs/modele/twarze`, `NUMBA_CACHE_DIR` w `$TMPDIR` |
| urządzenie | tylko CPU; wątki ogranicz `OMP_NUM_THREADS`, uruchamiaj z `nice -n 10` |

Ten sam interpreter wywołany bez nakładki (`python-twarze` albo pełna ścieżka do `python`) nie ma
zmiennych z katalogiem wag: facexlib próbuje pobrać `detection_Resnet50_Final.pth` z GitHuba do katalogu
programu, do którego nie ma zapisu — skrypt kończy się błędem albo wisi na sieci. Do twarzy zawsze `danaco-twarze`.

## Modele na dysku

| Plik | Rola |
|---|---|
| `modele/twarze/GFPGANv1.4.pth` | przywracanie twarzy (`arch="clean"`, `channel_multiplier=2`) |
| `modele/twarze/detection_Resnet50_Final.pth` | detektor RetinaFace (facexlib) |
| `modele/twarze/parsing_parsenet.pth` | maska regionów twarzy przy wklejaniu |
| `modele/twarze/codeformer.pth` | same wagi — kodu CodeFormer w środowisku nie ma |
| `modele/esrgan/RealESRGAN_x2plus.pth`, `RealESRGAN_x4plus.pth`, `realesr-general-x4v3.pth` | powiększanie tła |

Ścieżki są względem `/danaco-nexus/danaco-programs`. Nazwa modelu bez ścieżki albo adres URL w
`model_path` uruchamia pobieranie, które bez sieci się nie powiedzie.

## `GFPGANer(model_path, upscale, arch, channel_multiplier, bg_upsampler)`

- `upscale` — skala całego obrazu wynikowego (twarz i tło); twarz zawsze przechodzi przez 512×512.
- `arch` i `channel_multiplier` muszą pasować do checkpointu; dla v1.4 `clean` i `2`. Niezgodność nie
  daje błędu, tylko zniekształcony wynik.
- `bg_upsampler=None` — tło jest tylko przeskalowane interpolacją; `RealESRGANer(...)` — tło powiększone
  siecią (na tym serwerze pod obciążeniem 9 s zamiast 1,9 s na portret 256 px). Dla dużych zdjęć ustaw
  `tile=400`, inaczej Real-ESRGAN zajmuje kilka GB pamięci.

## `enhance(img, has_aligned=False, only_center_face=False, paste_back=True, weight=0.5)`

- `img` — obraz BGR z `cv2.imread`; `None` (zła ścieżka) kończy się wyjątkiem w głębi biblioteki.
- `has_aligned=True` tylko dla już wyciętych i wyrównanych twarzy 512×512.
- `only_center_face=True` — jedna twarz najbliżej środka (portret z ludźmi w tle).
- Zwraca `(wycinki_wejsciowe, twarze_przywrocone, obraz_wynikowy)`; pusta lista twarzy oznacza, że
  detektor nic nie znalazł, a obraz wynikowy to samo powiększenie.
- `weight` nie zmienia wyniku dla v1.4 (`clean`) — sprawdzone: 0,0, 0,5 i 1,0 dają identyczne twarze.
  Siłę ustawiasz mieszaniem z powiększonym oryginałem (`--mieszanie` w skrypcie paczki).

## Detektor facexlib

```python
from facexlib.detection import init_detection_model
import torch
det = init_detection_model("retinaface_resnet50", half=False, device="cpu",
                           model_rootpath="/danaco-nexus/danaco-programs/modele/twarze")
with torch.no_grad():
    ramki = det.detect_faces(obraz_bgr, 0.97)   # [x1, y1, x2, y2, pewność, 10 współrzędnych punktów]
```

Bez `torch.no_grad()` facexlib 0.3.0 z torch 2.14 kończy się `Can't call numpy() on Tensor that requires grad`.

## CodeFormer

`codeformer.pth` leży na dysku, ale `import codeformer` daje `ModuleNotFoundError`, a rejestr architektur
basicsr nie ma klasy `CodeFormer`. Nie obiecuj CodeFormer — jedyną gotową metodą jest GFPGAN v1.4.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-twarze` · danaco-id-0098 · plik `references/gfpgan-parametry.md`
