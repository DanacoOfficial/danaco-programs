---
name: darktable
description: "darktable-cli 5.6.1 — wywoływanie zdjęć RAW (NEF, CR2/CR3, ARW, RAF, DNG, ORF, RW2…) i wsadowy eksport bez okna do JPEG, PNG, TIFF 16-bit, WebP, AVIF z profilem ICC (sRGB, AdobeRGB, P3), skalowaniem i stylami. Użyj, gdy pada „wywołaj RAW-y z sesji”, „zdjęcia z aparatu do JPEG na stronę”, „seria RAW pod druk w AdobeRGB”, „nałóż jeden wygląd na całą sesję”, „dlaczego RAW wyszedł prześwietlony”. Uczy wyboru potoku (scene-referred/sigmoid albo display-referred), korekty ekspozycji bez GUI (styl w bazie), pułapek: kompensacja ekspozycji z EXIF, style dokładane do historii, blokada bazy przy równoległych procesach, cicha zmiana nazwy na _01, brak EXIF w wyniku. Prostsza alternatywa z tekstowym profilem: rawtherapee; nie-RAW bez korekty koloru: vips/magick."
---

# darktable-cli — wywoływanie RAW i wsadowy eksport bez okna

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`darktable-cli` to silnik darktable bez interfejsu: wczytuje RAW (albo JPEG/TIFF/PNG), odtwarza historię
edycji (domyślną, z pliku XMP albo ze stylu), renderuje i zapisuje wynik. Plik RAW nigdy nie jest
zmieniany. Na tym serwerze nie ma okna, więc **wszystko, co w GUI robi się suwakiem, tu robi się
przez: wybór potoku (`--conf`), styl (`--style`) albo gotowy XMP** — patrz przepisy.

Kiedy sięgać:
- seria RAW z sesji (produkt, wnętrza, reportaż) do JPEG/WebP/AVIF na stronę albo do TIFF pod druk;
- spójny wygląd całej serii (ten sam styl na setki zdjęć);
- RAW z aparatów, których inne narzędzia na serwerze nie czytają (vips, magick, sharp nie dekodują RAW).

Kiedy NIE — i czym:

| Sytuacja | Narzędzie | Dlaczego |
|---|---|---|
| prosty, przewidywalny wsad RAW z ustawieniami w pliku tekstowym (ekspozycja, krzywa, rozmiar w `.pp3`) | `rawtherapee-cli` (skill `rawtherapee`) | każdą wartość wpiszesz tekstem; darktable trzyma parametry modułów binarnie |
| JPEG/PNG bez korekty koloru (skalowanie, format) | `vips`, `magick` | bez narzutu 0,4–1 GB RAM i 1–2 s na plik |
| fuzja ekspozycji, stos ostrości z kilku klatek | `enfuse` (po wywołaniu klatek tutaj) | darktable-cli eksportuje pojedyncze pliki |
| sterowanie żywą sesją darktable (oceny, moduły, maski) | `darktable-mcp` | wymaga uruchomionego GUI z wtyczką |
| kompresja gotowego JPEG/PNG | `jpegoptim`, `oxipng`, `cwebp`, `avifenc` | darktable koduje „po swojemu”, bez kontroli rozmiaru |

## 2. Uruchamianie na serwerze

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| Polecenie | `darktable-cli` → `/danaco-nexus/danaco-programs/grafika/darktable/program/app/usr/bin/darktable-cli` |
| Wersja | `darktable-cli --version` → `darktable 5.6.1` |
| Style z wydania | `/danaco-nexus/danaco-programs/grafika/darktable/program/app/usr/share/darktable/styles/` — 534 pliki `.dtstyle` (510 „camera styles” per model + 24 przykładowe) |
| Konfiguracja | domyślnie `~/.config/darktable` (baza `data.db`, `library.db`, `darktablerc`) — **zawsze podawaj własny `--core --configdir`** |
| Wzorzec | `darktable-cli WEJŚCIE [PLIK.xmp] WYJŚCIE [opcje] --core --configdir KAT [--conf klucz=wartość]` |

`--core` musi stać **po** opcjach darktable-cli — wszystko za nim trafia do silnika (`--configdir`,
`--conf`, `-d pipe`). Bez `--configdir` program zapisuje bazy w `~/.config/darktable`, a na tym serwerze
`~` jest tylko do konfiguracji kont — trzymaj katalog konfiguracji w `$TMPDIR` albo w projekcie:

```bash
DT=$TMPDIR/dt-konf; mkdir -p "$DT"
darktable-cli zdjecie.nef wynik.jpg --core --configdir "$DT"
```

Pierwsze uruchomienie z nowym katalogiem tworzy `data.db` i **importuje do niej wszystkie 534 style**
z wydania (sprawdzone: `sqlite3 $DT/data.db 'select count(*) from styles'` → 534). Program nie zapisuje
nic obok pliku RAW (żadnego `.xmp`) — źródła zostają nietknięte.

Zasoby (zmierzone `/usr/bin/time` na 32 rdzeniach): NEF 6 Mpx (Nikon D40) — 1,4 s, 12 s CPU, 0,4 GB RAM;
RAF 24 Mpx (Fujifilm X-T20, X-Trans) — 1,85 s, 19 s CPU, 1,1 GB RAM. Przy `OMP_NUM_THREADS=8`: 2,8 s
i 9,4 s CPU; przy `4`: 3,7 s i 8,8 s CPU. Na współdzielonym serwerze ustaw `OMP_NUM_THREADS=8`
(prawie połowa CPU mniej, czas +50%) i `nice -n 19` przy wsadach.

## 3. Wiedza dziedzinowa: co decyduje o jakości wywołania

**Potok (workflow).** darktable 5.x domyślnie używa potoku *scene-referred (sigmoid)*: moduł `exposure`
podnosi ekspozycję o +0,7 EV i **dodatkowo kompensuje korektę ekspozycji zapisaną w EXIF**, potem
`sigmoid` mapuje tony do ekranu. Zmieniasz go kluczem `plugins/darkroom/workflow`:

| Wartość `--conf plugins/darkroom/workflow=…` | Co dostajesz | Kiedy |
|---|---|---|
| `scene-referred (sigmoid)` (domyślnie) | naturalny kontrast, miękkie światła | zdjęcia naświetlone „normalnie” (korekta EV = 0) |
| `scene-referred (filmic)` | podobnie, starszy mapper | zgodność ze starymi XMP |
| `display-referred (legacy)` | krzywa bazowa jak w aparacie | wygląd zbliżony do JPEG z aparatu, zdjęcia z ujemną korektą EV |
| `none` | bez krzywej tonalnej, płasko, ciemniej | materiał do dalszej gradacji |

Sprawdzone 02.10.2026 — średnia jasność (`vips avg`, 0–255) po zmniejszeniu do 600 px:

| Plik | JPEG z aparatu | sigmoid (domyślnie) | display-referred | none | RawTherapee (domyślnie) |
|---|---|---|---|---|---|
| Nikon D40, korekta EXIF **−3 EV** | 127 | **212** (prześwietlony, wyblakły) | 137 | 117 | 114 |
| Fuji X-T20, korekta EXIF 0 | 122 | 116 | — | — | 94 |

Wniosek: **zanim puścisz serię, odczytaj korektę ekspozycji z EXIF.** Fotograf, który chronił światła
(−1…−3 EV), dostanie z domyślnego potoku jasne, wyblakłe zdjęcia — wybierz wtedy `display-referred`
albo dołóż styl z ujemnym EV (przepis 5).

```bash
exiftool -s -ExposureCompensation -ISO -ExposureTime -FNumber -Model sesja/*.nef
```

**Balans bieli.** Bez XMP darktable bierze balans zapisany przez aparat („as shot”) i adaptację
chromatyczną `channelmixerrgb` — przy świetle mieszanym poprawka wymaga XMP z GUI.

**Kolor wyjściowy.** Domyślnie sRGB (osadzony profil „sRGB”, sprawdzone `exiftool -ProfileDescription`).
Web → sRGB; druk → `--icc-type ADOBERGB` i TIFF 16-bit; ekrany P3 → `DISPLAY_P3` (ale przeglądarka bez
zarządzania barwą pokaże go źle — na strony zostaw sRGB).

**Kryteria dobrego wyniku:**
- jasność i kontrast zbliżone do intencji fotografa (porównaj z podglądem JPEG osadzonym w RAW, przepis 2);
- brak wypalonych świateł nieba i „zabrudzonych” cieni (histogram, przepis 9);
- jednolity wygląd całej serii (ten sam potok, ten sam styl, ten sam profil);
- właściwy profil ICC osadzony w pliku i właściwe metadane (darktable domyślnie ich nie przenosi — przepis 8).

## 4. Opcje istotne w praktyce

| Opcja | Znaczenie |
|---|---|
| `--width N` / `--height N` | maksymalne wymiary (proporcje zachowane; 0 = pełne) |
| `--out-ext jpg\|png\|tif\|webp\|avif\|exr\|jxl` | format niezależnie od nazwy wyjścia |
| `--hq 1` | wysokiej jakości skalowanie (domyślnie włączone) |
| `--upscale 0` | nie powiększaj ponad oryginał (domyślnie) |
| `--style "PEŁNA NAZWA"` | styl z bazy `data.db` — nazwa wewnętrzna, nie nazwa pliku (przepis 4) |
| `--style-overwrite` | styl zastępuje całą domyślną historię zamiast być dopisany |
| `--icc-type SRGB\|ADOBERGB\|DISPLAY_P3\|LIN_REC2020\|…` | profil wyjścia (`darktable-cli --help icc-type`) |
| `--icc-file plik.icc`, `--icc-intent` | własny profil, intencja |
| `--apply-custom-presets 0` | nie stosuj własnych presetów z bazy (zalecane przy kilku instancjach) |
| `--core --conf klucz=wartość` | dowolne ustawienie silnika (jakość, głębia, potok) |
| `--core -d pipe` | wypisuje kolejne moduły potoku — diagnostyka „co zostało zastosowane” |

Klucze `--conf` sprawdzone w `darktablerc` tej wersji: `plugins/imageio/format/jpeg/quality` (domyślnie
95, próbkowanie 4:4:4), `plugins/imageio/format/tiff/bpp` (8; daj 16), `plugins/imageio/format/png/bpp`
(8), `plugins/imageio/format/avif/quality` (90), `plugins/darkroom/workflow`.

## 5. Przepisy krok po kroku (sprawdzone 02.10.2026)

Próbki: `DSC_1842.NEF` (Nikon D40) i plik RAF z Fujifilm X-T20 z bazy raw.pixls.us (CC0,
`https://raw.pixls.us/data/<Marka>/<Model>/`, pobranie przez `curl -L`). Katalog prób w `$TMPDIR`.

### Przepis 1. Pierwszy eksport i kontrola

```bash
DT=$TMPDIR/dt-konf; mkdir -p "$DT"
darktable-cli d40.nef wynik.jpg --core --configdir "$DT"
# notice: no XMP sidecar file nor library path provided, using default settings for export
# [export_job] exported to `wynik.jpg'
vipsheader wynik.jpg     # wynik.jpg: 3038x2014 uchar, 3 bands, srgb, jpegload  (2,5 MB, jakość 95)
```

Wymiary wyniku to obszar aktywny matrycy, nie wartość z EXIF (D40: 3038×2014; X-T20: 6034×4032 zamiast
6000×4000). Kod 0 i wiersz `exported to` są jedynym potwierdzeniem — sprawdzaj oba.

### Przepis 2. Porównanie z podglądem z aparatu (szybka kontrola ekspozycji)

```bash
exiftool -b -JpgFromRaw d40.nef > aparat.jpg      # Nikon; Fuji/Sony/Canon: -PreviewImage
vips thumbnail aparat.jpg a.jpg 600; vips thumbnail wynik.jpg w.jpg 600
echo "aparat $(vips avg a.jpg)  darktable $(vips avg w.jpg)"
vips arrayjoin "a.jpg w.jpg" porownanie.jpg --across 2   # obejrzyj obok siebie
```

Różnica średniej o więcej niż ~25 (w skali 0–255) to sygnał, że potok albo ekspozycja nie pasują do
intencji — na D40 z korektą −3 EV było 127 vs 212.

### Przepis 3. Wybór potoku dla serii

```bash
darktable-cli d40.nef wynik.jpg --core --configdir "$DT" --conf "plugins/darkroom/workflow=display-referred (legacy)"
```

Zmierzone: średnia 137 (aparat 127) zamiast 212. Ustawienie zapisuje się w `darktablerc` danego
`--configdir` — dla innej serii użyj innego katalogu albo podawaj `--conf` za każdym razem.

### Przepis 4. Style z wydania — pełna nazwa wewnętrzna

Nazwa pliku `examples_colors_faded.dtstyle` **nie działa** jako `--style examples_colors_faded`
(`cannot find the style … to apply during export`). Style są w bazie pod nazwami z prefiksami `_l10n_`:

```bash
sqlite3 "$DT/data.db" "select name from styles where name like '%faded%' or name like '%D40'"
# _l10n_darktable|_l10n_examples|_l10n_colors|_l10n_faded
# _l10n_darktable|_l10n_camera styles|Nikon|D...|D40
darktable-cli d40.nef faded.jpg --style '_l10n_darktable|_l10n_examples|_l10n_colors|_l10n_faded' --core --configdir "$DT"
```

Uwaga: **styl jest dopisywany do historii domyślnej**. Styl aparatu `…|Nikon|D...|D40` zawiera własne
`exposure` +0,7 EV i `filmicrgb`; dopisany do domyślnego potoku (drugie `exposure` i drugi mapper) dał
obraz niemal biały (średnia 254). Z `--style-overwrite` — 211, czyli jak domyślnie. Style aparatów
podawaj z `--style-overwrite`; style „kreatywne” (jeden moduł, np. `colorbalancergb`) — bez.

### Przepis 5. Korekta ekspozycji bez GUI (własny styl w bazie)

Parametry modułów są binarne, więc ekspozycję dodaje skrypt skilla, który wpisuje styl z modułem
`exposure` do `data.db` (najpierw jedno uruchomienie z tym `--configdir`, żeby baza powstała):

```bash
python3 /danaco-nexus/danaco-programs/katalog/skille/darktable/references/styl-ekspozycji.py "$DT" -1.5
# ekspozycja -1.50 EV
darktable-cli fuji.raf ciemniej.jpg --style "ekspozycja -1.50 EV" --core --configdir "$DT"
```

Zmierzone: średnia 116 → 66. Styl dokłada drugą instancję `exposure`, więc EV działa **względem wyniku
domyślnego** (na D40 −2 EV: 213 → 163). Do serii z różną ekspozycją przygotuj kilka stylów
(−1, −0,5, +0,5) i przydziel je według `ExposureCompensation` z EXIF.

### Przepis 6. Eksport na stronę: rozmiar i nowoczesne formaty

```bash
darktable-cli fuji.raf web.webp --width 1600 --core --configdir "$DT"    # 322 KB
darktable-cli fuji.raf web.avif --width 1600 --core --configdir "$DT"    # 267 KB (jakość 90)
darktable-cli fuji.raf web.jpg --core --configdir "$DT" --conf plugins/imageio/format/jpeg/quality=80
```

Pełny RAF 24 Mpx jako JPEG: jakość 95 — 7,0 MB, 90 — 2,9 MB, 80 — 1,6 MB. Na stronę lepiej wywołać do
PNG/TIFF 16-bit raz, a rozmiary i kompresję zrobić `vips`/`avifenc`/`cwebp` z pomiarem jakości (skille
`avifenc`, `cwebp`, `jakosc-obrazu-metryki`) — darktable nie mierzy jakości ani nie trzyma budżetu bajtów.

### Przepis 7. Druk: AdobeRGB, TIFF 16-bit

```bash
darktable-cli d40.nef druk.tif --icc-type ADOBERGB --core --configdir "$DT" --conf plugins/imageio/format/tiff/bpp=16
exiftool -s -ProfileDescription -BitsPerSample druk.tif   # Adobe RGB (compatible) / 16 16 16
```

Bez `bpp=16` TIFF ma 8 bitów (sprawdzone) — za mało pod dalszą gradację. CMYK dla drukarni robi się
później (`gs`, `transicc`) z profilem drukarni.

### Przepis 8. Metadane: darktable ich nie przenosi

Wynik ze świeżego `--configdir` **nie ma EXIF** (brak marki, modelu, daty — tylko JFIF i ICC). Gdy są
potrzebne (portfolio, archiwum), skopiuj wybrane pola; GPS świadomie pomiń:

```bash
exiftool -q -overwrite_original -tagsFromFile fuji.raf -Make -Model -LensModel -DateTimeOriginal \
  -ExposureTime -FNumber -ISO -Artist -Copyright wynik.jpg
exiftool -s -Model -DateTimeOriginal wynik.jpg   # X-T20 / 2017:03:08 15:24:42
```

### Przepis 9. Wsad katalogu — katalog wyjściowy musi istnieć

```bash
mkdir -p wyjscie
darktable-cli sesja wyjscie --width 800 --out-ext webp --core --configdir "$DT"
# exported to `wyjscie/d40.webp' … `wyjscie/fuji.webp'
darktable-cli sesja 'wyjscie/$(FILE_NAME)-web' --width 800 --out-ext jpg --core --configdir "$DT"
# wyjscie/d40-web.jpg, wyjscie/fuji-web.jpg
```

Gdy katalog **nie istnieje**, nazwa jest traktowana jako wzorzec pliku: `wy/wsad2` → `wy/wsad2_0001.webp`,
`wy/wsad2_0002.webp`. Ścieżka zakończona `/` (`wy/wsad/`) kończy się wypisaniem pomocy i kodem 1.
Zmienne we wzorcu: `$(FILE_NAME)`, `$(SEQUENCE)`, `$(EXIF.ISO)` itd. — w apostrofach, żeby powłoka ich
nie rozwinęła.

Kontrola jasności i wypalonych świateł całej serii (wyłapuje odstające zdjęcia):

```bash
for f in wyjscie/*.jpg; do
  printf '%s %s %s\n' "$(vips avg "$f")" \
    "$(magick "$f" -colorspace Gray -threshold 99% -format '%[fx:mean*100]' info:)" "$f"
done | sort -n     # średnia jasność, % pikseli prawie białych, plik
```

Zmierzone: D40 w domyślnym potoku — 36,3% pikseli prawie białych (niebo i ściany wypalone),
w `display-referred` — 1,4%, JPEG z aparatu — 0,7%, Fuji domyślnie — 0%. Powyżej kilku procent
(poza zdjęciami na białym tle) obejrzyj plik.

### Przepis 10. Diagnostyka: jakie moduły zadziałały

```bash
darktable-cli d40.nef x.jpg --width 600 --core --configdir "$DT" -d pipe 2>&1 \
  | grep -oE ' (exposure|sigmoid|filmicrgb|basecurve|temperature|highlights|demosaic|colorbalancergb)\b' | sort | uniq -c
```

Domyślnie (sigmoid): `rawprepare`, `temperature`, `highlights`, `demosaic`, `exposure`, `colorin`,
`channelmixerrgb`, `sigmoid`, `colorout`. Dwa `exposure` albo `sigmoid` + `filmicrgb` naraz = styl
dopisany do historii (przepis 4).

### Przepis 11. Gotowy XMP z GUI (najwyższa jakość pojedynczych ujęć)

Gdy klient albo fotograf przygotował edycję w darktable na swoim komputerze, przekaże plik
`zdjecie.nef.xmp`. Podaj go jako drugi argument:

```bash
darktable-cli zdjecie.nef zdjecie.nef.xmp wynik.jpg --core --configdir "$DT"
```

XMP z jednego zdjęcia możesz użyć dla całej serii z tego samego oświetlenia (te same moduły i
parametry), ale kadrowanie i retusz punktowy z XMP przeniosą się 1:1 — dla innych kadrów usuń je w GUI
i zapisz jako styl.

## 6. Pułapki (wszystkie potwierdzone 02.10.2026)

- **Równoległe procesy z tym samym `--configdir`**: drugi kończy się `database is locked … can't acquire
  database lock, aborting.` i nie zapisuje pliku. Wsad równoległy = osobny `--configdir` na proces (albo
  jeden proces na cały katalog — darktable i tak używa wielu wątków).
- **Istniejący plik wyjściowy nie jest nadpisywany** — powstaje `nazwa_01.jpg`. W skryptach usuń stary
  wynik (`rm`) albo pisz do pustego katalogu; inaczej kontrola sprawdzi stary plik.
- **Nazwy stylów** — tylko pełne nazwy z `data.db` (przepis 4); styl nieznaleziony = kod ≠ 0, brak pliku.
- **Style dokładane, nie zastępujące** — style aparatów z `--style-overwrite`.
- **Kompensacja ekspozycji z EXIF** w domyślnym potoku — przepisy 2–3.
- **Brak EXIF w wyniku** — przepis 8.
- **TIFF i PNG domyślnie 8-bit** — `--conf plugins/imageio/format/tiff/bpp=16`.
- **`--core` na końcu** — opcje darktable-cli po `--core` trafiają do silnika i są ignorowane albo
  powodują błąd.

## 7. Łączenie z innymi programami i weryfikacja

- `exiftool` — przed: korekta EV, model, ISO (wybór potoku/stylu); po: kopia metadanych, kontrola ICC.
- `vips avg` i `magick` — liczbowa kontrola jasności i wypalonych świateł (przepis 9).
- `enfuse` — fuzja ekspozycji wywołanych tu klatek bracketingu (wywołaj wszystkie tym samym potokiem,
  TIFF 16-bit).
- `jakosc-obrazu-metryki` (`ssimulacra2`, `butteraugli`) — jakość po kompresji na stronę względem
  TIFF z darktable.
- `rawtherapee` — druga opinia przy trudnym pliku (inne demozaikowanie, tekstowy profil).
- Kontrola końcowa: kod 0 + wiersz `exported to`, `vipsheader` (wymiary, pasma), `exiftool
  -ProfileDescription`, porównanie z podglądem z aparatu na 1–2 plikach przed całą serią.

## 8. Licencja

darktable — GNU GPL v3 lub nowsza. Przetwarzanie zdjęć klienta nie nakłada obowiązków GPL na wyniki.
Style z wydania — ta sama licencja. Próbki raw.pixls.us — CC0.
