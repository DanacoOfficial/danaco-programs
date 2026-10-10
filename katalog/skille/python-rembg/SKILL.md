---
name: python-rembg
description: "Uruchamia Pythona 3.13 środowiska rembg do usuwania tła we własnych skryptach: rembg 2.0.84 (remove, new_session) z modelami ONNX z dysku, onnxruntime 1.30 na CPU, PyMatting, scikit-image, Pillow i Gradio 6. Używaj zawsze, gdy usuwanie tła ma być częścią skryptu albo usługi — pętla po plikach z jedną sesją modelu, własne nazwy i formaty wyników, maski i alpha matting z parametrami, łączenie z Pillow, demo w Gradio — także gdy zlecenie mówi tylko „napisz skrypt, który wytnie tło”. Jednorazowe wycięcie z pliku lub katalogu robi rembg z wiersza poleceń, poprawę krawędzi trimapą pymatting, włosy i szkło transparent-background."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0986
  program: python-rembg
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, rembg 2.0.84"
---

# python-rembg

Interpreter środowiska `/danaco-nexus/danaco-programs/obraz/rembg/srodowisko`. Najważniejsza różnica
wobec wiersza poleceń: **w API nie działa nakładka**, więc `remove()` bez `session=` używa
domyślnego modelu biblioteki `bria-rmbg` (ten sam co w nakładce wiersza poleceń, około 9 GB RAM)
i wczytuje go przy każdym wywołaniu. Zawsze twórz sesję jawnie i raz.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-rembg` → skrypt `exec /danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python "$@"` |
| pakiety | Python 3.13.15, rembg 2.0.84, onnxruntime 1.30.0, pymatting 1.1.16, scikit-image 0.26.0, Pillow 12.3.0, gradio 6.15.1 |
| modele | `U2NET_HOME=/danaco-nexus/danaco-programs/modele/rembg` z `/etc/environment`: `birefnet-general`, `birefnet-portrait`, `bria-rmbg`, `isnet-general-use`, `u2net`, `u2netp`, `u2net_human_seg`, `silueta` |
| czasy (obraz 320×480, serwer obciążony) | sesja `isnet-general-use` 0,9 s, obraz 2,5–3 s; `u2netp` 0,2 s na obraz |

Uruchamiaj zawsze przez `python-rembg`, nie przez dowiązanie do `python` środowiska — Python szuka
`pyvenv.cfg` obok wywołanego pliku i bez niego nie widzi pakietów.

Kiedy co innego: plik albo katalog bez własnej logiki — `rembg`; poprawa krawędzi z trimapą —
`pymatting`; włosy i szkło — `transparent-background`; modele PyTorch (twarze, powiększanie) —
`python-twarze`.

## API w pigułce

| Wywołanie | Wynik |
|---|---|
| `new_session("isnet-general-use")` | sesja z modelem z dysku (nazwa spoza listy: `PermissionError` przy próbie pobrania) |
| `remove(obraz, session=s)` | PIL.Image RGBA (dla bajtów na wejściu — bajty PNG) |
| `remove(…, only_mask=True)` | maska w trybie `L` |
| `remove(…, bgcolor=(R, G, B, 255))` | kolor zamiast przezroczystości |
| `remove(…, post_process_mask=True)` | wygładzona maska |
| `remove(…, alpha_matting=True, alpha_matting_foreground_threshold=240, alpha_matting_background_threshold=10, alpha_matting_erode_size=10)` | miękkie krawędzie (włosy, futro), dłużej |

## Przepisy

### Sesja raz, wiele obrazów

```bash przepis
# limit: 300
magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 256x foto.jpg
cat > api.py <<'EOF'
from PIL import Image
from rembg import new_session, remove
s = new_session("u2netp")
we = Image.open("foto.jpg")
for i in range(3):
    out = remove(we, session=s)
print(out.mode, out.size)
remove(we, session=s, only_mask=True).save("maska.png")
print(Image.open("maska.png").mode)
EOF
OMP_NUM_THREADS=4 nice -n 10 python-rembg api.py 2>/dev/null
# oczekiwane: RGBA (256, 384)
# oczekiwane: L
```

### Wsad katalogu skryptem paczki

```bash przepis
# limit: 300
mkdir we
for n in a b; do magick /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/J-qS7KbOHWY.jpg -resize 256x we/$n.jpg; done
OMP_NUM_THREADS=4 nice -n 10 python-rembg "$SKILL_DIR/scripts/usun-tlo-wsad.py" we wy u2netp --tlo 255,255,255 2>/dev/null
magick identify -format '%f %[channels]\n' wy/a.jpg
# oczekiwane: gotowe: 2 plików, model u2netp
# oczekiwane: a.jpg srgb
```

Skrypt przyjmuje model jako trzeci argument (domyślnie `isnet-general-use`), `--maska` zapisuje same
maski, `--tlo R,G,B` spłaszcza na kolor i zapisuje JPEG.

### Wersje pakietów i lista modeli

```bash przepis
python-rembg -c 'import importlib.metadata as m; print("rembg", m.version("rembg"), "onnxruntime", m.version("onnxruntime"))'
python-rembg -c 'import os; print(sorted(os.listdir(os.environ["U2NET_HOME"] + "/models")))'
# oczekiwane: rembg 2.0.84 onnxruntime 1.30.0
# oczekiwane: 'isnet-general-use'
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każdy obraz trwa kilkanaście sekund, 9 GB RAM | `remove()` bez `session=` — `bria-rmbg` wczytywany za każdym razem | `s = new_session(…)` raz, `remove(…, session=s)` |
| `ModuleNotFoundError: rembg` | uruchomienie przez dowiązanie do `python` | `python-rembg skrypt.py` |
| `PermissionError … Pooch could not create data` | model spoza dysku | nazwa z listy modeli |
| `Failed to persist telemetry device ID` na stderr | ostrzeżenie onnxruntime | nieszkodliwe |
| serwer obciążony przy wsadzie | onnxruntime zajmuje wiele rdzeni | `OMP_NUM_THREADS=4`, `nice -n 10`, jeden proces |

## Pliki paczki

- `scripts/usun-tlo-wsad.py` — uruchom `python-rembg …/usun-tlo-wsad.py WE WY [MODEL]` do wsadu katalogu
  z jedną sesją modelu (opcje `--maska`, `--tlo R,G,B`).

## Powiązane programy

`rembg`, `pymatting`, `transparent-background`, `python-twarze`, `magick`, `vips`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-rembg` · danaco-id-0986 · plik `SKILL.md`
