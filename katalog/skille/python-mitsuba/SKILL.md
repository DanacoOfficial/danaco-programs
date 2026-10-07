---
name: python-mitsuba
description: Mitsuba 3.9.1 (Python, wariant llvm_ad_rgb na CPU) — fizycznie poprawny render produktu ze szkła, metalu i tworzyw sztucznych, scena jako słownik Pythona (mi.load_dict) albo plik XML (mi.load_file). Sięgaj po ten skill do packshotów materiałowych (szkło/dielektryk, metal/roughconductor, plastik/roughplastic) sterowanych w pełni z kodu — nie do scen z gotowej biblioteki modeli/animacji (od tego jest `blender`) i nie gdy wystarczy prostszy render 2D/wektorowy.
---

# python-mitsuba — fizyczny render produktu (Mitsuba 3, CPU)

# python-mitsuba — fizyczny render materiałów (Mitsuba 3, CPU)

## 1. Kiedy Mitsuba, a kiedy coś innego

| Zadanie | Wybór |
|---|---|
| wierny materiał: szkło (załamanie, kaustyki), metale wg danych spektralnych, plastik/lakier — scena z kodu | **python-mitsuba** |
| seria wariantów koloru/materiału tego samego ujęcia | **python-mitsuba** + `mi.traverse` |
| packshot z modelem klienta, tło z łukiem, rigi światła | `blender-produkt` (Cycles) |
| wiele ujęć/dane syntetyczne | `blenderproc` |
| szybki podgląd modelu | `f3d` |

Mitsuba 3.9.1, wariant **`llvm_ad_rgb`** (JIT LLVM, wielowątkowy, CPU). Warianty `cuda_*` są
wkompilowane, ale serwer nie ma GPU (`ImportError … CUDA backend hasn't been initialized`).
`scalar_rgb` — jednowątkowy, do debugowania (2,5× wolniej). Dostępne też `llvm_ad_spectral`
(dyspersja w szkle, metale spektralne) i warianty polaryzacyjne.

## 2. Uruchamianie

`/danaco/programy/bin/python-mitsuba` = Python 3.12 z `mitsuba`, `drjit`, `numpy`, `pillow`.
```bash
python-mitsuba -c "import mitsuba as mi; mi.set_variant('llvm_ad_rgb')"          # test środowiska
python-mitsuba /danaco/programy/3d/mitsuba/program/przyklad-produkt.py llvm_ad_rgb wynik.png   # scena z rejestru (0,9 s)
R=/danaco/programy/katalog/skille/python-mitsuba/references
nice -n 19 python-mitsuba $R/produkt.py plastik:#E30613:0.05 kula.png --spp 256    # próba materiału (sekcja 4)
```
- `mi.set_variant(...)` przed jakimkolwiek `load_dict`/`load_file`.
- Ciężki proces na współdzielonym serwerze: `nice -n 19 ionice -c3 timeout 600`, `dr.set_thread_count(8)`
  (domyślnie 32 wątki = cały serwer). Czas skaluje się prawie liniowo z wątkami: 1 wątek 41,2 s,
  16 — 3,6 s, 32 — 2,7 s (960×640, 512 spp).
- Czas ≈ liniowy w spp i liczbie pikseli: zmierz przy 16–64 spp i przeskaluj.

## 3. Wiedza materiałowa i oświetleniowa (zmierzone 02.10.2026)

### Kolor marki: wartości RGB są LINIOWE
W `llvm_ad_rgb` `{"type":"rgb","value":[r,g,b]}` to **liniowe** RGB. Podanie wprost wartości sRGB
(np. 227/255, 6/255, 19/255 dla #E30613) daje kolor jaśniejszy i różowy. Test: płaszczyzna
`diffuse` w stałym, białym otoczeniu (powinna oddać dokładnie swój kolor):

| Podane `reflectance` | Kolor w PNG |
|---|---|
| sRGB wprost (0,890, 0,024, 0,075) | **#EF294C** (różowa) |
| przeliczone na liniowe (0,768, 0,002, 0,007) | **#DF0612** ≈ #E30613 |

Przeliczenie: `c/12.92` dla c ≤ 0,04045, inaczej `((c+0.055)/1.055)**2.4` (`produkt.py` robi to sam).

### Oświetlenie: HDRI zamiast punktów
Materiały połyskliwe (metal, szkło, lakier) pokazują to, co odbijają. Emiter `envmap` z mapą HDRI daje
realistyczne odbicia jednym wierszem:
`"env": {"type": "envmap", "filename": "…/brown_photostudio_02_2k.hdr", "scale": 1.0}` —
997 map Poly Haven 2K (CC0): `/danaco/programy/zasoby/media/blender/polyhaven-hdri-pelne/` (studyjne:
`*photostudio*`, `*studio*`). Obrót mapy: `"to_world": mi.ScalarTransform4f().rotate([0,1,0], kąt)`.
`.exr` też działa w Mitsubie (inaczej niż w f3d).

### Szkło: `max_depth` decyduje, czy w ogóle widać szkło
Kula `dielectric` (IOR 1,5), HDRI, 400×300, 128 spp — średnia jasność kuli:

| `max_depth` | Jasność kuli | Wygląd |
|---|---|---|
| 3 | 0,159 | górna połowa czarna (promień nie zdążył wyjść) |
| 4 | 0,416 | poprawnie dla pełnej kuli (2 granice) |
| 6, 8, 16 | 0,424 | bez zmian; czas ten sam (~0,5 s) |

Butelka, szklanka (ścianka = 4 granice na przejście) i obiekty za szkłem potrzebują więcej:
**`max_depth` 12–16 dla szkła** (koszt pomijalny, ścieżki i tak giną), 8 dla metalu/plastiku.
IOR: szkło 1,5; woda 1,33; akryl 1,49; diament 2,42. Cienka szyba bez przesunięcia obrazu — `thindielectric`; kolorowe szkło —
`specular_transmittance` (liniowy kolor) albo ośrodek pochłaniający; butelka z płynem — osobne
powierzchnie szkło→płyn z IOR względnym.

### Szum: szkło na podłodze wymaga dużo próbek, odszumiacza nie ma
Ta sama scena, odniesienie 2048 spp, SSIMULACRA2:

| spp | Czas (8 wątków) | SSIMULACRA2 |
|---|---|---|
| 16 | 0,1 s | −4,9 |
| 64 | 0,2 s | 34,4 |
| 256 | 0,6 s | 62,7 |
| 1024 | 2,4 s | 78,1 |

Kaustyki (światło skupione przez szkło na podłodze) to najgłośniejszy element — **szkło: ≥ 1024 spp**
(druk ≥ 2048 z podziałem na przebiegi, 6D); metal/plastik bez kaustyk: 256–512. **Odszumiacz
OptiX nie działa** (`OptixDenoiser is only available in CUDA mode!`), innego odszumiacza na serwerze
nie ma — jedyna droga to więcej próbek albo render 2× i pomniejszenie. Trik: kaustyki na podłodze
można ograniczyć, dając podłodze materiał bez połysku i dalsze źródło światła.

### Metale i plastiki — parametry
- `roughconductor` z `material`: `Au`, `Ag`, `Cu`, `Al`, `Cr` (i inne z tabel spektralnych) — kolor
  metalu z danych fizycznych, nie z RGB (sprawdzone 02.10.2026: złoto, miedź, aluminium różnią się
  barwą odbić poprawnie). Własny kolor metalu: `material: "none"` + `specular_reflectance` (liniowe!).
- `alpha` (chropowatość, GGX): 0,01–0,05 polerowany/chrom; 0,1–0,2 szczotkowany/satyna; 0,3–0,5 mat.
- `roughplastic` (`diffuse_reflectance` + `alpha`): 0,02 = lakier fortepianowy (ostre odbicia okien
  HDRI), 0,15 = satyna, 0,4 = plastik matowy — porównanie wizualne w próbach 02.10.2026 zgodne.
- Tkaniny, skóra, papier: `diffuse` (+ mapa normalnych) — Mitsuba nie ma gotowego modelu tkaniny.

### Wynik do dalszej pracy
`hdrfilm` daje liniowy obraz HDR: `write_bitmap("x.exr", img)` zachowuje zakres (do korekty, kompozycji),
`.png` — sRGB 8-bit z przycięciem jasnych miejsc (prześwietlenia odblasków). Do kompozycji z tłem
zapisuj EXR, do podglądu PNG.

## 4. Szybka próba materiału — `references/produkt.py`

```bash
R=/danaco/programy/katalog/skille/python-mitsuba/references
nice -n 19 python-mitsuba $R/produkt.py szklo szklo.png --spp 1024
nice -n 19 python-mitsuba $R/produkt.py metal:Au:0.15 zloto.png
nice -n 19 python-mitsuba $R/produkt.py plastik:#E30613:0.05 lakier.png
nice -n 19 python-mitsuba $R/produkt.py mat:#7C5CFF:0 mat.png --obj model.obj     # własny model OBJ
```
Kula (albo model OBJ) na szarej podłodze, HDRI studyjne, `max_depth` 12, 8 wątków; kolory hex
przeliczane na liniowe. Sprawdzone 02.10.2026: 400×300, 64 spp — 0,3 s. Do serii wariantów użyj
`mi.traverse` (niżej) zamiast wielokrotnego ładowania sceny.

## 5. Przegląd API istotnych w praktyce

| Wywołanie | Znaczenie |
|---|---|
| `mi.set_variant('llvm_ad_rgb')` | wybór backendu obliczeniowego — **musi** być pierwsze |
| `mi.variants()` | lista wszystkich wkompilowanych wariantów (przetestowane: zwraca 13 pozycji, w tym `cuda_*` mimo braku GPU) |
| `mi.load_dict({...})` | scena ze słownika Pythona — pełna kontrola programistyczna |
| `mi.load_file('scena.xml')` | scena z pliku XML w formacie Mitsuby |
| `mi.render(scene)` | render — **zwraca leniwy tensor, patrz 6A** |
| `mi.util.write_bitmap(sciezka, img)` | zapis do pliku (format wg rozszerzenia: `.png`, `.exr`, ...) — **zapis na dysk jest asynchroniczny, patrz 6B** |
| `mi.traverse(scene)` | słownik-jak-obiekt z parametrami sceny do odczytu/edycji bez przeładowania |
| `drjit.set_thread_count(n)` / `drjit.thread_count()` | sterowanie pulą wątków JIT — **duży wpływ na czas, patrz 6C** |
| `drjit.eval(x)` / `np.array(img)` | wymuszenie pełnej ewaluacji leniwego tensora |

Typy geometrii BSDF użyte w przykładach: `dielectric` (szkło), `roughconductor` (metal
szczotkowany, `alpha` = chropowatość), `roughplastic` (plastik/lakier), `diffuse` (matowa
powierzchnia referencyjna). Typ integratora użyty we wszystkich testach: `path` (path tracing,
`max_depth` = liczba odbić).

## 6. Pułapki techniczne (sprawdzone 01.10.2026)

**A. Pułapka krytyczna — `mi.render()` jest LENIWY, sam pomiar czasu wokół niego kłamie**
```python
t = time.time()
img = mi.render(scene)          # <- stoper zatrzymany TUTAJ jest zwodniczy
dt = time.time() - t
arr = np.array(img)             # <- prawdziwe obliczenia dzieją sie DOPIERO TUTAJ
```
Wynik próby — dowód w jednym, wewnętrznie spójnym pomiarze: stoper zatrzymany **zaraz po**
`mi.render()`, przed jakimkolwiek odczytem danych, dał **0,16–0,17 s w kółko, niezależnie od
ustawień** — `spp=16`, `spp=128` i `spp=512` (960×640) po **tyle samo** (16→512 to 32× więcej
próbek), a nawet zmiana rozdzielczości 960×640 → 1920×1280 (4× więcej pikseli) też nie ruszyła
czasu. **To samo w sobie jest niemożliwe dla prawdziwych obliczeń** — 32× więcej pracy nie może
kosztować tyle samo czasu — i jednoznacznie dowodzi, że `mi.render()` zwraca leniwy tensor
`drjit`, którego zawartość nie jest jeszcze policzona w momencie zwrotu. Dla porównania, scena tej
samej klasy (spp=512, 960×640, `llvm_ad_rgb`) zmierzona **poprawnie** w osobnym uruchomieniu — ze
stoperem zatrzymanym **po** wymuszeniu ewaluacji przez `np.array(img).mean()` w tej samej mierzonej
sekcji — dała **2,616 s**, rząd wielkości więcej niż myląca liczba powyżej.

**Wniosek praktyczny**: każdy pomiar czasu renderu Mitsuby musi wymusić ewaluację **wewnątrz**
mierzonego bloku — przez `np.array(img)`, `img.numpy()`, `dr.eval(img)` albo (najprościej, tak jak w
oryginalnym `przyklad-produkt.py`) przez wywołanie `mi.util.write_bitmap(...)` **przed**
zatrzymaniem stopera. Pomiar samego `mi.render()` bez wymuszenia jest **bezwartościowy** i może
zaniżyć rzeczywisty czas nawet o rząd wielkości.

**B. Zapis pliku przez `write_bitmap` jest asynchroniczny**
```python
mi.util.write_bitmap("wynik.png", img)
print(os.path.exists("wynik.png"))   # sprawdzone 6 ms po wywolaniu
```
Wynik próby: **6 ms po wywołaniu `write_bitmap` plik jeszcze NIE ISTNIEJE na dysku**
(`os.path.exists` zwraca `False`); dopiero **po ok. 1 sekundzie** plik jest kompletny (152 809 B,
stabilny rozmiar). Zapis do pliku jest realizowany w tle (wątek/kolejka zapisu Mitsuby), nie
synchronicznie w linii wywołania. **Wniosek praktyczny**: jeśli kolejny krok skryptu/potoku
(np. `magick`, `exiftool`, upload) ma natychmiast przetworzyć plik zapisany przez `write_bitmap`,
**nie polegaj na tym w tym samym procesie Pythona bez opóźnienia** — najbezpieczniej zakończ proces
Pythona całkowicie (zakończenie procesu wymusza pełny zrzut na dysk) i dopiero potem, z osobnego
kroku powłoki, operuj na pliku; w skrypcie jednorazowym wystarczy krótkie `time.sleep(1)` po
ostatnim `write_bitmap` przed odczytem rozmiaru/zawartości pliku.

**C. Sterowanie liczbą wątków (`drjit.set_thread_count`) — ogromny, realny wpływ na czas**
```python
import drjit as dr
print(dr.thread_count())   # domyslna wartosc na serwerze
dr.set_thread_count(1)
# ... mi.render(scene) tej samej sceny (spp=512, 960x640) ...
dr.set_thread_count(32)
# ... mi.render(scene) ponownie ...
```
Wynik próby — ta sama scena (spp=512, 960×640, `llvm_ad_rgb`), zmienna tylko liczba wątków:

| Wątki | Czas |
|---|---|
| 1 | 41,222 s |
| 16 | 3,579 s |
| 32 (domyślnie na ns341156) | 2,689 s |

**Przyspieszenie ok. 15× między 1 a 32 wątkami** — w jaskrawym kontraście do modelu językowego
`bielik` (skill osobny), gdzie liczba wątków **prawie nie miała znaczenia** (generacja
autoregresywna jest ograniczona pamięcią, nie mocą obliczeniową). Rendering Mitsuby jest
**obliczeniowo związany** — nigdy nie zmniejszaj `drjit.set_thread_count()` na tym serwerze, chyba że
celowo chcesz oddać rdzenie innemu, równoległemu zadaniu kosztem czasu renderu.

**D. Awaria przy bardzo wysokim spp — `RuntimeError: samples_per_wavefront` — i działające obejście**
```python
scene = make_scene(spp=8192, w=1920, h=1280)
img = mi.render(scene)   # RuntimeError
```
Wynik próby: **potwierdzone dwukrotnie** (dwa niezależne uruchomienia) —
`RuntimeError: drjit.custom(...): error while performing a custom differentiable operation`, z
poprzedzającym ostrzeżeniem `[Sampler] sample_count should be a multiple of samples_per_wavefront!`.
Przy bardzo dużej liczbie próbek Mitsuba automatycznie dzieli zadanie na kilka mniejszych przebiegów
(widoczne ostrzeżenie `WARN [SamplingIntegrator] ... splitting into N passes`), ale przy pewnych
kombinacjach spp/rozdzielczości ten mechanizm sam się wywraca. **Działające obejście, potwierdzone w
tej sesji**: ręcznie podziel na kilka mniejszych renderów o „bezpiecznym" spp i uśrednij tablice
numpy:
```python
acc = None
for i in range(4):
    img = np.array(mi.render(make_scene(spp=2048, w=960, h=640)))
    acc = img if acc is None else acc + img
acc /= 4
```
Wynik: 4× spp=2048 (960×640) zamiast 1× spp=8192 (1920×1280) — zakończone poprawnie w **47,9 s**,
bez błędu. Jeśli potrzebujesz naprawdę wysokiego spp przy dużej rozdzielczości, dziel ręcznie i
uśredniaj, nie licz na automatyczny multi-pass przy skrajnych wartościach.

**E. Introspekcja i edycja parametrów sceny bez przeładowania (`mi.traverse`)**
```python
params = mi.traverse(scene)
print(len(params.keys()))                              # ile parametrow ma scena
k = 'obj.bsdf.specular_reflectance.value'
params[k] = mi.Color3f(0.1, 0.9, 0.2)
params.update()
img2 = mi.render(scene)                                 # renderuje ze zmienionym kolorem
```
Wynik próby: scena z kulą, podłogą i dwoma światłami ma **38 parametrów** dostępnych przez `traverse()` (m.in.
`sensor.film.size`, `sensor.near_clip`, kolory i szorstkości materiałów); zmiana koloru materiału
`obj` (z `[0.49, 0.36, 1.0]` na zielony) i ponowny render bez przebudowy całej sceny zakończona
poprawnie (`0,16 s`, nowa średnia jasność obrazu). **Wniosek praktyczny**: do iteracji nad wariantami
tego samego ujęcia (np. seria packshotów w różnych kolorach) `mi.traverse()` + `params.update()` jest
szybszym i czystszym wzorcem niż budowanie całej sceny od nowa przy każdej zmianie.

**Błędy wejścia** są natychmiastowe i jednoznaczne: brak pliku XML →
`RuntimeError: … file does not exist!`; zła nazwa wariantu → `ImportError: Requested an unsupported
variant … The following variants are available: …`.

**Scena z XML** (`mi.load_file("scena.xml")`) — ten sam model co słownik; przydatne, gdy scena pochodzi
z eksportu (np. dodatek Mitsuba dla Blendera). Ścieżki do tekstur/modeli w XML względem pliku XML.

## 7. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuch packshotu produktowego**: opis materiału/koloru klienta → scena `mi.load_dict` (wzorzec: `references/produkt.py`) → render serii wariantów kolorystycznych przez `mi.traverse()`
(6E, bez przeładowania geometrii) → `magick`/`oxipng` (końcowa optymalizacja PNG) →
`ocena-estetyki`/`ssimulacra2` (skill `jakosc-obrazu-metryki`; szkło: SSIMULACRA2 ≥ 75 względem renderu 4× więcej próbek).

**Łańcuch z rozdzielczością docelową**: mały render testowy (16–64 spp — czas skaluje się liniowo) → decyzja o docelowym spp/rozdzielczości na podstawie zmierzonego skalowania →
pełny render przez `nice`/`timeout` z odpowiednio dobranym limitem czasu.

**Weryfikacja wyniku bez GUI**:
- `file wynik.png` — potwierdzenie rozdzielczości i głębi bitowej (np. „PNG image data, 960 x 640, 8-bit/color RGB”).
- `python-mitsuba -c "import numpy as np, mitsuba as mi; mi.set_variant('llvm_ad_rgb'); ..."` —
  szybki odczyt średniej jasności/zakresu wartości (`arr.mean()`, `arr.min()/arr.max()`) jako
  sanity check przed przekazaniem dalej (np. wykrycie całkowicie czarnej/białej klatki po błędzie w
  scenie).
- Zawsze poczekaj na pełne zakończenie procesu Pythona (albo `time.sleep`, 6B) przed
  odczytem/przesłaniem pliku wynikowego dalej w tym samym skrypcie.

## 8. Licencja

**Mitsuba 3** i **Dr.Jit** (silnik JIT pod spodem): licencja **BSD 3-Clause** (Wenzel Jakob/EPFL),
potwierdzona wprost z pliku `LICENSE` w obu pakietach — pozwala na dowolne użycie, w tym komercyjne,
modyfikację i redystrybucję, pod warunkiem zachowania noty copyright i bez używania nazwy autora do
promocji pochodnych produktów bez zgody. Brak ograniczeń na komercyjne wykorzystanie renderów
wygenerowanych tym narzędziem.
