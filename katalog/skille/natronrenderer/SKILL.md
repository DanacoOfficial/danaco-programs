---
name: natronrenderer
description: "NatronRenderer — kompozycja węzłowa (Natron 2.5, silnik OpenFX/CImg, ten sam ekosystem wtyczek co Nuke) uruchamiana bez okna: buduje graf efektów (generatory, blur, korekcja koloru, keying) z projektu `.ntp` albo ze skryptu Pythona i renderuje klatki/wideo. Sięgaj po ten skill przy „skomponuj/przetwórz sekwencję klatek węzłowo\", „render projektu Natrona bez interfejsu\", „zbuduj graf efektów (blur, grade, keying) skryptem Pythona\", „wsadowy render wielu klatek/animacji z pipeline'u kompozytowego\". NIE do prostych operacji na jednym obrazie (to `magick`/`gimp`), NIE do montażu wideo z cięciami/przejściami (to `ffmpeg9`/`shotcut`/`melt`), NIE do renderu 3D (to `python-bpy`/`pbrt`) — Natron pracuje na już istniejącym materiale 2D (obraz/sekwencja/wideo) jako pipeline efektów."
license: Natron — GNU General Public License v2.0. Wtyczki OpenFX używane w przepisach (CImg, IO/WriteOIIO, WriteFFmpeg) mają własne licencje zgodne z GPL/LGPL projektu Natron — do sprawdzenia indywidualnie tylko przy dystrybucji samych wtyczek, nie przy zwykłym renderowaniu na potrzeby klienta.
---

# NatronRenderer — kompozycja węzłowa bez okna (OpenFX)

## 1. Do czego służy i kiedy sięgać

`NatronRenderer` to wersja **Natrona** (darmowego edytora kompozycji węzłowej, odpowiednika Nuke) do
uruchamiania **bez interfejsu graficznego** — z projektu `.ntp` zapisanego wcześniej w interaktywnym
Natronie, albo ze **skryptu Pythona budującego graf węzłów od zera** przez API `NatronEngine`. Typowe
zastosowanie: keying (usunięcie zielonego tła), korekcja koloru, blur/sharpen, prosta kompozycja
warstw, render sekwencji do PNG/EXR albo wideo — jako etap pipeline'u, nie jako interaktywny edytor.

**Mocne strony:**
- Pełen ekosystem wtyczek **OpenFX** (ten sam standard co w Nuke/DaVinci Resolve) — `CImg` (blur,
  szum, korekty), `Misc` (transformacje, miksowanie), `IO` (odczyt/zapis wielu formatów przez OIIO i
  FFmpeg) już zainstalowane na serwerze.
- Skrypt Pythona może budować **cały graf programowo** — parametryczne, powtarzalne przetwarzanie
  wielu plików bez klikania.
- Renderowanie sekwencji klatek z zakresem (`1-100`, `1-100:2` co druga klatka, kilka zakresów
  naraz) jednym poleceniem.
- Statystyki renderu per klatka (`-s/--render-stats`) do diagnostyki wydajności grafu.

**Kiedy NIE używać:**
- Jedna prosta operacja na jednym obrazie (skalowanie, przycięcie, konwersja formatu) →
  `magick`/`vips` są prostsze i szybsze — Natron ma sens, gdy operacji jest więcej i trzeba je
  złożyć w graf albo powtórzyć na sekwencji.
- Montaż wideo z cięciami, przejściami, wieloma ścieżkami czasowymi → `ffmpeg9`/`shotcut`/`melt` —
  Natron nie jest edytorem osi czasu, tylko kompozytorem efektów na pojedynczym materiale/sekwencji.
- Render 3D → poza zakresem (Natron kompozytuje 2D; renderem 3D zajmują się `python-bpy`/`pbrt`).
- Transkrypcja/napisy → `pycaps`/`whisperx`.

**Zamienniki/uzupełnienia na serwerze:** `ffmpeg9` (filtry wideo prostsze niż pełny graf węzłowy,
zwykle szybsze dla typowych operacji), `magick`/`vips` (obraz statyczny), `gmic` (ponad 1000 filtrów
obrazu z linii poleceń, alternatywa dla części efektów CImg), `melt`/`shotcut` (montaż osi czasu),
`rvm`/`transparent-background` (matting/segmentacja pierwszego planu — inny sposób niż klasyczny
green-screen keying).

## 2. Uruchamianie na serwerze Nexusa

```
NatronRenderer --version
# Natron version 2.5 at commit ... on branch tags/v2.5.0
```

`/danaco-nexus/danaco-programs/bin/NatronRenderer` woła
`/danaco-nexus/danaco-programs/wideo/natron/program/NatronRenderer`. Bez okna X11 program **zawsze** wypisuje na
starcie `Error while loading OpenGL: X11: Failed to open display` i `OpenGL rendering is disabled` —
to nie jest błąd wymagający naprawy, tylko informacja, że renderowanie idzie ścieżką CPU (CImg),
bez akceleracji GPU. Ignoruj te dwie linie w logach.

**Katalog domowy — potwierdzona pułapka i naprawa.** Natron przy starcie tworzy/czyta
`$HOME/.config/INRIA/Natron.conf` (ustawienia Qt) i `$HOME/.Natron` (cache). Zawsze nadpisuj `HOME`
na katalog roboczy zadania:
```
mkdir -p KATALOG_ROBOCZY/home
HOME=KATALOG_ROBOCZY/home TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp NatronRenderer ...
```
Potwierdzone testem: przy takim wywołaniu `.config/INRIA/Natron.conf` i `.Natron/` powstają w
`KATALOG_ROBOCZY/home/`, nie w prawdziwym `$HOME`.

## 3. Trzy tryby wywołania

1. **Render projektu `.ntp`** (zapisanego wcześniej w interaktywnym Natronie — poza zakresem tej
   piaskownicy, bo `.ntp` zwykle powstaje w GUI, ale można otrzymać taki plik od klienta/z innego
   źródła):
   ```
   NatronRenderer -w NazwaWriterNode projekt.ntp 1-100
   ```
2. **Skrypt Pythona z funkcją `createInstance(app, group)`** — **główny tryb w piaskownicy
   bezekranowej**, bo graf budujemy kodem od zera:
   ```
   NatronRenderer -w Write1 skrypt.py 1-10
   ```
   Zakres klatek podany jest tu **po** ścieżce projektu/skryptu — to kolejność zalecana zawsze
   (zgodna z `--help`: `<plik projektu> [<zakresyKlatek>]`); umieszczenie zakresu między `-w
   NazwaWriter` a skryptem bywa dla niektórych składni (krok `:N`) błędnie zinterpretowane jako
   opcjonalna nazwa pliku writera — pełne wyjaśnienie i test w przepisie 5.
3. **Tryb interpretera (`-t`)** — komendy Pythona wpisywane na żywo albo skrypt wczytany przed
   wejściem w interaktywny prompt. **Pułapka potwierdzona testem:** w tym środowisku serwerowym
   (bez X11) tryb `-t` z prostym skryptem tylko wypisującym dane (bez renderu) **kończy się
   segfaultem przy zamykaniu procesu** (widoczny ślad `PyGILState_Ensure`) — mechanizm zadziałał
   (wypisał dane poprawnie), ale sam proces padł na wyjściu. **Unikaj `-t` do celów innych niż
   krótka, jednorazowa introspekcja API** — do budowania i renderowania grafu używaj trybu 2
   (`createInstance`), który w testach zawsze kończył się czysto (kod wyjścia 0).

## 4. Kluczowa pułapka potwierdzona testem: który węzeł Write faktycznie zapisuje plik

Natron ma **dwa sposoby** stworzenia węzła zapisu:

- `app.createNode("fr.inria.built-in.Write")` — uniwersalny węzeł-przełącznik, który *powinien*
  sam dobrać enkoder na podstawie rozszerzenia pliku (parametr `encodingPluginID`/
  `encodingPluginChoice`).
- `app.createNode("fr.inria.openfx.WriteOIIO")` (obrazy: PNG/JPG/TIFF/EXR...) albo
  `app.createNode("fr.inria.openfx.WriteFFmpeg")` (wideo: MP4/MOV/...) — **konkretna wtyczka
  enkodera**, tworzona bezpośrednio.

**W tym środowisku serwerowym węzeł-przełącznik `fr.inria.built-in.Write` renderuje bez błędów
(log pokazuje „Rendering started/finished", 100% progress) ale NIE zapisuje żadnego pliku na
dysku** — potwierdzone wielokrotnie testem (z i bez ustawienia `encodingPluginID`, z różnymi
rozszerzeniami). **Naprawa: twórz węzeł konkretnej wtyczki enkodera bezpośrednio**
(`fr.inria.openfx.WriteOIIO` dla obrazu, `fr.inria.openfx.WriteFFmpeg` dla wideo) — to w testach
zawsze zapisywało plik poprawnie. Traktuj to jako **obowiązkową zasadę w tym środowisku**, nie
opcjonalną optymalizację.

## 5. Elementy API i parametry istotne w praktyce (potwierdzone introspekcją i testem)

- **Generator koloru:** `app.createNode("net.sf.openfx.ConstantPlugin")` — parametr `color`
  (`ColorParam`, `.set(r, g, b, a)`, 4 argumenty typu float 0–1), parametr `size`
  (`Double2DParam`, `.set(szer, wys)`, **2 argumenty** — pomylenie z 1 argumentem daje błąd `set
  expected at least 2 arguments, got 1`, potwierdzone testem), parametr `extent`
  (`ChoiceParam` z opcjami `format`/`size`/`project`/`default` — kontroluje, czy bbox generatora to
  jego własny `size`, czy cały format projektu).
- **Rozmycie:** `app.createNode("net.sf.cimg.CImgBlur")` — parametr `size` to **też
  `Double2DParam`** (rozmycie X i Y osobno), `.set(promien_x, promien_y)`, **2 argumenty** — ta sama
  pułapka jak wyżej, potwierdzona testem (`.set(8.0)` z jednym argumentem rzuca ten sam błąd).
- **Rozdzielczość finalnego renderu — pułapka potwierdzona testem.** Rozmiar zapisanego obrazu/wideo
  wynika z **formatu projektu** (`app.outputFormat`, domyślnie 1920×1080), NIE z parametru
  `size`/`extent` pojedynczego węzła generatora — ustawienie `extent="size"` na Constant i
  `size=(320,240)` **nie zmniejszyło** finalnej rozdzielczości pliku (test dał 1920×1080 mimo tego).
  Naprawa: zmień format projektu przed budowaniem grafu:
  ```python
  app.outputFormat.set("square_512")   # albo: PC_Video, HD_720, HD, UHD_4K, ...
  ```
  Potwierdzone testem: `square_512` dało plik wynikowy realnie 512×512. Pełna lista opcji (przez
  `app.outputFormat.getOptions()`): `PC_Video, NTSC, PAL, NTSC_16:9, PAL_16:9, HD_720, HD, UHD_4K,
  1K/2K/4K_Super_35, 1K/2K_Cinemascope, 2K/4K_DCP, square_256/512/1K/2K`. **Nie używaj
  `app.newFormat(...)` jako funkcji** — to `ButtonParam` (przycisk „Nowy format" w GUI), nie
  wywoływalna metoda; próba `app.newFormat(320, 240, 1.0, "nazwa")` rzuca
  `'NatronEngine.ButtonParam' object is not callable` (potwierdzone testem).
- **Kodek wideo (`WriteFFmpeg`) — pułapka potwierdzona testem.** Domyślny kodek to `prores_ks*`
  (ProRes), który **nie jest wspierany w kontenerze MP4** — render bez zmiany kodeka daje
  „Persistent message: The codec prores_ks is not supported in container mp4" i **plik nie
  powstaje**. Naprawa — ustaw explicite kontener i kodek zgodny z nim:
  ```python
  w.getParam("format").set("mp4")
  w.getParam("codec").set("libx264")
  ```
  Lista dostępnych kodeków (przez `w.getParam("codec").getOptions()`) obejmuje m.in. `libx264,
  libx265, libvpx, libvpx-vp9, libaom-av1, mjpeg, png, ffv1` — dla dostawy webowej `libx264` w
  kontenerze `mp4` jest bezpiecznym domyślnym wyborem.
- **Uwaga o kolejności logów.** Komunikaty renderu Natrona (C++, niebuforowane) i `print()` z
  Pythona (buforowane) mogą pojawić się w konsoli w innej kolejności niż w kodzie — nie sugeruj się
  porządkiem linii w logu przy debugowaniu, tylko treścią komunikatów.
- **Render bez `-w`** — jeśli skrypt tworzy węzeł Write, a wywołanie nie ma `-w NazwaWriter`,
  Natron **automatycznie renderuje wszystkie writery** w domyślnym zakresie klatek projektu (w
  testach: 1–250) — potwierdzone testem (nieoczekiwany render 250 klatek przy introspekcji API bez
  flagi `-w`). Zawsze podawaj `-w NazwaWriter ZAKRES` explicite, żeby kontrolować, co i ile się
  renderuje.

## 6. Przepisy krok po kroku (przetestowane na tym serwerze)

Próby w katalogu tymczasowym konta (`$TMPDIR/…`), skrypty wzorcowe w `references/` i `proby/`.

**1) Pojedyncza klatka: kula koloru na tle, blur, zapis PNG przez `WriteOIIO`**
```python
def createInstance(app, group):
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.9, 0.2, 0.1, 1.0)
    const.getParam("size").set(320.0, 240.0)

    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, const)
    w.getParam("filename").set("/sciezka/out5/test.png")
```
```
nice -n 19 ionice -c3 timeout 300 \
  NatronRenderer -w Write1 1 skrypt5.py
```
(pojedynczy numer klatki jak `1` jest bezpieczny w obu pozycjach — kolejność zakresu ma znaczenie
tylko dla bardziej złożonej składni z krokiem, patrz przepis 5; dla zgodności z kanoniczną kolejnością
z sekcji 3 można też pisać `NatronRenderer -w Write1 skrypt5.py 1`).
Wynik: `out5/test.png`, 10 655 B, **czas 13,7 s** (koszt startu Natrona + wczytania pluginów
dominuje przy jednej klatce). Uwaga: rozdzielczość finalna to 1920×1080 (format domyślny projektu),
mimo `size=320×240` na generatorze — patrz sekcja 5 dla naprawy przez `app.outputFormat`.
Sprawdzenie: `magick identify out5/test.png`.

**2) Naprawiona rozdzielczość: mały format wideo (512×512) przez `app.outputFormat`**
```python
def createInstance(app, group):
    app.outputFormat.set("square_512")

    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.1, 0.6, 0.9, 1.0)
    const.getParam("extent").set("project")

    blur = app.createNode("net.sf.cimg.CImgBlur")
    blur.connectInput(0, const)
    blur.getParam("size").set(6.0, 6.0)

    w = app.createNode("fr.inria.openfx.WriteFFmpeg")
    w.connectInput(0, blur)
    w.getParam("filename").set("/sciezka/out9/test.mp4")
    w.getParam("format").set("mp4")
    w.getParam("codec").set("libx264")
```
```
nice -n 19 ionice -c3 timeout 300 \
  NatronRenderer -w Write1 1-5 skrypt9.py
```
Wynik: `out9/test.mp4`, 1 798 B, H.264, **512×512 potwierdzone `ffprobe9`**, 5 klatek, **czas 0,34 s**
(scena trywialna geometrycznie — dominuje koszt startu procesu, nie renderu). To referencyjny,
kompletny przepis „mały render wideo, poprawna rozdzielczość, poprawny kodek" do kopiowania jako
punkt wyjścia.

**3) Introspekcja API węzła przed użyciem (jak sprawdzić nazwy/typy parametrów)**
```python
def createInstance(app, group):
    n = app.createNode("net.sf.openfx.ConstantPlugin")
    print("PARAMS:", [p.getScriptName() for p in n.getParams()])
```
```
NatronRenderer skrypt_introspekcja.py < /dev/null
```
Wynik potwierdzony testem: pełna lista nazw parametrów węzła (np. `extent, size, color, ...`) —
**tak właśnie ustalono nazwy i liczbę argumentów `set()` użyte w przepisach 1–2**, zamiast zgadywać.
Zawsze warto zrobić taki krok diagnostyczny na nowym typie węzła przed pisaniem pełnego grafu.
Uwaga: bez `-w` i bez pliku Write renderowanie się nie uruchamia, więc taki skrypt jest bezpieczny
do samej introspekcji (nie wywoła nieoczekiwanego renderu 250 klatek).

**4) Sprawdzenie dostępnych opcji parametru wyboru (`ChoiceParam`)**
```python
def createInstance(app, group):
    p = app.createNode("fr.inria.openfx.WriteFFmpeg").getParam("codec")
    print("opcje kodeka:", p.getOptions())
```
Wynik potwierdzony testem: pełna lista kodeków FFmpeg dostępnych w tej wtyczce (patrz sekcja 5) —
tą metodą ustalono, że `libx264` jest bezpiecznym wyborem dla MP4, zamiast zgadywać z dokumentacji
FFmpeg ogólnie (część kodeków z listy nie jest kompatybilna z każdym kontenerem).

**5) Zakres klatek z krokiem — potwierdzona pułapka: kolejność argumentów, nie parser zakresu**
```
NatronRenderer -w Write1 1-8:2 skrypt12.py
```
Wynik testu: **renderuje tylko klatkę 1**, mimo że `--help` opisuje `<firstFrame>-<lastFrame>:
<frameStep>` jako poprawną składnię (np. „1-10:2 would render 1,3,5,7,9"). Diagnoza potwierdzona
testem: `-w NazwaWriter` przyjmuje **opcjonalną nazwę pliku wyjściowego** jako kolejny token
(`-w Writer [<filename>]` — patrz `--help`). Token `1-8:2` zawierający dwukropek nie przechodzi
walidacji jako zakres klatek w tej pozycji i zostaje po cichu połknięty jako *nazwa pliku
wyjściowego writera* (nadpisując `filename` ustawiony w skrypcie) — potwierdzone: w wcześniejszym
teście z `-s` powstał plik `1,3,5-8:2-stats.txt`, czyli dosłownie ten token użyty jako baza nazwy
pliku. `skrypt12.py` staje się wtedy właściwą ścieżką projektu **bez podanego zakresu klatek**, więc
renderuje się tylko domyślna pierwsza klatka. Proste zakresy (`1-5`) i listy (`1,3,5`) **nie mają
tego problemu w tej pozycji**, bo przechodzą walidację składni zakresu i nie są traktowane jako
nazwa pliku — tylko token z dwukropkiem trafia w tę niejednoznaczność.

**Naprawa potwierdzona testem — umieść zakres klatek PO ścieżce skryptu/projektu**, zgodnie z
kanoniczną składnią z `--help` (`NatronRenderer [opcje] <plik projektu> [<zakresyKlatek>]`):
```
NatronRenderer -w Write1 skrypt12.py 1-8:2
```
Wynik potwierdzony testem: cztery pliki `klatka_0001.png`, `klatka_0003.png`, `klatka_0005.png`,
`klatka_0007.png` — dokładnie klatki 1,3,5,7 zgodnie ze specyfikacją kroku. **Zasada do zapamiętania:
zawsze podawaj zakres klatek jako ostatni argument, po nazwie skryptu/projektu**, nie między `-w
NazwaWriter` a skryptem — dla prostych zakresów (`1-5`, `1,3,5`) obie kolejności działały w testach,
ale tylko kolejność „po skrypcie" jest odporna na każdą składnię zakresu, włącznie z krokiem.

**6) Render kilku węzłów Write w jednym przebiegu**
```
NatronRenderer -w Write1 -w Write2 1 skrypt_z_dwoma_writerami.py
```
Wynik potwierdzony testem (graf z generatorem koloru rozdzielonym do dwóch gałęzi — jedna bez blur do
`Write1`, druga z `CImgBlur` do `Write2`): log pokazuje `Write2 ==> Rendering started` i `Write1 ==>
Rendering started` (kolejność nie gwarantowana), obie gałęzie renderują się w tym samym przebiegu,
oba pliki (`a_0001.png`, `b_0001.png`) powstają poprawnie. Przydatne np. gdy jeden Write ma dawać
podgląd niskiej jakości, a drugi finalny wysokiej — jeden przebieg grafu, dwa wyjścia.

**7) Diagnostyka: błąd przy podaniu nieistniejącej nazwy Writer node**
```
NatronRenderer -w NieIstniejeTakiWezel 1 skrypt.py
```
Wynik potwierdzony testem: czytelny błąd `ERROR: Natron: NieIstniejeTakiWezel does not belong to
the project file. Please enter a valid Write node script-name.` — dobra pierwsza diagnoza przy
literówce w nazwie węzła (nazwa domyślna to `Write1`, `Write2`... w kolejności tworzenia, albo
nadana explicite przez `node.setScriptName(...)`).

**8) Statystyki renderu per klatka (tylko dla obrazów, nie dla wideo)**
```
NatronRenderer -s -w Write1 1 skrypt12.py
```
Wynik potwierdzony testem: obok `klatka_0001.png` powstaje `klatka_0001-stats.txt` z rozbiciem czasu
per węzeł (`Constant1`: 0,01 s, `internalEncoderNode`: 0,13 s, region of definition, cache
hit/miss...) — bardzo przydatne przy diagnozowaniu, który węzeł w bardziej złożonym grafie jest
kosztowny. Potwierdzona też pułapka z dokumentacji: przy `WriteFFmpeg` (wideo) ta sama flaga `-s` nie
generuje pliku statystyk (dokumentowane w `--help`: „does not work when writing video files") —
używaj `-s` tylko z writerem obrazu (`WriteOIIO`).

**9) Render z izolowanym `$HOME` (wzorzec do stosowania zawsze)**
```
mkdir -p home
HOME=$TMPDIR/natron-praca/home \
  TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp \
  NatronRenderer -w Write1 1 skrypt5.py
```
Potwierdzone testem: `.config/INRIA/Natron.conf` i `.Natron/` powstają w podanym katalogu, nie w
prawdziwym `$HOME`.

**10) Wczytanie istniejącego obrazu lub sekwencji – tylko `ReadMisc` (sprawdzone 02.10.2026)**

Porównanie czytników na PNG 1920×1080 przepisanym bez zmian do PNG (`magick compare -metric RMSE`
wejścia z wyjściem):

| Węzeł odczytu | Wynik |
|---|---|
| `fr.inria.openfx.ReadMisc` | **RMSE 0 – kopia wierna** |
| `fr.inria.openfx.ReadPNG` | obraz wyraźnie ciemniejszy (średnie RGB 36/102/18 zamiast 83/168/71 – podwójna konwersja liniowa) |
| `fr.inria.openfx.ReadFFmpeg` | **obraz całkowicie czarny** – także dla MP4; plik powstaje, render „finished” |
| `fr.inria.openfx.ReadOIIO` | `Persistent message: Failure to find requested layer in file`, brak pliku |
| `fr.inria.built-in.Read` | zawiesza się bez końca |

Uwaga: wcześniejsza wersja tego skilla zalecała `ReadFFmpeg` na podstawie samego powstania pliku –
plik był czarny. **Zawsze porównuj wynik z wejściem**, nie tylko sprawdzaj, czy plik istnieje.
```python
def createInstance(app, group):
    r = app.createNode("fr.inria.openfx.ReadMisc")
    r.getParam("filename").set("/sciezka/wejscie.png")          # albo sekwencja: /sciezka/k_####.png
    w = app.createNode("fr.inria.openfx.WriteOIIO"); w.connectInput(0, r)
    w.getParam("filename").set("/sciezka/wyjscie_####.png")
```
**Wideo na wejściu** – ponieważ `ReadFFmpeg` zwraca czerń, rozpakuj klatki: `ffmpeg -i we.mp4
-start_number 0 klatki/k_%04d.png`. `ReadMisc` z nazwą ustawioną skryptem czyta dla klatki N plik
o numerze **N−1** (sprawdzone: render `1-3` przeczytał `k_0000…k_0002`; przy plikach od `0001` pierwsza
klatka kończy się `Cannot load frame` i segfaultem). Stąd `-start_number 0`.

**11) Zapis do EXR — przekazanie wyniku do dalszej kompozycji HDR (np. z `pbrt`/`python-bpy`)**
```python
def createInstance(app, group):
    app.outputFormat.set("square_256")
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.3, 0.5, 0.9, 1.0)
    const.getParam("extent").set("project")

    blur = app.createNode("net.sf.cimg.CImgBlur")
    blur.connectInput(0, const)
    blur.getParam("size").set(3.0, 3.0)

    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, blur)
    w.getParam("filename").set("/sciezka/out14/wynik.exr")
```
```
NatronRenderer -w Write1 skrypt_exr.py 1
```
Wynik potwierdzony testem: `wynik.exr`, 256×256 (`app.outputFormat.set("square_256")`), 6 492 B,
**czas 0,32 s**, potwierdzone przez `exiftool` jako poprawny plik EXR. `WriteOIIO` zapisuje EXR tą
samą ścieżką API co PNG w przepisie 1 — sama zmiana rozszerzenia w `filename` wystarcza, żaden
dodatkowy parametr nie jest wymagany. Naturalne domknięcie łańcucha: render fizyczny z `pbrt` albo
Cycles z `python-bpy` w formacie EXR → dalsza korekta/kompozycja w Natronie → zapis finalny (PNG dla
web albo znów EXR, jeśli dalej w potoku jest jeszcze inny etap HDR).

**12) Sprawdzenie wyniku**
```
magick identify out5/test.png
ffprobe9 -v error -show_entries stream=width,height,codec_name -of default=noprint_wrappers=1 out9/test.mp4
```
Zawsze warto zweryfikować rozdzielczość i kodek pliku wynikowego — patrz pułapki w sekcji 5, gdzie
oba te parametry miały nieoczywiste wartości domyślne.

## 6a. Keying zielonego tła – wiedza, przepis, pomiar jakości maski

**Co decyduje o dobrym kluczu.** Maska (alfa) ma być: pełna wewnątrz postaci (bez dziur), zerowa w tle
(bez „mgły” z nierówno oświetlonego ekranu), miękka i szczegółowa na krawędziach (włosy, rozmycie
ruchu). Do tego **przelanie (spill)** – zielona poświata odbita od ekranu na skórze i krawędziach – musi
zostać usunięte, inaczej postać na nowym tle ma zielony obrys. Największy wróg: nierówne oświetlenie
ekranu. Pojedynczy „kolor klucza” pasuje tylko do części tła; reszta zostaje półprzezroczysta.

**Węzły dostępne w tej instalacji:** `net.sf.openfx.PIK` (port IBK z Nuke – najlepszy, z wejściem
czystej planszy), `net.sf.openfx.ChromaKeyerPlugin`, `net.sf.openfx.KeyerPlugin`, `net.sf.openfx.HueKeyer`,
`net.sf.openfx.Despill`, `fr.inria.PIKColor` (odpowiednik IBKColour – przybliżona czysta plansza z samego kadru; w tej sesji niesprawdzony), do obróbki maski
`net.sf.cimg.CImgErode`/`CImgDilate`/`eu.cimg.ErodeBlur`, łączenie `net.sf.openfx.MergePlugin`,
`Premult`/`Unpremult`. Wejścia PIK: 0 `Fg`, 1 `PFg`, 2 `C` (czysta plansza), 3 `Bg`.

**Pomiar (02.10.2026)** na syntetycznym kadrze 1920×1080 ze znaną maską (`references/zielone_testowe.py`:
postać + cienkie „włosy”, tło z gradientem jasności 41/155/59 → 67/193/59, przelanie zieleni na
krawędziach), ocena `references/ocen_maske.py` (MAE alfy, błąd na krawędzi, % tła z alfą > 0,05, % dziur):

| Ustawienie | MAE | MAE krawędzi | tło resztkowe | dziury |
|---|---|---|---|---|
| PIK, kolor wybrany (`pick`, średnia tła) | 0,052 | 0,091 | **42 %** | 0,16 % |
| PIK `pick` + `screenClipMin 0,10` | 0,023 | 0,071 | 20 % | 0,01 % |
| PIK `pick` + `screenClipMin 0,25` | 0,007 | **0,169** (twarde krawędzie, utrata włosów) | 0,18 % | 0,02 % |
| **PIK + czysta plansza (`green`, wejście C)** | 0,009 | 0,077 | 1,3 % | 0,16 % |
| PIK + czysta plansza + `screenClip 0,08/0,95` | 0,005 | 0,123 | 0 % | 0,03 % |
| `ChromaKeyerPlugin` (kolor tła) | 0,066 | 0,126 | 52 % | 0 % |
| `KeyerPlugin` `mode=screen` | 0,798 | – | 100 % (klucz nie zadziałał) | – |

Wnioski: (1) **czysta plansza** (kadr pustego tła z tej samej kamery i światła) daje najlepszą
równowagę – zawsze o nią proś przy zleceniu zdjęć; (2) `screenClipMin` „sprząta” tło, ale każde
podniesienie zjada miękkie krawędzie – to suwak tło↔włosy, ustaw najniższą wartość, przy której tło
znika; (3) PIK sam usuwa przelanie (dodatkowy `Despill` nie zmienił wyniku); (4) render klatki 1080p
z kluczem: 1,2 s.

**Przepis (skrypt w `references/klucz_pik.py`, sterowany zmiennymi):**
```bash
mkdir -p home
WE=$PWD/kadr.png WY=$PWD/klucz.png CP=$PWD/pusta_plansza.png \
  HOME=$PWD/home timeout -k 10 120 nice -n 19 NatronRenderer -w Write1 /danaco-nexus/danaco-programs/katalog/skille/natronrenderer/references/klucz_pik.py 1
# bez planszy: KOLOR="0.21,0.68,0.23" (próbka tła 0–1), opcjonalnie CLIP="0.1,0.9"
magick klucz.png -background '#203040' -flatten podglad.png      # obejrzyj na kontrastowym tle
```
Wynik to RGBA z kanałem alfa premultiplikowanym (PNG 8-bit lub EXR 16-bit – rozszerzenie `WY`).
Sekwencja: `WE=…/k_####.png WY=…/o_####.png` i zakres klatek po skrypcie.

**Kontrola maski bez prawdziwej maski (materiał klienta):**
- podgląd na trzech tłach – czarnym, białym, nasyconym (np. `#ff00ff`): mgła w tle, dziury i zielony
  obrys widać od razu;
- sam kanał alfa: `magick klucz.png -alpha extract alfa.png` – tło ma być czysto czarne, postać biała;
  `magick alfa.png -format "%[fx:mean]" info:` porównuj między ustawieniami;
- przelanie: w obszarze krawędzi `G − max(R, B)` > 0 oznacza zieloną poświatę (liczy to
  `ocen_maske.py`, ostatnia kolumna);
- na sekwencji – „gotowanie się” krawędzi między klatkami (oglądaj w ruchu, nie tylko jedną klatkę).

**Kiedy nie keying węzłowy:** brak jednolitego ekranu (zwykłe tło) → modele segmentacji
`transparent-background`/`rvm`; zielone tło, ale bardzo cienkie włosy na nierównym ekranie → PIK z
planszą jako maska rdzenia + model segmentacji tylko na krawędzie (łączenie przez `MergePlugin`).

## 7. Jakość, wydajność, pułapki (podsumowanie)

- **Używaj `fr.inria.openfx.WriteOIIO`/`WriteFFmpeg` bezpośrednio, nie `fr.inria.built-in.Write`**
  — przełącznik nie zapisywał plików w tym środowisku (sekcja 4).
- **Do wczytywania używaj wyłącznie `fr.inria.openfx.ReadMisc`** – `ReadFFmpeg` daje czarny obraz,
  `ReadPNG` zmienia jasność, `ReadOIIO` nie znajduje warstwy, `built-in.Read` się zawiesza (przepis 10).
  Wideo → sekwencja PNG z `ffmpeg -start_number 0`.
- **Zawsze `timeout -k 10 …`** – po segfaulcie w wątku renderu (np. brak pliku wejściowego) NatronRenderer
  wisi i ignoruje SIGTERM; sam `timeout 60` go nie zatrzyma (sprawdzone: proces trwał > 2 min).
- **Nazwa pliku skryptu musi być poprawną nazwą modułu Pythona** – `klucz-pik.py` kończy się
  `invalid syntax … import klucz-pik`; używaj podkreśleń (`klucz_pik.py`).
- **Parametry koloru ustawiaj składowymi**: `p.setValue(v, i)` dla i = 0, 1, 2 – `color.set(r, g, b)`
  w PIK rzuca `set expected at least 4 arguments, got 3`.
- **Podawaj zakres klatek PO ścieżce skryptu/projektu, nie między `-w NazwaWriter` a skryptem** —
  token zakresu z dwukropkiem (`START-KONIEC:KROK`) umieszczony przed skryptem bywa połknięty jako
  opcjonalna nazwa pliku wyjściowego writera (`-w Writer [<filename>]`), co po cichu psuje zarówno
  nazwę pliku, jak i zakres renderu — patrz przepis 5. Kolejność `-w NazwaWriter SKRYPT ZAKRES` jest
  bezpieczna dla każdej składni zakresu.
- **`-s/--render-stats` działa tylko z writerem obrazu, nie z `WriteFFmpeg`** (dokumentowane i
  potwierdzone) — dla wideo nie oczekuj plików `-stats.txt`.
- **Rozdzielczość renderu = `app.outputFormat`, nie `size` węzła generatora** (sekcja 5).
- **`WriteFFmpeg` wymaga zgodnego kodeka z kontenerem** — `format="mp4"` + `codec="libx264"` jest
  bezpiecznym domyślnym wyborem; domyślny ProRes nie działa w MP4 (sekcja 5).
- **Parametry wielowymiarowe (`size` typu `Double2DParam`, `color` typu `ColorParam`) wymagają
  odpowiedniej liczby argumentów w `.set(...)`** — sprawdzaj przez introspekcję (przepis 3) przy
  nowym typie węzła, zamiast zgadywać.
- **`app.newFormat` to przycisk (`ButtonParam`), nie funkcja** — nie próbuj go wywoływać z
  argumentami.
- **Tryb `-t` (interpreter) może segfaultować na wyjściu w tym środowisku** — używaj trybu
  skryptowego z `createInstance` do rzeczy poważniejszych niż jednorazowa introspekcja.
- **Bez `-w` Natron renderuje wszystkie writery w domyślnym zakresie projektu (1–250 klatek)** —
  zawsze podawaj `-w NazwaWriter ZAKRES` explicite.
- **`$HOME`** — patrz sekcja 2, zawsze nadpisuj przy pracy w piaskownicy.
- **Sceny trywialne renderują się w <1 s do kilkunastu sekund** — czas dominujący to start procesu i
  wczytanie cache pluginów, nie sama praca CImg/OIIO na małych klatkach.

## 8. Łączenie z innymi programami serwera

- **Materiał wejściowy:** `ffmpeg9` (przygotowanie/normalizacja sekwencji wideo przed importem do
  grafu Natrona — konwersja kontenera/kodeka, wyodrębnienie klatek do PNG/EXR jeśli graf ma czytać
  sekwencję obrazów, nie wideo bezpośrednio).
- **Alternatywne/uzupełniające przetwarzanie obrazu:** `gmic` (filtry CImg z linii poleceń bez
  budowania grafu węzłowego — szybsze dla jednorazowych operacji), `magick`/`vips` (proste operacje
  rastrowe).
- **Segmentacja/matting jako alternatywa dla keyingu węzłowego:** `transparent-background`/`rvm` —
  gdy tło nie jest czystą zielenią, klasyczny keying w Natronie może nie dać dobrego wyniku;
  modele segmentacji bywają lepszym punktem wyjścia.
- **Weryfikacja wyniku:** `magick identify` (obraz), `ffprobe9` (wideo — kodek, wymiary, czas
  trwania), `ssimulacra2`/`dssim` (porównanie percepcyjne wariantów efektów zastosowanych w grafie).
- **Dalsza postprodukcja sekwencji wyrenderowanej z Natrona:** `ffmpeg9` (złożenie klatek w finalny
  plik wideo z odpowiednim kodekiem/kontenerem pod dystrybucję, jeśli `WriteFFmpeg` nie był użyty
  bezpośrednio w grafie).
