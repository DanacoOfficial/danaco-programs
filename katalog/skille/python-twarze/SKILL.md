---
name: python-twarze
description: "Python 3.13 ze środowiskiem twarzy na CPU: GFPGAN 1.4 poprawia rozmyte twarze na starych i małych zdjęciach, facexlib wykrywa twarze RetinaFace z punktami charakterystycznymi i parsuje regiony, do tego torch, OpenCV 5 bez GUI, scikit-image, numba, matplotlib i filtr Kalmana; wagi w /danaco-nexus/danaco-programs/modele/twarze. Używaj zawsze, gdy pada „popraw rozmytą twarz na zdjęciu”, „wykryj i wytnij twarze”, „rozmyj twarze przed publikacją”, „policz osoby na zdjęciu”, albo gdy piszesz własny skrypt z modelami twarzy. Całe zdjęcie bez twarzy powiększa realesrgan, tło usuwa rembg, segmentację obiektów robi sam3, koloryzację koloryzuj."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0987
  program: python-twarze
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "Python 3.13.15, gfpgan 1.3.8, facexlib 0.3.0, torch 2.14.0+cpu"
---

# python-twarze — wykrywanie i poprawa twarzy w Pythonie

Wagi modeli leżą na dysku tylko do odczytu; każda funkcja ładująca model dostaje jawną ścieżkę z
`/danaco-nexus/danaco-programs/modele/twarze`, inaczej biblioteka próbuje pobierać do katalogu pakietu
i kończy się błędem uprawnień.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `python-twarze` → `/danaco-nexus/danaco-programs/obraz/twarze/srodowisko/bin/python` (Python 3.13.15) |
| pakiety | gfpgan 1.3.8, facexlib 0.3.0, basicsr, realesrgan, torch 2.14.0+cpu, OpenCV 5.0.0, scikit-image, numba, matplotlib, filterpy, timm |
| wagi | `GFPGANv1.4.pth`, `detection_Resnet50_Final.pth`, `parsing_parsenet.pth`, `codeformer.pth` w `/danaco-nexus/danaco-programs/modele/twarze` |
| wagi segmentacji | `mobile_sam.pt` (MobileSAM, 40 MB) w `/danaco-nexus/danaco-programs/modele/obraz/mobilesam` |
| drugi uruchamiacz | `danaco-twarze` — ustawia ścieżki modeli twarzy i cache numby w `$TMPDIR` |
| wątki | `OMP_NUM_THREADS=4` na wspólnym serwerze |

| Zadanie | Program |
|---|---|
| wykrycie, wycinki, rozmycie, poprawa twarzy | `python-twarze` |
| powiększenie całego zdjęcia | `realesrgan` |
| segmentacja obiektu wskazanego punktem, na CPU | `python-twarze` (MobileSAM, przepis 6) |
| segmentacja obiektów maską, GPU lub duże zdjęcia | `sam3` |
| usunięcie tła | `rembg` |
| koloryzacja | `koloryzuj` |
| skalowanie i konwersja | `vips`, `magick` |

## Przepisy

Obraz testowy z twarzą daje `skimage.data.astronaut()` — bez sieci.

### Przepis 1. Środowisko

```bash przepis
python-twarze -c "import sys, torch, cv2, importlib.metadata as m; print(sys.version.split()[0], torch.__version__, cv2.__version__, m.version('gfpgan'))" 2>/dev/null
python-twarze -c "import cv2; print('Haar:', hasattr(cv2, 'CascadeClassifier'))" 2>/dev/null
# oczekiwane: 3.13.15 2.14.0+cpu 5.0.0 1.3.8
# oczekiwane: Haar: False
```

OpenCV 5 nie ma klasyfikatorów Haara ani okien (`cv2.imshow`) — stare przykłady nie zadziałają.

### Przepis 2. Wykrycie twarzy i wycinki

```bash przepis
# limit: 300
python-twarze -c "import cv2; from skimage import data; cv2.imwrite('astronauta.png', cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR))"
OMP_NUM_THREADS=4 python-twarze "$SKILL_DIR/scripts/wykryj-twarze.py" astronauta.png --wycinki twarz 2> log.txt
ls twarz_*.png
# oczekiwane: twarzy: 1
# oczekiwane: 179,57,269,177	1.00
# oczekiwane: twarz_0.png
```

RetinaFace zwraca ramkę, pewność i 5 punktów charakterystycznych. Próg 0,97 odrzuca fałszywe
trafienia; małe twarze na zdjęciu grupowym — `--prog 0.8` i kontrola wzrokowa.

### Przepis 3. Anonimizacja przed publikacją

```bash przepis
# limit: 300
python-twarze -c "import cv2; from skimage import data; cv2.imwrite('astronauta.png', cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR))"
OMP_NUM_THREADS=4 python-twarze "$SKILL_DIR/scripts/wykryj-twarze.py" astronauta.png --rozmyj anonim.png > wynik.txt 2> log.txt
for f in astronauta.png anonim.png; do magick "$f" -crop 90x120+179+57 +repage -colorspace gray -format "$f detal=%[fx:round(standard_deviation*255)]\n" info:; done
# oczekiwane: astronauta.png detal=50
# oczekiwane: anonim.png detal=16
```

Rozmycie Gaussa (sigma 25) usuwa rysy twarzy. Detektor może pominąć twarz z profilu albo zasłoniętą —
przy materiałach z danymi osobowymi wynik zawsze ogląda człowiek.

### Przepis 4. Poprawa rozmytej twarzy (GFPGAN)

```bash przepis
# limit: 600
python-twarze -c "
import cv2; from skimage import data
img = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)
cv2.imwrite('rozmyte.png', cv2.resize(cv2.resize(img, (128, 128), interpolation=cv2.INTER_AREA), (512, 512), interpolation=cv2.INTER_CUBIC))"
OMP_NUM_THREADS=4 python-twarze "$SKILL_DIR/scripts/popraw-twarze.py" rozmyte.png poprawione.png 2> log.txt
python-twarze -c "
import cv2
o = lambda p: cv2.Laplacian(cv2.cvtColor(cv2.imread(p)[50:190, 170:280], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()
print('ostrość wzrosła ponad 5 razy' if o('poprawione.png') > 5 * o('rozmyte.png') else 'bez poprawy')" 2>/dev/null
# oczekiwane: poprawionych twarzy: 1
# oczekiwane: ostrość wzrosła ponad 5 razy
```

Twarz pomniejszona do 128 px i powiększona z powrotem odzyskała ostre krawędzie (wariancja laplasjanu
43 → 894); tło zostaje bez zmian (`bg_upsampler=None`). GFPGAN dorysowuje rysy — na zdjęciach
dowodowych i dokumentach nie używaj. Brak wykrytej twarzy: skrypt kończy się błędem i nic nie zapisuje.

### Przepis 5. Zdjęcie bez twarzy

```bash przepis
# limit: 300
magick -size 300x200 xc:'#88aadd' niebo.png
kod=0; OMP_NUM_THREADS=4 python-twarze "$SKILL_DIR/scripts/popraw-twarze.py" niebo.png x.png > wynik.txt 2>&1 || kod=$?
echo "kod=$kod"; grep -o 'nie wykryto twarzy' wynik.txt; test -e x.png || echo "brak pliku wyniku"
# oczekiwane: kod=1
# oczekiwane: nie wykryto twarzy
# oczekiwane: brak pliku wyniku
```

Sam `GFPGANer.enhance` zwraca wtedy pustą listę twarzy bez błędu — skrypt to wykrywa, żeby wsad nie
„przechodził” z niepoprawionymi plikami.

### Przepis 6. Wycięcie obiektu wskazanego punktem (MobileSAM)

```bash przepis
# limit: 300
python-twarze -c "
import cv2, numpy as np
obraz = np.full((256, 256, 3), 200, np.uint8)
obraz[64:192, 64:192] = (40, 40, 220)
cv2.imwrite('kwadrat.png', obraz)"
OMP_NUM_THREADS=4 python-twarze "$SKILL_DIR/scripts/wytnij-obiekt.py" kwadrat.png 128 128 wyciety.png 2> /dev/null
python-twarze -c "
import cv2
alfa = cv2.imread('wyciety.png', cv2.IMREAD_UNCHANGED)[:, :, 3]
print('alfa w obiekcie', int(alfa[128, 128]), 'poza obiektem', int(alfa[10, 10]))"
# oczekiwane: piksele maski: 16380
# oczekiwane: alfa w obiekcie 255 poza obiektem 0
```

Kwadrat 128 × 128 ma 16 384 piksele, maska 16 380. Model ładuje się z `mobile_sam.pt` w kilka sekund; ostrzeżenia
`Overwriting tiny_vit_… in registry` przy imporcie są niegroźne. Punkt musi leżeć wewnątrz obiektu; dla obiektów
złożonych z części podaj kilka punktów albo ramkę (`predict(box=…)`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `PermissionError`, pobieranie `detection_Resnet50_Final.pth` | brak `model_rootpath` | `model_rootpath="/danaco-nexus/danaco-programs/modele/twarze"` |
| `cv2.imshow` — `not implemented` | OpenCV bez GUI | `cv2.imwrite` |
| brak `CascadeClassifier` | OpenCV 5 | RetinaFace (przepis 2) |
| niebieska skóra | RGB i BGR pomieszane | `cv2.cvtColor` |
| twarz „plastikowa”, inne rysy | GFPGAN dorysowuje | lżejsze zmniejszenie, kontrola człowieka |
| błąd zapisu przy `pretrained=True` | `danaco-twarze` ustawia katalog tylko do odczytu | `python-twarze` albo `weights=None` |
| serwer zwalnia przy wsadzie | 16 wątków torch na proces | `OMP_NUM_THREADS=4`, model raz na wiele zdjęć |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/wykryj-twarze.py` | ramki i pewność twarzy, wycinki z marginesem, kopia z rozmytymi twarzami |
| `scripts/wytnij-obiekt.py` | maska i wycinek z alfa obiektu wskazanego punktem modelem MobileSAM (przepis 6) |
| `scripts/popraw-twarze.py` | poprawa rozmytych twarzy GFPGAN z wklejeniem w zdjęcie, błąd przy braku twarzy |
| `references/srodowisko-i-api.md` | własny skrypt: pakiety, dwa uruchamiacze, OpenCV bez GUI, wideo z klatek, filtr Kalmana, numba, timm, wydajność |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-twarze` · danaco-id-0987 · plik `SKILL.md`
