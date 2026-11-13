---
skill: depthflow
danaco-id: danaco-id-1128
program: depthflow
plik: references/diagnosis.md
temat: "Diagnoza DepthFlow: objaw, przyczyna, naprawa, lista kontrolna i łączenie z innymi programami"
---

# Diagnoza i łączenie z programami

## Kiedy czytać ten plik

Czytaj, gdy render kończy się błędem, film stoi, krawędzie się rozmazują, a także gdy wynik ma trafić do montażu.

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| film stoi, `kontrola-ruchu.py` pisze `nieruchomy` | `depthflow` 1.0.1 nie ma ruchu w scenie | `paralaksa.sh` albo `ruch-paralaksy.py` |
| próba pobrania modelu, błąd sieci | brak `-d` | mapa z `glebia`, podana jako `-d` |
| `1 validation error … less_than_equal` | wartość `state` spoza zakresu | zakresy w `movements-and-image.md` |
| render 1080p i bardzo wolny | `--ratio` z jednym wymiarem | oba `-w` i `-h` |
| smugi po bokach kadru | inne proporcje zdjęcia i wyniku | przytnij zdjęcie do proporcji wyniku |
| rozmazane, zdublowane krawędzie | za duża siła | 0,2–0,4, krótszy zakres ruchu |
| przeskok przy zapętleniu | ruch jednokierunkowy | `okrag`, `poziomo`, `orbita`, `dolly` |
| `szew-za-duzy` | pętla kończy się daleko od początku | ruch cykliczny, `-t` równe długości pętli |
| schodki na gładkim ruchu | mapa 8 bit | `glebia --16bit` |
| `nieznany ruch` | literówka | `poziomo`, `pionowo`, `okrag`, `orbita`, `dolly`, `najazd`, `odjazd` |
| pełna konsola paska postępu | DepthFlow pisze postęp na wyjście | `>log.txt 2>&1` |

## Lista kontrolna

Przed renderem: zdjęcie z planami, proporcje zdjęcia równe proporcjom wyniku, mapa 16 bit obejrzyta obok zdjęcia,
oba wymiary podane, `env -u DISPLAY`, próba 2 s w 320 px.
Po renderze: `kontrola-ruchu.py` (z `--petla` dla tła), siatka klatek
(`ffmpeg -vf "select='not(mod(n,30))',scale=320:-1,tile=4x1"`) obejrzana narzędziem Read pod kątem krawędzi pierwszego
planu i brzegów kadru, `ffprobe` (kodek, wymiary, czas).

## Łączenie

- Zdjęcie: wycięcie tła `rembg`, uzupełnienie brakującego tła `iopaint`, powiększenie `realesrgan` przed paralaksą,
  mapa głębi `glebia`.
- Wynik: napisy i logo `ffmpeg` (`drawtext`, `overlay`), format pionowy, dźwięk, zapętlenie `<video loop muted playsinline>`
  w stronie, montaż wielu ujęć `ffmpeg` (`concat` z ponownym kodowaniem).
- Pełne 3D z modelem produktu: `blender`. Ruch postaci: `fastwan`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depthflow` · danaco-id-1128 · plik `references/diagnosis.md`
