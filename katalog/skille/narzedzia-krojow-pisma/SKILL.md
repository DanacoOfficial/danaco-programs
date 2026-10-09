---
name: narzedzia-krojow-pisma
description: "Sześć wąskich narzędzi inżynierii krojów pisma uzupełniających `fonttools`/`fontc` — porównanie dwóch wersji kroju przed wydaniem (`diffenator2`), kolorowy font z plików SVG, np. emoji/ikony marki (`nanoemoji`: COLRv1, COLRv0, OT-SVG, CBDT), zamrażanie funkcji OpenType jako domyślnych dla programów biurowych (`pyftfeatfreeze`), prosty font z ręcznie narysowanych liter SVG (`birdfont-export`/`birdfont-import`), automatyczny hinting TrueType pod małe stopnie (`ttfautohint`) i zgadywanie kroju z obrazu napisu (`rozpoznaj-kroj`, mało wiarygodne). Sięgaj po ten skill przy: „co się zmieniło w nowej wersji kroju marki”, „emoji/ikony marki jako znaki fontu”, „alternatywne cyfry/zestaw stylistyczny domyślnie w Wordzie”, „szybki font z narysowanych liter”, „krój ostry w małych rozmiarach na Windows”, „z jakiego kroju jest ten szyld/logo klienta”."
license: diffenator2, nanoemoji, pyftfeatfreeze — Apache License 2.0. birdfont-export/import — GNU GPLv2. ttfautohint — FreeType License (FTL) lub GNU GPLv2 (wybór licencjobiorcy). rozpoznaj-kroj — model klasyfikatora open source (gaborcselle/font-identifier), do potwierdzenia dokładna licencja wag przy komercyjnym rozpowszechnianiu modelu (samo użycie na serwerze bez ograniczeń).
---

# Narzędzia inżynierii krojów pisma

## 1. Mapa narzędzi

| Narzędzie | Zadanie | Wiarygodność / uwaga |
|---|---|---|
| `diffenator2 diff` | różnice dwóch buildów **tego samego stylu** (glify, tabele, kerning, słowa) | wysoka; ~15 s na styl |
| `nanoemoji` | font kolorowy z SVG | wynik w `build/`; wybór formatu = zgodność (sekcja 3) |
| `pyftfeatfreeze` | funkcja OpenType (`zero`, `ss01`…) na stałe w `cmap` | nieistniejący tag = cichy brak efektu |
| `birdfont-import/export` | prosty TTF z kilku liter SVG | nazwy plików `A.svg`/`U+XXXX.svg`; wynik zawsze „Typeface.*” |
| `ttfautohint` | hinting TrueType (Windows, małe stopnie) | +~50% rozmiaru; zbędny na HiDPI/macOS |
| `rozpoznaj-kroj` | klasyfikator 49 krojów z obrazu | **niski** — w próbach 0/4 trafień dla kroju z listy |

Polecenia `diffenator2`, `nanoemoji`, `pyftfeatfreeze` dzielą środowisko
`/danaco-nexus/danaco-programs/grafika/kroje-python/srodowisko/`; `birdfont-*`, `ttfautohint` — pakiety systemowe.
Wszystko offline, CPU. Pełny cykl budowy kroju: skill `fontc`; ocena i licencje krojów: skill
`narzedzia-krojow` (najpierw sprawdź, czy licencja pozwala modyfikować krój — FFL Fontshare nie pozwala).

## 2. diffenator2 — co się zmieniło między wersjami

```bash
diffenator2 diff -fb stara/Kroj-Regular.ttf -fa nowa/Kroj-Regular.ttf -o raport \
  --no-diffbrowsers --filter-styles Regular > d2.log 2>&1
```
- `--no-diffbrowsers` obowiązkowo (bez okna). Postęp (paski tqdm) zalewa wyjście — przekieruj do pliku.
- Porównuje **ten sam styl** z dwóch buildów. Regular vs Light → `ValueError: Matcher was not able to
  detect any matching styles` (sprawdzone 01.10.2026).
- Czas: ~15,5 s na styl (594 760 par kerningowych, 4798 słów testowych) — także dla fontu zmiennego
  z `--filter-styles`.

**Czytanie raportu** (`raport/<styl>-diffenator.html`; dane są w zmiennej JS `fontdiff`):
```bash
python3 - <<'E'
import re, json
t = open('raport/Kroj-Regular-diffenator.html').read()     # nazwa pliku wg stylu
d = json.loads(re.search(r'fontdiff\s*=\s*(\{.*?\});\s*</script>', t, re.S).group(1))
print({k: (len(v.get('glyphs', v)) if isinstance(v, dict) else v) for k, v in d.items()})
E
```
Przykład sprawdzony 02.10.2026: Oswald skompilowany `fontc` bez i z `--flatten-components`
(skill `fontc`) → zmiany tylko w tabelach: `glyf` 56 glifów (inna struktura komponentów, np. Ó jako
O + acutecomb), `maxp.maxComponentDepth` 3 → 1, `head` (data, suma kontrolna); **brak zmienionych
kształtów i słów** — dokładnie to, czego oczekuje się od refaktoryzacji bez zmian wizualnych.

Ocena przed wydaniem:
- zmiany w `glyf`/`gvar` bez zamierzonej zmiany projektu → wyjaśnij przed wydaniem;
- sekcje „Misshapen words” niepuste → zmienił się wygląd słów (kerning, kształt) — obejrzyj każde;
- zmiany `hhea`/`OS/2` (metryki pionowe) → zmieni się interlinia w dokumentach klienta — zgłoś;
- zmiany `cmap` (znaki dodane/usunięte) → sprawdź polskie znaki (`pokrycie_pl.py` w `narzedzia-krojow`).

## 3. nanoemoji — emoji i ikony marki jako font kolorowy

Nazwy wejściowe: `emoji_uXXXX.svg` (sekwencje: `emoji_u1f469_200d_1f4bc.svg`). Wynik zawsze w
**`build/<output_file>`** (mimo komunikatu „Wrote marka.ttf”).

```bash
nanoemoji --family "Marka Ikony" --output_file marka.ttf --color_format glyf_colr_1 svg/emoji_u*.svg
cp build/marka.ttf .
```

Pomiar 02.10.2026: 40 emoji Twemoji (`zasoby/grafika/ilustracje/twemoji/assets/svg/1f600–1f64f`,
45 KB SVG):

| `--color_format` | Czas | Rozmiar | Render `hb-view` | Obsługa (stan wiedzy, nie mierzona tu) |
|---|---|---|---|---|
| `glyf_colr_1` (COLRv1) | 2,7 s | **15 060 B** | poprawny | Chrome/Edge, Firefox, Android; **brak w Safari** |
| `glyf_colr_0` (COLRv0) | 2,6 s | 15 364 B | poprawny | wszystkie współczesne przeglądarki, Windows, macOS; **bez gradientów** |
| `picosvg` (OT-SVG) | 2,4 s | 56 744 B | **pusty** (HarfBuzz/cairo nie rysuje OT-SVG) | Firefox, Safari, Adobe; nie Chrome |
| `cbdt` (bitmapy) | 3,9 s | 55 560 B | poprawny | Android/Chrome; skaluje się rastrowo |

Decyzja:
- ikony płaskie (bez gradientów) na stronę/aplikację → **COLRv0** (najszersza zgodność, mały plik);
- ikony z gradientami → COLRv1 + zapasowy plik (COLRv0 albo SVG w `<img>`) dla Safari;
- do druku/Adobe/Office → OT-SVG albo w ogóle nie font, tylko SVG/PDF ikon;
- kontrola: `hb-view marka.ttf --unicodes=U+1F600,U+1F60D --font-size=96 -O png -o podglad.png`
  (OT-SVG da pusty obraz — to ograniczenie podglądu, nie błąd fontu).

Przygotowanie SVG: jeden glif = jeden plik, kwadratowy `viewBox`, bez tekstu (zamień na krzywe),
bez filtrów i masek (nanoemoji je odrzuca lub spłaszcza), kolory jako pełne `fill`. Dla ikon marki
użyj kodów z obszaru prywatnego (`emoji_ue000.svg` … `emoji_ue0ff.svg`; sprawdzone: U+E000/E001 kształtują się na glify kolorowe) — nie nadpisuj prawdziwych emoji.

## 4. pyftfeatfreeze — funkcja OpenType na stałe (Word, PowerPoint, Canva)

Programy biurowe zwykle nie włączają zestawów stylistycznych ani wariantów cyfr. `pyftfeatfreeze`
przepina `cmap` na alternatywne glify, więc wariant działa wszędzie.
```bash
fonttools ttx -t GSUB -o - Kroj.ttf | /usr/bin/grep -o 'FeatureTag value="[a-z0-9]*"' | sort -u   # dostępne tagi
pyftfeatfreeze -f 'zero' -S -U Biuro Kroj-Regular.ttf Kroj-Biuro-Regular.ttf
hb-shape Kroj-Biuro-Regular.ttf "0"            # [zero.alt01=…] = działa; [zero=…] = bez efektu
```
Sprawdzone 02.10.2026 na IBM Plex Serif: `zero` → `hb-shape` pokazuje `zero.alt01` (przekreślone 0),
nazwa rodziny „IBM Plex Serif Biuro”, 0,06 s. `-f onum` (tagu brak w kroju) → plik powstaje, cyfry
bez zmian, **bez ostrzeżenia**. Działa tylko dla podstawień 1:1 (`ss01`–`ss20`, `zero`, `onum`,
`lnum`, `tnum`, `smcp`, `case`), nie dla ligatur.

Licencja: to modyfikacja kroju. OFL pozwala, ale zmieniony plik nie może nosić zastrzeżonej nazwy
(„Reserved Font Name”; IBM Plex zastrzega „Plex” — przy przekazaniu klientowi zmień nazwę rodziny
całkowicie: `-S -U` tylko dopisuje sufiks). FFL Fontshare i większość licencji komercyjnych —
zabrania. Instaluj obok oryginału (inna nazwa rodziny = brak konfliktu).

## 5. ttfautohint — hinting dla Windows i małych stopni

```bash
ttfautohint Kroj.ttf Kroj-hinted.ttf                          # domyślnie
ttfautohint --hinting-range-max=30 Kroj.ttf Kroj-h.ttf         # hinty tylko do 30 px
ttfautohint -d Kroj-hinted.ttf Kroj-bez.ttf                    # usuń hinty
```
Kiedy ma sens: krój instalowany na Windows (GDI/ClearType), tekst 9–14 px na ekranach 96 dpi,
dokumenty biurowe. Bez sensu: WOFF2 na współczesne strony (przeglądarki na HiDPI i macOS ignorują
lub prawie nie używają hintów), PDF, druk.

Koszt (zmierzone 02.10.2026, Oswald Bold, podzbiór łacina+PL, WOFF2): 11 340 B → **17 844 B** (+57%).
Dla IBM Plex Serif (wcześniej z własnymi hintami) plik się zmniejszył (163 068 → 151 816 B) —
`ttfautohint` zastępuje istniejące hinty. Dowód działania: wzrost tabeli `fpgm` (371 → 3596 B),
obecność `prep`. Tylko TrueType (`glyf`) — na OTF z CFF nie działa.

## 6. birdfont — font z kilku narysowanych liter

```bash
# pliki A.svg, B.svg … albo U+0041.svg (NIE emoji_uXXXX.svg — to konwencja nanoemoji)
birdfont-import projekt.bf A.svg B.svg
mkdir -p out && birdfont-export -t -o out projekt.bf          # Typeface.ttf, "Typeface Mac.ttf", Typeface.eot
mv out/Typeface.ttf out/logo-znaki.ttf
```
Ostrzeżenia GTK/Vala (`glyph has already been added: .notdef`) — nieszkodliwe. Nazwa rodziny w
pliku to „Typeface” — przed użyciem ustaw ją fontTools (`name` ID 1, 4, 6). Zastosowanie: logotyp
lub 3–10 ikon jako znaki do wpisania w programie biurowym. Bez kerningu i metryk projektowych —
nie do kroju tekstowego (od tego `fontc`/`fontforge`).

## 7. rozpoznaj-kroj — tylko pierwsza wskazówka

```bash
rozpoznaj-kroj --lista                    # 49 krojów klasyfikatora (Arial, Helvetica, Inter, Lato, Roboto…)
rozpoznaj-kroj napis.png -n 5 [--json]
```
Naprawione 02.10.2026: `--lista` wymagało podania obrazu (błąd argparse); teraz działa samo
(kopia `kopie-programow/rozpoznaj-kroj.py.przed`).

Wiarygodność (sprawdzone 01–02.10.2026): Lato **jest** na liście, a w 4 renderach (różny tekst,
rozmiar, kadr) nie trafił ani razu do top 3 (wyniki: Rubik 42%, RobotoSlab 32%, Rubik 36%, Inter 31%);
IBM Plex Serif (spoza listy) → kroje bezszeryfowe i mono. **Nie podawaj wyniku klientowi jako
identyfikacji.** Lepsza procedura:
1. Opisz cechy: szeryfy (tak/nie, kształt), kontrast kresek, oczko „a” i „g” (jedno/dwupiętrowe),
   zakończenia „t”, „y”, ogon „Q”, „R”, proporcje (wąski/szeroki), wysokość x.
2. Wybierz 5–10 kandydatów z `/danaco-nexus/danaco-programs/zasoby/kroje/` (74 pliki) i katalogów Google Fonts.
3. Wyrenderuj ten sam napis każdym kandydatem: `hb-view kandydat.ttf "Napis z szyldu" -O png -o k_N.png`
   i porównaj wzrokowo z oryginałem (zestaw `magick montage`).
4. `rozpoznaj-kroj` może dorzucić kandydatów, ale nie rozstrzyga.

## 8. Kontrola po każdej modyfikacji kroju

```bash
fontspector -p universal wynik.ttf | tail -1                 # skill narzedzia-krojow
hb-shape wynik.ttf "Zażółć gęślą jaźń 0123"                   # brak .notdef, oczekiwane glify
hb-view wynik.ttf "Zażółć gęślą jaźń 0123" -O png -o probka.png
diffenator2 diff -fb oryginal.ttf -fa wynik.ttf -o d --no-diffbrowsers   # co faktycznie zmieniono
```
Zachowuj oryginał; zmieniony krój zawsze pod inną nazwą rodziny.

## 9. Licencje

diffenator2, nanoemoji, pyftfeatfreeze: Apache-2.0; birdfont: GPL-2.0; ttfautohint: FTL lub
GPL-2.0; rozpoznaj-kroj: model gaborcselle/font-identifier (licencja wag do potwierdzenia przy
redystrybucji). Twemoji (grafiki testowe): CC-BY 4.0 — wymaga podpisu przy użyciu. Licencja kroju
wejściowego decyduje, czy wolno go modyfikować.
