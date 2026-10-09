---
name: rvm
description: "RobustVideoMatting (RVM) — usuwa tło z filmu z osobą bez green screenu na CPU, generując maskę alfa, sam pierwszy plan i gotową kompozycję na nowym tle, klatka po klatce ze spójnością czasową. Nazwa NIE ma nic wspólnego z Ruby Version Manager (RVM z ekosystemu Ruby) — to sieć neuronowa do segmentacji wideo. Sięgaj po ten skill, gdy trzeba wyciąć osobę z materiału wideo bez studyjnego tła (nagranie z domu/biura), zrobić przezroczyste tło do kompozycji w edytorze, albo podmienić tło filmu na inne bez sprzętu do green screenu."
license: RobustVideoMatting (kod i wagi modelu) — GPL-3.0 (sekcja 9).
---

# rvm (RobustVideoMatting) — maska alfa i usuwanie tła z wideo

## 1. Do czego służy i kiedy sięgać

RobustVideoMatting to rekurencyjna sieć neuronowa do **matowania wideo** (video matting): dla filmu
z osobą na dowolnym tle wylicza maskę alfa z miękkimi krawędziami (włosy, palce), oszacowany
pierwszy plan i — opcjonalnie — kompozycję. Sieć ma cztery warstwy ConvGRU, które przenoszą
„pamięć” z klatki na klatkę, dlatego maska nie migocze tak jak przy niezależnym wycinaniu każdej
klatki osobno.

Matowanie to nie segmentacja: segmentacja daje maskę 0/1 (piksel należy albo nie należy do osoby),
matowanie daje ułamkowe alfa na krawędziach (pasmo włosów ma 0,3–0,7). Dobra maska z RVM to taka,
w której pasmo półprzezroczyste jest wąskie i leży dokładnie na krawędzi, wnętrze sylwetki ma
alfa = 1 bez dziur, tło ma alfa = 0 bez „duchów”, a krawędź nie skacze między klatkami.

**Kiedy NIE używać / czym zastąpić:**
- Pojedyncze zdjęcie → `rembg` (skill `rembg`) — bez stanu czasowego, prościej.
- Dowolny obiekt (nie człowiek), wskazany punktem lub ramką → `sam3`. RVM jest trenowany wyłącznie
  na ludziach: zwierzę, produkt czy samochód wytnie źle albo wcale.
- Materiał nagrany na prawdziwym green screenie → `ffmpeg9` z `chromakey`/`colorkey` + `despill`:
  szybciej i dokładniej niż sieć.
- Zamiana twarzy, synchronizacja ust → `facefusion`, `musetalk`, `latentsync`.

## 2. Uruchamianie na serwerze

```bash
PY=/danaco-nexus/danaco-programs/wideo/python-wideo/srodowisko/bin/python
RVM=/danaco-nexus/danaco-programs/wideo/rvm/program
CKPT=/danaco-nexus/danaco-programs/modele/wideo/rvm/rvm_mobilenetv3.pth
$PY $RVM/inference.py --help
```
Brak polecenia w `/danaco-nexus/danaco-programs/bin` — w rejestrze pozycja `rvm (inference.py)`. Uruchamiasz
oryginalny skrypt interpreterem środowiska `python-wideo` (to samo co MoviePy/PySceneDetect).
Jedyny checkpoint na dysku: `rvm_mobilenetv3.pth` (wariant `mobilenetv3`). Wariantu `resnet50`
nie ma — `--variant resnet50` z tym plikiem kończy się serią `size mismatch for decoder…`.

Tylko CPU (`--device cpu` obowiązkowe). Serwer jest współdzielony: każde dłuższe wywołanie owijaj
w `OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout …` i przed startem sprawdź `uptime`.
Ostrzeżenie `'pin_memory' argument is set as true but no accelerator is found` jest nieszkodliwe.

## 3. Opcje istotne w praktyce (sprawdzone w kodzie `inference.py`, 02.10.2026)

| Opcja | Działanie i decyzja |
|---|---|
| `--variant mobilenetv3 --checkpoint $CKPT` | jedyna działająca para na tym serwerze |
| `--input-source` | plik wideo albo katalog z PNG/JPG (posortowane rosnąco) |
| `--downsample-ratio R` | rozdzielczość etapu 1 (lokalizacja sylwetki) = wejście × R; etap 2 dopracowuje krawędź w pełnej rozdzielczości. **Bez tej opcji** skrypt liczy `min(512 / dłuższy_bok, 1)` — dłuższy bok etapu 1 = 512 px (sekcja 4) |
| `--input-resize W H` | zmienia rozdzielczość WYJŚCIA (podgląd, wersja robocza) |
| `--output-type video` | H.264 `yuv420p`, bitrate z `--output-video-mbps` (**domyślnie 1 Mb/s**) |
| `--output-type png_sequence` | bezstratne PNG; kompozycja zapisuje się jako **RGBA** (przezroczyste tło) |
| `--output-alpha` | maska alfa (szarość) |
| `--output-foreground` | oszacowany pierwszy plan **RGB bez alfy** — w miejscach tła zawiera przypadkowe kolory; samodzielnie bezużyteczny, łącz go z alfą |
| `--output-composition` | wideo: pierwszy plan na stałym zielonym tle RGB(120,255,155); PNG: RGBA |
| `--output-video-mbps N` | bitrate każdego z wyjść wideo |
| `--seq-chunk N` | ile klatek naraz przez sieć (równoległość); stan rekurencyjny i tak przechodzi dalej |

## 4. Wiedza o jakości: jak dobrać `--downsample-ratio`

Zalecenia autorów (`documentation/inference.md`): rozdzielczość etapu 1 ma wypaść **między 256 a 512
px**; ujęcie portretowe (popiersie) znosi niższy współczynnik, cała sylwetka wymaga wyższego.

| Wejście | Portret | Cała postać |
|---|---|---|
| ≤ 512×512 | 1 | 1 |
| 1280×720 | 0,375 | 0,6 |
| 1920×1080 | 0,25 | 0,4 |
| 3840×2160 | 0,125 | 0,2 |

**Wyższy współczynnik NIE znaczy lepiej.** Sprawdzone 02.10.2026 na klipie 1280×720, 75 klatek,
25 kl./s (zdjęcie kobiety siedzącej przy oknie z `zasoby/zdjecia/unsplash-lite`, powolny najazd
kamery), alfa jako PNG, `--seq-chunk 4`, 8 wątków, serwer pod obciążeniem ~11. Referencją jest
ds = 0,6; metryki skryptem `references/metryki_alfy.py`:

| ds | czas | półprzezr. | migotanie | MAE vs ref | IoU vs ref |
|---|---|---|---|---|---|
| auto (= 0,4) | 15,3 s | 3,05% | 3,41e-3 | 6,9e-3 | 0,983 |
| 0,375 | 20,8 s | 2,45% | 3,01e-3 | 6,7e-3 | 0,984 |
| 0,25 | 15,8 s | 2,81% | 3,64e-3 | 9,2e-3 | 0,976 |
| 0,6 | 26,7 s | 2,91% | 3,23e-3 | — | 1 |
| 1,0 | 48,2 s | **5,08%** | **4,23e-3** | **21,9e-3** | **0,941** |

Wnioski:
- ds = 1,0 jest 3× wolniejsze i **gorsze**: przy etapie 1 w pełnej 720p sieć traci kontekst całej
  sylwetki, w masce pojawiają się dziury i przebicia tła w rękawie i tułowiu (widoczne na podglądzie
  na czerwonym tle), pasmo półprzezroczyste rośnie prawie dwukrotnie.
- Pomiędzy 0,25 a 0,6 różnice są małe; tryb automatyczny (512 px) to rozsądny punkt startowy.
  Czasy mają rozrzut ±30% przy obciążonym serwerze — porównuj jakość, nie sekundy.
- Szybkość na tym serwerze: 720p ≈ 4–5 kl./s przy ds 0,25–0,4. Minuta 1080p25 to rząd 10–15 min.

**Kryteria dobrej maski** (sprawdzaj na klatce ze środka ujęcia, nie na pierwszej):
1. wnętrze sylwetki = 1: brak „okien” w ubraniu ciemnym lub w kolorze tła;
2. tło = 0: brak resztek przedmiotów stykających się z osobą (krzesło, rama okna między rękami);
3. pasmo półprzezroczyste wąskie (typowo 2–4% kadru w popiersiu) i tylko na krawędziach, włosach;
4. migotanie w tej samej skali co referencja (około 3e-3 dla powolnego ruchu kamery); skok o rząd
   wielkości to drgająca krawędź;
5. pierwsze klatki: stan rekurencyjny startuje od zera — różnica klatek 0→1 była 5,6e-3, potem
   spadała do ~3,6e-3. Jeśli ujęcie zaczyna się od kluczowej klatki, dołóż ~1 s rozbiegu (sekcja 5,
   przepis 4).

## 5. Przepisy

Zmienne `PY`, `RVM`, `CKPT` jak w sekcji 2. Katalog roboczy: `$TMPDIR/rvm/` albo katalog projektu.

### Przepis 1 — sprawdzenie materiału i próbka

```bash
ffprobe9 -v error -show_entries stream=width,height,r_frame_rate,nb_frames,pix_fmt \
  -of default=noprint_wrappers=1 wejscie.mp4
ffmpeg9 -ss 5 -i wejscie.mp4 -t 3 -c:v libx264 -crf 16 probka.mp4 -y
```
Decyzje: zmienna liczba klatek (`r_frame_rate` ≠ `avg_frame_rate`) → najpierw `-vsync cfr -r 25`,
bo `inference.py` zapisuje wyjście ze stałym klatkażem źródła i maska rozjedzie się z dźwiękiem.
Materiał z przeplotem → `yadif` przed RVM. Pionowe wideo z telefonu (tag rotate) → `ffmpeg9`
obróci je automatycznie przy przekodowaniu próbki; RVM czyta przez PyAV i może zignorować rotację.

### Przepis 2 — dobór `downsample-ratio` na próbce (pomiar zamiast zgadywania)

```bash
for ds in 0.25 0.4 0.6; do
  mkdir -p a_$ds
  OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout 900 $PY $RVM/inference.py \
    --variant mobilenetv3 --checkpoint $CKPT --device cpu --input-source probka.mp4 \
    --downsample-ratio $ds --output-type png_sequence --output-alpha a_$ds \
    --seq-chunk 4 --disable-progress
done
$PY /danaco-nexus/danaco-programs/katalog/skille/rvm/references/metryki_alfy.py a_0.4 a_0.25 a_0.6
```
Wybór: najniższy ds, którego IoU wobec sąsiedniego wyższego ≥ 0,98 i którego podgląd (przepis 5)
nie pokazuje dziur. Jeśli wyższy ds daje WIĘKSZE pasmo półprzezroczyste i wyższe migotanie —
przekroczyłeś optimum (tak wyglądało ds = 1,0 w tabeli z sekcji 4).

### Przepis 3 — produkcja: przezroczysty materiał dla montażysty

```bash
mkdir -p rgba
OMP_NUM_THREADS=8 nice -n 19 ionice -c3 timeout 3600 $PY $RVM/inference.py \
  --variant mobilenetv3 --checkpoint $CKPT --device cpu --input-source wejscie.mp4 \
  --downsample-ratio 0.4 --output-type png_sequence --output-composition rgba \
  --seq-chunk 4 --disable-progress
# ProRes 4444 z alfą (Premiere, DaVinci, Final Cut)
ffmpeg9 -framerate 25 -i rgba/%04d.png -c:v prores_ks -profile:v 4444 \
  -pix_fmt yuva444p10le wynik.mov
# WebM VP9 z alfą (przeglądarka, lekki plik)
ffmpeg9 -framerate 25 -i rgba/%04d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 wynik.webm
```
Sprawdzone 02.10.2026 (25 klatek 720p): `rgba/0010.png` ma kanał alfa (`magick identify -format
%[channels]` → `srgba`); `wynik.mov` = `prores, yuva444p12le` (prores_ks podnosi do 12 bit),
14,5 MB/s materiału; `wynik.webm` = 298 KB, tag `alpha_mode=1`; średnia alfa po odczycie z WebM
0,3138 wobec 0,3137 w PNG — alfa przetrwała.

Pułapka VP9: domyślny dekoder ffmpeg (`vp9`) **gubi alfę** (`alphaextract` → `Requested planes not
available`). Do odczytu wymuś dekoder: `ffmpeg9 -c:v libvpx-vp9 -i wynik.webm …`. Montażysta
sprawdzający plik w innym narzędziu może zobaczyć czarne tło i uznać wynik za zły — dołącz informację.

`-framerate` ustaw na klatkaż źródła (z przepisu 1), inaczej materiał przyspieszy albo zwolni.
Dźwięk: `-i wejscie.mp4 -map 0:v -map 1:a -c:a copy` przy łączeniu.

### Przepis 4 — gotowa kompozycja na własnym tle

```bash
# alfa i pierwszy plan jako PNG (bezstratnie), potem złożenie w ffmpeg9
mkdir -p a f
$PY $RVM/inference.py --variant mobilenetv3 --checkpoint $CKPT --device cpu \
  --input-source wejscie.mp4 --output-type png_sequence --output-alpha a --output-foreground f \
  --seq-chunk 4 --disable-progress
ffmpeg9 -framerate 25 -i f/%04d.png -framerate 25 -i a/%04d.png -loop 1 -framerate 25 -i tlo.jpg \
  -filter_complex "[2:v]scale=1280:720,setsar=1[bg];[1:v]format=gray[al];[0:v][al]alphamerge[fg];\
[bg][fg]overlay=shortest=1:format=auto" -c:v libx264 -crf 18 -pix_fmt yuv420p kompozycja.mp4
```
Decyzje:
- Tło-wideo musi mieć **ten sam klatkaż** co źródło. Sprawdzone 28.09.2026: tło 25 kl./s pod
  materiałem 12 kl./s dało 50 klatek zamiast 24, bez żadnego ostrzeżenia.
- Tło jaśniejsze niż oryginalne otoczenie → na krawędziach włosów zostaje ciemna obwódka (kolor
  starego tła w pikselach półprzezroczystych). Zaradzi lekka erozja alfy: między `format=gray` a
  `alphamerge` wstaw `erosion,gblur=sigma=0.6` — kosztem cieńszych włosów; oceniaj na powiększeniu.
  Sprawdzone 02.10.2026: cały łańcuch z erozją → `kompozycja.mp4` 1280×720, 25/25 klatek.
- Rozbieg rekurencji: jeśli ujęcie zaczyna się od ważnej klatki, przetwórz materiał z 1 s
  wcześniejszym startem (`-ss` o sekundę wcześniej przy cięciu) i odrzuć pierwsze 25 klatek wyniku.

### Przepis 5 — kontrola wizualna maski (obowiązkowa przed oddaniem)

```bash
ffmpeg9 -v error -i wejscie.mp4 -vf "select=eq(n\,40)" -vframes 1 src.png -y
magick src.png a/0040.png -alpha off -compose CopyOpacity -composite \
  \( -size 1280x720 xc:'#d02020' \) +swap -compose over -composite podglad_czerwone.png
```
Jaskrawe tło w kolorze kontrastowym do ubrań ujawnia dziury (czerwień wewnątrz sylwetki) i resztki
tła (fragmenty pokoju na czerwieni). Sprawdź co najmniej 3 klatki: początek (po rozbiegu), środek,
moment najszybszego ruchu (machnięcie ręką, odwrócenie głowy). Dla włosów zrób wycinek 1:1
(`-crop 400x400+X+Y`), bo zmniejszony podgląd ukrywa obwódki.

### Przepis 6 — wideo zamiast PNG: ile kosztuje domyślny bitrate

Maska jako H.264 traci dokładność. Sprawdzone 02.10.2026 (75 klatek 720p, odniesienie = PNG):

| `--output-video-mbps` | plik | PSNR alfy | maks. błąd | tło z alfą > 0,02 |
|---|---|---|---|---|
| 1 (domyślnie) | 290 KB | 48,3 dB | 0,365 | 0,04% kadru |
| 8 | 1,49 MB | 61,9 dB | 0,114 | 0,00% |

Maks. błąd 0,365 przy 1 Mb/s to blok kompresji na krawędzi — widoczny jako „schodek” w włosach.
Do podglądu wystarczy 1 Mb/s; do kompozycji używaj PNG albo co najmniej `--output-video-mbps 8`.
Poza tym `yuv420p` przechowuje kolor w połowie rozdzielczości — kompozycja zapisana jako wideo ma
miększe krawędzie kolorowe niż złożona z PNG.

### Przepis 7 — długi materiał bez przerw w masce

Nie dziel filmu na kawałki do równoległego przetwarzania: każdy kawałek startuje z pustym stanem
rekurencyjnym i na granicach powstaje skok krawędzi. Wyjątek — granice ujęć: na cięciu montażowym
stan i tak jest bezużyteczny (sieć przez kilka klatek „pamięta” poprzednie ujęcie). Dlatego dla
filmu zmontowanego najpierw wykryj ujęcia (`scenedetect` w skillu `python-wideo`), potnij po
granicach i przetwórz każde ujęcie osobno — to poprawia pierwsze klatki po cięciu.

### Przepis 8 — mylące komunikaty błędów

- Nieistniejący plik wejściowy → `FileNotFoundError` ze śladem przez `ImageSequenceReader`/
  `os.listdir`: skrypt uznał ścieżkę za katalog klatek, bo nie znalazł pliku. Sprawdź literówkę.
- Zły checkpoint → `FileNotFoundError` przez `torch.serialization` — jednoznaczne.
- Brak wyjścia → `AssertionError: Must provide at least one output.`
- `--downsample-ratio 0` lub > 1 → `AssertionError` z zakresem (0, 1].
- Plik wyjściowy 0 B mimo kodu 0 → przerwany zapis (np. `timeout`); zawsze sprawdzaj `ffprobe9`
  (`nb_frames` = liczba klatek źródła) albo liczbę PNG.

## 6. Typowe błędy i jak je rozpoznać w wyniku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dziury, tło przebija przez ubranie | ds za wysoki albo ubranie w kolorze tła | ds według tabeli; przy kolorze tła — `sam3` z maską jako pomocą |
| fragmenty krzesła, stołu przy osobie | obiekt styka się z sylwetką | ręczna korekta maski (`magick`/`natronrenderer` z rotoskopią) |
| krawędź „pływa” między klatkami | ds za niski, szybki ruch, rozmycie ruchu | podnieś ds o krok; przy rozmyciu ruchu to ograniczenie metody |
| ciemna lub jasna obwódka na nowym tle | kolor starego tła w półprzezroczystych pikselach | erozja + lekkie rozmycie alfy (przepis 4) |
| schodki na krawędziach maski | wideo 1 Mb/s, `yuv420p` | PNG albo `--output-video-mbps 8` |
| montażysta widzi czarne tło | WebM odczytany dekoderem `vp9` lub PNG bez alfy (`--output-foreground`) | `-c:v libvpx-vp9`; kompozycja PNG = RGBA |
| maska rozjeżdża się z obrazem | VFR na wejściu albo inny klatkaż tła | `-vsync cfr`, jeden `-framerate` |
| zła maska w pierwszych klatkach | pusty stan rekurencyjny | rozbieg 1 s (przepis 4) |

## 7. Łączenie z innymi programami katalogu

- `ffmpeg9` (skill `ffmpeg-9`) — próbki, normalizacja klatkażu, kompozycja `alphamerge`/`overlay`,
  eksport ProRes 4444 i WebM z alfą.
- `magick` — podgląd na kontrastowym tle, wycinki 1:1, erozja/rozmycie maski w klatkach PNG.
- `rembg` — pojedyncze zdjęcia; `sam3` — obiekty inne niż człowiek albo wskazana osoba w tłumie
  (RVM wycina wszystkich ludzi w kadrze naraz — nie da się wybrać jednej osoby).
- `python-wideo` — `scenedetect` do podziału na ujęcia (przepis 7), MoviePy do składania.
- `natronrenderer` — dalsza kompozycja węzłowa i korekty, gdy `ffmpeg9` nie wystarcza.

## 8. Weryfikacja wyniku — lista kontrolna

1. Liczba klatek wyjścia = liczba klatek źródła (`ffprobe9 … nb_frames` albo `ls | wc -l`).
2. Rozdzielczość i klatkaż zgodne ze źródłem (`ffprobe9`).
3. `metryki_alfy.py`: pokrycie sensowne dla kadru, półprzezroczyste ≤ ~5%, migotanie bez skoków.
4. Podgląd na czerwonym tle 3 klatek + wycinek włosów 1:1 (przepis 5).
5. Dla plików z alfą: `magick identify -format %[channels]` → `srgba`; ProRes → `yuva444p…`;
   WebM → `alpha_mode=1` i odczyt dekoderem `libvpx-vp9`.

## 9. Licencja

Kod i wagi: **GPL-3.0** (plik `LICENSE` w katalogu programu). Przetwarzanie materiału klienta bez
dystrybucji samego kodu nie rodzi dodatkowych obowiązków; dystrybucja zmodyfikowanego RVM wymaga
udostępnienia źródeł na tej samej licencji. Odczyt historii repozytorium (`git log`) w
`/danaco-nexus/danaco-programs/wideo/rvm/program` kończy się `dubious ownership` — `LICENSE` czytaj zwykłym `head`.
