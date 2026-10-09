---
name: enfuse
description: "enfuse/enblend 4.2 i align_image_stack (Hugin 2025.0.1) — fuzja ekspozycji (naturalny „HDR” z bracketingu bez tonemappingu), stos ostrości (focus stacking) i wyrównanie klatek zrobionych z ręki, bez okna. Użyj, gdy pada „połącz zdjęcia z bracketingu”, „okno i wnętrze naraz poprawnie naświetlone”, „stos ostrości makro/produktu”, „klatki z ręki są przesunięte”. Uczy doboru wag (exposure/contrast/saturation, hard-mask) z pomiarem: jasność, odsetek wypalonych i zaczernionych pikseli, ssimulacra2 dla stosu ostrości, korelacja krawędzi przed i po wyrównaniu (skrypt w references). Pułapki: wynik ma kanał alfa, align wymaga detali i tych samych wymiarów, domyślne wyjście a.tif. Wywołanie RAW-ów: rawtherapee/darktable; tonemapping prawdziwego HDR: poza zakresem."
---

# enfuse, enblend, align_image_stack — fuzja ekspozycji i stos ostrości

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`enfuse` łączy kilka zdjęć tej samej sceny w jedno, biorąc z każdej klatki piksele „najlepsze” wg wag:
dobrze naświetlone (`exposure`), nasycone (`saturation`), ostre (`contrast`), bogate w detal
(`entropy`). Mieszanie odbywa się w piramidzie Laplace'a, więc przejścia są gładkie. Wynik to obraz
zwykłego zakresu (8/16 bit) — **bez tonemappingu i bez pliku HDR**, dlatego wygląda naturalnie.
`align_image_stack` (z Hugina) wyrównuje klatki przesunięte lub obrócone; `enblend` skleja panoramy
z maskami szwów (rzadziej potrzebny).

Kiedy sięgać:
- wnętrza z oknem, architektura, krajobraz pod światło — bracketing −2/0/+2 EV;
- makro i packshot z głębią ostrości większą niż daje obiektyw — seria z przesuwaną ostrością;
- seria z ręki (drobne przesunięcia) — najpierw wyrównanie.

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| jedno zdjęcie RAW z zapasem w światłach | `rawtherapee` (`HLRecovery`, krzywa) / `darktable` | często wystarcza bez bracketingu |
| ruchome obiekty między klatkami (ludzie, liście) | jedna klatka + korekta lokalna | fuzja da „duchy” |
| panorama z wielu kadrów | `hugin`/`enblend` z punktami kontrolnymi | inna geometria |
| zwykła korekta jasności | `vips`, `magick` | bez serii |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenia | `enfuse`, `enblend`, `align_image_stack` w `/danaco-nexus/danaco-programs/bin` |
| Wersje | `enfuse --version` → `enfuse 4.2`; `align_image_stack` 2025.0.1 (nie zna `--version` — numer w `--help`) |
| Wejście | TIFF/PNG/JPEG o **identycznych wymiarach**; najlepiej TIFF 16-bit z wywołania RAW |
| Wyjście | domyślnie `a.tif` — zawsze `-o`; TIFF 16-bit **RGBA (4 pasma, z kanałem alfa)** |
| Zasoby | 3 klatki 2000×1333 16-bit: 0,6 s, 2,4 s CPU, 175 MB RAM (`OMP_NUM_THREADS=8`); `align_image_stack` 3 klatki: 1,0 s, 82 MB |

Wielowątkowy (OpenMP) — ustaw `OMP_NUM_THREADS=8`, przy wsadach `nice -n 19`.

## 3. Wiedza dziedzinowa: wagi i ocena wyniku

| Zadanie | Wagi | Dlaczego |
|---|---|---|
| fuzja ekspozycji (domyślnie) | `--exposure-weight=1 --saturation-weight=0.2 --contrast-weight=0` | piksele bliskie środkowej szarości wygrywają |
| jaśniejszy wynik | `--exposure-optimum=0.6` (domyślnie 0.5) | przesuwa „ideał” ekspozycji w górę |
| stos ostrości | `--exposure-weight=0 --saturation-weight=0 --contrast-weight=1 --hard-mask` | wygrywa lokalnie najostrzejsza klatka, bez uśredniania |
| detal w teksturach | `--entropy-weight` 0,2–0,5 | uzupełnienie, nie podstawa |

Mieszanie wag „wszystko na 1” daje szarawe, bez wyrazu wyniki i półprzezroczyste nakładanie
nieostrych fragmentów.

**Ocena liczbami** (miniatura 600 px; „wypalone” = jasność > 99%, „zaczernione” = < 3%):

```bash
st(){ vips thumbnail "$1" m.jpg 600 2>/dev/null
  echo "$1 jasnosc=$(vips avg m.jpg 2>/dev/null)" \
    "wypalone%=$(magick m.jpg -colorspace Gray -threshold 99% -format '%[fx:mean*100]' info:)" \
    "zaczernione%=$(magick m.jpg -colorspace Gray -negate -threshold 97% -format '%[fx:mean*100]' info:)" \
    "kontrast=$(magick m.jpg -colorspace Gray -format '%[fx:standard_deviation*255]' info:)"; }
```

Dobra fuzja: wypalonych i zaczernionych ~0%, jasność bliska klatce 0 EV albo nieco wyższa, kontrast
nie mniejszy niż w klatce środkowej o więcej niż kilka punktów (spadek = efekt „mdłego HDR”). Do tego
wycinek 100% przy krawędziach okien i sylwetek — tam widać aureole i duchy.

## 4. Przepisy krok po kroku (sprawdzone 02.10.2026)

Bracketing przygotowany z prawdziwego RAW (Fujifilm X-T20, raw.pixls.us, CC0) przez RawTherapee:
`[Exposure] Compensation=-2/0/+2`, dłuższy bok 2000 px, TIFF 16-bit (skill `rawtherapee`).

### Przepis 1. Fuzja ekspozycji

```bash
export OMP_NUM_THREADS=8
enfuse -o fuzja.tif ev-2.tif ev0.tif ev2.tif
st ev0.tif; st fuzja.tif
```

| Plik | jasność | wypalone % | zaczernione % | kontrast |
|---|---|---|---|---|
| −2 EV | 46 | 0 | 2,47 | — |
| 0 EV | 93,7 | 0,01 | 0,17 | 49,0 |
| +2 EV | 165 | 15,9 | 0 | — |
| `enfuse` domyślnie | 105,3 | 0 | 0,02 | 46,3 |
| `--exposure-optimum=0.6` | 119,9 | 0 | 0 | 50,6 |
| `--contrast-weight=0.3 --saturation-weight=0` | 103,4 | 0 | 0,03 | 45,7 |

Fuzja usunęła zarówno wypalone, jak i zaczernione piksele. `exposure-optimum=0.6` dał jaśniejszy
obraz bez utraty kontrastu — dobry punkt startu dla wnętrz. Scena próbna miała umiarkowaną
rozpiętość tonalną; przy oknie w ciemnym wnętrzu różnice będą większe.

### Przepis 2. Wyrównanie klatek z ręki

```bash
align_image_stack -a wyr_ -m -C -c 30 ev-2.tif ev0.tif ev2.tif     # wyr_0000.tif …
enfuse -o fuzja.tif wyr_*.tif
```

Test: klatki przesunięte względem siebie o 4–10 px (wycinki z przesunięciem). Zgodność krawędzi
(korelacja map gradientu, `references/zgodnosc-krawedzi.py`) między klatkami −2 i +2 EV:

| Stan | zgodność krawędzi |
|---|---|
| bez wyrównania | 0,084 |
| `align_image_stack` (domyślnie 8 punktów kontrolnych) | 0,662 |
| `align_image_stack -c 30` | 0,723 |

```bash
PY=/danaco-nexus/danaco-programs/obraz/transparent-background/srodowisko/bin/python
for f in wyr_0000 wyr_0002; do vips colourspace $f.tif t.v srgb; vips extract_band t.v t1.v 0 --n 3; vips colourspace t1.v g-$f.png b-w; done
$PY /danaco-nexus/danaco-programs/katalog/skille/enfuse/references/zgodnosc-krawedzi.py g-wyr_0000.png g-wyr_0002.png
```

Log `align_image_stack -v` podaje `Number of good matches: 8, bad matches: 32` — przy klatkach o
różnej ekspozycji wiele dopasowań odpada; `-c 30` (więcej punktów) poprawia wynik. `-C` przycina do
części wspólnej (tu 1980×1320 → 1968×1312). Obrazy bez detali (gładkie płaszczyzny) kończą się
`No Feature Points` — wtedy statyw albo ręczne przesunięcie (`vips crop`). Klatki ze statywu:
pomiń wyrównanie.

### Przepis 3. Stos ostrości

```bash
enfuse --exposure-weight=0 --saturation-weight=0 --contrast-weight=1 --hard-mask -o stos.tif f1.png f2.png
```

Test: dwie klatki tego samego zdjęcia, w jednej rozmyta górna połowa, w drugiej dolna (σ=4).
ssimulacra2 względem ostrego oryginału:

| Wariant | ssimulacra2 |
|---|---|
| jedna klatka (pół rozmyte) | 6,9 |
| `enfuse` z wagami domyślnymi | 39,0 |
| `--contrast-weight=1` (miękka maska) | 61,8 |
| `--contrast-weight=1 --hard-mask` | **63,8** |

Domyślne wagi nie nadają się do stosu ostrości (uśredniają ostre z nieostrym). Przy prawdziwym makro
zmiana ostrości zmienia też lekko powiększenie — wyrównaj z `align_image_stack -m` (optymalizacja pola
widzenia) przed `enfuse`.

### Przepis 4. Wynik do dalszej pracy i do publikacji

```bash
vipsheader fuzja.tif                      # 2000x1333 ushort, 4 bands, rgb16 — z kanałem alfa
vips flatten fuzja.tif plaski.tif         # usuń alfę (krawędzie po -C bywają przezroczyste)
vips colourspace plaski.tif web.v srgb && vips copy web.v web.jpg[Q=85,strip]
```

16-bit TIFF zostaw do retuszu; na stronę — 8-bit sRGB i kompresja z pomiarem (skille `cwebp`,
`avifenc`, `jpegoptim`). `--compression=deflate` zmniejsza TIFF bezstratnie.

## 5. Pułapki

- **Ruch w scenie** → duchy (półprzezroczyste postacie, gałęzie). Wybierz jedną klatkę dla tego
  obszaru albo `--hard-mask` (ostrzejsze przejścia) i sprawdź wycinek.
- **Różne wymiary klatek** → natychmiastowy błąd; `vipsheader` na całej serii przed fuzją.
- **Brak punktów kontrolnych** (`No Feature Points`, `good matches: 0`) przy obrazach bez tekstury.
- **Domyślny plik `a.tif`** nadpisuje wynik poprzedniej serii — zawsze `-o`.
- **Kanał alfa w wyniku** — przed JPEG `vips flatten`.
- **Klatki 8-bit JPEG** łączą się poprawnie, ale cienie po fuzji mają mniej tonów — przy możliwości
  wywołaj RAW-y do 16-bit TIFF jednym profilem (te same balans bieli i krzywa).
- **Ostrzeżenia `VIPS-WARNING … Copyright contains null byte`** przy odczycie TIFF z RawTherapee —
  nieszkodliwe (przekieruj `2>/dev/null`).

## 6. Łączenie z innymi programami

- `rawtherapee`/`darktable` — wywołanie bracketingu jednym profilem do TIFF 16-bit (wejście).
- `exiftool` — kontrola, że klatki to jedna seria (`-ExposureCompensation`, `-DateTimeOriginal`).
- `jakosc-obrazu-metryki` (`ssimulacra2`) — porównanie wariantów wag.
- `cwebp`/`avifenc`/`jpegoptim` — publikacja.

## 7. Licencja

enblend/enfuse — GPL-2.0-or-later; align_image_stack (Hugin) — GPL-2.0-or-later. Wyniki należą do
właściciela zdjęć.
