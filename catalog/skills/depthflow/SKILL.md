---
name: depthflow
description: "Zamienia zdjęcie i jego mapę głębi w wideo z ruchem kamery 2.5D (paralaksa) bez GPU: DepthFlow 1.0.1, OpenGL przez Mesa llvmpipe, enkodery H.264, H.265, AV1. Ważne: polecenie samo renderuje obraz nieruchomy, ruch dają skrypty paczki (poziomo, pionowo, okrąg, orbita, dolly, najazd, odjazd, siła 0,2–0,4) z kontrolą ruchu i szwu pętli. Używaj, gdy pada: ożyw zdjęcie produktu, efekt 3D ze zdjęcia, animowane tło marki, pętla do strony, ruch kamery w kadrze, wideo z jednego zdjęcia. Mapę głębi robi glebia, pełne 3D blender, animację tekstu hyperframes, ruch postaci ze zdjęcia fastwan."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1128
  program: depthflow
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "1.0.1"
---

# depthflow — paralaksa ze zdjęcia i mapy głębi

DepthFlow buduje z płaskiego zdjęcia i mapy głębi siatkę 3D, przesuwa kamerę i renderuje klatki shaderem OpenGL.
Bliskie piksele przesuwają się szybciej niż dalekie, więc kilka sekund ruchu daje wrażenie przestrzeni. Wynik to
film z kamery, nie animacja postaci: nic na zdjęciu się nie rusza, rusza się punkt widzenia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `depthflow` 1.0.1; nakładka ustawia `WINDOW_BACKEND=headless`, `HF_HUB_OFFLINE=1` i `ffmpeg` w `PATH` |
| python | `/danaco-nexus/danaco-programs/video/depthflow/srodowisko/bin/python` (Python 3.12, numpy, attrs) |
| render | OpenGL przez Mesa llvmpipe (`llvmpipe (LLVM 21.1.8)`), bez okna; uruchamiaj z `env -u DISPLAY` |
| mapa głębi | polecenie `glebia --16bit`; bez `-d` DepthFlow próbuje pobrać model z sieci i kończy się błędem |
| szybkość | 320×320: 80–250 kl./s; 1920×1080 kilka razy wolniej niż czas rzeczywisty |
| enkodery | `h264`, `h265`, `av1-svt`, `av1-rav1e` (warianty `nvenc` wymagają GPU) |

## Pułapka nr 1: samo `depthflow` nie rusza kamerą

W wersji 1.0.1 scena ma pustą metodę `update`: `depthflow input -i foto.jpg -d glebia.png main -o ruch.mp4`
daje film, w którym klatka 50 jest identyczna z klatką 0 (ruch 0,06 w skali 0–255). Ruch kamery dodaje
`scripts/ruch-paralaksy.py`; jego owijką jest `scripts/paralaksa.sh`: mapa głębi, render, kontrola ruchu.

## Koncepcja przed wykonaniem

Paralaksa jest krótkim, pojedynczym gestem kamery; o jakości decyduje pomysł na ruch i wybór zdjęcia.

1. **Po co ten ruch?** Kamera ma coś odsłonić, związać albo wywołać nastrój: odsłonięcie planów (`poziomo`
   za krawędzią przedmiotu), uwięzienie widza (`dolly` na twarz), spokojne tło (`okrag` pod tekstem).
2. **Trzy kierunki różniące się ideą**, każdy w jednym zdaniu: ruch ujawnia głębię (przedmiot odsłania się przed
   tłem), ruch prowadzi wzrok (najazd na punkt ostrości), ruch tworzy pętlę-tło (`okrag` 0,25 pod hasłem).
3. **Wybór zdjęcia:** wyraźne plany (przedmiot, postać, tło w odstępie), bez płaskiej grafiki, tekstu i zrzutów
   ekranu. Mapę głębi obejrzyj obok zdjęcia, zanim ruszy render (`references/concept-and-framing.md`).
4. **Test koncepcji:** 2 s w 320 px z tą samą siłą i ruchem (kilka sekund pracy); obejrzyj siatkę klatek.

Banały do ominięcia: każde zdjęcie z `okrag 0.6`, najazd na wszystko, ruch wolniejszy niż czas trwania cyklu,
zdjęcie bez planów, siła podbita „żeby było widać”.

## Szybki start

```bash
bash $SKILL_DIR/scripts/paralaksa.sh foto.jpg okrag 0.3 ruch.mp4 6 1920 1080 30
bash $SKILL_DIR/scripts/paralaksa.sh foto.jpg najazd 0.5 najazd.mp4 4 1080 1920 30
PY=/danaco-nexus/danaco-programs/video/depthflow/srodowisko/bin/python
$PY $SKILL_DIR/scripts/kontrola-ruchu.py ruch.mp4 --petla
```

`paralaksa.sh` kończy się kodem 1 i napisem `nieruchomy` (ruch poniżej 0,5) albo `szew-za-duzy` (pętla z
przeskokiem). Wartość `ruch` zależy od zdjęcia: portret 320×320 przy `okrag 0.25` ma ok. 20, krajobraz mniej.

## Ruchy i siła

| `RUCH` | Charakter | Pętla bez szwu |
|---|---|---|
| `okrag` | kamera krąży, głębia „oddycha” | tak |
| `poziomo`, `pionowo` | kołysanie w jednej osi | tak |
| `orbita` | obrót wokół punktu ostrości | tak |
| `dolly` | zmiana perspektywy (efekt vertigo) | tak |
| `najazd`, `odjazd` | zbliżenie lub oddalenie z lekkim zoomem | nie |

Siła `0,2–0,4` dla zdjęć z wyraźnym pierwszym planem; do `0,6` tylko krajobrazy bez ostrych krawędzi blisko kamery.
Paralaksa nie zna tego, co jest za obiektem, więc przy dużej sile krawędzie pierwszego planu się rozciągają.
Dłuższy film z tą samą siłą to wolniejszy ruch: cykl trwa całe `-t`; 6–10 s wygląda naturalnie, 3 s przy dużej
sile nerwowo. Szczegóły i dodatki obrazu (`state`): `references/movements-and-image.md`.

## Pułapki

- Zawsze podawaj oba wymiary `-w` i `-h`; `--ratio` z jednym wymiarem wymusza render 1920×1080 i bardzo długą pracę.
- Zakresy `state` są sprawdzane: `--vignette.intensity` 0–1, `--blur.intensity` 0–2, `--lens.intensity` 0–2,
  `--color.saturation` 0–200 (100 = bez zmiany); wartość spoza zakresu daje błąd walidacji i brak pliku.
- Mapa 8 bit daje schodki przy powolnym `dolly` i `najazd`; używaj `glebia --16bit`.
- Zdjęcie i wynik w innych proporcjach zostaną przycięte lub rozciągnięte; przygotuj kadr wcześniej.
- Postęp renderu trafia na wyjście; skrypt paczki zapisuje go do pliku tymczasowego.
- Wynik nie ma dźwięku; podkład dołóż `ffmpeg -shortest`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| mapa głębi ze zdjęcia | `glebia` |
| prawdziwa przestrzeń 3D, model produktu | `blender` |
| ruch postaci, mimika, gest ze zdjęcia | `fastwan`, `python-awatar-liveportrait` |
| animacja tekstu i grafiki z danymi | `hyperframes`, `remotion` |
| abstrakcyjne tło z kodu | `scena-wideo` |
| montaż ujęć, napisy, dźwięk | `ffmpeg` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/concept-and-framing.md` | wybór zdjęcia, ocena mapy głębi, kierunki ruchu, przygotowanie kadru i formatów |
| `references/movements-and-image.md` | parametry ruchów, siła, pętle, dodatki `state` z zakresami, kodeki i jakość dostawy |
| `references/diagnosis.md` | objaw → przyczyna → naprawa, lista kontrolna, łączenie z innymi programami |
| `scripts/paralaksa.sh` | zdjęcie → mapa głębi → render z ruchem → kontrola |
| `scripts/ruch-paralaksy.py` | scena z ruchami kamery dla `depthflow`, wywoływana przez `paralaksa.sh` lub bezpośrednio |
| `scripts/kontrola-ruchu.py` | pomiar ruchu i szwu pętli w gotowym filmie |

## Przepisy

### Wersja i zakresy walidacji

```bash przepis
depthflow --version 2>&1 | tail -1
depthflow state --help | grep -c 'vignette.intensity'
# oczekiwane: 1.0.1
# oczekiwane: 1
```

### Samo depthflow daje film bez ruchu, skrypt paczki ma ruch

```bash przepis
PY=/danaco-nexus/danaco-programs/video/depthflow/srodowisko/bin/python
magick -size 256x256 gradient:'#203080'-'#e0c060' foto.png
magick -size 256x256 radial-gradient:white-black glebia.png
env -u DISPLAY depthflow input -i foto.png -d glebia.png main -o stoi.mp4 -w 256 -h 256 -t 1 -f 20 >/dev/null 2>&1
env -u DISPLAY WINDOW_BACKEND=headless $PY $SKILL_DIR/scripts/ruch-paralaksy.py okrag 0.4 input -i foto.png -d glebia.png main -o ruch.mp4 -w 256 -h 256 -t 1 -f 20 >/dev/null 2>&1
($PY $SKILL_DIR/scripts/kontrola-ruchu.py stoi.mp4 || true) | tail -1
$PY $SKILL_DIR/scripts/kontrola-ruchu.py ruch.mp4 | tail -1
# oczekiwane: nieruchomy
# oczekiwane: ruch-ok
```

### Zdjęcie do ożywionego tła z kontrolą pętli

```bash przepis
cp /danaco-nexus/danaco-programs/video/awatary/ditto/program/example/image.png foto.png
bash $SKILL_DIR/scripts/paralaksa.sh foto.png okrag 0.25 tlo.mp4 2 256 256 20 | tail -1
ffprobe -v error -show_entries stream=width,height,codec_name -of csv=p=0 tlo.mp4
# oczekiwane: ruch-ok
# oczekiwane: h264,256,256
```

### Najazd i odrzucenie błędnego ruchu

```bash przepis
cp /danaco-nexus/danaco-programs/video/awatary/ditto/program/example/image.png foto.png
bash $SKILL_DIR/scripts/paralaksa.sh foto.png najazd 0.5 najazd.mp4 1 192 192 20 | tail -1
(env -u DISPLAY /danaco-nexus/danaco-programs/video/depthflow/srodowisko/bin/python $SKILL_DIR/scripts/ruch-paralaksy.py skok 2>&1 || true) | head -1
# oczekiwane: ruch-ok
# oczekiwane: nieznany ruch 'skok'
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depthflow` · danaco-id-1128 · plik `SKILL.md`
