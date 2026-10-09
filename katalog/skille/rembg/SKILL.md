---
name: rembg
description: Usuwa tło ze zdjęcia lokalnym modelem segmentacji (rembg, silnik ONNX Runtime na CPU) — bez internetu, bez usług zewnętrznych (Remove.bg itp.), z ośmioma modelami już pobranymi na serwer (bria-rmbg — domyślny nakładki bez -m, birefnet-general, birefnet-portrait, isnet-general-use, u2net, u2netp, silueta, u2net_human_seg). Sięgaj po ten skill przy przygotowaniu zdjęć produktowych do katalogu/sklepu, wycinaniu osoby/obiektu do kompozycji, generowaniu masek alfa do dalszej obróbki (Blender, montaż wideo) albo umieszczaniu elementu na nowym tle w materiale marketingowym.
---

# rembg — usuwanie tła ze zdjęcia (lokalny model AI)

## 1. Do czego to służy

`rembg` uruchamia model segmentacji obrazu (sieć neuronowa w formacie ONNX, wykonywana na CPU przez
`onnxruntime`) i zwraca obraz z usuniętym tłem — kanał alfa zamiast tła albo tło zastąpione wybranym
kolorem. Cały proces jest **lokalny**: modele leżą już na dysku serwera
(`/danaco-nexus/danaco-programs/modele/rembg/models/`), zero zależności od usług zewnętrznych typu Remove.bg, zero
kosztu API, zero ograniczeń liczby zdjęć.

Na tym serwerze dostępnych jest **8 modeli już pobranych** (bez dodatkowego pobierania): `bria-rmbg`
(**model domyślny** — nakładka bez `-m` wybiera go jawnie; najlepszy w porównaniu 09.10.2026, przepis 6),
`birefnet-general`, `birefnet-portrait` (portrety), `isnet-general-use` (ogólny, dokładniejszy niż u2net),
`u2net` (ogólny, szybki), `u2netp` (mniejszy/szybszy wariant u2net), `silueta` (mały, szybki),
`u2net_human_seg` (wyspecjalizowany pod ludzi). Pełna lista obsługiwanych nazw modeli jest szersza
(`birefnet-dis`, `isnet-anime`, `sam`, `u2net_cloth_seg`…), ale te spoza wymienionej ósemki
**nie są jeszcze lokalnie pobrane** — użycie ich uruchomi pobieranie przez pośrednika sieci przy
pierwszym wywołaniu.

## 2. Kiedy NIE używać i czym zastąpić

- **Precyzyjne, ręczne wycinanie z korektą włos po włosie** (np. okładka premium, zdjęcie ślubne do
  druku wielkoformatowego) → `rembg` daje bardzo dobry punkt startowy (zwłaszcza z `-a`/`-vm`, przepisy
  3 i 4), ale finalna korekta brzegów w `gimp`/`krita` bywa konieczna dla najwyższej jakości studyjnej.
- **Usuwanie tła z klatek wideo z osobą, bez green screenu** → to zadanie `rvm`
  (RobustVideoMatting) — dedykowane wideo, śledzi ruch między klatkami; `rembg` liczyłby każdą klatkę
  osobno, wolniej i bez spójności czasowej.
- **Maska obiektu śledzona przez cały film od kliknięcia na pierwszej klatce** → `sam3` — segmentacja i
  śledzenie w czasie, nie pojedyncze zdjęcie.
- **Alpha matting z gotową, ręcznie narysowaną trimapą** (dokładniejsza kontrola niż automatyczna `-a`)
  → `pymatting` bezpośrednio, gdy masz już trimapę; `rembg -a` generuje trimapę automatycznie z maski
  modelu — wygodniejsze, ale mniej kontrolowane.
- **Tło już jest jednolitym green/blue screenem** → prostsze i szybsze: `magick`/`ffmpeg` z chroma key
  (`-fuzz` + `-transparent`, albo filtr `colorkey`) — nie potrzeba modelu AI do jednolitego koloru.

## 3. Uruchamianie na serwerze Nexusa

### 3.1 Polecenie i wersja

W PATH jako `/danaco-nexus/danaco-programs/bin/rembg` (opakowanie środowiska `srodowiska/rembg`). Polecenie **nie ma**
prostego `--version` wypisującego numer w jednej linii poza standardowym `--version` Clicka — sprawdzone
działa (`rembg --version` zwraca numer pakietu PyPI `rembg`). Uwaga: każde wywołanie wypisuje na stderr
ostrzeżenie `onnxruntime: Failed to persist telemetry device ID; using an in-memory identifier` —
**nieszkodliwe** (brak zapisu telemetrii ONNX Runtime, zgodnie z piaskownicą bez trwałego zapisu poza
katalogiem roboczym) — czasem tworzy przy okazji mały plik `:memory:.ses` w katalogu roboczym; usuń go
przy sprzątaniu, nic nie zawiera poza pustym śladem sesji.

### 3.2 Modele: lokalizacja katalogów

Modele leżą pod `/danaco-nexus/danaco-programs/modele/rembg/models/<nazwa>/<nazwa>.onnx` — katalog `modele/` jest
osobny od katalogu samego programu, zgodnie z ogólną zasadą serwera: `/danaco-nexus/danaco-programs/modele/…`
trzyma wagi modeli niezależnie od tego, gdzie leży program, który z nich korzysta. Środowisko Python
programu: `/danaco-nexus/danaco-programs/obraz/rembg/srodowisko`.

### 3.3 Tryb pracy

Bez okna, **CPU only** (ONNX Runtime bez GPU na tym serwerze). Modele małe/średnie (u2net: dziesiątki MB)
liczą się w pojedyncze sekundy na obrazie 500×500 (sekcja 5); modele wysokiej jakości (birefnet)
są zauważalnie cięższe (przepis 6) — dla wsadu wielu zdjęć rozważ `nice -n 19 ionice -c3` i jeden proces
naraz, zgodnie z zasadami serwera produkcyjnego dla obciążających zadań.

## 4. Przegląd opcji istotnych w praktyce

- `rembg i <wejście> <wyjście>` — pojedynczy plik. `rembg p <katalog_wejście> <katalog_wyjście>` — cały
  katalog wsadowo (z paskiem postępu). `rembg b` — strumień bajtów (stdin/stdout, do potoków).
  `rembg s` — serwer HTTP (dla wielokrotnych żądań bez ponownego ładowania modelu za każdym razem —
  warte rozważenia przy dużej liczbie zdjęć, bo ładowanie modelu to główny koszt czasowy pojedynczego
  wywołania CLI).
- `-m, --model <nazwa>` — wybór modelu (domyślnie `bria-rmbg`). Podawaj jeden z ośmiu już pobranych
  modeli (sekcja 1), chyba że świadomie akceptujesz koszt pobrania nowego.
- `-a, --alpha-matting` — dopracowuje brzegi (włosy, futro, rozmyte krawędzie) metodą alpha matting z
  automatycznie wygenerowaną trimapą; wolniejsze, wyraźnie lepsze brzegi na trudnych obiektach.
- `-af`/`-ab`/`-ae` — progi trimapy dla `-a` (pierwszy plan/tło/rozmycie krawędzi) — dostrajaj przy
  nietypowym kontraście obiekt/tło.
- `-vm, --vitmatte` — alternatywne, nowsze dopracowanie krawędzi (ViTMatte) — jeszcze więcej detalu niż
  `-a`, kosztem czasu.
- `-om, --only-mask` — zwraca **samą maskę** w skali szarości zamiast pełnego obrazu z wyciętym tłem —
  przydatne, gdy maska ma trafić do dalszej obróbki (kompozycja w Blenderze/After Effects-podobnym
  narzędziu, warstwa w GIMP) zamiast gotowego PNG z alfa.
- `-ppm, --post-process-mask` — dodatkowe wygładzenie/domknięcie dziur w masce.
- `-dc, --decontaminate` — usuwa „obwódkę” koloru starego tła widoczną na miękkich krawędziach po
  wycięciu (typowy artefakt przy jasnym tle i ciemnym obiekcie lub odwrotnie).
- `-bgc, --bgcolor R G B A` — zamiast przezroczystości wstawia jednolite tło o podanym kolorze (przepis
  5) — gotowe od razu pod katalog produktowy z tłem marki, bez osobnego kroku kompozycji.

## 5. Przepisy krok po kroku (przetestowane na tym serwerze)

Katalog prób: `.../skille/rembg/proby/` (`produkt.png` — syntetyczny kształt 500×500 na jasnym tle, jako
zastępstwo prawdziwego zdjęcia produktowego dla celów pomiaru czasu i weryfikacji mechanizmu).

### Przepis 1 — model ogólny, szybki (`u2net`)

```bash
rembg i -m u2net produkt.png wynik_u2net.png
```
Wynik: PNG 500×500 z kanałem alfa (8-bit sRGB, 18 376 B — większy niż wejście 8 925 B, bo doszedł kanał
przezroczystości + mniej efektywna kompresja PNG na nieregularnym kształcie). Czas: **`real 0m1.940s`**
(`user 0m9.506s` — model korzysta z wielu wątków CPU naraz, stąd user > real).

### Przepis 2 — model nowszej generacji, dokładniejszy (`isnet-general-use`)

```bash
rembg i -m isnet-general-use produkt.png wynik_isnet.png
```
Czas: `real 0m2.310s` — nieznacznie wolniejszy niż `u2net`, ale zwykle wyraźnie dokładniejszy na
prawdziwych zdjęciach (drobne detale, cienkie elementy) — **dobry szybki wybór** dla materiałów
produktowych Danaco, gdy `u2net` zostawia widoczne niedociągnięcia na krawędziach.

### Przepis 3 — dopracowanie krawędzi (alpha matting)

```bash
rembg i -m u2net -a produkt.png wynik_matting.png
```
Czas: `real 0m2.309s` (ok. 19% wolniej niż bez `-a` na tym samym modelu). Włącz przy obiektach z
niejednoznacznymi krawędziami (włosy, futro, tkanina z frędzlami, rozmycie ruchu) — na twardych,
geometrycznych krawędziach (jak nasza próbka syntetyczna) różnica jest niewielka, ale na prawdziwym
zdjęciu produktowym z miękką krawędzią bywa decydująca dla jakości „studyjnej”.

### Przepis 4 — sama maska (do dalszej kompozycji)

```bash
rembg i -m u2net -om produkt.png maska.png
```
Wynik: `maska.png` — **8-bit Grayscale** (nie RGBA) — biały = pierwszy plan, czarny = tło, odcienie szarości
na krawędziach. Format gotowy do wczytania jako maska warstwy w GIMP/Kricie/Blenderze albo jako `alpha`
w potoku kompozycji wideo, zamiast gotowego wyciętego obrazu.

### Przepis 5 — zamiana tła na kolor marki zamiast przezroczystości

```bash
rembg i -m u2net -bgc 124 58 237 255 produkt.png wynik_tlo_iris.png
```
`124 58 237` = `#7c3aed` (akcent Iris marki C3 „Przestrzeń”), `255` = pełna nieprzezroczystość. Wynik:
gotowy PNG z jednolitym tłem marki bez osobnego kroku kompozycji w edytorze grafiki — przydatne przy
masowym przygotowaniu miniatur/kafli produktowych w spójnym stylu.

### Przepis 6 — wybór modelu: domyślny `bria-rmbg`, szybki `isnet-general-use`

Porównanie 09.10.2026 (`/danaco-server/danaco-projects/e-kancelaria-app/przekazanie-2026-10-08/rembg-porownanie/`):
16 prawdziwych zdjęć 1024 px (produkty, włosy, zwierzęta, szkło, rower, dokumenty) oceniono wizualnie
na arkuszach, 8 kompozycji z wzorcową alfą (obiekty `fluent-emoji-3d` na teksturach) — IoU i MAE:

| Model | śr. IoU (8 kompozycji) | min IoU | śr. MAE | mediana czasu na zdjęcie | Zdjęcia prawdziwe |
|---|---:|---:|---:|---:|---|
| `bria-rmbg` | 0,988 | 0,969 | 0,0018 | 16,2 s | najmniej błędów: tukan z gałęzią, cały kot, cały naszyjnik; błąd: obrus pod butelką |
| `birefnet-general` | 0,993 | 0,984 | 0,0013 | 20,3 s | rozbity tukan, ucięta łapa kota, część naszyjnika |
| `birefnet-portrait` | 0,990 | 0,973 | 0,0015 | 16,7 s | gubi rower i kieliszki, zostawia tło (koc, obrus) |
| `isnet-general-use` | 0,990 | 0,977 | 0,0017 | 1,1 s | gubi aparat na liściach, prześwitujące włosy i kartki |
| `u2net` / `u2netp` / `silueta` | 0,962–0,964 | 0,917–0,937 | 0,0044–0,0054 | 0,2–0,8 s | gubią kartki, twarz w zbliżeniu, części obiektów |
| `u2net_human_seg` | 0,504 | 0,000 | 0,0597 | 0,4 s | tylko ludzie |

Wnioski: na kompozycjach cztery najlepsze modele różnią się o mniej niż 0,006 IoU (wyniki wizualnie
nie do odróżnienia), na prawdziwych zdjęciach najmniej błędów daje `bria-rmbg` — dlatego jest domyślny
w nakładce (`rembg i` bez `-m`; czasy przy równoległym renderze innego procesu). `isnet-general-use`
jest ok. 15× szybszy i dobry na prostych zdjęciach produktowych. Przy złym wyniku rembg spróbuj
`transparent-background` (osobny program), zanim sięgniesz po ręczną maskę (`sam3`).

```bash
rembg i produkt.png wynik.png                              # bria-rmbg (ok. 17 s, ok. 9,4 GB)
rembg i -m isnet-general-use produkt.png wynik_szybki.png  # szybki podgląd (ok. 1 s)
```

### Przepis 7 — przetwarzanie wsadowe całego katalogu

```bash
mkdir -p wejscie wyjscie
rembg p -m u2net wejscie wyjscie
```
Wynik (2 pliki testowe): pasek postępu `100%|██████████| 2/2`, `real 0m2.172s` łącznie dla obu obrazów —
tańsze na plik niż dwa osobne wywołania `rembg i` (model ładuje się raz na cały przebieg polecenia `p`,
nie za każdym plikiem z osobna). **Preferuj `rembg p` nad pętlą powłoki wywołującą `rembg i` w kółko**
przy więcej niż kilku plikach — realna oszczędność czasu ładowania modelu.

### Przepis 8 — API Pythona (`python-rembg`): sesja raz, porównanie modeli (sprawdzone 01.10.2026)

```python
import time
from PIL import Image
from rembg import remove, new_session
we = Image.open("kubek.png")                                   # zdjęcie produktowe 512×512
for model in ("u2net", "isnet-general-use", "birefnet-general"):
    s = new_session(model)                                      # model z U2NET_HOME, bez pobierania
    out = remove(we, session=s)                                 # PIL.Image RGBA
    out.save(f"kubek_{model}.png")
```
```bash
nice -n 19 python-rembg api.py
```
| Model | Wczytanie sesji | 1. obraz | Kolejny obraz | Uwagi |
|---|---|---|---|---|
| `u2net` | 0,21 s | 0,17 s | 0,16 s | najszybszy, krawędzie zgrubne |
| `isnet-general-use` | 0,20 s | 0,52 s | 0,37 s | dobry kompromis – czysta krawędź, otwór ucha kubka przezroczysty |
| `birefnet-general` | 2,58 s | 8,87 s | – | najdokładniejszy, ok. 20× wolniejszy |

Modele na dysku (`$U2NET_HOME/models`): `bria-rmbg`, `u2net`, `u2netp`, `u2net_human_seg`, `silueta`,
`isnet-general-use`, `birefnet-general`, `birefnet-portrait`. `remove()` bez `session=` używa `bria-rmbg`. **Nazwa spoza listy**
(np. `birefnet-general-lite`) kończy się `PermissionError … Pooch could not create data` – rembg próbuje
pobrać model do katalogu tylko do odczytu. Wybieraj z listy; nowy model – decyzja właściciela.

### Przepis 9 — tło w kolorze, maski, alpha matting z API

```python
s2 = new_session("isnet-general-use")
remove(we, session=s2, bgcolor=(255, 255, 255, 255)).convert("RGB").save("kubek_biale_tlo.jpg", quality=92)
remove(we, session=s2, only_mask=True).save("maska.png")                          # skala szarości, 4,9 kB
remove(we, session=s2, only_mask=True, post_process_mask=True).save("maska_wygladzona.png")
remove(we, session=s2, alpha_matting=True, alpha_matting_foreground_threshold=240,
       alpha_matting_background_threshold=10, alpha_matting_erode_size=10).save("kubek_matting.png")   # +0,67 s
```
Wynik obejrzany (Read): kubek na niebieskim i białym tle z czystą krawędzią, ucho z przezroczystym
otworem; **cień na stole jest usuwany razem z tłem** – do sklepu dodaj cień sztucznie (przepis 10).
`post_process_mask` wygładza postrzępione krawędzie maski (morfologia), `alpha_matting` – półprzezroczyste
krawędzie (włosy, futro); przy twardych obiektach (ceramika, opakowania) nie jest potrzebny.

### Przepis 10 — zdjęcie produktu do sklepu: kadr, cień, kwadrat 1000×1000

```bash
magick kubek_isnet-general-use.png -trim +repage -resize '800x800>' \
  \( +clone -background black -shadow 40x12+0+18 \) +swap -background none -layers merge +repage \
  -background white -gravity center -extent 1000x1000 -flatten produkt_1000.jpg      # 0,08 s
```
`-trim` przycina do obiektu, `-shadow 40x12+0+18` – miękki cień 40 % pod spodem, `-extent` centruje na
kwadracie (wymagania większości platform: białe tło, obiekt ok. 80 % kadru). **Znak `>` w `-resize
'800x800>'` jest ważny** – bez niego mały wycinek (tu ok. 230 px szerokości) został powiększony do
800 px i wynik był wyraźnie rozmyty (obejrzany). Do sklepu potrzebne jest źródło w wysokiej
rozdzielczości albo powiększenie AI przed wycinaniem (`realesrgan`).

### Przepis 11 — portret: `u2net_human_seg` czy `birefnet-portrait`

```python
for m in ("u2net_human_seg", "birefnet-portrait"):
    o = remove(Image.open("astronauta.png"), session=new_session(m)); o.save(f"portret_{m}.png")
# u2net_human_seg 0.26 s, obiekt 42.6 % kadru   |   birefnet-portrait 8.7 s, obiekt 51.2 % kadru
```
Porównanie na niebieskim tle (obejrzane): `u2net_human_seg` wycina samą osobę i **odcina trzymany
przedmiot** (hełm w prawym dolnym rogu), `birefnet-portrait` zostawia osobę z hełmem i ma dokładniejsze
włosy – ale jest ok. 33× wolniejszy. Do zdjęć legitymacyjnych/awatarów (sama osoba) – `u2net_human_seg`;
do portretów z rekwizytami i trudnymi włosami – `birefnet-portrait` (albo `transparent-background`).

## 6. Jakość, wydajność, limity, pułapki

- **Polecenia `rembg` i `python-rembg`**: pierwsze to CLI (pliki, katalogi – przepisy 1–7), drugie to
  interpreter Pythona środowiska (`exec /danaco-nexus/danaco-programs/obraz/rembg/srodowisko/bin/python`) do własnych
  skryptów (przepisy 8–9). `U2NET_HOME=/danaco-nexus/danaco-programs/modele/rembg` pochodzi z `/etc/environment`
  (wszystkie konta i Nexus) – nakładki go nie ustawiają; w środowisku bez tej zmiennej rembg szukałby
  modeli w `~/.u2net` i próbował je pobrać.
- **Pomiary API (01.10.2026, 512×512)**: `u2net` 0,16 s/obraz, `isnet-general-use` 0,37 s,
  `birefnet-general` 8,9 s, alpha matting +0,67 s, kompozycja `magick` 0,08 s.

- **Wydajność**: `u2net`/`u2netp`/`isnet-general-use` — ok. 2 s na obraz 500×500 na CPU tego serwera;
  `birefnet-general` — ok. 17–22 s na 1024² (próba 02.10.2026), **6–8× więcej**. Skaluje się z rozdzielczością obrazu — na zdjęciach
  wysokiej rozdzielczości (np. 4000×3000 z aparatu) licz się z czasem rzędu dziesiątek sekund do minut
  dla cięższych modeli; rozważ wstępne skalowanie do rozsądnego rozmiaru roboczego (`magick`/`vips`)
  przed wycięciem tła, jeśli finalna rozdzielczość nie musi być maksymalna.
- **Poziom jakości studyjnej**: dla materiału marki Danaco (katalog produktowy, landing page) minimum to
  `isnet-general-use` albo `birefnet-general` z `-a`/`-vm` na finalnym materiale; `u2net`/`u2netp` zostaw do
  szybkich podglądów/iteracji roboczej — surowy wynik `u2net` bez dopracowania krawędzi bywa zauważalnie
  „poszarpany” na miękkich obiektach, poniżej poziomu obecnej marki.
- **Model domyślny** (przepis 6) — bez `-m` pracuje `bria-rmbg` (ok. 17 s na obraz 1024 px, ok. 9,4 GB
  pamięci); do szybkich podglądów podawaj `-m isnet-general-use`.
- **Pułapka ostrzeżenia telemetrii**: `onnxruntime: Failed to persist telemetry device ID` na stderr przy
  **każdym** wywołaniu — nieszkodliwe, ignoruj; nie traktuj jako oznaki błędu w automatycznym
  parsowaniu wyjścia (filtruj po kodzie wyjścia, nie po obecności komunikatów na stderr).
- **Modele spoza lokalnej ósemki** (`sam`, `isnet-anime`, `birefnet-dis`, `birefnet-hrsod`,
  `birefnet-cod`, `birefnet-massive`, `u2net_cloth_seg`, `ben_custom`, `withoutbg`, `dis_custom`,
  `birefnet-general-lite`) próbują pobrać wagi przy pierwszym użyciu — sprawdź `find
  /danaco-nexus/danaco-programs/modele/rembg/models -maxdepth 1` przed użyciem, żeby wiedzieć, czy operacja będzie
  natychmiastowa czy wymaga pobrania przez pośrednika.
- **`-a`/`-vm` nie naprawią złej segmentacji bazowej**: dopracowują **krawędzie** istniejącej maski, nie
  poprawiają błędnej decyzji modelu co jest pierwszym planem — jeśli model myli obiekt z tłem (rzadkie na
  prostych zdjęciach produktowych, częstsze na złożonych scenach), zmień model, nie tylko dodawaj `-a`.
- **Limit pamięci przy dużych wsadach**: `rembg p` trzyma model załadowany przez cały przebieg (dobre dla
  czasu, patrz przepis 7) — dla bardzo dużych katalogów (setki zdjęć wysokiej rozdzielczości) monitoruj
  pamięć na współdzielonym serwerze produkcyjnym, dziel na mniejsze partie w razie potrzeby.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **`rembg` → `oxipng`**: wynik z kanałem alfa to zwykły PNG — domknij łańcuch bezstratną optymalizacją
  przed wdrożeniem (osobny skill „oxipng”, sekcja `-a`/optymalizacja kanału alfa tam opisana pasuje
  bezpośrednio do wyników `rembg`).
  z tego skilla wprost.
- **`rembg -om` (maska) → `magick`/GIMP/Blender**: maska w skali szarości jako wejście do kompozycji
  wielowarstwowej albo jako maska przycinająca w renderze 3D.
  do dalszej obróbki artystycznej, gdy sam automatyczny wynik nie wystarcza.
- **`rembg -bgc` → materiał katalogowy gotowy do publikacji**: jeden krok zamiast rembg+kompozycja
  osobno — szczególnie przy dużych seriach zdjęć produktowych o jednolitym stylu tła.
- **Weryfikacja wyniku**: `magick identify -format '%[colorspace] alfa=%A\n' wynik.png` potwierdza
  obecność kanału alfa (spodziewane `alfa=Blend`/`True` po `rembg i` bez `-bgc`); wizualna kontrola
  krawędzi (powiększenie fragmentu w podglądzie) — automatyczne metryki jakości segmentacji nie są
  częścią `rembg`, ocena „czy wygląda dobrze” pozostaje zadaniem człowieka/agenta z podglądem obrazu.

## Checklista

- [ ] Model z listy modeli na dysku (`-m` w CLI, `new_session("…")` w API); bez `-m` — `bria-rmbg`.
- [ ] Sesja tworzona raz na proces, pętla po plikach w tym samym procesie (przepis 7–8).
- [ ] Źródło w wysokiej rozdzielczości; przy zmniejszaniu `-resize 'WxH>'` (bez powiększania małych wycinków).
- [ ] Krawędzie i otwory (ucha, szprychy, przestrzenie między palcami) obejrzane w powiększeniu na
      kontrastowym tle (np. `#3366cc`) – na białym błędy są niewidoczne.
- [ ] Cień i odbicia dodane świadomie (przepis 10) – usuwanie tła zabiera naturalny cień.
- [ ] Wynik w formacie z kanałem alfa (PNG/WebP) albo spłaszczony na tło docelowe (JPEG) – zgodnie z miejscem użycia.

## Ścieżka nauki

1. Przepisy 1–2, 8 – modele i ich szybkość, CLI i API.
2. Przepisy 3–5, 9 – krawędzie, maski, kolor tła.
3. Przepisy 6–7 – wybór modelu (próba IoU) i praca wsadowa.
4. Przepisy 10–11 – kompozycja zdjęć produktowych do sklepu, portrety.

Zasada: model wycina, człowiek ocenia – zawsze obejrzyj wynik na kontrastowym tle, zanim trafi do sklepu
lub klienta.

## 8. Licencja

`rembg` (biblioteka i CLI) jest open source na licencji **MIT**. Modele mają własne licencje:
`u2net`/`u2netp`/`u2net_human_seg` (Apache-2.0, ich oryginalne repozytorium), `isnet-general-use`
(Apache-2.0), rodzina `birefnet` (MIT), `bria-rmbg` (Bria AI; licencja właściciela serwera).
