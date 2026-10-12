---
name: fontforge
description: "FontForge 20251009 edytuje kroje pisma skryptami Pythona bez okna (moduł fontforge, polecenie fontforge -lang=py -script): kontrola pokrycia polskich znaków i metryk, dobudowanie brakujących liter z bazy i akcentu, konwersje OTF, TTF, WOFF2, SVG i UFO, wariant kroju (pochylenie, zwężenie), znak marki z SVG jako glif, eksport konturu litery, autohinting i wsadowa obróbka katalogów. Używaj, gdy trzeba sprawdzić, czy krój ma ąćęłńóśźż, skonwertować krój, zrobić krój pochodny dla marki, dodać znak firmowy do fontu albo zmienić strukturę fontu. Podgląd tekstu to hb-view, podzbiór i instancje fonttools, kompilacja UFO fontc, audyt jakości fontspector."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0557
  program: fontforge
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "20251009"
---

# fontforge

FontForge to pełny edytor krojów z API w Pythonie (moduł `fontforge`). Na serwerze bez okna jest jedynym narzędziem,
które faktycznie edytuje strukturę fontu: dodaje glify, zmienia kontury, składa litery z bazy i akcentu, konwertuje
formaty i poprawia hinting. Do samego odczytu i przycinania są prostsze `hb-shape`, `hb-subset` i `fonttools`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fontforge -lang=py -script SKRYPT.py [argumenty]` albo `-c "kod"`; argumenty trafiają do `sys.argv[1:]` |
| wersja | 20251009; moduł działa tylko w Pythonie z paczki (`fontforge -lang=py`) |
| katalog roboczy | zachowany z wywołania, więc ścieżki względne działają; w razie błędu `Open failed` podaj bezwzględne |
| stderr | baner, ostrzeżenie `pkg_resources` i uwagi o pominiętych tabelach; wynik czytaj ze stdout (`2>/dev/null`) |
| kroje | `/danaco-nexus/danaco-programs/zasoby/kroje/` (298 plików TTF i zestawy OTF, manifest `manifest.json`) |
| czas | operacje trwają ułamki sekundy, `nice` i `timeout` zbędne |

Kiedy co innego: podgląd tekstu, kerning i ligatury — `hb-view`, `hb-shape`; podzbiór znaków bez edycji —
`hb-subset`, `pyftsubset`; inspekcja tabel OpenType — `fonttools` (`ttx`); kompilacja UFO i designspace — `fontc`;
audyt jakości kroju — `fontspector`; rysowanie liter od zera — edytor graficzny.

## Koncepcja przed zmianą kroju

Krój pochodny ma sens, gdy jedna cecha wyróżnia markę, a reszta zostaje czytelna: pochylenie, zwężenie albo własny znak,
nie wszystko naraz. Dobierz krój wyjściowy do idei, zrób próbkę (`scripts/podglad-kroju.sh`) i porównaj z oryginałem
na tym samym rozmiarze, zanim krój trafi do projektu. Banały do ominięcia: pochylenie „na kursywę” bez oględzin,
zwężenie bez sprawdzenia odstępów, znak firmowy o innej wadze niż litery. Szczegóły i granice (kerning, zmiana grubości):
`references/kroje-pochodne-i-glify-wlasne.md`.

## Przepisy

### Kontrola kroju przed użyciem w projekcie

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Regular.otf
fontforge -lang=py -script $SKILL_DIR/scripts/kontrola_kroju.py $K 2>/dev/null
echo "kod=$?"
# oczekiwane: braki PL/typografia: -
# oczekiwane: glifow 504
# oczekiwane: kod=0
```

Raport na krój: rodzina i grubość, prawdziwa liczba glifów, brakujące znaki z zestawu `ĄąĆćĘęŁłŃńÓóŚśŹźŻż„”–—…`, metryki
pionowe (typo, hhea, win, flaga `USE_TYPO_METRICS`) i zliczenie problemów konturów. Kod wyjścia 1 oznacza braki znaków
albo błędy krytyczne (kontur otwarty, zły kierunek, odwrócone odwołanie). `len(font)` to liczba slotów kodowania,
nie glifów; glify licz `sum(1 for _ in f.glyphs())`.

### Konwersja OTF do WOFF2 i TTF

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Regular.otf
fontforge -lang=py -c "import fontforge,sys; f=fontforge.open(sys.argv[1]); f.generate('satoshi.woff2'); f.generate('satoshi.ttf'); f.close()" $K 2>/dev/null
file satoshi.woff2 satoshi.ttf | sed 's/,.*//'
# oczekiwane: satoshi.woff2: Web Open Font Format (Version 2)
# oczekiwane: TrueType Font data
```

WOFF2 z Satoshi Regular ma około 25 KB i nadaje się do `@font-face`. Format zapisu wynika z rozszerzenia ścieżki w `generate()`.

### Wsadowa konwersja katalogu

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi
mkdir -p wejscie && cp $K/Satoshi-Regular.otf $K/Satoshi-Bold.otf wejscie/
fontforge -lang=py -script $SKILL_DIR/scripts/konwertuj_wsadowo.py wejscie wyjscie woff2 2>/dev/null
# oczekiwane: 2 udanych, 0 bledow, 2 plikow razem
```

Kod wyjścia skryptu to 1, gdy choć jeden plik się nie skonwertował.

### Dobudowanie brakujących polskich liter

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/kohinoor-zerone/KohinoorZerone-One.otf
fontforge -lang=py -script $SKILL_DIR/scripts/uzupelnij_pl.py $K kz-pl.otf 2>/dev/null
fontforge -lang=py -script $SKILL_DIR/scripts/kontrola_kroju.py kz-pl.otf 2>/dev/null | grep braki
hb-shape kz-pl.otf "Ćó"
# oczekiwane: dobudowano: ĆćŃńÓóŚśŹźŻż
# oczekiwane: braki PL/typografia: -
# oczekiwane: Cacute
```

`glyph.build()` składa literę z glifu bazowego i znaku diakrytycznego (`acute`, `dotaccent`, `ogonek`) jako odwołania,
więc późniejsza zmiana „C” przenosi się na „Ć”. Skrypt wypisuje `NIE DA SIE ZBUDOWAC`, gdy krój nie ma akcentu (Styro nie
ma `ogonekcomb`): wtedy ogonek trzeba narysować albo zmienić krój, nie składaj „Ą” z przecinka.
Oceń wynik wzrokiem: `hb-view kz-pl.otf "ĆŃÓŚŹŻ ćńóśźż" --font-size=96 -o pl.png`. Akcent ma stać nad optycznym środkiem
litery, kreska Ć i Ś nie może dotykać sąsiada, kropka Ż w osi litery; `build()` centruje geometrycznie, więc w krojach
pochyłych i przy wąskich literach popraw `g.references` ręcznie.

### Kontur litery jako baza logotypu

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Bold.otf
fontforge -lang=py -c "import fontforge,sys; f=fontforge.open(sys.argv[1]); f['N'].export('litera_N.svg')" $K 2>/dev/null
grep -o 'fill="currentColor"' litera_N.svg
# oczekiwane: fill="currentColor"
```

SVG ma jedną ścieżkę wektorową z konturem „N”; dalszą obróbkę prowadzi `inkscape`.

### Wariant kroju, znak marki jako glif i próbka

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Bold.otf
fontforge -lang=py -c "import fontforge,sys; f=fontforge.open(sys.argv[1]); f['N'].export('znak.svg')" $K 2>/dev/null
fontforge -lang=py -script $SKILL_DIR/scripts/wariant-kroju.py $K wariant.otf --pochylenie 10 --szerokosc 0.88 --nazwa "Satoshi Skos" 2>/dev/null
fontforge -lang=py -script $SKILL_DIR/scripts/glif-z-svg.py wariant.otf marka.otf znak.svg --kod E000 --nazwa znak_n 2>/dev/null
fontforge -lang=py -script $SKILL_DIR/scripts/kontrola_kroju.py marka.otf 2>/dev/null | grep -E 'braki|samoprz'
bash $SKILL_DIR/scripts/podglad-kroju.sh marka.otf probka.png 64
# oczekiwane: zapisano wariant.otf: 504 glifów
# oczekiwane: glif znak_n U+E000
# oczekiwane: braki PL/typografia: -
# oczekiwane: zapisano probka.png
```

Pochylenie i zwężenie nie psują konturów (kontrola nie zgłasza samoprzecięć); zmiana grubości `--grubosc` tak,
dlatego przepis jej nie używa. Obejrzyj `probka.png`: skos wspólny dla liter i cyfr, akcenty nad literami.

### Pary kerningu dopisane do kroju i sprawdzone hb-shape

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Regular.otf
fontforge -lang=py -script $SKILL_DIR/scripts/dodaj-pary-kerningu.py $K pary.otf T,y,-70 V,a,-30 2>/dev/null
hb-shape $K "Ty"
hb-shape pary.otf "Ty"
# oczekiwane: zapisano pary.otf: par 2
# oczekiwane: [T=0+503|y=1+471]
# oczekiwane: [T=0+433|y=1+471]
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `len(font)` pokazuje dziesiątki tysięcy | to sloty kodowania | `sum(1 for _ in f.glyphs())` |
| `RuntimeError: Glyph object is not valid` | odczyt właściwości glifu po `export()` | odczytaj `width` i inne przed `export()` |
| `ValueError: Encoding is out of range` | `select` po nazwie nieistniejącego glifu | najpierw `createChar` |
| `SystemError` przy `font.close()` po `glyph.export()` | zamknięcie fontu po eksporcie glifu zgłasza wyjątek | w skrypcie jednorazowym pomiń `close()` po `export()` |
| `AttributeError: hasChar` | metody w tej wersji nie ma | `kod in font` |
| `Open failed` przy ścieżce względnej | stare wywołanie przez AppImage bez nakładki | ścieżki bezwzględne |
| brak liter w podglądzie, choć `cmap` ich nie ma | HarfBuzz składa literę z bazy i akcentu | pokrycie sprawdzaj w `cmap`, nie wzrokiem |
| ostrzeżenia „glyph named X is mapped to U+Y” | niezgodność nazwy glifu z mapowaniem | informacyjne, nie przerywaj |
| po zmianie grubości samoprzecięcia i brak ekstremów | `changeWeight` na krzywych | grubość przez krój zmienny i `fonttools`; po zmianie `kontrola_kroju.py` |
| zwężony krój ma luki w parach | kerning nie jest skalowany | zwężenie bliskie 1 albo ręczna poprawa par |

Po konwersji OTF do TTF przelicz hinting (`autoHint()`, `autoInstr()`). Szczegóły walidacji konturów, metryk i edycji glifów
leżą w pliku referencji. Łańcuchy: `kontrola_kroju.py` → `hb-subset` (przycięcie do używanych znaków) → wdrożenie; eksport
glifu do SVG → `inkscape` (znak marki); `hb-view` przed i po edycji.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/kontrola_kroju.py` | raport kroju: pokrycie polskich znaków, metryki, walidacja konturów (kod 1 przy brakach) |
| `scripts/uzupelnij_pl.py` | dobudowanie brakujących polskich liter z bazy i akcentu oraz czyszczenie konturów |
| `scripts/konwertuj_wsadowo.py` | konwersja całego katalogu OTF i TTF do WOFF2, TTF albo OTF |
| `references/edycja-i-naprawa.md` | tabela API, dodanie glifu, autohinting, eksport glifu, naprawa konturów, odczyt bitów walidacji i metryk |
| `references/kroje-pochodne-i-glify-wlasne.md` | krój marki z wariantu i znak firmowy jako glif: koncepcja, granice zmian, ocena obrazem |
| `references/kerning-i-ligatury.md` | gdy trzeba poprawić pary liter w logotypie, dodać ligaturę albo naprawić luki po zwężeniu kroju |
| `scripts/dodaj-pary-kerningu.py` | dopisanie par kerningu w nowej tabeli GPOS jednym poleceniem |
| `scripts/wariant-kroju.py` | pochylenie, zwężenie i nowa nazwa rodziny z czyszczeniem konturów |
| `scripts/glif-z-svg.py` | kontur z SVG jako nowy glif w obszarze prywatnym Unicode |
| `scripts/podglad-kroju.sh` | próbka kroju z polskimi znakami i znakiem własnym do PNG, do oględzin |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fontforge` · danaco-id-0557 · plik `SKILL.md`
