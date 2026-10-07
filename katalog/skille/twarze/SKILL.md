---
name: twarze
description: Środowisko Pythona (danaco-twarze) do naprawy i podniesienia jakości twarzy na zdjęciu — GFPGAN (przywracanie/upscaling twarzy, gotowe do użycia, modele lokalne) i facexlib (detekcja/wyrównanie twarzy, silnik pod spodem GFPGAN), na CPU. Sięgaj po ten skill, gdy trzeba poprawić stare, rozmyte, niskiej rozdzielczości zdjęcie z osobą (materiał archiwalny klienta, awatar, portret do profilu) — odszumić, wyostrzyć i powiększyć twarz z zachowaniem tożsamości, bez generowania nowej osoby od zera.
---

# twarze (danaco-twarze) — naprawa i podniesienie jakości twarzy na zdjęciu

## 1. Do czego to służy

`danaco-twarze` to **interpreter Pythona domeny „twarze”** (nie osobne polecenie CLI) — środowisko z
zainstalowanym **GFPGAN 1.3.8** (sieć przywracająca szczegóły twarzy: ostrość, tekstura skóry, oczy,
zęby), **facexlib 0.3.0** (detekcja twarzy RetinaFace + wyrównanie + parsowanie regionów twarzy, silnik
pod spodem GFPGAN), **realesrgan 0.3.0** (opcjonalne powiększenie **tła** wokół twarzy, ta sama rodzina co
skill `oxipng`… nie, to inny program: powiększanie obrazu ogólnego) i `torch`/`torchvision`/`basicsr` na
CPU. Modele leżą już lokalnie — **zero pobierania** przy typowym użyciu.

Zadanie GFPGAN: z pojedynczego zdjęcia twarzy (nawet niskiej jakości, rozmytego, zaszumionego) wygenerować
wersję **ostrzejszą i większą**, zachowując tożsamość osoby (to nie generator nowej twarzy — rekonstrukcja
sterowana rozpoznanymi cechami oryginału). W naszym teście: wejście 256×256 (symulowane pogorszenie
jakości: rozmycie + szum), wynik 512×512, **1 twarz wykryta i przywrócona w 1,34 s** (sekcja 5).

**Ważne ograniczenie znalezione podczas testów** (sekcja 2/6): plik wagi `codeformer.pth` **jest** na
dysku (`/danaco/programy/modele/twarze/`), ale **kod architektury CodeFormer nie jest zainstalowany**
w tym środowisku jako moduł Pythona — próba `import codeformer` kończy się `ModuleNotFoundError`, a
rejestr architektur `basicsr` (`ARCH_REGISTRY`) **nie zawiera** klasy `CodeFormer` (tylko standardowe
architektury basicsr: `RRDBNet`, `SwinIR`, `EDSR`…). **CodeFormer nie jest obecnie gotowy do użycia**
przez to środowisko mimo obecności pliku wag — tylko GFPGAN działa od razu.

## 2. Kiedy NIE używać i czym zastąpić

- **Zamiana twarzy na inną (face swap)** → to `python-awatar-facefusion`, nie `danaco-twarze` — GFPGAN
  **nie zmienia tożsamości**, tylko poprawia jakość istniejącej twarzy.
- **Synchronizacja ust z nagraniem głosu** → `python-awatar-musetalk`/`python-awatar-latentsync`
  — inne zadanie (animacja ust w wideo), nie poprawa jakości statycznego zdjęcia.
- **Animacja twarzy/mimika ze zdjęcia** → `python-awatar-fasterlp` (LivePortrait na ONNX; SadTalker i Wav2Lip wycofane 02.10.2026) —
  tworzą ruch, `danaco-twarze` (GFPGAN) pracuje na pojedynczej, statycznej klatce.
- **Ogólne powiększenie CAŁEGO obrazu bez specjalizacji pod twarze** (krajobraz, produkt, tekstura) →
  `realesrgan`/`realesrgan-ncnn-vulkan` bezpośrednio — szybsze i bez ryzyka artefaktów specyficznych dla
  sieci wytrenowanej pod twarze, jeśli w kadrze nie ma osoby albo twarz nie jest głównym motywem.
- **Usunięcie tła zamiast poprawy twarzy** → `rembg` (osobny skill) — inne zadanie.
- **CodeFormer konkretnie** (nie GFPGAN) → **obecnie niedostępny w tym środowisku** (patrz sekcja 1) —
  zanim skill zostanie zaktualizowany o działający import, traktuj GFPGAN jako jedyną gotową opcję
  przywracania twarzy na tym serwerze.

## 3. Uruchamianie na serwerze Nexusa

### 3.1 Polecenie

```bash
danaco-twarze skrypt.py [argumenty]
```
To **interpreter Pythona** (`/danaco/programy/obraz/twarze/srodowisko/bin/python`), nie gotowe polecenie z
podkomendami — pracujesz pisząc krótki skrypt Pythona wołający API GFPGAN/facexlib (sekcja 5), tak jak z
innymi środowiskami domenowymi (`python-dane`, `python-obrazy` itd.).

### 3.2 Wersje potwierdzone na tym serwerze

```
gfpgan 1.3.8, facexlib 0.3.0, basicsr 1.4.2, realesrgan 0.3.0,
torch 2.14.0+cpu, torchvision 0.29.0+cpu, opencv-python 5.0.0.93, numpy 2.5.3, Python 3.13.15 (sprawdzone 01.10.2026)
```

### 3.3 Modele: lokalizacja katalogów

Środowisko Python programu leży pod **`obraz/twarze/srodowisko`**; modele pod `modele/twarze` —
katalog `modele/` jest osobny od katalogu programu, zgodnie z regułą omówioną w skillu „rembg”.
Pliki wag na tym serwerze:

| Model | Ścieżka | Rola |
|---|---|---|
| `GFPGANv1.4.pth` | `/danaco/programy/modele/twarze/GFPGANv1.4.pth` | główna sieć przywracania twarzy |
| `detection_Resnet50_Final.pth` | `/danaco/programy/modele/twarze/detection_Resnet50_Final.pth` | detekcja twarzy (RetinaFace, facexlib) |
| `parsing_parsenet.pth` | `/danaco/programy/modele/twarze/parsing_parsenet.pth` | parsowanie regionów twarzy (facexlib) |
| `codeformer.pth` | `/danaco/programy/modele/twarze/codeformer.pth` | **wagi obecne, kod architektury brak** (sekcja 1) |
| `RealESRGAN_x2plus.pth` | `/danaco/programy/modele/esrgan/RealESRGAN_x2plus.pth` | opcjonalne powiększenie tła (przepis 2) |

`torch.hub.get_dir()` w tym środowisku wskazuje `/danaco/programy/modele/twarze/hub` — facexlib czerpie
stamtąd modele detekcji automatycznie, bez ręcznego pobierania.

### 3.4 Tryb pracy

Bez okna, **CPU only** (`torch 2.14.0+cpu` — bez CUDA na tym serwerze). Start + jedna restauracja
niewielkiego obrazu — rzędu kilku sekund (sekcja 5); dla wsadu wielu zdjęć trzymaj model załadowany raz w
pamięci i pętluj po plikach **w tym samym procesie** (nie uruchamiaj `danaco-twarze` osobno na każde
zdjęcie — koszt ładowania modelu ponosiłby się wielokrotnie). Zgodnie z zasadami serwera produkcyjnego:
`nice -n 19 ionice -c3`, jeden ciężki proces naraz, `timeout` na wywołaniach wsadowych.

## 4. Przegląd API istotnego w praktyce

Klasa `GFPGANer` (`from gfpgan import GFPGANer`):
- `model_path` — ścieżka do `.pth` (sekcja 3.3).
- `upscale` — mnożnik powiększenia całego obrazu (twarz + ewentualne tło) — `2` w naszych testach.
- `arch='clean'` — wariant architektury (`clean` to zalecany, nowszy wariant dla `GFPGANv1.4`; inne
  warianty istnieją dla starszych checkpointów `v1`/`v1.2`/`v1.3` — dopasuj do konkretnego pliku wag).
- `channel_multiplier=2` — musi być zgodny z tym, na czym trenowano dany checkpoint (2 dla `v1.3`/`v1.4`).
- `bg_upsampler` — `None` (tło bez zmian poza samym skalowaniem najbliższego sąsiada) albo instancja
  `RealESRGANer` do faktycznego powiększenia **tła** wokół twarzy tą samą operacją (przepis 2).

Metoda `.enhance(img, has_aligned=False, only_center_face=False, paste_back=True)`:
- `img` — obraz OpenCV (BGR, `numpy.ndarray`) wczytany np. `cv2.imread(...)`.
- `has_aligned=False` — obraz to **pełna scena** (detekcja+wyrównanie twarzy robi się automatycznie);
  `True` tylko gdy wejście to już wycięta, wyrównana twarz (np. z innego kroku pipeline'u).
- `only_center_face=True/False` — ogranicz do jednej, centralnej twarzy albo przetwórz wszystkie
  wykryte (zdjęcia grupowe).
- `paste_back=True` — wklej przywróconą twarz z powrotem w kontekst pełnego zdjęcia (zwykły wybór);
  `False` zwraca tylko wycięte, przywrócone twarze bez kompozycji z resztą obrazu.
- Zwraca `(cropped_faces, restored_faces, restored_img)` — surowe wycięcia przed/po plus pełny obraz
  wynikowy po wklejeniu.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/twarze/proby/`. Zdjęcie testowe: klasyczny obraz demonstracyjny biblioteki
scikit-image (`astronaut.png`, prawdziwa twarz ludzka, licencja dopuszczająca użycie testowe/edukacyjne —
patrz sekcja 8) sztucznie pogorszony (`magick -resize 50% -blur 0x1.2 +noise Gaussian`) do 256×256, żeby
symulować niskiej jakości zdjęcie archiwalne klienta.

### Przepis 1 — podstawowe przywrócenie i powiększenie twarzy

```python
import cv2
from gfpgan import GFPGANer

img = cv2.imread("niskiej_jakosci.png", cv2.IMREAD_COLOR)   # 256×256
restorer = GFPGANer(
    model_path="/danaco/programy/modele/twarze/GFPGANv1.4.pth",
    upscale=2, arch="clean", channel_multiplier=2, bg_upsampler=None,
)
cropped_faces, restored_faces, restored_img = restorer.enhance(
    img, has_aligned=False, only_center_face=False, paste_back=True
)
cv2.imwrite("wynik_gfpgan.png", restored_img)
```
```bash
danaco-twarze przywroc_gfpgan.py
```
Wynik: `zaladowanie modelu: 0.71s`, `restauracja: 1.34s`, `liczba wykrytych twarzy: 1`, wyjście
`(512, 512, 3)` — dwukrotne powiększenie względem wejścia `(256, 256, 3)`. Czas całkowity procesu:
`real 0m3.805s`.

### Przepis 2 — przywrócenie twarzy Z jednoczesnym powiększeniem tła (RealESRGAN)

```python
from realesrgan import RealESRGANer
from basicsr.archs.rrdbnet_arch import RRDBNet

model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=2)
bg_upsampler = RealESRGANer(
    scale=2, model_path="/danaco/programy/modele/esrgan/RealESRGAN_x2plus.pth",
    model=model, tile=0, half=False,
)
restorer = GFPGANer(
    model_path="/danaco/programy/modele/twarze/GFPGANv1.4.pth",
    upscale=2, arch="clean", channel_multiplier=2, bg_upsampler=bg_upsampler,
)
```
Wynik: `restauracja z tlem: 2,68s` (**ok. 2× wolniej** niż bez `bg_upsampler`, przepis 1: 1,34 s) —
sensowny koszt tylko wtedy, gdy tło rzeczywiście ma znaczenie w kadrze (portret z widocznym otoczeniem);
dla ciasno kadrowanej twarzy/awatara `bg_upsampler=None` wystarcza i jest szybsze.

### Przepis 3 — pułapka: CodeFormer nie jest gotowy do użycia (potwierdzone)

```bash
danaco-twarze -c "import codeformer"
```
Wynik: `ModuleNotFoundError: No module named 'codeformer'`. Sprawdzenie rejestru architektur `basicsr`:
```python
from basicsr.utils.registry import ARCH_REGISTRY
print(sorted(ARCH_REGISTRY._obj_map.keys()))
# ['BasicVSR', 'BasicVSRPlusPlus', 'DFDNet', …, 'SwinIR', …] — brak 'CodeFormer'
```
Plik wag `codeformer.pth` **istnieje** na dysku, ale bez kodu architektury (normalnie dostarczanego przez
własny fork `basicsr` w repozytorium CodeFormer, nie przez standardowy pakiet PyPI) nie da się go wczytać
w tym środowisku. **Traktuj to jako znany, potwierdzony brak** — nie obiecuj CodeFormer jako gotowej
opcji, dopóki środowisko nie zostanie uzupełnione o odpowiedni kod architektury.

### Przepis 4 — wsad i zdjęcia grupowe: model raz, wiele plików, wycięte twarze (sprawdzone 01.10.2026)

```python
import cv2, time, os
from gfpgan import GFPGANer
r = GFPGANer(model_path="/danaco/programy/modele/twarze/GFPGANv1.4.pth", upscale=2, arch="clean",
             channel_multiplier=2, bg_upsampler=None)                      # 0,64 s
os.makedirs("wyniki", exist_ok=True)
for f in ["slaby.png", "grupa.png"]:
    img = cv2.imread(f, cv2.IMREAD_COLOR)
    crops, faces, out = r.enhance(img, has_aligned=False, only_center_face=False, paste_back=True)
    cv2.imwrite(f"wyniki/{f}", out)
    for i, fc in enumerate(faces):                                         # każda twarz osobno, 512×512
        cv2.imwrite(f"wyniki/{os.path.splitext(f)[0]}_twarz{i}.png", fc)
```
```bash
nice -n 19 danaco-twarze wsad.py
# model 0.64 s
# slaby.png twarzy: 1 czas 1.52 s (512, 512, 3)
# grupa.png twarzy: 2 czas 2.71 s (512, 1024, 3)        ← dwie twarze, czas rośnie z liczbą twarzy
```
Ostrzeżenia `torchvision … 'pretrained' is deprecated` przy starcie są nieszkodliwe. Wycięte twarze
(`faces`) przydają się na awatary i do kontroli jakości (porównanie z `crops` – wejściem).

### Przepis 5 — siła przywracania: parametr `weight` NIE działa, mieszaj ręcznie

```python
for w in (0.0, 0.5, 1.0):
    crops, faces, out = r.enhance(img, paste_back=True, weight=w)
# weight=0.0 / 0.5 / 1.0: średnia różnica twarzy przywróconej względem wejściowej = 16.0 – identyczna
```
`enhance(..., weight=…)` jest przyjmowany, ale przy GFPGAN v1.4 (`arch='clean'`) nie zmienia wyniku
(parametr dotyczy innych architektur). Gdy przywrócona twarz wygląda „zbyt gładko”/obco, zmieszaj ją z
powiększonym oryginałem:
```python
we = cv2.resize(cv2.imread("slaby.png"), (512, 512), interpolation=cv2.INTER_CUBIC)
wy = cv2.imread("wyniki/slaby.png")
cv2.imwrite("mieszanka_0.7.png", cv2.addWeighted(wy, 0.7, we, 0.3, 0))     # 70 % GFPGAN, 30 % oryginału
```
Przy zdjęciach archiwalnych klienta (członkowie rodziny) zbyt mocna rekonstrukcja zmienia rysy – pokaż
klientowi warianty 0,5 / 0,7 / 1,0 do wyboru.

### Przepis 6 — tło zostaje zaszumione: odszum albo `bg_upsampler`

Porównanie wejścia i wyniku (obejrzane narzędziem Read): twarz wyraźna i naturalna, ale **szum i
rozmycie tła, kombinezonu i flagi zostały** – GFPGAN zmienia tylko obszar twarzy. Dla całego kadru:
`bg_upsampler` (przepis 2, ok. 2× wolniej) albo osobny krok na tle przed wklejeniem twarzy, np.
`magick slaby.png -enhance -enhance -resize 512x512 tlo.png` lub `realesrgan`/`upscayl` (skille obrazu),
a potem GFPGAN na odszumionym obrazie. Kolejność: najpierw odszum/powiększenie całości, potem twarze.

### Przepis 7 — wykrycie i zamazanie twarzy (anonimizacja, RODO) – sprawdzone 01.10.2026
```python
import cv2, time
from facexlib.detection import init_detection_model
t = time.time()
det = init_detection_model("retinaface_resnet50", half=False, device="cpu",
                           model_rootpath="/danaco/programy/modele/twarze")
import torch
img = cv2.imread("grupa.png")
with torch.no_grad():                       # bez tego: "Can't call numpy() on Tensor that requires grad"
    boxy = det.detect_faces(img, 0.97)          # [x1, y1, x2, y2, pewność, 5 punktów]
print("twarzy:", len(boxy), "czas", round(time.time() - t, 2), "s")
for b in boxy:
    x1, y1, x2, y2 = [max(0, int(v)) for v in b[:4]]
    print(" ramka", (x1, y1, x2, y2), "pewność", round(float(b[4]), 3))
    roi = img[y1:y2, x1:x2]
    img[y1:y2, x1:x2] = cv2.GaussianBlur(roi, (0, 0), sigmaX=max(8, (x2 - x1) // 6))
cv2.imwrite("grupa_anonim.png", img)
```
```bash
nice -n 19 danaco-twarze /danaco/programy/katalog/skille/twarze/references/anonimizacja.py
# twarzy: 2 czas 0.24 s
#  ramka (88, 33, 136, 89) pewność 0.999
#  ramka (376, 34, 422, 89) pewność 0.999
```
Wynik obejrzany: obie twarze zamazane, reszta kadru bez zmian. Detektor RetinaFace z facexlib (ten sam
co w GFPGAN, modele lokalne – `model_rootpath`) jest szybki (0,24 s na zdjęcie z dwiema twarzami).
**Pułapka**: bez `torch.no_grad()` `detect_faces` kończy się `RuntimeError: Can't call numpy() on Tensor
that requires grad` (zgodność facexlib 0.3.0 z torch 2.14). Próg pewności `0.97` – obniż do 0,8 dla
małych/profilowych twarzy, ale sprawdź wynik wzrokowo: niezamazana twarz to wyciek danych osobowych.
Do anonimizacji na stałe zamazuj mocno (sigma ≥ 1/6 szerokości twarzy) albo zamaluj prostokątem –
łagodne rozmycie bywa odwracalne. Wideo: ta sama detekcja klatka po klatce (`ffmpeg` → klatki → skrypt →
`ffmpeg`).
Przy wideo sprawdzaj co kilkadziesiąt klatek, czy żadna twarz nie „wypadła” z detekcji (ruch, profil).

## 6. Jakość, wydajność, limity, pułapki

- **Czas (01.10.2026, CPU)**: wczytanie modelu 0,64 s; jedna twarz 256→512 px 1,52 s; dwie twarze 2,71 s;
  szum tła odszumiony `magick -enhance -enhance` w 0,07 s – sam GFPGAN to większość kosztu.
- **`weight` w `enhance()` nie działa dla GFPGAN v1.4** (przepis 5) – siłę reguluj mieszaniem obrazów.
- **CodeFormer**: poza brakiem kodu architektury (przepis 3) ma licencję NTU S-Lab 1.0 – **tylko do
  użytku niekomercyjnego**; nawet po doinstalowaniu nie nadaje się do zleceń klientów.

- **Wydajność**: ładowanie modelu GFPGAN — poniżej 1 s; restauracja pojedynczej twarzy na małym obrazie
  (256×256→512×512) — **1,34 s** bez powiększenia tła, **2,68 s** z powiększeniem tła RealESRGAN (CPU,
  ta sama skala). Skaluje się z rozdzielczością wejścia i liczbą wykrytych twarzy (zdjęcie grupowe —
  koszt rośnie z liczbą osób, bo restauracja liczy się per wykryta twarz).
- **Poziom jakości studyjnej**: dla materiału marki Danaco (retusz portretu klienta, awatar) GFPGAN z
  `upscale=2`+`bg_upsampler` daje solidny punkt startowy, ale **nie zastępuje ręcznej korekty** na
  materiale finalnym premium — sprawdzaj wynik wizualnie na pełnej rozdzielczości, nie tylko po
  metrykach automatycznych (patrz pułapka niżej).
- **PUŁAPKA: naiwne metryki ostrości mylą szum z detalem**. W naszym teście wariancja Laplace’a (prosta
  miara „ostrości” — wyższa = ostrzejszy obraz) wyszła **wyższa** na zdjęciu wejściowym z sztucznym
  szumem Gaussa (372,9) niż na wyniku po restauracji (115,1) — **mimo że wynik jest wizualnie czystszy i
  większy**. Powód: restauracja **odszumia** obraz, a szum sam w sobie podbija wariancję Laplace’a,
  udając „ostrość” dla tej naiwnej metryki. **Nie oceniaj jakości restauracji twarzy samą wariancją
  Laplace’a/podobnymi prostymi miarami krawędzi** — użyj oceny wizualnej albo modelu percepcyjnego
  (`pyiqa`/`ImageReward` z osobnego środowiska `python-ocena`) do wiarygodnego porównania przed/po.
- **`has_aligned`/`arch`/`channel_multiplier` muszą być zgodne z checkpointem** — złe dopasowanie
  (np. `channel_multiplier` niezgodny z tym, na czym model trenowano) daje bezsensowny/zaszumiony
  wynik bez błędu w czasie wykonania — sprawdzaj dokumentację konkretnego pliku `.pth`, jeśli używasz
  innego checkpointu niż `GFPGANv1.4`.
- **Detekcja twarzy może zawieść na trudnych kadrach** (profil skrajny, mocne zasłonięcie, bardzo mała
  twarz w kadrze) — `len(cropped_faces) == 0` to sygnał do sprawdzenia kadrowania wejścia przed
  obwinianiem modelu restauracji.
- **CodeFormer niegotowy** (sekcja 1/przepis 3) — realny limit obecnego stanu środowiska, nie tylko
  teoretyczna możliwość.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`danaco-twarze` → `rembg`**: po przywróceniu twarzy, usunięcie/zamiana tła jako osobny krok (kolejność
  ma znaczenie — restauruj twarz na pełnym kadrze **przed** wycięciem tła, bo GFPGAN korzysta z kontekstu
  wokół twarzy do detekcji).
- **`danaco-twarze` → `oxipng`**: wynikowy PNG domknij bezstratną optymalizacją przed wdrożeniem
  (rozmiar w naszym teście: 480 KB dla 512×512 — typowy dla PNG z detalem fotograficznym, patrz też
  granice PNG omówione w skillu „oxipng”).
- **`danaco-twarze` → `python-ocena` (`pyiqa`)**: obiektywna ocena jakości percepcyjnej przed/po zamiast
  naiwnych metryk (sekcja 6, pułapka) — właściwe narzędzie do liczbowego potwierdzenia poprawy.
- **`danaco-twarze` → `python-awatar-*`**: przywrócone, ostre zdjęcie twarzy jako **lepsze źródło**
  wejściowe dla FasterLivePortrait/MuseTalk/FaceFusion — jakość wejścia bezpośrednio wpływa na jakość
  animacji/zamiany w tych narzędziach, warto restaurować przed, nie po.
- **Weryfikacja wyniku**: `magick identify` (potwierdzenie wymiarów i braku uszkodzenia pliku),
  `len(cropped_faces)` z samego wywołania `.enhance()` (czy w ogóle coś wykryto i przetworzono) jako
  automatyczny sygnał sukcesu/porażki bez potrzeby otwierania obrazu.

## Checklista

- [ ] Zgoda osoby z wizerunku / klienta na obróbkę zdjęcia; dane osobowe (twarze) tylko w katalogu zadania.
- [ ] Model wczytany raz, pętla po plikach w jednym procesie, `nice -n 19`, jeden ciężki proces naraz.
- [ ] Najpierw odszum/powiększenie całego kadru (jeśli potrzebne), potem GFPGAN (przepis 6).
- [ ] Liczba wykrytych twarzy sprawdzona (`len(faces)`) – 0 oznacza brak detekcji (zbyt mała/obrócona twarz).
- [ ] Warianty siły (mieszanie 0,5/0,7/1,0 – przepis 5) przy zdjęciach rodzinnych i archiwalnych.
- [ ] Wynik obejrzany (Read) i porównany z wejściem obok siebie; metadane EXIF z oryginału świadomie
      zachowane albo usunięte (`exiftool`).

## Ścieżka nauki

1. Sekcje 3–4 i przepis 1 – środowisko, modele, pierwsze przywrócenie.
2. Przepisy 2 i 6 – tło: powiększenie i odszum.
3. Przepisy 4–5, 7 – wsad, zdjęcia grupowe, siła przywracania, anonimizacja twarzy.
4. Przepis 3 i sekcja 8 – CodeFormer i licencje modeli.

Zasada: przywracanie twarzy to rekonstrukcja, nie odtworzenie – model „dorysowuje” szczegóły. Przy
materiałach dokumentalnych i prawnych (np. identyfikacja osoby) wynik nie może zastępować oryginału.

## 8. Licencja

`GFPGAN` (Tencent ARC Lab) jest wydany na licencji **Apache 2.0** dla kodu; sam **checkpoint
`GFPGANv1.4`** jest udostępniony na licencji zezwalającej na użycie niekomercyjne/badawcze przez autorów
— **przed użyciem w materiale komercyjnym dla klienta zewnętrznego zweryfikuj aktualne warunki licencji
konkretnego pliku wag** (nota licencyjna w repozytorium źródłowym GFPGAN). `facexlib`/`basicsr` — licencja
**Apache 2.0**/**MIT** odpowiednio, bez ograniczeń. `RealESRGAN_x2plus` — licencja **BSD-3-Clause**
(repozytorium Real-ESRGAN), bez ograniczeń komercyjnych. Zdjęcie testowe użyte w tym skillu
(`skimage.data.astronaut`, domena publiczna NASA/materiał dydaktyczny scikit-image) posłużyło wyłącznie
do wewnętrznego testu technicznego — **nie** jako materiał do wykorzystania w produkcie końcowym.
