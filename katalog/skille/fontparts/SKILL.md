---
name: fontparts
description: "Interpreter Pythona 3.12 z fontParts 1.1.1, defcon 0.12, ufo2ft 3.9 i fontTools 4.66 do skryptowej edycji krojów w formacie UFO: nowe glify z konturów, znak marki lub litery logotypu z pliku SVG (skrypt paczki), glify złożone z komponentów (Ą z A i ogonka), kerning i grupy, metryki i nazwy, poprawa kierunku konturów, kompilacja do OTF i TTF. Używaj zawsze, gdy znak firmowy ma trafić do kroju jako glif, litery logotypu mają powstać jako krój, trzeba dodać brakujący glif lub parę kerningową do źródła UFO albo zautomatyzować zmiany w wielu glifach, także gdy użytkownik nie wymienia programu. Kompilacja całej rodziny to gftools builder lub fontc, kontrola jakości fontspector, edycja pliku binarnego bez UFO fontforge."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0558
  program: fontparts
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "1.1.1"
---

# fontparts — skrypty edycji krojów UFO

`fontparts` to `python` ze środowiska `grafika/fontparts/srodowisko`: uruchamiasz nim skrypt,
`-c` albo heredoc (`fontparts - <<'KONIEC'`). Bez argumentów otwiera konsolę i czeka na wejście.
fontParts pracuje na źródłach UFO; plik TTF lub OTF czytasz i zmieniasz fontTools (`TTFont`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontparts` → `/danaco-nexus/danaco-programs/bin/fontparts` → `grafika/fontparts/srodowisko/bin/python` |
| wersje | Python 3.12.14, fontParts 1.1.1, defcon 0.12.2, ufo2ft 3.9.0, fontTools 4.66.0, booleanOperations |
| brak | `extractor` i `ufoLib2` — TTF do UFO zamienisz w `fontforge`, nie tutaj |
| czas | UFO z kilkoma glifami i kompilacja OTF poniżej 0,5 s |

Kiedy co innego: budowa rodziny ze źródeł — `gftools builder`, `fontc`; kontrola jakości —
`fontspector`; ręczna edycja kształtu przez człowieka — `fontforge`, edytor Fontra; podzbiór —
`pyftsubset`; podgląd i kształtowanie — `hb-view`, `hb-shape`.

## Podstawy API

| Cel | Wywołanie |
|---|---|
| nowy krój, otwarcie UFO | `fp.NewFont(familyName=…, styleName=…)`, `fp.OpenFont("Kroj.ufo")` |
| metryki | `f.info.unitsPerEm`, `ascender`, `descender`, `capHeight`, `xHeight` — ustaw jawnie |
| glif | `g = f.newGlyph("A"); g.unicodes = [0x41]; g.width = 600` |
| kontur | `p = g.getPen(); p.moveTo(…); p.lineTo(…); p.curveTo(…); p.closePath()` |
| komponent | `g.appendComponent("ogonek", offset=(400, -200))` |
| kerning, grupy | `f.kerning[("A", "V")] = -60`, `f.groups["public.kern1.A"] = [...]` |
| kierunek konturów | `g.correctDirection()` (konwencja PostScript, otwory przeciwnie) |
| kompilacja | `ufo2ft.compileOTF(f.naked())`, `ufo2ft.compileTTF(f.naked())` — ufo2ft chce obiektu defcon |

## Przepisy

### 1. Znak marki z SVG jako glif w obszarze prywatnym

`scripts/svg-na-glif.py` skaluje `viewBox` do zadanej wysokości, odwraca oś Y, stawia kształt na linii
bazowej i poprawia kierunki konturów, więc otwór w znaku zostaje otworem.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M10 90 L50 10 L90 90 Z M35 70 L65 70 L50 40 Z"/></svg>' > znak.svg
# opcja-spoza-pomocy: --glif — opcja skryptu scripts/svg-na-glif.py
# opcja-spoza-pomocy: --kod — opcja skryptu scripts/svg-na-glif.py
# opcja-spoza-pomocy: --wysokosc — opcja skryptu scripts/svg-na-glif.py
fontparts "$SKILL_DIR/scripts/svg-na-glif.py" Znak.ufo znak.svg --glif znak --kod E000 --wysokosc 700
fontparts -c "
import fontParts.world as fp, ufo2ft
from fontTools.ttLib import TTFont
ufo2ft.compileOTF(fp.OpenFont('Znak.ufo').naked()).save('Znak.otf')
print('U+E000 ->', TTFont('Znak.otf').getBestCmap()[0xE000])"
# oczekiwane: znak U+E000: konturów 2, szerokość 700, granice (70, 70, 630, 630)
# oczekiwane: U+E000 -> znak
```

Na stronie: `@font-face` z tym krojem i znak `&#xE000;`; częściej jednak znak marki zostaw jako SVG,
a krój buduj dla liter logotypu lub ikon w tekście.

### 2. Glif złożony i kerning, kompilacja OTF i TTF

```bash przepis
fontparts - <<'KONIEC'
import fontParts.world as fp, ufo2ft
f = fp.NewFont(familyName="Proba", styleName="Regular"); f.info.unitsPerEm, f.info.ascender, f.info.descender = 1000, 750, -250
for nazwa, kod, szer in [("A", 0x41, 600), ("V", 0x56, 600), ("ogonek", 0x2DB, 200)]:
    g = f.newGlyph(nazwa); g.unicodes = [kod]; g.width = szer
    p = g.getPen(); p.moveTo((50, 0)); p.lineTo((300, 700)); p.lineTo((550, 0)); p.closePath()
a = f.newGlyph("Aogonek"); a.unicodes = [0x104]; a.width = 600; a.appendComponent("A")
a.appendComponent("ogonek", offset=(400, -200))
f.kerning[("A", "V")] = -60; f.save("Proba.ufo")
ufo2ft.compileOTF(f.naked()).save("Proba.otf"); ufo2ft.compileTTF(f.naked()).save("Proba.ttf")
KONIEC
hb-shape Proba.otf "AV"
fontparts -c "from fontTools.ttLib import TTFont; print('Ą złożone:', TTFont('Proba.ttf')['glyf']['Aogonek'].isComposite())"
# oczekiwane: [A=0+540|V=1+600]
# oczekiwane: Ą złożone: True
```

Szerokość A w kształtowaniu 540 = 600 − 60: kerning trafił do tabeli GPOS.

### 3. Zmiana istniejącego UFO: brakująca twarda spacja i metryki

```bash przepis
fontparts -c "
import fontParts.world as fp
f = fp.NewFont(familyName='Marka', styleName='Regular'); f.info.unitsPerEm = 1000
s = f.newGlyph('space'); s.unicodes = [0x20]; s.width = 260
f.save('Marka.ufo')"
fontparts - <<'KONIEC'
import fontParts.world as fp
f = fp.OpenFont("Marka.ufo")
if "nbspace" not in f:
    g = f.newGlyph("nbspace"); g.unicodes = [0x00A0]; g.width = f["space"].width
f.info.ascender, f.info.descender, f.info.capHeight = 760, -240, 700
f.save()
print(sorted(f.keys()), f["nbspace"].width, f.info.ascender)
KONIEC
# oczekiwane: ['nbspace', 'space'] 260 760
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi | `fontparts` bez skryptu | skrypt, `-c` albo `-` z heredoc |
| `AttributeError` w ufo2ft | przekazany obiekt fontParts | `ufo2ft.compileOTF(f.naked())` |
| znaki się nie wyświetlają | brak `unicodes` albo metryk | ustaw `unicodes`, `unitsPerEm`, `ascender`, `descender` |
| znak z SVG do góry nogami | oś Y SVG w dół | odbicie w `TransformPen` (skrypt paczki) |
| otwór zalany | kontury w tym samym kierunku | `g.correctDirection()` |
| fontspector: krój „monospace” | wszystkie glify tej samej szerokości w szkicu | zróżnicuj szerokości albo ustaw `post.isFixedPitch` świadomie |
| `OpenFont("kroj.ttf")` nie działa | fontParts czyta UFO | fontTools `TTFont` albo konwersja w `fontforge` |

## Pliki paczki

- `scripts/svg-na-glif.py` — wstawia kształt z SVG jako glif UFO (skalowanie viewBox, odbicie osi,
  kierunki konturów); użyj przy znaku marki, ikonach w kroju i literach logotypu rysowanych w edytorze
  wektorowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontparts` · danaco-id-0558 · plik `SKILL.md`
