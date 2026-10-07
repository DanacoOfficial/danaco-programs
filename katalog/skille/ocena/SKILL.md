---
name: ocena
description: "Środowisko Pythona „ocena\" na serwerze Danaco (python-ocena, Python 3.12, torch CPU) do obiektywnej oceny grafiki: metryki jakości bez odniesienia (pyiqa 0.1.16 — NIQE, BRISQUE, MUSIQ, CLIP-IQA), estetyka (LAION aesthetic), zgodność obrazu z opisem (ImageReward, HPSv2.1, CLIP), symulacja daltonizmu (daltonlens), nauka o kolorze (colour-science) oraz mapa uwagi widza/saliency (UNISAL, `run.py`). Sięgaj po ten skill przy „wybierz najlepszy wariant grafiki z AI\", „oceń jakość/estetykę obrazu\", „czy wzrok trafia w nagłówek i CTA (saliency)\", „symulacja daltonizmu palety\", „czy obraz zgadza się z opisem (ImageReward/HPS)\", „pomiar kontrastu planszy\". Do generowania obrazu użyj `sd-cpp`/`comfyui`, do edycji `gimp`/`magick`."
---

# ocena (python-ocena) — obiektywna, mierzalna ocena grafiki

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Środowisko Pythona do **mierzalnej oceny obrazu** na CPU: bezreferencyjne metryki jakości (NIQE, BRISQUE,
MUSIQ, CLIP-IQA), estetyka (LAION aesthetic), zgodność obrazu z opisem tekstowym (ImageReward, HPSv2.1,
CLIP), symulacja widzenia daltonisty (daltonlens), analiza koloru (colour-science) i mapa uwagi widza —
saliency — modelem UNISAL. Służy do **obiektywnego wyboru i kontroli** grafiki, zwłaszcza serii wariantów
z generatorów AI, zanim człowiek zaakceptuje materiał.

**Mocne strony na tym serwerze:**
- Kilkanaście metryk w jednym środowisku: od tanich (NIQE/BRISQUE) po ciężkie sieci (MUSIQ, CLIP-IQA, laion_aes).
- Zgodność z opisem: ImageReward/HPSv2/CLIP — czy wygenerowano to, co zamówiono.
- Saliency (UNISAL): czy wzrok trafia w nagłówek/CTA na banerze — mapa uwagi bez badań z ludźmi.
- Dostępność: symulacja daltonizmu (PROTAN/DEUTAN/TRITAN) i pomiar kontrastu planszy tekstowej.
- Wagi modeli leżą lokalnie (`/danaco/programy/modele/ocena/…`) — praca offline (`HF_HUB_OFFLINE=1`).

**Kiedy NIE używać i czym zastąpić na serwerze:**
- **Generowanie obrazu** → `sd-cpp`/`comfyui`; `ocena` tylko ocenia gotowe obrazy.
- **Edycja/retusz/kadrowanie** → `gimp`/`magick`/`inkscape`; `ocena` nie zmienia pikseli.
- **Odczyt metadanych/EXIF** → `exiftool`; `ocena` patrzy na treść obrazu, nie metadane.
- **Pojedyncza, oczywista decyzja wizualna** → obejrzyj obraz; metryki opłacają się przy serii wariantów
  albo automatycznej bramce jakości, nie przy jednym oczywistym przypadku.

**Konkretny obieg pracy na tym serwerze.** Generator (`sd-cpp`/`comfyui`) daje serię wariantów tego samego
promptu; zamiast oglądać każdy, odsiewasz je tanią metryką (NIQE/BRISQUE) do kilku finalistów, na
finalistach liczysz droższą ocenę jakości (MUSIQ/CLIP-IQA) i estetyki (laion_aes), a jeśli liczy się
zgodność z zamówieniem — ImageReward/HPS względem opisu. Do materiału trafiającego do odbiorców dokładasz
kontrolę dostępności: symulację daltonizmu i pomiar kontrastu, a dla banerów mapę uwagi (saliency), by
sprawdzić, czy wzrok pada na nagłówek i CTA. Wynik liczbowy jest kryterium *priorytetyzacji i odsiewu*, a
ostateczną decyzję o publikacji podejmuje człowiek na podstawie dwóch niezależnych metryk plus oglądu —
żadna pojedyncza liczba nie zastępuje oka, ale dobrze zawęża pole i wyłapuje regresje.

## 2. Ścieżki i środowisko

```
command -v python-ocena   # /danaco/programy/bin/python-ocena  (skrypt-uruchamiacz venv)
```

`python-ocena` to **skrypt `#!/bin/sh`** wykonujący interpreter środowiska
`/danaco/programy/obraz/ocena/srodowisko/bin/python` (dowiązanie z `bin/` uruchamiałoby bazowego Pythona
bez pakietów). Zweryfikowane pakiety (import dziś): **pyiqa 0.1.16**, ImageReward, hpsv2, clip, fire 0.7.1,
daltonlens 0.1, colour 0.4.7, **torch 2.14.0+cpu**, PIL 12.3.0, numpy 2.5.3. Modele:
`/danaco/programy/modele/ocena/` (imagereward, hpsv2, clip-vit-l-14) oraz UNISAL
`/danaco/programy/obraz/unisal/program/…/weights_best.pth`. Rejestr:
`/danaco/programy/katalog/rejestr/obraz.json`, polecenie `python-ocena`, dział `obraz`. Cały torch jest
**CPU** — serwer bez GPU.

## 3. Pliki tymczasowe, cache i pobieranie modeli

- **`device='cpu'` zawsze jawnie** — część metryk domyślnie próbuje `cuda`; bez GPU kończy się to błędem
  albo cichym fallbackiem zależnym od wersji.
- **Pierwsze użycie cięższej metryki pobiera wagi** (MUSIQ 104 MB, CLIP-IQA 244 MB, laion_aes 890 MB, CLIP
  338 MB) — planuj to w budżecie czasu; kolejne wywołania korzystają z cache. Domyślnie biblioteki szukają
  w `~/.cache`, ale `~` jest zamknięty do zapisu — wskazuj ścieżki wag jawnie (przepisy) albo ustaw cache
  w `/danaco/cache/konta/$USER`.
- **Praca offline:** wagi ImageReward/HPS/CLIP leżą lokalnie; z `HF_HUB_OFFLINE=1` i jawnymi ścieżkami
  działają bez sieci.
- Obrazy wejściowe i wyniki (mapy saliency, symulacje daltonizmu) trzymaj w `$TMPDIR`
  (`/danaco/cache/konta/$USER/tmp`), nie w projekcie ani `~`. UNISAL czyta z `KATALOG/images`, pisze do `KATALOG/saliency`.
- Metryki nie mają trwałego cache wyników — każde wywołanie liczy od nowa (poza jednorazowym pobraniem
  wag modelu). Przy powtarzalnej ocenie tej samej serii zapisz wyniki do pliku (CSV/JSON) sam, zamiast
  liczyć wielokrotnie.
- Modele ładują się do pamięci przy każdym uruchomieniu procesu Pythona — dla wsadu wielu obrazów wczytaj
  metrykę RAZ i iteruj w pętli w jednym procesie (jak w przepisach 12–13), nie wołaj `python-ocena` per obraz.

## 4. Przegląd metryk i narzędzi

| Metryka/narzędzie | Charakter | Kierunek |
|---|---|---|
| NIQE / BRISQUE (pyiqa) | bezreferencyjna, tania (statystyczna) | niżej = lepiej/naturalniej |
| MUSIQ / CLIP-IQA (pyiqa) | bezreferencyjna, sieć głęboka | wyżej = lepiej |
| laion_aes (pyiqa) | estetyka (CLIP + głowica) | wyżej = lepiej (skala ~1–10) |
| ImageReward | zgodność obraz↔opis (nagroda ludzka) | wyżej = lepiej (ok. −3…+3) |
| HPSv2.1 | preferencja człowieka obraz↔opis | wyżej = lepiej |
| CLIP | dopasowanie obrazu do zestawu opisów | softmax prawdopodobieństw |
| daltonlens | symulacja daltonizmu (PROTAN/DEUTAN/TRITAN) | obraz wyjściowy do oceny wzrokowej |
| UNISAL (`run.py`) | mapa uwagi/saliency | mapa cieplna (gdzie pada wzrok) |
| colour-science / kontrast | analiza koloru, kontrast RMS/Michelson | wartości fizyczne |

Wywołanie: `python-ocena skrypt.py` albo `python-ocena -c '...'`. Prompty tekstowe (CLIP/ImageReward/HPS)
**po angielsku** (modele trenowane na angielskich podpisach).

## 5. Przepisy krok po kroku (metryki sprawdzone 28.09.2026; import/proba potwierdzone 29.09.2026)

### Przepis 1. NIQE — szybka, tania metryka naturalności
```python
import pyiqa
m = pyiqa.create_metric('niqe', device='cpu')
print(float(m('wariant_a.png')))
```
Czas ~8 s (w tym pobranie 8 KB wag). Wynik na wariantach: neutralny **2,69**, mocno stylizowany **3,43** —
**niżej = bardziej naturalny**. Stylizacja celowo odchodzi od „naturalności", co NIQE wychwytuje; to nie
znaczy „gorszy", tylko „mniej neutralny". **Uwaga:** na obrazie zdegenerowanym (płaski gradient, jednolite
bloki) NIQE potrafi rzucić `torch._C._LinAlgError` (SVD nie zbiega) — licz metrykę na realnych obrazach, nie na syntetykach testowych.

### Przepis 2. BRISQUE — zniekształcenia percepcyjne
```python
m = pyiqa.create_metric('brisque', device='cpu')
```
Wynik: neutralny **17,9**, stylizowany **27,6** (niżej = lepiej) — spójne z NIQE. BRISQUE i NIQE to tanie
metryki statystyczne (bez dużej sieci), idealne do szybkiego wstępnego odsiania serii wariantów przed cięższą oceną.

### Przepis 3. MUSIQ — ogólna jakość percepcyjna (sieć)
```python
m = pyiqa.create_metric('musiq', device='cpu')
```
Wynik: neutralny **72,6**, stylizowany **70,1** (wyżej = lepiej); różnica mniejsza niż w NIQE/BRISQUE, bo
MUSIQ trenowano na ludzkich ocenach *ogólnej* jakości, nie tylko naturalności — mniej karze stylizację.
Czas ~17 s (pobranie 104 MB jednorazowo).

### Przepis 4. CLIP-IQA — jakość+estetyka bez opisu
```python
m = pyiqa.create_metric('clipiqa', device='cpu')
```
Wynik: neutralny **0,512**, stylizowany **0,482** (0–1, wyżej = lepiej). Czas ~23 s (244 MB jednorazowo).
Łączy ocenę jakości i estetyki w jednej liczbie bez potrzeby opisu tekstowego — wygodne do rankingu wariantów.

### Przepis 5. Estetyka LAION
```python
m = pyiqa.create_metric('laion_aes', device='cpu')
```
Wynik: neutralny **5,20**, stylizowany **5,00** (skala ~1–10). Czas ~27 s (pobranie **890 MB** — najcięższa
metryka, pełny backbone CLIP). Używaj, gdy zależy konkretnie na estetyce ogólnej, nie przy każdym drobnym
porównaniu — NIQE/BRISQUE są dużo tańsze i do wyboru „ostrzejszy/mniej zaszumiony" wystarczające.

### Przepis 6. CLIP — zgodność obrazu z opisem (czy wygenerowano zamówione)
```python
import torch, clip
from PIL import Image
model, preprocess = clip.load('ViT-B/32', device='cpu')
teksty = ['a cup of coffee', 'a dog on the beach', 'a sports car']
tok = clip.tokenize(teksty)
img = preprocess(Image.open('wariant.png')).unsqueeze(0)
with torch.no_grad():
    logits, _ = model(img, tok)
    probs = logits.softmax(dim=-1).numpy()[0]
```
Wynik: neutralny → `a cup of coffee` 92,3% (poprawnie); mocno przebarwiony → `a sports car` 90,9%
(**błędnie!**). **Ważny wniosek:** silna korekta kolorystyczna potrafi zmylić CLIP — traktuj wynik jako
orientacyjny przy takich materiałach, sprawdź wzrokowo. Czas ~19 s (model 338 MB jednorazowo).

### Przepis 7. ImageReward — nagroda zgodności obraz↔opis (offline)
```python
import ImageReward as RM
rm = RM.load("/danaco/programy/modele/ocena/imagereward/ImageReward.pt",
             med_config="/danaco/programy/modele/ocena/imagereward/med_config.json", device="cpu")
print(rm.score("a chair", "obraz.png"))
```
Sprawdzono (offline, `HF_HUB_OFFLINE=1`): dla zdjęcia krzesła „a chair" **1,05**, a błędny opis „a red
sports car" **−2,27** — wyraźnie rozróżnia trafny i nietrafny opis (skala ok. −3…+3, wyżej = lepiej).
Wagi leżą na dysku, podawaj ścieżki jawnie (domyślnie szuka w `~/.cache`, który jest zamknięty).

### Przepis 8. HPSv2.1 — preferencja człowieka (offline)
```python
from hpsv2 import img_score   # hpsv2.score() nie przyjmuje ścieżki wag
print(img_score.score(["obraz.png"], "a chair",
      cp="/danaco/programy/modele/ocena/hpsv2/HPS_v2.1_compressed.pt", hps_version="v2.1"))
```
Sprawdzono: „a chair" **0,24** vs błędny opis **0,04** (wyżej = lepiej). **Pułapka:** HPSv2 wymaga obrazu
**RGB** — PNG z kanałem alfa daje `expected input[1, 4, 224, 224] to have 3 channels`; najpierw
`Image.open(p).convert("RGB")`. Opis po angielsku.

### Przepis 9. Mapa uwagi widza — saliency (UNISAL)
```bash
mkdir -p "$TMPDIR/baner/images"; cp plansza.png "$TMPDIR/baner/images/"
python-ocena /danaco/programy/obraz/unisal/program/run.py predictions_from_folder \
  --folder_path "$TMPDIR/baner" --is_video False
# mapy w $TMPDIR/baner/saliency/
```
UNISAL generuje mapę cieplną „gdzie pada wzrok w pierwszej chwili" — kluczowe dla banerów i plansz: czy
uwaga trafia w nagłówek i przycisk CTA, czy ucieka w tło/ozdobnik. Obrazy w `KATALOG/images`, mapy w
`KATALOG/saliency`. Nałóż mapę na oryginał (`magick`), by ocenić, czy najważniejsze elementy są w gorących punktach. Saliency przewiduje, gdzie wzrok pada w pierwszej sekundzie oglądania (uwaga oddolna, sterowana
kontrastem/twarzami/tekstem), więc jest testem KOMPOZYCJI, nie treści: baner z pięknym, ale peryferyjnym
CTA dostanie zimną mapę na przycisku — sygnał, że układ trzeba poprawić, zanim materiał pójdzie do klienta.

### Przepis 10. Symulacja daltonizmu (dostępność)
```python
from daltonlens import simulate
import numpy as np
from PIL import Image
img = np.array(Image.open('plansza.png').convert('RGB'))
sim = simulate.Simulator_Vienot1999()
for cvd in [simulate.Deficiency.PROTAN, simulate.Deficiency.DEUTAN, simulate.Deficiency.TRITAN]:
    Image.fromarray(sim.simulate_cvd(img, cvd, severity=1.0)).save(f'daltonizm_{cvd.name}.png')
```
Czas ~16 s dla 3 symulacji obrazu 1024 px. Porównaj wynikowe PNG z oryginałem — szczególnie gdy kolor
*jedynie* koduje informację (wykres bez etykiet/kształtów). Ok. 8% mężczyzn ma daltonizm (głównie DEUTAN/
PROTAN), więc plansza czytelna tylko w kolorze jest realnym problemem dostępności.

### Przepis 11. Pomiar kontrastu planszy tekstowej
```python
import numpy as np
from PIL import Image
from skimage import color
lum = color.rgb2gray(np.array(Image.open('plansza.png').convert('RGB'))/255.0)
print("RMS", float(lum.std()), "Michelson", float((lum.max()-lum.min())/(lum.max()+lum.min()+1e-8)))
```
Kontrast RMS (odchylenie luminancji) i Michelsona (skrajne wartości) to szybka, obiektywna miara
czytelności — niski kontrast = tekst słabo widoczny. Łącz z symulacją daltonizmu (przepis 10): plansza może
mieć dobry kontrast dla widzenia typowego, a zły po symulacji deuteranopii.

### Przepis 12. Wybór najlepszego wariantu z serii (bramka)
```python
import pyiqa, glob
m = pyiqa.create_metric('musiq', device='cpu')
oceny = {f: float(m(f)) for f in glob.glob('warianty/*.png')}
najlepszy = max(oceny, key=oceny.get)
print(najlepszy, oceny)
```
Automatyczny wybór najwyżej ocenionego wariantu z serii generacji (`sd-cpp -b`, comfyui) — wynik liczbowy
jako kryterium. **Nie polegaj na jednej metryce** przy finalnej decyzji (przepis 16); do wstępnego odsiania serii jedna wystarcza.

### Przepis 13. Łączenie dwóch metryk o różnym charakterze
```python
import pyiqa
niqe = pyiqa.create_metric('niqe', device='cpu')
musiq = pyiqa.create_metric('musiq', device='cpu')
for f in ['a.png','b.png']:
    print(f, "niqe", round(float(niqe(f)),2), "musiq", round(float(musiq(f)),1))
```
NIQE (naturalność, niżej lepiej) i MUSIQ (ogólna jakość, wyżej lepiej) mierzą różne rzeczy — zgodność obu
wzmacnia decyzję, rozbieżność to sygnał do oceny wzrokowej. To rdzeń rzetelnej oceny: dwie niezależne metryki, nie jedna.

### Przepis 14. Praca offline z jawnymi ścieżkami wag
```bash
HF_HUB_OFFLINE=1 python-ocena skrypt.py
```
Ciężkie modele (ImageReward, HPS, CLIP-L/14) mają wagi na dysku w `/danaco/programy/modele/ocena/`. Z
`HF_HUB_OFFLINE=1` i jawnym `download_root`/`cp`/ścieżką wag biblioteki nie próbują sieci — konieczne, gdy
serwer nie ma dostępu albo chcesz uniknąć pobierania 890 MB. Cały zestaw ImageReward+HPS+LAION zajął ~2 min i ~12 GB RAM.

### Przepis 15. Analiza koloru (colour-science)
```python
import colour, numpy as np
# konwersje przestrzeni barw, różnica ΔE, temperatura barwowa itp.
print(colour.difference.delta_E([50,2,3],[50,5,7]))
```
`colour-science` liczy różnice barw (ΔE), konwersje przestrzeni (sRGB↔Lab↔XYZ), temperaturę barwową — do
obiektywnej kontroli zgodności kolorów marki (czy odcień na grafice mieści się w tolerancji ΔE względem koloru CI). ΔE poniżej ~1 jest niezauważalne dla oka, ~2–3 zauważalne przy zestawieniu, powyżej wyraźne —
to daje twarde kryterium „czy niebieski na tej grafice to jeszcze kolor marki". Łącz z `exiftool`/`magick`
do odczytu profilu ICC, bo ta sama wartość RGB w różnych przestrzeniach barw to różne kolory.

### Przepis 16. Rzetelna decyzja: metryka + wzrok
Do finalnego wyboru do publikacji porównaj co najmniej dwie metryki o różnym charakterze (np. `niqe` +
`musiq`, przepis 13) i przy rozbieżności pokaż warianty do wzrokowej akceptacji, zamiast automatyzować
całą decyzję. Metryki są narzędziem *odsiewania i priorytetyzacji*, nie ostatecznym sędzią estetyki — brak
uniwersalnego progu, kalibruj na materiałach zaakceptowanych wcześniej przez klienta.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `sd-cpp`/`comfyui` | źródło wariantów do oceny; wybór najlepszej generacji z serii (przepisy 12–13) |
| `ffmpeg` | klatki z wideo (`-vf select`) do oceny jakości pojedynczych ujęć |
| `rawtherapee`/`gimp` | obraz po różnych profilach/retuszu → ocena, który wariant lepszy |
| `magick` | nałożenie mapy saliency na oryginał, przygotowanie/konwersja obrazu (RGB dla HPS) |
| `logo3d`/`blender` | render CI → kontrola estetyki i dostępności (daltonizm, kontrast) |
| decyzja agenta | wynik liczbowy jako kryterium wyboru albo bramka jakości przed dostawą |

`bramka` nie dotyczy tego środowiska (to ocena grafiki, nie kod), choć skrypty oceniające to kod Pythona.

## 7. Wydajność

- Metryki tanie (NIQE ~8 s, BRISQUE) vs ciężkie sieci (MUSIQ ~17 s, CLIP-IQA ~23 s, laion_aes ~27 s) —
  pierwszy przebieg dominowany pobraniem wag (do 890 MB) i ładowaniem modelu; kolejne szybsze (cache).
- Zestaw ImageReward+HPS+LAION: ~2 min i ~**12 GB RAM** za całość — uruchamiaj świadomie, `free -g` przed startem.
- Do serii wielu wariantów: odsiej tanio (NIQE/BRISQUE), a ciężką metrykę (MUSIQ/laion_aes) uruchom tylko
  na finalistach — nie licz laion_aes dla każdego z kilkudziesięciu wariantów.
- torch CPU: brak akceleracji GPU; przy dużych wsadach planuj czas liniowo z liczbą obrazów × koszt metryki.
- Ładowanie modelu dominuje czas pojedynczej oceny — dlatego wsad (jedna metryka, wiele obrazów w pętli)
  jest wielokrotnie tańszy niż osobne uruchomienia. Trzymaj proces przy życiu i przetwarzaj listę plików.
- UNISAL (saliency) przetwarza cały katalog `images/` w jednym wywołaniu `run.py` — to najefektywniejszy
  tryb dla wielu plansz naraz, zamiast uruchamiać go per obraz.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd `cuda`/cichy zły wynik | brak jawnego `device='cpu'` | `pyiqa.create_metric(..., device='cpu')` zawsze |
| `torch._C._LinAlgError` (NIQE/BRISQUE) | obraz zdegenerowany (płaski gradient, syntetyk) | licz na realnym obrazie (przepis 1) |
| HPSv2 `expected … 3 channels` | PNG z alfą (4 kanały) | `Image.open(p).convert("RGB")` (przepis 8) |
| próba pobrania mimo braku sieci | domyślne szukanie w `~/.cache` (zamknięty) | jawne ścieżki wag + `HF_HUB_OFFLINE=1` (przepisy 7–8, 14) |
| CLIP daje fałszywe dopasowanie | polski prompt albo silna korekta koloru | prompt po angielsku; wynik orientacyjny, sprawdź wzrokowo (przepis 6) |
| pierwszy wynik bardzo długo | pobranie wag (do 890 MB) | zaplanuj w budżecie; kolejne z cache |
| brak RAM | ciężki zestaw (12 GB) | jeden zestaw naraz; `free -g`; odsiej tanimi metrykami |
| UNISAL nie znajduje obrazów | zła struktura katalogu | obrazy w `KATALOG/images`, wynik w `KATALOG/saliency` (przepis 9) |

## 9. Checklista

- [ ] `device='cpu'` przy każdej metryce pyiqa; prompty CLIP/ImageReward/HPS zawsze po angielsku.
- [ ] Ciężkie modele: jawne ścieżki wag + `HF_HUB_OFFLINE=1`; `free -g` przed zestawem (do 12 GB).
- [ ] HPSv2: obraz `convert("RGB")` (alfa psuje wejście).
- [ ] Seria wariantów: odsiej tanio (NIQE/BRISQUE), ciężką metrykę tylko na finalistach.
- [ ] Finalna decyzja: ≥2 metryki różnego typu + wzrokowa akceptacja przy rozbieżności.
- [ ] Dostępność: symulacja daltonizmu + kontrast dla plansz tekstowych/wykresów.
- [ ] Saliency: obrazy w `images/`, mapy w `saliency/`; nałóż mapę na oryginał do oceny.
- [ ] Wsad wielu obrazów: wczytaj metrykę raz, iteruj w pętli (nie `python-ocena` per plik).
- [ ] Obrazy i wyniki w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Metryki tanie (15 min).** Przepisy 1–2: NIQE, BRISQUE; kierunek skali, pułapka zdegenerowanego obrazu.
2. **Metryki-sieci.** Przepisy 3–5: MUSIQ, CLIP-IQA, laion_aes; koszt pobrania i kiedy je uruchamiać.
3. **Zgodność z opisem.** Przepisy 6–8, 14: CLIP, ImageReward, HPSv2 (offline, RGB, angielski prompt).
4. **Dostępność i kolor.** Przepisy 10–11, 15: daltonizm, kontrast, colour-science (ΔE, przestrzenie barw).
5. **Uwaga widza.** Przepis 9: saliency UNISAL — czy wzrok trafia w nagłówek/CTA.
6. **Decyzja.** Przepisy 12–13, 16, sekcja 6: wybór z serii, łączenie metryk, bramka jakości, integracja z `sd-cpp`/`comfyui`/`ffmpeg`.

## 11. Licencja

Środowisko łączy pakiety o różnych licencjach: pyiqa (MIT/Apache), ImageReward (Apache-2.0), HPSv2
(Apache-2.0), CLIP (MIT), daltonlens (MIT/BSD), colour-science (BSD-3-Clause), UNISAL (badawcza — sprawdź
kartę repozytorium przed użyciem komercyjnym). Same **wyniki oceny** (liczby, mapy saliency, symulacje) są Twoje;
przed użyciem komercyjnym modelu (zwłaszcza UNISAL) zweryfikuj jego licencję. Modele oceniają, nie generują
treści, więc nie dotyczą ich ograniczenia licencji generatywnych.
