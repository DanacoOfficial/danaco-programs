---
skill: fontforge
danaco-id: danaco-id-0557
program: fontforge
plik: references/edycja-i-naprawa.md
temat: "Edycja glifów, autohinting i odczyt wyników walidacji FontForge"
---

# Edycja glifów, autohinting i odczyt wyników walidacji FontForge

## Kiedy czytać ten plik

Czytaj go, gdy `scripts/kontrola_kroju.py` zgłasza problemy z konturami albo metrykami, gdy trzeba dodać
glif, przeliczyć hinting po konwersji OTF do TTF, wyciągnąć kontur litery jako bazę logotypu albo
zinterpretować brak polskich liter w podglądzie. Wszystkie ścieżki w przykładach są bezwzględne, bo skrypt
FontForge dziedziczy katalog roboczy wywołania tylko po nakładce `fontforge`; w razie wątpliwości podaj pełną ścieżkę.

## Spis treści

- Tabela API w praktyce
- Dodanie glifu przez skopiowanie konturu
- Autohinting przy konwersji do TTF
- Eksport glifu do SVG
- Naprawa konturów po walidacji
- Jak czytać wynik kontroli kroju
- Pokrycie znaków a podgląd HarfBuzz

## Tabela API w praktyce

| Wywołanie | Znaczenie |
|---|---|
| `fontforge.open(ścieżka)` | otwiera OTF, TTF, SFD, UFO i inne; zwraca obiekt `font` |
| `kod in font` | czy kod Unicode ma glif; metody `hasChar` w tej wersji nie ma |
| `font[kod]` | glif po kodzie Unicode |
| `sum(1 for _ in font.glyphs())` | prawdziwa liczba glifów; `len(font)` to liczba slotów kodowania (Satoshi: 65609 wobec 504 glifów) |
| `font.createChar(kod, nazwa)` | nowy pusty glif; `-1` = bez kodu, tylko nazwa |
| `font.selection.select(cel)`, `font.copy()`, `font.paste()` | kopiowanie konturów między glifami |
| `glyph.export(ścieżka)` | eksport glifu do SVG lub obrazu |
| `font.autoHint()`, `font.autoInstr()` | hinting i instrukcje TrueType |
| `font.generate(ścieżka)` | zapis; format wynika z rozszerzenia (`.ttf`, `.otf`, `.woff2`, `.svg`, `.pfa`) |
| `font.close()` | zawsze na końcu; w pętli po wielu plikach pamięć rośnie bez tego |

## Dodanie glifu przez skopiowanie konturu

```python
import fontforge
f = fontforge.open("/ścieżka/Satoshi-Regular.otf")
f.createChar(-1, "nowyGlif")
f.selection.select("A")
f.copy()
f.selection.select("nowyGlif")
f.paste()
f.close()
```

`select` po nazwie nieistniejącego glifu bez wcześniejszego `createChar` kończy się `ValueError: Encoding is out of range`.
Wynik próby: liczba slotów wzrosła z 65609 do 65610.

## Autohinting przy konwersji do TTF

```python
f = fontforge.open("/ścieżka/Satoshi-Bold.otf")
f.autoHint()
f.autoInstr()
f.generate("/ścieżka/satoshi_hinted.ttf")
```

Hinting CFF z OTF nie przenosi się na instrukcje TrueType, więc po konwersji przelicz go; plik wyjściowy 74,3 KB,
czas 0,1 s. TTF jest większy od OTF (73,6 KB wobec 49,6 KB), bo używa krzywych kwadratowych zamiast sześciennych.

## Eksport glifu do SVG

```python
f = fontforge.open("/ścieżka/Satoshi-Bold.otf")
g = f["N"]
szerokosc = g.width
g.export("/ścieżka/litera_N.svg")
```

Odczytaj właściwości glifu przed `export()`: po eksporcie kolejne odwołania do tego obiektu kończą się
`RuntimeError: Glyph object is not valid`. SVG ma ścieżkę z `fill="currentColor"`, gotową do dalszej obróbki w `inkscape`.

## Naprawa konturów po walidacji

```python
for g in f.glyphs():
    if g.validate(True) & (0x4 | 0x8 | 0x20):
        g.removeOverlap(); g.correctDirection(); g.addExtrema(); g.round()
```

`removeOverlap()` zostawia niecałkowite współrzędne (bit `0x80000`), dlatego kończ `round()`. W TTF z hintingiem
po naprawie przelicz instrukcje (`autoHint()`, `autoInstr()`).

## Jak czytać wynik kontroli kroju

| Bit `glyph.validate(True)` | Znaczenie | Waga | Działanie |
|---|---|---|---|
| `0x2` | kontur otwarty | krytyczny, dziury w wypełnieniu | popraw kontur w edytorze |
| `0x4` | samoprzecięcie | średni, prześwity w niektórych rendererach | `removeOverlap()` i `round()` |
| `0x8` | zły kierunek konturu | krytyczny przy wypełnieniu niezerowym | `correctDirection()` |
| `0x20` | brak punktów w ekstremach | niski, gorszy hinting | `addExtrema()` |
| `0x80000` | współrzędne niecałkowite | niski | `round()` |
| `0x100000` | glif bez części kotwic | informacyjny | zwykle ignoruj |

Metryki pionowe (linia `metryki:`): `typo` (OS/2), `hhea` (macOS, przeglądarki) i `win` (Windows, obcinanie). Dobry
krój webowy ma `USE_TYPO_METRICS=True`, równe typo i hhea (inaczej wysokość wiersza różni się między Windows
i macOS) oraz `winAscent` i `winDescent` nie mniejsze niż najwyższy i najniższy punkt glifów (inaczej Windows obcina
ogonki „ą”, „ę” i kreski „Ś”). Satoshi spełnia te warunki.

## Pokrycie znaków a podgląd HarfBuzz

Brak glifu „Ć” bywa niewidoczny w `hb-view`: HarfBuzz rozkłada literę na `C` i `U+0301` i składa ją, jeśli krój ma
`acutecomb`. Kohinoor bez „Ć” renderuje się poprawnie (`[C|acutecomb@-508,162]`), Styro bez kotwic stawia akcent w złym
miejscu, a „ą” daje `.notdef`. Generatory PDF, Word i starsze systemy nie składają liter, więc pokrycie sprawdzaj w `cmap`
(`kontrola_kroju.py`), a wzrokowi zostaw uzupełnienie. Po dobudowaniu liter `hb-shape kroj.otf "Ćó"` ma pokazać
`[Cacute=…|oacute=…]`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontforge` · danaco-id-0557 · plik `references/edycja-i-naprawa.md`