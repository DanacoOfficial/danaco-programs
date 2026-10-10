---
name: enfuse
description: "Łączy serię zdjęć tej samej sceny w jedno metodą fuzji w piramidzie Laplace'a (Enfuse 4.2): fuzja ekspozycji z bracketingu bez tonemappingu i pliku HDR, czyli naturalnie wyglądające wnętrze z oknem albo krajobraz pod światło, oraz stos ostrości (focus stacking) dla makro i packshotu ostrego na całej głębi. Używaj zawsze, gdy pada „połącz zdjęcia z bracketingu”, „okno i wnętrze naraz poprawnie naświetlone”, „zdjęcie produktu ostre od przodu do tyłu”, „stos ostrości”, „połącz klatki z różną ostrością”. Klatki z ręki najpierw wyrównaj align_image_stack, panoramę z kadrów skleja enblend po rzutowaniu w hugin_executor, a pojedyncze RAW z zapasem w światłach wywołaj w rawtherapee albo darktable-cli."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0963
  program: enfuse
  dziedzina: obraz
  plik: SKILL.md
  wersja-programu: "4.2"
---

# enfuse

Z każdej klatki bierze piksele najlepsze według wag: dobrze naświetlone (`exposure`), nasycone
(`saturation`), ostre (`contrast`), bogate w detal (`entropy`), i miesza je w piramidzie Laplace'a,
więc przejścia są gładkie. Wynik ma zwykły zakres (8 albo 16 bitów), dlatego wygląda naturalnie,
bez „efektu HDR”.

## Kiedy `enfuse`, a kiedy inny program

| Sytuacja | Wybór |
|---|---|
| bracketing −2/0/+2 EV ze statywu | `enfuse` |
| ta sama seria z ręki | `align_image_stack -a`, potem `enfuse` |
| makro, packshot z serią przesuwanej ostrości | `enfuse` z wagami stosu ostrości |
| panorama z wielu kadrów | `hugin_executor` (rzutowanie), `enblend` (szwy) |
| jedno zdjęcie RAW z zapasem w światłach | `rawtherapee-cli`, `darktable-cli` |
| ruch w scenie (ludzie, liście) | jedna klatka i korekta lokalna — fuzja da duchy |

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `enfuse` → `/danaco-nexus/danaco-programs/bin/enfuse` (pakiet `enfuse`) |
| wersja | `enfuse --version` → `enfuse 4.2` |
| wejście | TIFF, PNG, JPEG o identycznych wymiarach; najlepiej TIFF 16-bit wywołany z RAW jednym profilem |
| wyjście | domyślnie `a.tif` — zawsze podawaj `-o`; wynik ma kanał alfa (`srgba`) |
| czas | 3 klatki 600×400: 0,2 s; wielowątkowy (OpenMP) — ustaw `OMP_NUM_THREADS=4` |

## Wagi

| Zadanie | Opcje | Dlaczego |
|---|---|---|
| fuzja ekspozycji | domyślne (`--exposure-weight=1 --saturation-weight=0.2 --contrast-weight=0`) | wygrywają piksele bliskie środkowej szarości |
| jaśniejszy wynik, wnętrza | `--exposure-optimum=0.6` | przesuwa „ideał” ekspozycji w górę |
| stos ostrości | `--exposure-weight=0 --saturation-weight=0 --contrast-weight=1 --hard-mask` | lokalnie wygrywa najostrzejsza klatka, bez uśredniania |
| detal faktur | `--entropy-weight=0.2…0.5` | uzupełnienie, nie podstawa |
| mniejszy TIFF | `--compression=deflate` | bezstratnie |

Wszystkie wagi na 1 dają szary, mdły obraz i półprzezroczyste nakładanie nieostrych fragmentów.

## Zasady

1. **Oceniaj liczbami.** `scripts/ocena.sh` podaje jasność, odsetek wypalonych i zaczernionych
   pikseli, kontrast i kanały. Dobra fuzja: wypalonych i zaczernionych blisko 0%, kontrast nie
   niższy od klatki 0 EV o więcej niż kilka punktów (spadek to „mdły HDR”). Potem obejrzyj wycinek
   100% przy krawędziach okien i sylwetek — tam widać aureole i duchy.
2. **Kanał alfa w wyniku.** Przed JPEG spłaszcz: `magick wynik.tif -alpha off …` albo `vips flatten`.
3. **Te same wymiary klatek** — inaczej błąd; sprawdź serię `magick identify` przed fuzją.
4. **Klatki z ręki wyrównaj.** Bez `align_image_stack` krawędzie się dublują.
5. **Wywołaj RAW-y jednym profilem** (ten sam balans bieli i krzywa) do TIFF 16-bit; klatki 8-bit
   JPEG działają, ale cienie po fuzji mają mniej tonów.
6. **Domyślny `a.tif` nadpisuje poprzedni wynik** — `-o` w każdym wywołaniu.

## Przepisy

Przepisy budują serię bracketingu z próbnego zdjęcia skryptem `scripts/seria-ekspozycji.sh`
(mnożenie w świetle liniowym: −2 EV = ×0,25, +2 EV = ×4, TIFF 16-bit).

### 1. Fuzja ekspozycji

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg zdjecie.jpg
bash "$SKILL_DIR/scripts/seria-ekspozycji.sh" zdjecie.jpg ev
OMP_NUM_THREADS=4 nice -n 10 enfuse -o fuzja.tif ev-2.tif ev0.tif ev+2.tif 2>/dev/null
bash "$SKILL_DIR/scripts/ocena.sh" ev0.tif ev+2.tif fuzja.tif
# oczekiwane: ev+2.tif jasnosc=216 wypalone=1.93%
# oczekiwane: fuzja.tif jasnosc=135 wypalone=0.00%
# oczekiwane: kanaly=srgba
```

Klatka +2 EV ma 1,93% wypalonych pikseli (niebo), fuzja żadnych, przy jasności i kontraście
klatki 0 EV (133 / 20,3 wobec 135 / 19,2).

### 2. Jaśniejsza fuzja do wnętrz

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg zdjecie.jpg
bash "$SKILL_DIR/scripts/seria-ekspozycji.sh" zdjecie.jpg ev >/dev/null
OMP_NUM_THREADS=4 enfuse --exposure-optimum=0.6 -o jasna.tif ev-2.tif ev0.tif ev+2.tif 2>/dev/null
bash "$SKILL_DIR/scripts/ocena.sh" jasna.tif
# oczekiwane: jasna.tif jasnosc=153 wypalone=0.00% czarne=0.01%
```

### 3. Stos ostrości

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
magick "$Z" \( +clone -crop 640x214+0+0 +repage -blur 0x4 \) -geometry +0+0 -composite ostry-dol.png
magick "$Z" \( +clone -crop 640x213+0+214 +repage -blur 0x4 \) -geometry +0+214 -composite ostra-gora.png
OMP_NUM_THREADS=4 enfuse -o domyslnie.tif ostry-dol.png ostra-gora.png 2>/dev/null
OMP_NUM_THREADS=4 enfuse --exposure-weight=0 --saturation-weight=0 --contrast-weight=1 --hard-mask -o stos.tif ostry-dol.png ostra-gora.png 2>/dev/null
for f in ostry-dol.png domyslnie.tif stos.tif; do
  magick "$f" -alpha off ocena.png
  echo "$f $(magick compare -metric PSNR "$Z" ocena.png null: 2>&1 | awk '{printf "%.0f dB", $1}')"
done
# oczekiwane: ostry-dol.png 30 dB
# oczekiwane: domyslnie.tif 32 dB
# oczekiwane: stos.tif 48 dB
```

Domyślne wagi prawie nie pomagają (uśredniają ostre z nieostrym); `--contrast-weight=1` bez
`--hard-mask` dało 42 dB. Przy prawdziwym makro zmiana ostrości zmienia też powiększenie —
wyrównaj klatki `align_image_stack -m`.

### 4. Seria z ręki: wyrównanie i fuzja

```bash przepis
Z=/danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg
i=0
for k in "+0+0 0.25" "+7+4 1" "+13+9 4"; do
  set -- $k
  magick "$Z" -crop "600x400$1" +repage -colorspace RGB -evaluate multiply "$2" -colorspace sRGB k$i.jpg
  i=$((i+1))
done
OMP_NUM_THREADS=4 align_image_stack -a wyr_ -C -c 30 k0.jpg k1.jpg k2.jpg 2>/dev/null | tail -n 1
OMP_NUM_THREADS=4 enfuse -o fuzja.tif wyr_*.tif 2>/dev/null
magick identify -format '%w x %h\n' fuzja.tif
# oczekiwane: Written aligned images to files with prefix "wyr_"
# oczekiwane: 584 x 389
```

`-C` przycina do części wspólnej (600×400 → 584×389). Bez wyrównania krawędzie palmy się dublują.

### 5. Wynik na stronę

```bash przepis
cp /danaco-nexus/danaco-programs/zasoby/zdjecia/unsplash-lite/podglad/-3qSsolbivo.jpg zdjecie.jpg
bash "$SKILL_DIR/scripts/seria-ekspozycji.sh" zdjecie.jpg ev >/dev/null
OMP_NUM_THREADS=4 enfuse --compression=deflate -o fuzja.tif ev-2.tif ev0.tif ev+2.tif 2>/dev/null
magick fuzja.tif -alpha off -depth 8 -quality 85 fuzja.jpg
magick identify -format '%m %[channels] %[depth]\n' fuzja.tif fuzja.jpg
# oczekiwane: TIFF srgba
# oczekiwane: JPEG srgb
```

16-bit TIFF zostaw do retuszu; na stronę JPEG albo WebP z kompresją dobraną metryką.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| duchy postaci, gałęzi | ruch między klatkami | jedna klatka w tym obszarze albo `--hard-mask` i kontrola wycinka |
| podwójne krawędzie | klatki z ręki | `align_image_stack -a` przed fuzją |
| mdły, szary obraz | wszystkie wagi ustawione na 1 | wagi z tabeli |
| przezroczyste brzegi, czarne tło w JPEG | kanał alfa wyniku | `-alpha off` albo `vips flatten` |
| `Warning: TIFFDecoder: no TIFFTAG_SAMPLEFORMAT` | TIFF z magick bez znacznika | nieszkodliwe; przekieruj `2>/dev/null` |

## Pliki paczki

- `scripts/seria-ekspozycji.sh` — próbna seria −2/0/+2 EV z jednego zdjęcia; do przepisów i do
  sprawdzenia wag przed pracą na prawdziwym bracketingu.
- `scripts/ocena.sh` — jasność, wypalone, zaczernione, kontrast i kanały; uruchamiaj na klatce 0 EV
  i na każdym wariancie fuzji.

## Powiązane programy

`align_image_stack` (wyrównanie), `enblend` (szwy panoram), `hugin_executor` (panorama),
`rawtherapee-cli`, `darktable-cli` (wywołanie RAW), `magick`, `vips` (spłaszczenie, eksport),
`ssimulacra2` (porównanie wariantów).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `enfuse` · danaco-id-0963 · plik `SKILL.md`
