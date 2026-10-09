---
name: unisal
description: "UNISAL na serwerze Danaco (środowisko python-ocena, CPU) — przewiduje mapę uwagi widza (saliency): gdzie w kadrze skupi się wzrok w pierwszych sekundach, dla obrazów (banery, plansze, zrzuty stron) i sekwencji klatek wideo (model z pamięcią czasową). Wagi SALICON, DHF1K, Hollywood, UCFSports i dostrojone MIT1003 są na dysku. Mapa w skali szarości w rozmiarze oryginału, liczbowy udział uwagi w obszarze (np. przycisk CTA) i kolorowa nakładka do przeglądu. Sięgaj po ten skill przy „mapa uwagi (saliency): czy wzrok trafia w nagłówek i CTA”, „który wariant banera lepiej eksponuje przycisk”, „czy logo w reklamie jest zauważalne”, „mapa cieplna uwagi dla strony albo filmu”. Nie ocenia estetyki ani jakości obrazu — to python-ocena (pyiqa, CLIP) i ocena-estetyki."
---

# UNISAL — mapa uwagi widza (saliency) na CPU

UNISAL (Unified Image and Video Saliency Modeling, licencja Apache-2.0) to sieć, która przewiduje rozkład
uwagi wzrokowej na podstawie danych z eye-trackingu. Na serwerze Danaco to skrypt `run.py` (interfejs
python-fire) uruchamiany interpreterem środowiska `python-ocena`, z wagami w katalogu programu.

## 1. Do czego służy i kiedy go używać

- **Kontrola kompozycji przed publikacją**: czy przycisk CTA, nagłówek, logo przyciągają wzrok —
  mapa i liczba „jaki udział uwagi trafia w obszar” (przepisy 2–3). W próbie duże pomarańczowe CTA
  zebrało 38,6% uwagi przy 5,3% powierzchni (wskaźnik 7,27), małe szare — 2,4% przy 1,2% (1,97).
- **Porównanie wariantów** banerów i stron na tej samej mierze.
- **Zrzuty stron WWW** z Chrome bez okna → mapa uwagi → udział uwagi na przycisku (przepis 7).
- **Wideo**: klatki z ffmpeg, model uwzględnia poprzednie klatki (przepis 5).

### Kiedy NIE używać — alternatywy na tym serwerze

| Zadanie | Lepsze narzędzie |
|---|---|
| Ocena jakości i estetyki obrazu, zgodność z opisem | `python-ocena` (pyiqa, ImageReward, HPSv2.1, CLIP), `ocena-estetyki` |
| Porównanie z wzorcem po kompresji | `ssimulacra2`, `butteraugli`, `dssim` |
| Kontrast tekstu i tła (dostępność) | `apca-kontrast`; dla stron `pa11y`, `lighthouse` |
| Śledzenie konkretnego obiektu w filmie | `sam3` |
| Symulacja daltonizmu | `python-ocena` (daltonlens) |

UNISAL przewiduje uwagę „przeciętnego widza” — nie zna marki, kontekstu ani zadania odbiorcy. Traktuj mapę
jako sygnał wspomagający decyzję, nie wyrocznię.

## 2. Ścieżki na serwerze

| Element | Wartość |
|---|---|
| Interpreter | `python-ocena` → `/danaco-nexus/danaco-programs/bin/python-ocena` (skrypt `sh`: `exec /danaco-nexus/danaco-programs/obraz/ocena/srodowisko/bin/python "$@"`) — torch 2.14.0+cpu, OpenCV 5.0.0, fire |
| Program | `/danaco-nexus/danaco-programs/obraz/unisal/program/run.py` (+ pakiet `unisal/`, `LICENSE`, `README.md`) |
| Wagi | `…/program/training_runs/pretrained_unisal/weights_best.pth` i `weights_ft_mit1003.pth` (+ konfiguracje `*Dataset.json`, `Trainer.json`, `UNISAL.json`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/obraz.json`, wpis `python-ocena` (skill `ocena`); wywołanie: `python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path baner --is_video False` |
| Własny wpis | brak osobnego polecenia `unisal` — zawsze `python-ocena …/run.py` |
| Opis | `/danaco-nexus/danaco-programs/obraz/unisal/README.md` |

## 3. Pliki tymczasowe i pamięć podręczna

- UNISAL zapisuje wyniki **wewnątrz katalogu wejściowego**: `KATALOG/saliency/` obok `KATALOG/images/`.
  Katalog roboczy zakładaj więc w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`) albo w katalogu
  artefaktów projektu, nie w katalogu z oryginalnymi grafikami klienta.
- Wagi są lokalne; program nie pobiera niczego z sieci i nie zapisuje pamięci podręcznej torch (w próbach nic
  nie przybyło w `$TORCH_HOME`).
- Klatki wideo (ffmpeg) i zrzuty stron to pliki pośrednie — w `$TMPDIR`, usuwane po analizie.

## 4. Przegląd opcji i podkomend

`python-ocena …/run.py KOMENDA [argumenty]` — interfejs python-fire (flagi `--nazwa wartość`).

| Komenda | Działanie |
|---|---|
| `predictions_from_folder FOLDER_PATH IS_VIDEO [--source] [--train_id] [--model_domain]` | mapy dla plików z `FOLDER_PATH/images/` → `FOLDER_PATH/saliency/` |
| `generate_predictions`, `score_model`, `train`, `load_trainer` | praca na zbiorach treningowych (niepotrzebne w zadaniach) |
| `--help` | pomoc python-fire (`run.py predictions_from_folder --help`) |

| Parametr | Znaczenie |
|---|---|
| `--folder_path KATALOG` | katalog **bezpośrednio** zawierający `images/` |
| `--is_video False\|True` | niezależne obrazy albo sekwencja klatek z pamięcią czasową |
| `--source SALICON\|DHF1K\|Hollywood\|UCFSports\|MIT1003\|MIT300` | domena: domyślnie `SALICON` dla obrazów, `DHF1K` dla wideo; `MIT1003` ładuje osobne wagi dostrojone (`Fine-tuned MIT1003 weights loaded`) |
| `--train_id` | inny katalog w `training_runs` (domyślnie `pretrained_unisal`) |

Wynik: dla każdego pliku z `images/` plik o tej samej nazwie w `saliency/`, jednokanałowy (Grayscale), w rozmiarze
oryginału; jasność = przewidywana uwaga.

## 5. Przepisy krok po kroku

Sprawdzone 29.09.2026 w `$TMPDIR/unisal` przy obciążeniu serwera 50–60 (load average).

### Przepis 1. Dwa warianty banera

```bash
mkdir -p baner/images
magick -size 1200x628 gradient:'#0f172a-#1e3a8a' -fill white -font DejaVu-Sans-Bold -pointsize 64 \
  -annotate +60+180 'Nowa kolekcja jesień' -fill '#f59e0b' -draw 'roundrectangle 60,420 460,520 20,20' \
  -fill '#111827' -pointsize 44 -annotate +110+488 'Kup teraz' baner/images/a_duze_cta.png
magick -size 1200x628 gradient:'#0f172a-#1e3a8a' -fill white -font DejaVu-Sans-Bold -pointsize 64 \
  -annotate +60+180 'Nowa kolekcja jesień' -fill '#374151' -draw 'roundrectangle 980,560 1160,610 10,10' \
  -fill '#9ca3af' -pointsize 22 -annotate +1010+592 'Kup teraz' baner/images/b_male_cta.png
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path baner --is_video False --source SALICON
magick identify baner/saliency/*.png
```

Wynik: 5,0 s dla obu obrazów (w tym ładowanie modelu), `baner/saliency/a_duze_cta.png` i `b_male_cta.png`,
PNG 1200×628 Grayscale. W jednym wywołaniu podawaj wszystkie obrazy — model ładuje się raz.

### Przepis 2. Udział uwagi w obszarze (liczba zamiast oceny na oko)

```python
#!/usr/bin/env python3
"""udzial.py MAPA.png X0 Y0 X1 Y1 - udział uwagi (suma jasności mapy) w prostokącie wobec jego udziału w powierzchni."""
import sys
import numpy as np
from PIL import Image
m = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=np.float64)
x0, y0, x1, y1 = map(int, sys.argv[2:6])
uwaga = m[y0:y1, x0:x1].sum() / m.sum()
pole = (x1 - x0) * (y1 - y0) / m.size
print(f"uwaga w obszarze: {uwaga:.1%}, powierzchnia: {pole:.1%}, wskaźnik: {uwaga / pole:.2f}")
```

```bash
python-ocena udzial.py baner/saliency/a_duze_cta.png 60 420 460 520
python-ocena udzial.py baner/saliency/b_male_cta.png 980 560 1160 610
python-ocena udzial.py baner/saliency/a_duze_cta.png 60 100 1000 200      # nagłówek
```

| Obszar | Uwaga | Powierzchnia | Wskaźnik |
|---|---|---|---|
| duże CTA (wariant A) | 38,6% | 5,3% | 7,27 |
| małe szare CTA (wariant B) | 2,4% | 1,2% | 1,97 |
| nagłówek (wariant A) | 41,2% | 12,5% | 3,31 |

Wskaźnik > 1 oznacza, że obszar przyciąga więcej uwagi, niż wynika z jego rozmiaru. Porównuj warianty tym samym
prostokątem i tym samym `--source`.

### Przepis 3. Kolorowa nakładka do przeglądu

```bash
magick -size 1x256 gradient:black-'#1e40af' -size 1x256 gradient:'#1e40af'-'#f59e0b' \
  -size 1x256 gradient:'#f59e0b'-'#ef4444' -append -resize 1x256\! paleta.png
magick baner/images/b_male_cta.png \( baner/saliency/b_male_cta.png -colorspace gray paleta.png -clut \) \
  -compose blend -define compose:args=55 -composite kontrola-b.jpg
```

Wynik: baner z poświatą niebiesko-pomarańczowo-czerwoną tam, gdzie model przewiduje uwagę — w wariancie B
świeci nagłówek, a mały przycisk w rogu prawie wcale. Paleta `-clut` z trzech gradientów zamienia szarości
na kolory; bez niej nakładka szarej mapy tylko przyciemnia obraz.

### Przepis 4. Wagi MIT1003 — drugie zdanie modelu

```bash
cp -r baner baner-mit && rm -rf baner-mit/saliency
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path baner-mit --is_video False --source MIT1003
python-ocena udzial.py baner-mit/saliency/a_duze_cta.png 60 420 460 520
```

Wynik: w dzienniku `Fine-tuned MIT1003 weights loaded`; udział uwagi na dużym CTA 26,9% (wskaźnik 5,07) wobec
38,6% z SALICON — inna domena treningowa daje inne liczby, ale ten sam wniosek (CTA wyraźnie ponad średnią).
Do decyzji porównuj warianty w obrębie jednego `--source`.

### Przepis 5. Wideo z klatek

```bash
mkdir -p wideo/images
ffmpeg -v error -y -i film.mp4 -vf "fps=10,scale=640:-2" -frames:v 20 wideo/images/frame_%04d.jpg
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path wideo --is_video True --source DHF1K
ls wideo/saliency | wc -l
```

Wynik (klatki 640×360 z najazdu kamery na zdjęcie): 20 klatek w 6,7 s, 465 MB RAM; mapa dla **każdej** z 20 klatek
(`frame_0001.jpg`…). UNISAL nie czyta plików wideo — tylko klatki w `images/`. 8–10 kl/s wystarcza do oceny,
pełny klatkaż wydłuża czas proporcjonalnie. Poprzednia wersja skilla zmierzyła 1 min 54 s dla 20 klatek —
czas silnie zależy od rozmiaru klatek i obciążenia serwera.

### Przepis 6. Film z mapą uwagi obok oryginału

```bash
ffmpeg -v error -y -framerate 10 -i wideo/images/frame_%04d.jpg -framerate 10 -i wideo/saliency/frame_%04d.jpg \
  -filter_complex "[1:v]format=gray,format=yuv420p[m];[0:v][m]hstack" -c:v libx264 -pix_fmt yuv420p porownanie.mp4
```

Wynik: `porownanie.mp4` 1280×360 (dwa kadry 640×360 obok siebie), 20 klatek. Oryginał i mapa w jednym filmie —
do pokazania klientowi, gdzie „ucieka” wzrok. `-framerate` obu sekwencji musi być taki sam jak przy wycinaniu klatek.

### Przepis 7. Strona WWW: zrzut, mapa, udział uwagi na przycisku

```bash
mkdir -p strona/images
chrome --headless=new --no-sandbox --disable-gpu --window-size=1280,720 \
  --screenshot="$PWD/strona/images/strona.png" "file://$PWD/strona.html"
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path strona --is_video False
B=$(magick strona/images/strona.png -alpha off -fuzz 3% -fill '#ff0000' -opaque '#f59e0b' -fill black +opaque '#ff0000' -format '%@' info:)
echo "$B"                                         # 264x64+40+319  (ramka przycisku w kolorze #f59e0b)
python-ocena udzial.py strona/saliency/strona.png 40 319 304 383
```

Wynik: zrzut 1280×720 i mapa w 5,8 s łącznie; przycisk „Umów rozmowę” zebrał 16,3% uwagi przy 1,8% powierzchni
(wskaźnik 8,88). Ramkę elementu wyznacza kolor przycisku: wszystko w tym kolorze na czerwono, reszta na czarno,
`%@` podaje prostokąt. Uwaga: mapowanie „reszta na biało” zawodzi, gdy tło strony jest prawie białe (w próbie
wyszła ramka całej strony) — używaj koloru kontrastującego z tłem.

### Przepis 8. Błędna struktura katalogu — cichy brak wyniku

```bash
python-ocena …/run.py predictions_from_folder --folder_path baner/images --is_video False; echo $?   # 0!
ls baner/images            # pojawił się pusty katalog saliency, map brak
mkdir -p pusty/images && python-ocena …/run.py predictions_from_folder --folder_path pusty --is_video True
# IndexError: list index out of range  (kod 1)
```

W trybie obrazów wskazanie katalogu `images` zamiast jego rodzica kończy się kodem 0 i pustym `saliency/`
wewnątrz `images/` — sprawdzaj liczbę plików wynikowych. W trybie wideo pusty `images/` daje `IndexError`, kod 1.
Po pomyłce usuń pusty katalog `images/saliency`, bo przy kolejnym przebiegu zostałby potraktowany jak obraz wejściowy.

### Przepis 9. Wiele projektów — jeden katalog na zestaw

```bash
for d in kampania/*/; do
  [ -d "$d/images" ] || continue
  python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path "$d" --is_video False
  echo "$d: $(ls "$d/saliency" | wc -l) map"
done
```

Program przetwarza tylko `FOLDER_PATH/images/*`, nie podkatalogi — dla wielu zestawów pętla po katalogach
(każde wywołanie ładuje model od nowa, ok. 3–4 s).

### Przepis 10. Raport porównawczy wariantów

```bash
for f in baner/saliency/*.png; do n=$(basename "$f" .png); printf "%s: " "$n"; python-ocena udzial.py "$f" 60 420 460 520; done
```

Wynik: `a_duze_cta: uwaga w obszarze: 38.6% … wskaźnik: 7.27`, `b_male_cta: uwaga w obszarze: 0.0% … 0.00` —
w wariancie B w tym miejscu nie ma przycisku, więc obszar nie zbiera uwagi. Ten sam prostokąt ma sens tylko wtedy,
gdy element stoi w tym samym miejscu we wszystkich wariantach; gdy położenia się różnią, wyznacz ramki kolorem
(przepis 7) albo ze współrzędnych z pliku projektu (Figma, SVG).

### Przepis 11. Gdzie pada pierwszy rzut oka: środek i najjaśniejszy obszar

```python
#!/usr/bin/env python3
"""goraca.py MAPA.png [PROCENT] - środek ciężkości uwagi i ramka najjaśniejszych PROCENT pikseli (domyślnie 5)."""
import sys
import numpy as np
from PIL import Image
m = np.asarray(Image.open(sys.argv[1]).convert("L"), dtype=np.float64)
p = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
ys, xs = np.indices(m.shape)
cx, cy = (xs * m).sum() / m.sum(), (ys * m).sum() / m.sum()
prog = np.percentile(m, 100 - p)
yy, xx = np.nonzero(m >= prog)
print(f"środek uwagi: x={cx:.0f} y={cy:.0f}; najjaśniejsze {p:g}%: x {xx.min()}-{xx.max()}, y {yy.min()}-{yy.max()}")
```

| Mapa | Środek uwagi | Najjaśniejsze 5% pikseli |
|---|---|---|
| `a_duze_cta` (1200×628) | x=383, y=317 | x 102–807, y 134–523 (nagłówek i przycisk) |
| `b_male_cta` | x=520, y=187 | x 105–819, y 127–207 (tylko nagłówek) |
| `strona` (1280×720) | x=331, y=238 | x 95–674, y 151–398 |

Każda mapa jest normalizowana osobno (min 0, max 255; średnia 11,6–15,1), więc jasności nie porównuje się między
obrazami — porównuje się udziały (przepis 2) i położenie gorących obszarów. W wariancie B najjaśniejsze 5%
kończy się na y=207: przycisk przy dolnej krawędzi w ogóle nie trafia do strefy pierwszego spojrzenia.

### Przepis 12. Ta sama strona na telefonie

```bash
mkdir -p mobile/images
chrome --headless=new --no-sandbox --disable-gpu --window-size=390,844   --screenshot="$PWD/mobile/images/strona-390.png" "file://$PWD/strona.html"
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path mobile --is_video False
python-ocena udzial.py mobile/saliency/strona-390.png 40 403 304 467
```

Wynik: zrzut 390×844, przycisk w ramce `264x64+40+403`, 20,8% uwagi przy 5,1% powierzchni (wskaźnik 4,05) — mniej
niż na komputerze (8,88), bo na wąskim ekranie przycisk zajmuje większą część kadru i konkuruje z dłuższym
nagłówkiem. Oceniaj każdy punkt przerwania układu osobno.

### Przepis 13. Eksperyment: to samo CTA w innym miejscu

```bash
mkdir -p warianty/images && cp baner/images/a_duze_cta.png warianty/images/
magick -size 1200x628 gradient:'#0f172a-#1e3a8a' -fill white -font DejaVu-Sans-Bold -pointsize 64 \
  -annotate +60+180 'Nowa kolekcja jesień' -fill '#f59e0b' -draw 'roundrectangle 740,420 1140,520 20,20' \
  -fill '#111827' -pointsize 44 -annotate +790+488 'Kup teraz' warianty/images/c_cta_prawo.png
python-ocena /danaco-nexus/danaco-programs/obraz/unisal/program/run.py predictions_from_folder --folder_path warianty --is_video False
python-ocena udzial.py warianty/saliency/a_duze_cta.png 60 420 460 520      # 38,6%, wskaźnik 7,27
python-ocena udzial.py warianty/saliency/c_cta_prawo.png 740 420 1140 520   # 40,3%, wskaźnik 7,59
```

Ten sam przycisk (kolor, rozmiar, napis) przesunięty w prawo dostał podobny udział uwagi (40,3% wobec 38,6%) —
przy dużym kontraście o uwadze decydują przede wszystkim kolor i rozmiar, położenie zmienia wynik o kilka punktów.
Zmieniaj w eksperymencie jedną cechę naraz (kolor, rozmiar, położenie, tekst), inaczej nie wiadomo, co zadziałało.

### Jak UNISAL widzi obraz

W trybie obrazów (`FolderImageDataset` w `/danaco-nexus/danaco-programs/obraz/unisal/program/unisal/data.py`) wejście jest
skalowane do `out_size=(288, 384)` (wysokość × szerokość) z filtrem Lanczos, a mapa wraca do rozmiaru oryginału.
Drobne elementy (mały tekst w rogu dużego plakatu) po takim zmniejszeniu tracą szczegóły — do oceny małych
elementów kadruj fragment i analizuj go osobno. Obraz bardzo wąski albo bardzo wysoki (np. długa strona w jednym
zrzucie) jest zniekształcany proporcjonalnie — zrzuty stron rób w wysokości jednego ekranu.

## 6. Integracja z innymi programami serwera

- **`python-ocena`** (skill `ocena`): w tym samym środowisku pyiqa, ImageReward, HPSv2.1, CLIP — ocena jakości
  i zgodności z opisem obok mapy uwagi; `numpy`, `PIL` do własnych miar (przepis 2).
- **`magick`**: przygotowanie wariantów, nakładki (`-clut`), wyznaczanie ramek elementów po kolorze.
- **`chrome`** (Chrome for Testing) i **`playwright`**: zrzuty stron w zadanej szerokości (desktop, telefon)
  do analizy uwagi (przepis 7).
- **`ffmpeg`**: klatki z filmu i film porównawczy (przepisy 5–6).
- **`apca-kontrast`**, **`pa11y`**: dostępność — mapa uwagi nie zastępuje kontrastu.
- `bramka` nie dotyczy (to nie narzędzie do kodu).

## 7. Wydajność

| Pomiar (29.09.2026, load average 50–60) | Wynik |
|---|---|
| 2 banery 1200×628, SALICON | 5,0 s łącznie (ładowanie modelu ok. 3–4 s) |
| zrzut strony + mapa | 5,8 s |
| 20 klatek 640×360, DHF1K | 6,7 s, 465 MB RAM |
| 10 banerów 1200×628 w jednym wywołaniu | 33,6 s, 449 MB RAM (ok. 3 s na obraz po załadowaniu modelu, przy load average ok. 55) |
| `udzial.py`, `goraca.py` na mapie 1200×628 | ułamek sekundy |

- Najwięcej kosztuje ładowanie modelu — grupuj obrazy w jednym katalogu `images/`.
- Wideo: zmniejsz klatkaż (8–10 kl/s) i rozdzielczość klatek przed analizą.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Kod 0, brak map, pusty `images/saliency` | `--folder_path` wskazuje `images`, nie jego rodzica | wskaż katalog zawierający `images/`; usuń pusty `saliency` |
| `IndexError: list index out of range`, kod 1 (wideo) | brak klatek w `images/` albo zła ścieżka | `ffmpeg … images/frame_%04d.jpg`, poprawny katalog |
| Plik `.mp4` w `images/` nie jest analizowany | UNISAL nie dekoduje wideo | klatki z ffmpeg (przepis 5) |
| Nakładka szara, mało czytelna | mapa w skali szarości nałożona bez palety | `-clut` z paletą (przepis 3) |
| Ramka elementu obejmuje całą stronę | mapowanie kolorów z białym przy jasnym tle | koloruj element na czerwono, resztę na czarno (przepis 7) |
| Różne liczby dla tego samego obrazu | inny `--source` (SALICON vs MIT1003) | porównuj w jednym `--source` |
| Wyniki trafiają między oryginały klienta | `saliency/` powstaje w katalogu wejściowym | pracuj na kopii w `$TMPDIR` |

## 9. Checklista

- [ ] Kopie obrazów w `$TMPDIR/…/images/`, nie w katalogu oryginałów.
- [ ] `--folder_path` wskazuje rodzica `images/`; liczba map = liczba obrazów.
- [ ] Jeden `--source` dla porównywanych wariantów (domyślnie SALICON dla grafik, DHF1K dla wideo).
- [ ] Obszary (CTA, logo, nagłówek) opisane liczbowo (`udzial.py`), nie tylko na oko.
- [ ] Nakładka kolorowa dołączona do raportu dla człowieka.
- [ ] Wniosek traktowany jako wskazówka; kluczowe decyzje potwierdzone przez ludzi lub testy A/B.

## 10. Ścieżka nauki

1. **Pierwsza mapa.** Przepis 1 na własnym banerze; obejrzyj mapę i porównaj z oczekiwaniami.
2. **Liczby.** Przepis 2: udział uwagi w CTA i nagłówku; zmień kolor i rozmiar przycisku i zmierz różnicę.
3. **Prezentacja.** Przepis 3: nakładka z paletą; przygotuj zestaw „wariant A / wariant B”.
4. **Domeny.** Przepis 4: SALICON kontra MIT1003 na tych samych plikach.
5. **Strony i wideo.** Przepisy 5–7: klatki filmu, film porównawczy, zrzut strony z ramką przycisku.
6. **Automatyzacja.** Przepisy 8–10: kontrola struktury katalogów, pętla po zestawach, raport wariantów
   dla kampanii.

## 11. Licencja

UNISAL — Apache License 2.0 (`/danaco-nexus/danaco-programs/obraz/unisal/program/LICENSE`). Wagi trenowane na zbiorach
akademickich (SALICON, DHF1K, Hollywood-2, UCF Sports, MIT1003) — przed komercyjnym wykorzystaniem wyników
w raportach dla klienta sprawdź warunki tych zbiorów (niesprawdzone na serwerze).
