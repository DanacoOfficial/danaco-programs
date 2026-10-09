---
name: transparent-background
description: "transparent-background 1.3.4 (model InSPyReNet, CPU) — wycinanie tła ze zdjęć, katalogów i filmów z miękką maską alfa (włosy, futro, półprzezroczyste krawędzie); wyjścia: PNG z przezroczystością, maska, tło białe, zielone, rozmyte albo w dowolnym kolorze (API Pythona). Użyj, gdy pada „wytnij tło ze zdjęcia osoby/produktu”, „packshot na białym tle”, „usuń tło z całego katalogu”, „zielone tło w filmie”, „maska alfa obiektu”. Uczy wyboru trybu (fast/base, static/dynamic) i modelu (porównanie z rembg isnet i birefnet na tych samych zdjęciach), oceny maski liczbami (odsetek półprzezroczystych pikseli, zgodność dwóch modeli IoU), kontroli na kontrastowym tle, pułapek: rgba nie działa dla wideo, wideo traci dźwięk, --jit nie działa (katalog modeli tylko do odczytu), base-nightly nie istnieje. Szybkie proste przypadki: rembg; usuwanie obiektu z domalowaniem: iopaint."
license: "Kod transparent-background — MIT (Copyright (c) 2022 Taehun Kim). Wagi InSPyReNet z wydania plemeri/transparent-background 1.2.12 — README modeli na serwerze podaje MIT; przy materiale komercyjnym potwierdź warunki w repozytorium plemeri/InSPyReNet."
---

# transparent-background (InSPyReNet) — wycinanie tła z miękką maską

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Opakowanie sieci **InSPyReNet** do segmentacji pierwszego planu (salient object). Daje **miękką maskę**
(255 poziomów alfa), co dobrze oddaje włosy i rozmyte krawędzie. Działa na pliku, katalogu i wideo,
z CLI albo z Pythona (klasa `Remover` — jedno wczytanie modelu na wiele obrazów).

Kiedy sięgać:
- osoba, zwierzę, produkt na zdjęciu — PNG z przezroczystością, packshot na białym tle;
- maska alfa do dalszej kompozycji (`-t map`);
- wideo z tłem do wymiany (`-t green`, `white`, `blur`);
- druga opinia, gdy `rembg` daje „mgłę” albo urywa fragment obiektu.

Kiedy NIE — i czym (wszystko na tym serwerze):

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| prosty produkt na jednolitym tle, setki plików | `rembg i -m isnet-general-use` | 3,5–6 s na zdjęcie z ładowaniem, 1,3 GB RAM |
| najostrzejsza maska, pojedyncze ważne zdjęcie | `rembg i -m birefnet-general` | najmniej półprzezroczystych pikseli (przepis 3), ale 9,6 GB RAM i 13–23 s |
| dopracowanie trudnej krawędzi z trimapą | `pymatting` | alpha matting z ręczną trimapą |
| usunięcie obiektu i domalowanie tła | `iopaint` | inpainting, nie segmentacja |
| zaznaczenie konkretnego obiektu punktem/ramką | model `sam2.1-hiera-large` (`/danaco-nexus/danaco-programs/modele/obraz/`) | segmentacja wskazanego obiektu, nie „najważniejszego” |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/transparent-background` (nakładka sh) → `/danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/transparent-background` |
| Python środowiska (API) | `/danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python` |
| Wagi | `/danaco-nexus/danaco-programs/modele/obraz/inspyrenet/ckpt_base.pth` (wejście 1024 px), `ckpt_fast.pth` (384 px) — po 368 MB, MD5 zgodne z pakietem |
| Konfiguracja | nakładka ustawia `TRANSPARENT_BACKGROUND_FILE_PATH=/danaco-nexus/danaco-cache/konta/<konto>` — tam powstaje `.transparent-background/config.yaml` (nie w `~`) |
| Urządzenie | CPU (`Device=cpu`), bez sieci |

Nakładka sama dokleja `--ckpt` według `-m` (`base` domyślnie, `fast`). **`-m base-nightly` nie działa**
— pliku `ckpt_base_nightly.pth` nie ma, a nakładka i tak poda jego ścieżkę → `FileNotFoundError`.

Zasoby (zdjęcia 640×800 i 800×504, katalog 2 plików, `OMP_NUM_THREADS=8`):

| Wariant | Czas (z ładowaniem modelu) | RAM |
|---|---|---|
| `-m fast` | 11,6 s | 1,5 GB |
| `-m base` | 20,3 s | 3,8 GB |
| `-m base -r dynamic` (1 plik) | 11,5 s | 2,5 GB |
| API `Remover(mode='fast')` | 1,8 s ładowanie + 0,9 s na obraz | — |

Zawsze `nice -n 19` i `OMP_NUM_THREADS=8`; to „ciężki” proces — jeden naraz na serwerze.

## 3. Wiedza dziedzinowa: jak ocenić maskę

**Miękka czy twarda maska.** Domyślnie alfa ma 255 poziomów (włosy przechodzą płynnie w tło). `-th 0.5`
daje maskę binarną (sprawdzone: 2 wartości alfa) — ostre, „wycinankowe” krawędzie; używaj tylko do
produktów o twardych konturach albo do masek technicznych.

**Dwa liczbowe wskaźniki bez wzorca** (przepis 3):
- **odsetek półprzezroczystych pikseli** (0,02 < alfa < 0,98) — 1–3% przy osobie to normalne krawędzie
  i włosy; >5–10% oznacza „mgłę” (półprzezroczyste fragmenty tła albo obiektu);
- **zgodność dwóch modeli (IoU masek po progu 50%)** — ≥ 0,95 = obiekt jednoznaczny; < 0,8 = modele
  różnie rozumieją, co jest obiektem → obejrzyj i wybierz ręcznie.

**Kontrola wzrokowa:** złóż wynik na **kontrastowym kolorze** (purpura, jaskrawa zieleń), nie na bieli
— na białym tle nie widać jasnej obwódki i resztek tła. Oglądaj powiększony wycinek włosów i dolnej
krawędzi obiektu (styk z podłożem to najczęstsze miejsce błędu).

**Typowe błędy w wyniku:**
- „mgła” z fragmentu tła (pies: półprzezroczyste legowisko w `fast`, 13,7% pikseli półprzezroczystych);
- obcięty fragment obiektu albo dołączony sąsiedni obiekt (pies: `base` dołączył tułów za krawędzią
  legowiska, `birefnet` zostawił samą głowę — IoU 0,62);
- jasna obwódka (halo) z koloru starego tła na krawędzi — widać tylko na ciemnym/kontrastowym tle;
- dziury w obiekcie przy kolorze zbliżonym do tła.

## 4. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-s plik\|katalog` | wejście: obraz, wideo, katalog obrazów albo filmów |
| `-d katalog` | wyjście (bez tego — bieżący katalog); nazwy: `<nazwa>_<typ>.<rozszerzenie>` |
| `-t rgba\|map\|white\|green\|blur\|overlay\|'[R, G, B]'` | typ wyniku; `rgba` domyślny (PNG z alfą); `map` — maska; `overlay` — podgląd granicy |
| `-m base\|fast` | checkpoint 1024 px / 384 px |
| `-r static\|dynamic` | skalowanie wejścia: stały kwadrat / z zachowaniem proporcji |
| `-th 0.5` | maska binarna |
| `-R` | odwrotnie: usuń obiekt, zostaw tło (`<nazwa>_<typ>_reverse`) |
| `-f png\|jpg` | format wyniku (domyślnie jak wejście — `map`/`white` z JPEG-a wychodzą jako JPEG) |
| `-j` | TorchScript — **nie działa tutaj** (pułapki) |

## 5. Przepisy krok po kroku (sprawdzone 02.10.2026)

Zdjęcia z `/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/1920/` (kobieta `T8LSMfnGUKs`, szczeniak
`U6VJTsimGy4`), zmniejszone `vips thumbnail … 800`. Katalog prób w `$TMPDIR`.

### Przepis 1. Katalog zdjęć — szybki przebieg i kontrola

```bash
export OMP_NUM_THREADS=8
nice -n 19 transparent-background -s wejscie -d wynik -m fast
# Done. Results are saved in …/wynik   → kobieta_rgba.png, pies_rgba.png
vipsheader wynik/kobieta_rgba.png     # 640x800 uchar, 4 bands
```

Jedno wywołanie na katalog: model wczytuje się raz (pętla po plikach płaci za ładowanie przy każdym).

### Przepis 2. Wersja finalna — `base`

```bash
nice -n 19 transparent-background -s wejscie -d wynik-base -m base
```

`base` dał mniej półprzezroczystych pikseli niż `fast` (kobieta 1,9% vs 3,1%; pies 5,8% vs 13,7%) —
czystsze krawędzie. `-r dynamic` na tym zdjęciu dał maskę praktycznie identyczną jak `static`
(IoU 0,984) przy mniejszym RAM (2,5 GB) — przydaje się przy kadrach bardzo wydłużonych (panoramy,
banery), gdzie kwadratowe skalowanie zniekształca obiekt.

### Przepis 3. Ocena maski liczbami i porównanie z rembg

```bash
polprzezr() { magick "$1" -alpha extract -fx '(u>0.02&&u<0.98)?1:0' -format '%[fx:mean*100]\n' info:; }
iou() { magick "$1" -alpha extract -threshold 50% a.png; magick "$2" -alpha extract -threshold 50% b.png
  echo "$(magick a.png b.png -compose multiply -composite -format '%[fx:mean]' info:) $(magick a.png b.png -compose lighten -composite -format '%[fx:mean]' info:)" \
  | awk '{printf "%.3f\n", $1/$2}'; }
rembg i -m birefnet-general wejscie/pies.jpg pies-birefnet.png
polprzezr wynik-base/pies_rgba.png; iou wynik-base/pies_rgba.png pies-birefnet.png
```

| Model | kobieta: półprzezr. % | pies: półprzezr. % | czas (1 zdjęcie, z ładowaniem) | RAM |
|---|---|---|---|---|
| InSPyReNet `fast` | 3,1 | 13,7 | ok. 6 s | 1,5 GB |
| InSPyReNet `base` | 1,9 | 5,8 | ok. 10 s | 3,8 GB |
| rembg `isnet-general-use` | 1,4 | 10,1 | 3,5–6,3 s | 1,3 GB |
| rembg `birefnet-general` | 1,0 | 0,4 | 13–23 s | 9,6 GB |

IoU `base`/`birefnet`: kobieta **0,984** (zgodne), pies **0,62** (spór: tułów psa częściowo zasłonięty
legowiskiem). Decyzja: przy zgodności bierz model o mniejszej „mgle”; przy sporze obejrzyj oba na
kontrastowym tle (przepis 4) i wybierz to, co zgadza się z intencją (cały pies czy sama głowa).

### Przepis 4. Kontrola wzrokowa na kontrastowym tle

```bash
magick wynik-base/kobieta_rgba.png -background '#ff00ff' -flatten kontrola.jpg
magick wynik-base/kobieta_rgba.png -background '#00c000' -flatten -crop 300x300+150+200 +repage wlosy.png
```

### Przepis 5. Packshot: białe albo dowolne tło (API)

```bash
nice -n 19 transparent-background -s produkt.jpg -d wynik -m base -t white   # wynik/produkt_white.jpg
```

Dowolny kolor i wiele plików przy jednym wczytaniu modelu — API (sprawdzone: róg tła `srgb(254,239,198)`
po JPEG):

```python
# uruchom: /danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python packshot.py *.jpg
import sys
from PIL import Image
from transparent_background import Remover
r = Remover(mode='base', ckpt='/danaco-nexus/danaco-programs/modele/obraz/inspyrenet/ckpt_base.pth')
for p in sys.argv[1:]:
    img = Image.open(p).convert('RGB')
    r.process(img, type='rgba').save(p.rsplit('.', 1)[0] + '-alfa.png')
    r.process(img, type='[255, 240, 200]').save(p.rsplit('.', 1)[0] + '-tlo.jpg', quality=90)
```

Dla e-commerce lepiej złożyć wynik `rgba` na tle samodzielnie (`vips composite2 tlo.png alfa.png
wynik.png over`) — możesz dodać cień i margines, a maskę ocenić przed złożeniem.

### Przepis 6. Maska do dalszej pracy i odwrócenie

```bash
transparent-background -s kobieta.jpg -d maski -m fast -t map -f png    # maski/kobieta_map.png
transparent-background -s kobieta.jpg -d tlo -m fast -t white -R        # tlo/kobieta_white_reverse.jpg
```

`-t map` z JPEG-a bez `-f png` zapisze maskę jako JPEG (straty kompresji na krawędziach); z `-f png`
to PNG, ale nadal 3-kanałowy (szarość w RGB) — do użycia jako alfa weź jeden kanał:
`vips extract_band maski/kobieta_map.png alfa.png 0`. Maskę wykorzystasz w `iopaint` (domalowanie tła), `vips` (`bandjoin`
z obrazem) albo jako warstwę w GIMP.

### Przepis 7. Wideo — zielone tło i przywrócenie dźwięku

```bash
nice -n 19 transparent-background -s klip.mp4 -d wynik -m fast -t green        # wynik/klip_green.mp4
ffmpeg9 -y -i wynik/klip_green.mp4 -i klip.mp4 -map 0:v:0 -map 1:a:0? -c:v copy -c:a aac -shortest klip_green_audio.mp4
ffprobe9 -v error -show_entries stream=codec_type -of csv=p=0 klip_green_audio.mp4   # video, audio
```

Sprawdzone wcześniej na klipie 160×120: ok. 1 klatka/s w `fast`; wynik bez dźwięku (zapis przez
OpenCV, kodek `mpeg4`), `-t rgba` dla wideo → `AttributeError`. Długie materiały najpierw przytnij
(`ffmpeg9 -ss … -t …`) albo zmniejsz rozdzielczość.

### Przepis 8. Kompresja wyniku do publikacji

PNG z alfą bywa duży — na stronę: `cwebp -q 85 -alpha_q 100` albo `avifenc -q 60 --qalpha 100` (skille
`cwebp`, `avifenc`): ostre krawędzie maski wymagają wysokiej jakości kanału alfa.

## 6. Pułapki (sprawdzone)

- **`-j/--jit`**: `RuntimeError … Permission denied` — próbuje zapisać model TorchScript w katalogu wag
  (tylko do odczytu). Nie używaj.
- **`-m base-nightly`**: brak pliku wag → `FileNotFoundError`.
- **`-t rgba` dla wideo**: `AttributeError: type 'rgba' cannot be applied to video input`.
- **Wideo bez dźwięku** — przepis 7.
- **Format wyjścia jak wejścia** — `map`/`white` z JPEG-a wychodzą jako JPEG; maski i przezroczystość
  wymagają PNG (`-f png`).
- **Wyniki trafiają do bieżącego katalogu bez `-d`** — zawsze podawaj `-d`.
- **Ostrzeżenia Pythona** wycisza nakładka (`PYTHONWARNINGS=ignore`); przy wywołaniu Pythona wprost
  pojawią się — nieszkodliwe.
- **Duże zdjęcia** (np. 6000 px) są wewnętrznie skalowane do 1024/384 px; maska jest potem
  powiększana — przy bardzo drobnych włosach zmniejsz najpierw do 1600–2500 px albo porównaj z
  `birefnet`.

## 7. Łączenie z innymi programami

- Przed: `vips thumbnail` (rozmiar roboczy), `vips autorot` (orientacja z telefonu), `ffmpeg9` (wycinek
  wideo).
- Porównanie: `rembg` (`isnet-general-use`, `birefnet-general`, `birefnet-portrait`) — przepis 3.
- Po: `vips composite2` / `magick -composite` (nowe tło, cień), `iopaint` (domalowanie tła po usunięciu
  obiektu, `-R`), `pymatting` (poprawa trudnej krawędzi trimapą), `cwebp`/`avifenc`/`oxipng`
  (publikacja).
- Kontrola końcowa: `vipsheader` (4 pasma dla `rgba`), półprzezroczyste % i IoU (przepis 3), obraz na
  kontrastowym tle (przepis 4).
