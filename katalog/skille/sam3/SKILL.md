---
name: sam3
description: "sam3.cpp (EdgeTAM, SAM 2.1) na serwerze Danaco — maska pojedynczego obiektu na zdjęciu i śledzenie go przez cały film od kliknięcia (punkt), kilku punktów, punktu ujemnego albo ramki na pierwszej klatce, w pełni na CPU i bez sieci. Zwraca maski PNG 0/255 w rozmiarze źródła, podgląd PNG/MP4 z maską na czerwono i ocenę jakości `iou`; maski dalej łączy ffmpeg (alphamerge — obiekt na przezroczystym tle, rozmyte tło) i magick (wycięcie ze zdjęcia). Sięgaj po ten skill przy „maska obiektu na filmie do montażu albo efektu”, „śledzenie obiektu od punktu na 1. klatce”, „wytnij obiekt ze zdjęcia maską”, „segmentacja”, „SAM”, „rotoskopia bez ręcznego maskowania klatek”, „rozmyj tło za obiektem na filmie”."
---

# sam3.cpp — maski obiektów SAM 2.1 i EdgeTAM na CPU

`sam3` to wiersz poleceń dopisany na serwerze Danaco (`src/examples/cli.cpp`) do biblioteki sam3.cpp
(C++/GGML, implementacja modeli Segment Anything). Działa na CPU, bez Pythona i bez sieci. Na dysku są
dwa modele: EdgeTAM (szybszy) i SAM 2.1 Hiera Tiny (dokładniejszy).

## 1. Do czego służy i kiedy go używać

- **Wycięcie jednego wskazanego obiektu ze zdjęcia**: punkt (kliknięcie) albo ramka dają maskę PNG
  w rozmiarze oryginału; maskę nakłada się na zdjęcie jako kanał alfa (przepis 9).
- **Śledzenie obiektu przez film**: wskazujesz obiekt tylko na klatce 0, program zapisuje maskę dla
  każdej kolejnej klatki (`00000.png`, `00001.png`…) i opcjonalnie podgląd MP4. Maski służą potem do
  efektów w ffmpeg: rozmyte tło, obiekt na przezroczystym tle, podświetlenie (przepis 10).
- **Kilka hipotez dla niejednoznacznego kliknięcia** (`--multimask`): cały obiekt, część, detal —
  wybierasz maskę po ocenie `iou`.
- Liczby do automatyzacji: każda maska obrazu ma w wyniku `iou=` (szacunek jakości 0–1) i `area=`
  (procent kadru), każda klatka filmu — czas i `area` na stderr.

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Automatyczne usunięcie tła ze zdjęcia (produkt, portret) bez wskazywania obiektu | `rembg` (modele u2net, isnet, birefnet), `transparent-background` (InSPyReNet — dokładne krawędzie, włosy) |
| Dopracowanie przezroczystości krawędzi (włosy, futro) z trimapy | `pymatting` |
| Kluczowanie zielonego tła, kompozycja węzłowa, śledzenie punktów | `NatronRenderer` |
| Obróbka gotowych masek (piórko, erozja, dylatacja) | `magick`, `gmic` |
| Wiele obiektów naraz albo wykrywanie z opisu tekstowego („każdy kot”) | na serwerze brak modelu — sam3.cpp obsługuje SAM 3 z promptem tekstowym, ale pliku modelu SAM 3 nie ma w `/danaco-nexus/danaco-programs/modele/wideo/sam3`; nie pobieraj go bez zgody właściciela serwera |
| Montaż i render filmu z gotową maską | `melt` (skill `shotcut`), `ffmpeg` |

`sam3` śledzi **jeden** obiekt na przebieg. Kilka obiektów = kilka przebiegów z różnymi punktami
i sumowanie masek (`magick maska1.png maska2.png -compose Lighten -composite suma.png`).

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `sam3` → `/danaco-nexus/danaco-programs/bin/sam3` (dowiązanie, bez nakładki i bez zmiennych) |
| Program | `/danaco-nexus/danaco-programs/wideo/sam3/program/src/build/examples/sam3_cli` (ELF, zbudowany na serwerze) |
| Źródła i opis | `/danaco-nexus/danaco-programs/wideo/sam3/program/src` (`README.md` biblioteki, `examples/cli.cpp`, `LICENSE`); `/danaco-nexus/danaco-programs/wideo/sam3/README.md` — opis serwerowy |
| Modele | `/danaco-nexus/danaco-programs/modele/wideo/sam3/edgetam_f16.ggml` (29 MB, EdgeTAM RepViT), `sam2.1_hiera_tiny_f16.ggml` (79 MB, SAM 2.1 Hiera Tiny) |
| Obraz testowy | `/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg` (1200×1198) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`, wpis `sam3` (dział `wideo`, `status: dziala`, `zweryfikowano: 2026-09-29`); próba z rejestru: obraz kota, `--point 600,600` |
| Zależność | tryb `--video` woła `ffprobe` i `ffmpeg` z PATH (w sesji Danaco — ffmpeg 9.0.2 z `/danaco-nexus/danaco-programs/bin`, od 02.10.2026; bez PATH Danaco — systemowe `/usr/bin/ffmpeg`) |
| Pomocnicze binarki spoza PATH | w tym samym katalogu: `sam3_quantize` (kwantyzacja modelu), `sam3_benchmark`, `sam3_profile_edgetam`. README serwera każe wołać tylko polecenia z `/danaco-nexus/danaco-programs/bin` — traktuj je jako narzędzia zaawansowane (przepis 12) |

## 3. Pliki tymczasowe i pamięć podręczna

- Program nie ma pamięci podręcznej ani konfiguracji. Próba z `HOME` i `XDG_CACHE_HOME` ustawionymi na
  pusty katalog: po segmentacji katalog nadal pusty. Pisze wyłącznie do `--out` (tworzy go sam,
  `mkdir -p`) i do pliku `--overlay`.
- Model ładuje się w 20–40 ms (mapowanie pliku); nie ma sensu go nigdzie kopiować. Kwantyzowane
  warianty (przepis 12) zapisuj w `$TMPDIR` albo w projekcie, **nie** w `/danaco-nexus/danaco-programs/modele`.
- Maski filmu to jeden PNG na klatkę w rozmiarze klatki — film 1080p 25 kl/s × 60 s to 1500 plików.
  Próby i maski robocze trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`, czyszczony po 2 dniach),
  gotowe maski potrzebne do montażu — w katalogu projektu. Nigdy w `~` ani w katalogu programu.
- Podgląd MP4 powstaje w locie przez potok do `ffmpeg` (libx264, `-crf 20`, yuv420p, klatkaż źródła);
  pliki pośrednie nie powstają.

## 4. Przegląd opcji i podkomend

Składnia: `sam3 --model M.ggml (--image IMG | --video VID) --out KATALOG [opcje]`

| Opcja | Działanie (sprawdzone w `--help` i `cli.cpp`) |
|---|---|
| `--model PLIK` | model `.ggml` (EdgeTAM, SAM 2/2.1, SAM 3 visual); wymagany |
| `--image PLIK` | tryb obrazu (JPG/PNG) — jedna maska `mask.png` |
| `--video PLIK` | tryb filmu — śledzenie od klatki 0; dokładnie jedno z `--image`/`--video` |
| `--point X,Y` | punkt dodatni w pikselach oryginału; można powtarzać |
| `--neg X,Y` | punkt ujemny (to NIE jest obiekt); można powtarzać |
| `--box X0,Y0,X1,Y1` | ramka; można łączyć z punktami |
| `--out KATALOG` | obraz: `mask.png` (z `--multimask`: `mask_0.png`, `mask_1.png`…); film: `00000.png`… |
| `--overlay PLIK` | podgląd: PNG dla obrazu, MP4 dla filmu (maska na czerwono) |
| `--frames N` | przetwórz najwyżej N klatek filmu (domyślnie wszystkie) |
| `--threads N`, `-t N` | wątki CPU; domyślnie wszystkie rdzenie (32 na tym serwerze) |
| `--multimask` | tylko obraz: zapisz wszystkie kandydatki masek (zwykle 3) |
| `-h`, `--help` | pomoc, kod 0 |

Wyjście: stdout — `ścieżka  iou=0.784  area=47.7%` dla każdej maski obrazu, `KATALOG (N masks)` po filmie;
stderr — dziennik ładowania modelu, `segmentation: … ms`, `frame N  … ms  area …%`, `N frames in … s`.
Kody wyjścia: `0` sukces; `1` błąd argumentów, brak pliku, model, ffprobe, zapis; `2` — model nie znalazł
maski (obraz: `no mask found`) albo nie dodał obiektu na klatce 0 (film).

Maski: jednokanałowe PNG (Grayscale), wartości 0 i 255, zawsze w rozmiarze źródła. Model wewnętrznie
skaluje każdy obraz do 1024 px (`img_size = 1024`), więc czas prawie nie zależy od rozdzielczości.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 przy obciążeniu serwera 19–28 (load average), z `-t 4`, na obrazie `cat.jpg`
i na syntetycznym filmie z przepisu 5. Zmienne w przepisach:

```bash
M=/danaco-nexus/danaco-programs/modele/wideo/sam3
CAT=/danaco-nexus/danaco-programs/wideo/sam3/program/src/tests/cat.jpg
mkdir -p "$TMPDIR/sam3" && cd "$TMPDIR/sam3"
```

### Przepis 1. Maska obiektu z jednego kliknięcia

```bash
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn1 --point 600,600 --overlay wyn1/podglad.png -t 4
```

Wynik: `wyn1/mask.png  iou=0.784  area=47.7%`, 2,1 s łącznie, 443 MB RAM. Maska 1200×1198, Grayscale,
podgląd PNG 1200×1198 RGB. Na podglądzie głowa i przód kota są pokryte, z tyłu (lewa strona kadru)
maska jest dziurawa — `iou` poniżej ~0,8 zwykle oznacza właśnie takie niedoskonałości.
Współrzędne podaje się w pikselach **oryginału** (lewy górny róg = 0,0).

### Przepis 2. Lepsza maska: kilka punktów dodatnich albo model SAM 2.1

```bash
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn2 --point 600,400 --point 300,900 -t 4
sam3 --model $M/sam2.1_hiera_tiny_f16.ggml --image $CAT --out wyn2b --point 600,600 -t 4
```

Wynik: dwa punkty rozrzucone po obiekcie (głowa i tułów) — `iou=0.973 area=56.3%`, cały kot. Model
SAM 2.1 Tiny z jednym punktem — `iou=0.990 area=58.3%`, 2,8 s, 796 MB RAM. Najpierw dokładaj punkty
dodatnie na różnych częściach obiektu; gdy to nie wystarcza, przełącz model.

### Przepis 3. Punkt ujemny — tylko na tle

```bash
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn3 --point 600,600 --neg 600,300 -t 4
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn3b --point 600,600 --neg 60,700 -t 4
```

Wynik: punkt ujemny na czole kota (600,300) zniszczył maskę — `iou=0.079 area=0.3%`. Punkt ujemny na
futrze grzbietu (60,700) obciął maskę do samego pyska — `iou=0.595 area=14.6%`. `--neg` mówi modelowi
„to nie jest obiekt”, więc stawiaj go wyłącznie na tle, które maska błędnie obejmuje (np. podłoga,
sąsiedni przedmiot), nigdy na części obiektu.

### Przepis 4. Ramka i kandydatki masek

```bash
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn4 --box 300,300,900,900 -t 4
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn4b --box 300,300,900,900 --point 600,600 -t 4
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn4c --point 600,600 --multimask -t 4
```

Wynik: sama ramka — `iou=0.570 area=5.5%`; ramka + punkt — `iou=0.539 area=10.7%`; `--multimask` —
`mask_0.png iou=0.913 area=57.7%`, `mask_1.png iou=0.503 area=27.0%`, `mask_2.png iou=0.030 area=0.9%`.
Ramka, która przecina obiekt (tu środek kota), ogranicza maskę do fragmentu — rysuj ją z zapasem wokół
całego obiektu. Z `--multimask` wybieraj automatycznie maskę o najwyższym `iou`, nie pierwszy plik:

```bash
sam3 --model $M/edgetam_f16.ggml --image $CAT --out wyn4c --point 600,600 --multimask -t 4 2>/dev/null \
  | awk '{split($2,a,"="); print a[2], $1}' | LC_ALL=C sort -nr | head -1 | cut -d' ' -f2
```

(w tej próbie: `wyn4c/mask_0.png`). Nie używaj tu `sort -t=`: systemowy `sort` na serwerze to uutils
coreutils 0.10.0 i odrzuca taki separator (`separator must be exactly one character long: ''`).

### Przepis 5. Film próbny do nauki i testów

```bash
ffmpeg -v error -y -f lavfi -i "nullsrc=s=320x240:r=10:d=2,geq=r='if(lt(hypot(X-(60+100*T),Y-120),35),220,60+40*sin(X/9)*sin(Y/7))':g='if(lt(hypot(X-(60+100*T),Y-120),35),40,90+30*sin(X/11))':b='if(lt(hypot(X-(60+100*T),Y-120),35),40,70)'" \
  -c:v libx264 -pix_fmt yuv420p kolo.mp4
```

Czerwone koło o promieniu 35 px przesuwa się na teksturowanym tle ze środka x = 60 do x = 250 (y = 120),
20 klatek 320×240 przy 10 kl/s. Znane położenie obiektu pozwala sprawdzić śledzenie liczbowo (przepis 6).

### Przepis 6. Śledzenie obiektu — najpierw próbka klatek

```bash
sam3 --model $M/edgetam_f16.ggml --video kolo.mp4 --out wid5 --point 60,120 --frames 5 -t 4 2>&1 \
  | grep -E '^frame|frames in'
for f in wid5/0000{0..4}.png; do magick $f -format "%f %@\n" info:; done   # ramka maski: SxW+X+Y
```

Wynik: `frame 0 2395 ms area 5.8%` … `frame 4 2660 ms area 5.5%`, `5 frames in 12.6 s`, 507 MB RAM.
Ramki masek: klatka 1 `74x75+35+82`, klatka 4 `72x73+65+83` — zgodnie z ruchem koła (oczekiwane x 35–105
i 65–135). Klatka 0 (EdgeTAM) była za szeroka: `101x75+4+82` — maska objęła kawałek tła; SAM 2.1 Tiny
na tym samym filmie dał na klatce 0 dokładnie `70x70+26+86` (przepis 11). Zawsze zaczynaj od `--frames`
i obejrzyj maski, zanim puścisz cały materiał.

### Przepis 7. Cały film z podglądem MP4

```bash
sam3 --model $M/edgetam_f16.ggml --video kolo.mp4 --out wid20 --point 60,120 --overlay wid20.mp4 -t 4
ffprobe -v error -count_frames -select_streams v:0 \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames -of csv=p=0 wid20.mp4
ls wid20 | wc -l
```

Wynik: `20 frames in 47.2 s`, `wid20 (20 masks)`; podgląd `h264,320,240,10/1,20` — ta sama rozdzielczość,
klatkaż i liczba klatek co źródło; 20 plików PNG. Ostatnia maska `73x72+214+84` (oczekiwane x 215–285) —
obiekt śledzony do końca. Program czyta film z `-noautorotate`, więc film nagrany telefonem w pionie
z metadaną obrotu jest przetwarzany w orientacji zapisanej w strumieniu — współrzędne punktu podawaj
w tej orientacji (sprawdź `ffprobe … stream=width,height`).

### Przepis 8. Porównanie modeli i wybór do zadania

```bash
for m in edgetam_f16 sam2.1_hiera_tiny_f16; do
  /usr/bin/time -f "$m %e s %M KB" sam3 --model $M/$m.ggml --image $CAT --out cmp-$m --point 600,600 -t 4 2>&1 \
    | grep -E 'iou| s .*KB'
done
```

| Model | Obraz 1200×1198, 1 punkt, `-t 4` | Film 320×240, 5 klatek, `-t 8` |
|---|---|---|
| EdgeTAM f16 (29 MB) | 1,3–2,1 s, 441 MB, `iou=0.784` | 6,5 s (≈1,3 s/klatkę), klatka 0 z przeciekiem na tło |
| SAM 2.1 Tiny f16 (79 MB) | 2,8 s, 796 MB, `iou=0.990` | 14,6 s (2,4→3,4 s/klatkę, rośnie z pamięcią śledzenia), 833 MB, klatka 0 dokładna |

EdgeTAM wybieraj do długich filmów i szybkich prób, SAM 2.1 Tiny — gdy liczy się krawędź maski.

### Przepis 9. Obiekt ze zdjęcia na przezroczystym tle

```bash
magick $CAT wyn2b/mask.png -alpha off -compose CopyOpacity -composite kot.png
magick wyn2b/mask.png -blur 0x2 maska-mieka.png            # piórko 2 px na krawędzi
magick $CAT maska-mieka.png -alpha off -compose CopyOpacity -composite kot-miekki.png
magick identify -format '%wx%h %[channels] opaque=%[opaque]\n' kot.png
```

Wynik: `1200x1198 srgba 4.0 opaque=False` — PNG z kanałem alfa z maski. Maska sam3 ma twarde krawędzie
0/255; rozmycie `-blur 0x2` (albo `-morphology Erode Disk:1` przed nim, gdy maska wychodzi poza obiekt)
daje miękkie przejście przy wklejaniu na nowe tło.

### Przepis 10. Efekty na filmie: rozmyte tło, obiekt z przezroczystością

```bash
# ostry obiekt na rozmytym tle
ffmpeg -v error -y -i kolo.mp4 -framerate 10 -i wid20/%05d.png -filter_complex \
  '[1:v]format=gray[m];[0:v]split[a][b];[a]boxblur=8[tlo];[b][m]alphamerge[obj];[tlo][obj]overlay=format=auto,format=yuv420p' \
  -c:v libx264 -crf 20 rozmyte-tlo.mp4
# sam obiekt z kanałem alfa (WebM VP9)
ffmpeg -v error -y -i kolo.mp4 -framerate 10 -i wid20/%05d.png -filter_complex \
  '[1:v]format=gray[m];[0:v][m]alphamerge,format=yuva420p' \
  -c:v libvpx-vp9 -b:v 0 -crf 32 -auto-alt-ref 0 obiekt.webm
ffprobe -v error -show_entries stream_tags=alpha_mode -of csv=p=0 obiekt.webm     # 1
```

Wynik: `rozmyte-tlo.mp4` — 320×240, 20 klatek; `obiekt.webm` z `alpha_mode=1`. `-framerate` sekwencji
masek musi równać się klatkażowi źródła (tu 10), inaczej maski rozjadą się w czasie z obrazem.

### Przepis 11. Film z dokładniejszym modelem i kontrola każdej klatki

```bash
sam3 --model $M/sam2.1_hiera_tiny_f16.ggml --video kolo.mp4 --out wid5c --point 60,120 --frames 5 -t 8 2>&1 \
  | grep -E '^frame|frames in'
for f in wid5c/*.png; do magick $f -format "%f %[fx:mean*100]\n" info:; done    # % pikseli maski
```

Wynik: `frame 0 2363 ms area 5.0%` … `frame 4 3371 ms area 5.1%`, 14,6 s; ramki masek `70x70+26+86`
i `70x70+66+86` — koło o średnicy 70 px dokładnie. `%[fx:mean*100]` z magick daje ten sam udział maski
co `area` programu; nagły skok albo spadek między klatkami to sygnał zgubienia obiektu — wtedy podziel
film i zacznij śledzenie od nowa od klatki, na której obiekt znów jest dobrze widoczny (przytnij
`ffmpeg -ss … -i film.mp4 …` i wskaż punkt na pierwszej klatce wycinka).

### Przepis 12. Kwantyzacja modelu (zaawansowane, narzędzie spoza PATH)

```bash
Q=/danaco-nexus/danaco-programs/wideo/sam3/program/src/build/examples/sam3_quantize
$Q $M/edgetam_f16.ggml "$TMPDIR/sam3/edgetam_q8_0.ggml" q8_0        # typy: q4_0, q4_1, q8_0
sam3 --model "$TMPDIR/sam3/edgetam_q8_0.ggml" --image $CAT --out wyn12 --point 600,600 -t 4
```

Wynik: kwantyzacja w 0,04 s, plik 20 MB zamiast 29 MB; maska `iou=0.786 area=47.5%` (f16: 0,784 / 47,7%).
Czas w dwóch przebiegach naprzemiennych: q8_0 1,28 s i 2,09 s, f16 1,29 s i 1,78 s — bez zysku na
szybkości przy tym obciążeniu. Na tym serwerze kwantyzacja oszczędza tylko miejsce; `q4_*` nie
sprawdzano. README serwera zaleca wołanie wyłącznie poleceń z `/danaco-nexus/danaco-programs/bin` — ten przepis
jest dla eksperymentów, a wynik nie trafia do katalogu modeli.

## 6. Integracja z innymi programami serwera

- **`ffmpeg`/`ffprobe`**: `sam3 --video` sam korzysta z nich przez potoki (dekodowanie klatek do RGB24,
  kodowanie podglądu). Po śledzeniu — `alphamerge`, `overlay`, `boxblur` (przepis 10), przycinanie
  filmu przed śledzeniem (`-ss`, `-t`), zmniejszenie rozdzielczości nie przyspiesza sam3 (wewnętrznie
  zawsze 1024 px), ale skraca dekodowanie i kodowanie podglądu.
- **`magick`**: wycięcie obiektu (CopyOpacity), piórko i morfologia masek, suma masek kilku obiektów
  (`-compose Lighten`), odwrócenie maski (`-negate`) do efektów na tle, ramka obiektu (`%@`).
- **`gmic`**: bardziej zaawansowane filtry masek (wygładzanie krawędzi z zachowaniem kształtu).
- **`rembg`/`transparent-background`**: gdy obiekt to „główny motyw zdjęcia”, wynik bez wskazywania;
  sam3 — gdy trzeba wskazać konkretny obiekt wśród wielu albo śledzić go w czasie.
- **`pymatting`**: z maski sam3 można zrobić trimapę (`magick maska.png -morphology Erode Disk:5` jako
  pewny obiekt, `Dilate` jako granica) i policzyć miękką alfę dla włosów/futra (niesprawdzone w tej sesji).
- **`melt`/`NatronRenderer`**: montaż i kompozycja filmu, do którego maski z sam3 dają warstwę
  (sekwencja PNG jako klip).
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, load average 19–28) | Wynik |
|---|---|
| obraz 1200×1198, EdgeTAM, wątki 1 / 2 / 4 / 8 / 16 | 4,88 / 2,83 / 1,65 / 1,20 / 0,95 s; ok. 440 MB RAM niezależnie od wątków |
| obraz, SAM 2.1 Tiny, `-t 4` | 2,8 s, 796 MB |
| film 320×240, EdgeTAM, `-t 4` | 2,4–2,7 s na klatkę; 20 klatek w 47 s; 507 MB |
| film 320×240, EdgeTAM, `-t 8` | 5 klatek w 6,5 s |
| film 320×240, SAM 2.1 Tiny, `-t 8` | 2,4→3,4 s na klatkę (rośnie), 833 MB |
| ładowanie modelu | 20–40 ms |

- Koszt klatki filmu to głównie kodowanie obrazu (model zawsze skaluje do 1024 px) plus uwaga pamięci
  śledzenia — rozdzielczość źródła prawie nie zmienia czasu. Szacuj budżet jako klatki × czas klatki:
  film 25 kl/s × 10 s = 250 klatek ≈ 5–11 min EdgeTAM przy `-t 4`–`-t 8`.
- Domyślnie program bierze wszystkie 32 rdzenie. Na współdzielonym serwerze dawaj `-t 4`–`-t 8`
  i uruchamiaj długie przebiegi przez `nice -n 19 timeout …`.
- Obniż klatkaż przed śledzeniem, gdy obiekt porusza się wolno: `ffmpeg -i film.mp4 -vf fps=10 …`
  (mniej klatek = proporcjonalnie krócej); maski wróć do pełnego klatkażu w montażu, powielając klatki
  (niesprawdzone jakościowo — przy szybkim ruchu maska będzie się spóźniać).

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `give at least one --point or a --box`, kod 1 | brak promptu | dodaj `--point X,Y` albo `--box` |
| `bad point, use X,Y` / `bad box, use X0,Y0,X1,Y1`, kod 1 | zły zapis współrzędnych (np. średnik, spacja) | liczby oddzielone przecinkiem, bez spacji |
| maska zajmuje dziwnie dużo przy punkcie spoza kadru (np. `--point 5000,5000` dało `iou=0.693 area=39.1%`, kod 0) | program nie sprawdza zakresu współrzędnych | sprawdź wymiary (`magick identify`, `ffprobe`) i podawaj punkty w pikselach oryginału |
| maska prawie pusta (`area` < 1%) po dodaniu `--neg` | punkt ujemny na części obiektu | `--neg` tylko na tle (przepis 3) |
| maska obejmuje tylko fragment obiektu | ramka przecina obiekt albo jeden punkt na niejednoznacznym miejscu | ramka z zapasem, kilka `--point`, `--multimask`, SAM 2.1 (przepisy 2, 4) |
| `cannot load model …` (`failed to open`), kod 1 | zła ścieżka modelu | pełna ścieżka `/danaco-nexus/danaco-programs/modele/wideo/sam3/…ggml` |
| `sam3_load_image: failed to load '…'`, kod 1 | brak pliku lub nieobsługiwany format | JPG albo PNG; inne formaty przekonwertuj `magick` |
| `…: No such file or directory` + `ffprobe failed`, kod 1 | brak pliku filmu | popraw ścieżkę |
| `cannot create …` (`mkdir: …`), kod 1 | katalog `--out` nie do utworzenia | katalog w `$TMPDIR` lub projekcie |
| `no mask found`, kod 2 / `could not add the object on frame 0`, kod 2 | model nie znalazł obiektu przy tym prompcie | inny punkt, ramka, drugi model |
| maska „ucieka” na tło w kolejnych klatkach | zasłonięcie, szybki ruch, podobne tło | przytnij film i zacznij od nowa od dobrej klatki (przepis 11); SAM 2.1 Tiny |
| maski przesunięte w czasie po złożeniu w ffmpeg | `-framerate` sekwencji PNG inny niż klatkaż źródła | ten sam klatkaż (przepis 10) |
| serwer przeciążony, inne zadania zwalniają | domyślnie wszystkie rdzenie | `-t 4`–`-t 8`, `nice -n 19` |

## 9. Checklista

- [ ] Wymiary źródła znane (`magick identify` / `ffprobe`), punkty i ramka w pikselach oryginału, w kadrze.
- [ ] Punkty dodatnie na obiekcie (najlepiej 2–3 w różnych częściach), ujemne wyłącznie na tle.
- [ ] Obraz: sprawdzone `iou` (poniżej ~0,8 — popraw prompt lub model) i podgląd `--overlay`.
- [ ] Film: najpierw `--frames 5`–`10` i kontrola masek (ramka `%@`, udział `%[fx:mean*100]`), dopiero potem całość.
- [ ] Budżet czasu policzony (klatki × 1,3–3,4 s), `-t` ograniczone, długie przebiegi z `timeout` i `nice`.
- [ ] Liczba masek = liczba klatek źródła; podgląd MP4 ma te same wymiary i klatkaż.
- [ ] Przy złożeniu w ffmpeg `-framerate` sekwencji masek = klatkaż źródła.
- [ ] Wyniki robocze w `$TMPDIR`, docelowe w projekcie; nic w `~` ani w katalogach programów i modeli.
- [ ] Kod wyjścia obsłużony: 2 = brak maski (inny prompt), 1 = błąd wejścia.

## 10. Ścieżka nauki

1. **Pierwsza maska.** Przepis 1 na `cat.jpg`: zmieniaj punkt (głowa, łapa, tło) i zapisuj `iou`
   oraz `area`; obejrzyj podgląd (zmniejsz go `magick … -resize 400x`), żeby skojarzyć liczby z wyglądem.
2. **Prompty.** Przepisy 2–4: kilka punktów, punkt ujemny na tle i na obiekcie, ramka ciasna i z zapasem,
   `--multimask` z automatycznym wyborem najlepszego `iou`. Cel: wiedzieć, który prompt naprawia jaki błąd.
3. **Śledzenie.** Przepisy 5–7: film próbny ze znanym ruchem, próbka `--frames 5`, liczbowa kontrola
   ramek masek, potem całość z podglądem.
4. **Wybór modelu i wydajność.** Przepisy 8 i 11 oraz tabela z sekcji 7: zmierz oba modele na własnym
   materiale przy `-t 4` i `-t 8`, policz budżet dla filmu docelowego.
5. **Użycie masek.** Przepisy 9–10: obiekt na przezroczystym tle, rozmyte tło, WebM z alfą; dodaj piórko
   i erozję masek w `magick`.
6. **Zaawansowane.** Kilka obiektów (kilka przebiegów i suma masek), wznawianie śledzenia po zgubieniu
   obiektu, kwantyzacja (przepis 12), trimapa dla `pymatting` z maski sam3.

## 11. Licencja

sam3.cpp — licencja MIT (`/danaco-nexus/danaco-programs/wideo/sam3/program/src/LICENSE`, © 2025–2026 Pierre-Antoine
Bannier); wiersz poleceń `cli.cpp` dopisano na serwerze. Wagi modeli EdgeTAM i SAM 2.1 pochodzą od Meta.
