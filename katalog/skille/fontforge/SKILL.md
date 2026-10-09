---
name: fontforge
description: "FontForge — programowalny edytor krojów pisma sterowany skryptami Pythona (moduł `fontforge`), do sprawdzania pokrycia znaków (np. polskich diakrytyków), konwersji formatów (OTF/TTF/WOFF2/SVG), generowania logotypu z liter, autohintingu i wsadowej masowej obróbki wielu plików fontów naraz. Polecenie `fontforge -lang=py -script skrypt.py` (wersja 20251009) na serwerze Danaco. Użyj, gdy trzeba sprawdzić, czy dany krój ma pełne pokrycie polskich znaków przed użyciem w projekcie, przekonwertować krój między formatami (np. OTF→WOFF2 na stronę WWW), wyciągnąć kontur pojedynczej litery jako bazę logotypu, albo wsadowo przetworzyć całą bibliotekę krojów. Nie do samego PODGLĄDU renderowania tekstu (od tego `hb-view`/`hb-shape`, szybsze do tego celu), nie do prostego przycięcia fontu do zestawu znaków (od tego `hb-subset`/`pyftsubset`, prostsze API) — fontforge wygrywa, gdy trzeba faktycznie EDYTOWAĆ strukturę fontu (dodać/zmienić glif, kontur, metadane), nie tylko go odczytać czy przyciąć."
---

# fontforge — programowalna edycja krojów pisma

## 1. Do czego służy i mocne strony

FontForge to pełny edytor krojów pisma z bogatym API skryptowym w Pythonie (moduł `fontforge`) — pozwala
otwierać, analizować, modyfikować i eksportować fonty programowo, bez interfejsu graficznego. Na serwerze
bezokiennym to jedyne narzędzie do faktycznej **edycji struktury fontu** (nie tylko odczytu jak `hb-shape`
czy przycięcia jak `hb-subset`) — dodawanie/kopiowanie glifów, zmiana konturów, generowanie logotypów z liter,
konwersja formatów, poprawa hintingu.

**Mocne strony:**

- **Pełne API Pythona** (`fontforge.open()`, `font[kod_unicode]`, `glyph.export()`, `font.generate()` i
  dziesiątki innych metod) — dowolna operacja na foncie da się zaskryptować i uruchomić wsadowo na wielu
  plikach naraz.
- **Konwersja formatów** — OTF↔TTF, eksport do WOFF/WOFF2 (skompresowane formaty webowe), SVG (pojedynczy
  glif jako wektor), PFA/PFB (PostScript Type 1) — jeden silnik obsługujący wszystkie kierunki konwersji.
- **Sprawdzanie pokrycia znaków** — programowa kontrola, czy dany krój ma wszystkie potrzebne glify (np.
  pełny zestaw polskich znaków diakrytycznych) przed zatwierdzeniem do użycia w projekcie.
- **Eksport pojedynczego glifu do SVG** — szybki sposób na wyciągnięcie konturu jednej litery jako bazy do
  dalszej obróbki wektorowej (np. logotyp zbudowany z inicjału marki).
- **Autohinting** (`autoHint()`, `autoInstr()`) — automatyczna poprawa renderowania konturów w niskich
  rozdzielczościach ekranowych.
- Bardzo szybkie wykonanie typowych operacji — testy poniżej to ułamki sekund nawet dla fontu z
  dziesiątkami tysięcy glifów.

### Kiedy NIE używać i czym zastąpić

- **Sam podgląd renderowania tekstu, sprawdzenie kerningu/ligatur** — `hb-view`/`hb-shape` (HarfBuzz) są
  do tego szybsze i dają wynik dokładnie taki, jaki zobaczy przeglądarka (osobny skill `hb-view`).
- **Zwykłe przycięcie fontu do zestawu znaków (subsetting) bez żadnej edycji** — `hb-subset`/`pyftsubset`
  mają prostsze, celowane API do tego jednego zadania; fontforge da radę też to zrobić, ale to nie jego
  mocna strona.
- **Masowa inspekcja tabel binarnych fontu (nazwy, metadane, tabele OpenType)** — `fonttools`/`ttx`
  (konwersja do czytelnego XML) jest wygodniejsze do samej inspekcji niż pisanie skryptu FontForge.
- **Tworzenie kroju od zera z rysowaniem liter** — FontForge ma tryb graficzny do tego (poza zakresem tego
  skilla, który dotyczy trybu bezokiennego/skryptowego).
- **Renderowanie tekstu do obrazu w konkretnym foncie** — `hb-view --output-format png`, nie fontforge.

## 2. Uruchamianie na serwerze Nexusa

- Polecenie: `fontforge -lang=py -script <skrypt.py> [argumenty]` w `/danaco-nexus/danaco-programs/bin` (PATH) —
  skrypt bash uruchamiający AppImage FontForge.
- Wersja: **20251009** (`fontforge --version`).
- **PUŁAPKA KRYTYCZNA, potwierdzona w testach**: proces FontForge (opakowany jako AppImage) **zmienia
  katalog roboczy na `/danaco-nexus/danaco-programs/grafika/fontforge/program/app/usr`** zanim wykona skrypt — potwierdzone bezpośrednim
  sprawdzeniem `os.getcwd()` wewnątrz skryptu. Skutek: **każda ścieżka względna w wywołaniu (ścieżka do
  samego skryptu `-script`, ścieżki do fontów wejściowych, ścieżki wyjściowe) zostanie błędnie rozwiązana
  względem tego katalogu instalacyjnego, nie względem katalogu, z którego wywołano polecenie.** Zawsze
  używaj **bezwzględnych ścieżek** dla:
  1. samego pliku skryptu po `-script` (błąd bez tego: `can't open file
     '/danaco-nexus/danaco-programs/grafika/fontforge/program/app/usr/skrypt.py'`),
  2. wszystkich ścieżek plików wewnątrz skryptu (argumenty `sys.argv`, ścieżki w `fontforge.open()`,
     `font.generate()` itd.).
  ```bash
  # ŹLE (zawiedzie w tym katalogu roboczym):
  fontforge -lang=py -script skrypt.py krój.otf
  # DOBRZE:
  fontforge -lang=py -script "$(pwd)/skrypt.py" "$(pwd)/krój.otf"
  ```
- Brak modeli AI. Kroje marki Nexus: `/danaco-nexus/danaco-programs/zasoby/kroje/` (298 plików TTF + zestawy
  OTF, m.in. Fontshare: Satoshi, Clash, General Sans — manifest w `/danaco-nexus/danaco-programs/zasoby/kroje/manifest.json`).
- Praca bez okna (tryb `-script` nie otwiera GUI), CPU, bardzo lekka — operacje testowe (rozdz. 4) to
  pojedyncze setki milisekund (raport dwóch krojów: 0,38 s). Nie wymaga `nice`/`ionice`/`timeout`.
- **Ostrzeżenia przy otwieraniu fontu są normalne, nie błędy**: FontForge często wypisuje uwagi typu
  „The glyph named X is mapped to U+Y. But its name indicates it should be mapped to U+Z" — to informacja
  o niezgodności konwencji nazewnictwa glifów z ich faktycznym mapowaniem Unicode w danym foncie (częste w
  fontach eksportowanych z niektórych narzędzi projektowych), nieszkodliwe dla dalszej pracy skryptowej.

## 3. Przegląd API i opcji istotnych w praktyce

**Wywołanie z wiersza poleceń:**

```bash
fontforge -lang=py -script /bezwzgledna/sciezka/skrypt.py [argumenty dla skryptu]
```

Argumenty po ścieżce skryptu trafiają do `sys.argv[1:]` wewnątrz skryptu Pythona — standardowy mechanizm
`argv`, nie specjalna składnia FontForge.

**Najużywańsze metody API Pythona (moduł `fontforge`):**

| Wywołanie | Znaczenie |
|---|---|
| `fontforge.open(sciezka)` | otwórz plik fontu (OTF/TTF/PFA/SFD i inne), zwraca obiekt `font` |
| `len(font)` | liczba glifów w foncie |
| `punkt_kodowy in font` | czy dany kod Unicode ma przypisany glif (operator `in`, NIE metoda `hasChar` — sprawdzone, że ta metoda nie istnieje w tej wersji API) |
| `font[punkt_kodowy]` | dostęp do obiektu `glyph` po kodzie Unicode |
| `font.fontname` / `.familyname` / `.version` / `.em` | metadane fontu |
| `font.createChar(kod, nazwa)` | utwórz nowy, pusty glif pod danym kodem (`-1` = bez przypisania kodu, tylko nazwa) — **wymagane przed `selection.select(nazwa)` na nieistniejącej nazwie**, inaczej `ValueError: Encoding is out of range` |
| `font.selection.select(cel)` | zaznacz glif(y) po nazwie/kodzie do dalszych operacji (`copy`/`paste`) |
| `font.copy()` / `font.paste()` | kopiuj/wklej zaznaczone kontury między glifami |
| `glyph.export(sciezka)` | eksportuj pojedynczy glif jako obraz/SVG |
| `glyph.width` | szerokość (advance width) glifu |
| `font.autoHint()` / `font.autoInstr()` | automatyczny hinting konturów/instrukcji TrueType |
| `font.generate(sciezka)` | zapisz font w formacie określonym przez rozszerzenie ścieżki wyjściowej (`.ttf`, `.otf`, `.woff2`, `.svg`, `.pfa`...) |
| `font.close()` | zamknij font (zwolnij zasoby) |

## 4. Przepisy krok po kroku

Przepisy 2–6 pochodzą z prób 28.09.2026 na kroju Satoshi (Fontshare, OTF, 504 glify); przepisy 1, 7, 8, 9 i
skrypty w `scripts/` sprawdzono ponownie 01.10.2026.

### Przepis 1 — kontrola kroju przed zatwierdzeniem do projektu (gotowy skrypt)

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/fontforge/scripts
fontforge -lang=py -script $S/kontrola_kroju.py \
  /danaco-nexus/danaco-programs/zasoby/kroje/fontshare/satoshi/Satoshi-Regular.otf "$PWD/kandydat.otf" 2>/dev/null
```
Raport na krój: rodzina i grubość, **prawdziwa liczba glifów**, brakujące znaki z zestawu
`ĄąĆćĘęŁłŃńÓóŚśŹźŻż„”–—…`, metryki pionowe (typo/hhea/win, flaga `USE_TYPO_METRICS`) i zliczenie problemów
walidacji konturów. Kod wyjścia 1 = braki znaków albo błędy krytyczne (kontur otwarty, zły kierunek,
odwrócone odwołanie). Sprawdzone 01.10.2026 (0,38 s na dwa kroje):
- Satoshi Regular: 504 glify, braków brak, `typo 1010/-240 gap 100`, 35 glifów bez ekstremów — do użycia;
- Kohinoor Zerone One: brak `ĆćŃńÓóŚśŹźŻż`, 107 samoprzecięć, 6 złych kierunków — wymaga przepisu 8 albo
  innego kroju.

**`len(font)` to NIE liczba glifów**, tylko liczba slotów kodowania (Satoshi: `len(f)=65609`, a glifów 504 —
tyle samo co `maxp.numGlyphs` w fontTools). Glify licz `sum(1 for _ in f.glyphs())`.

### Przepis 2 — konwersja OTF → TTF

```python
import fontforge
f = fontforge.open("/bezwzgledna/sciezka/Satoshi-Regular.otf")
f.generate("/bezwzgledna/sciezka/satoshi.ttf")
f.close()
```

**Wynik próby**: 0,097 s, wynikowy TTF 73,6 KB (z 49,6 KB OTF — TTF koduje kontury krzywymi kwadratowymi
zamiast sześciennych jak OTF/CFF, co zwykle nieco zwiększa rozmiar pliku). Potwierdzone przez `file`:
poprawny `TrueType Font data`.

### Przepis 3 — konwersja do WOFF2 (skompresowany format webowy)

```python
import fontforge
f = fontforge.open("/bezwzgledna/sciezka/Satoshi-Regular.otf")
f.generate("/bezwzgledna/sciezka/satoshi.woff2")
f.close()
```

**Wynik próby**: 0,16 s, log potwierdził `Compressed 62376 to 25339` — kompresja WOFF2 zmniejszyła
rozmiar o ok. 59% względem nieskompresowanych danych fontu. Gotowy do bezpośredniego użycia w
`@font-face` na stronie WWW.

### Przepis 4 — eksport pojedynczego glifu do SVG (baza logotypu z litery)

```python
import fontforge
f = fontforge.open("/bezwzgledna/sciezka/Satoshi-Bold.otf")
g = f["N"]
szerokosc = g.width          # odczytaj wlasciwosci PRZED export()
g.export("/bezwzgledna/sciezka/litera_N.svg")
f.close()
```

**Wynik próby**: SVG 368 B z poprawną ścieżką wektorową konturu litery „N" (`<path fill="currentColor"
d="M207 800h-126v-731h127l343 518v-518h126v731h-126l-344 -518v518z" />`). **Pułapka potwierdzona w
teście**: po wywołaniu `glyph.export()` dalsze odwołania do właściwości tego samego obiektu `glyph` (np.
`g.width`) rzucają `RuntimeError: Glyph object is not valid, the font may have been closed` — **zawsze
odczytuj potrzebne właściwości glifu PRZED wywołaniem `export()`**, nie po.

### Przepis 5 — autohinting fontu przed finalnym generowaniem

```python
import fontforge
f = fontforge.open("/bezwzgledna/sciezka/Satoshi-Bold.otf")
f.autoHint()
f.autoInstr()
f.generate("/bezwzgledna/sciezka/satoshi_hinted.ttf")
f.close()
```

**Wynik próby**: 0,099 s, wynikowy plik 74,3 KB — automatyczna poprawa hintingu (instrukcji renderowania w
niskich rozdzielczościach ekranowych), przydatna zwłaszcza przy konwersji OTF→TTF, gdzie oryginalny hinting
OTF/CFF nie przenosi się bezpośrednio na instrukcje TrueType.

### Przepis 6 — dodanie nowego glifu przez skopiowanie istniejącego konturu (baza do dalszej edycji)

```python
import fontforge
f = fontforge.open("/bezwzgledna/sciezka/Satoshi-Regular.otf")
przed = len(f)
f.createChar(-1, "nowyGlif")   # najpierw utworz pusty slot pod nazwa
f.selection.select("A")
f.copy()
f.selection.select("nowyGlif")
f.paste()
print(przed, "->", len(f))
f.close()
```

**Wynik próby**: `65609 -> 65610` (`len(f)` liczy sloty kodowania; nowy slot = nowy glif) — potwierdzone dodanie. **Pułapka potwierdzona w teście**:
próba `f.selection.select("nazwa_nieistniejaca")` BEZ wcześniejszego `f.createChar()` rzuca
`ValueError: Encoding is out of range` — nazwany glif musi najpierw istnieć w foncie (przez `createChar`
albo już być obecny), zanim można go zaznaczyć po nazwie.

### Przepis 7 — wsadowa konwersja całego katalogu krojów (gotowy skrypt)

```bash
fontforge -lang=py -script "$(pwd)/konwertuj_wsadowo.py" \
  /bezwzgledna/sciezka/katalog_otf /bezwzgledna/sciezka/katalog_woff2 woff2
```
(skrypt leży w `/danaco-nexus/danaco-programs/katalog/skille/fontforge/scripts/konwertuj_wsadowo.py` — podawaj tę ścieżkę
bezwzględnie; kod wyjścia 1, gdy choć jeden plik się nie skonwertował).

**Wynik próby**: 2 pliki (Satoshi Regular + Bold) skonwertowane w jednym wywołaniu, log
`OK Satoshi-Bold -> .../Satoshi-Bold.woff2 (25240 B)` / analogicznie dla Regular, podsumowanie
`2 udanych, 0 bledow, 2 plikow razem`. Ten skrypt — **wszystkie trzy
argumenty (katalog wejściowy, wyjściowy, rozszerzenie) muszą być ścieżkami bezwzględnymi** zgodnie z
pułapką z rozdz. 2 (test z katalogiem względnym zwrócił `Brak plikow krojow w test_wejscie`, mimo że
katalog istniał — bo `glob.glob()` szukał go względem `/danaco-nexus/danaco-programs/grafika/fontforge/program/app/usr`, nie
bieżącego katalogu wywołania).

### Przepis 8 — dobudowanie brakujących polskich liter z bazy i akcentu (gotowy skrypt)

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/fontforge/scripts
fontforge -lang=py -script $S/uzupelnij_pl.py "$PWD/KohinoorZerone-One.otf" "$PWD/kz-pl.otf" 2>/dev/null
fontforge -lang=py -script $S/kontrola_kroju.py "$PWD/kz-pl.otf" 2>/dev/null; echo $?   # 0
hb-shape kz-pl.otf "Ćó"                                   # [Cacute=0+533|oacute=1+508]
```
`glyph.build()` składa literę z glifu bazowego i znaku diakrytycznego (`acute`/`acutecomb`, `dotaccent`,
`ogonek`) jako **odwołania** (references), więc późniejsza zmiana „C” albo akcentu przenosi się na „Ć”.
Sprawdzone 01.10.2026: Kohinoor Zerone One — dobudowano 12 liter `ĆćŃńÓóŚśŹźŻż` w 0,24 s, raport po
naprawie: kod 0, samoprzecięć 107 → 9. Decyzje:
- Skrypt wypisuje `NIE DA SIE ZBUDOWAC`, gdy krój nie ma akcentu (np. Styro: brak `ogonekcomb`) — wtedy
  ogonek trzeba narysować (GUI, `fontra`) albo zmienić krój; nie składaj Ą z przecinka.
- Oceń wynik wzrokiem: `hb-view kz-pl.otf "ĆŃÓŚŹŻ ćńóśźż" --font-size=96 -o pl.png`. Akcent ma stać
  nad optycznym środkiem litery (w „ó” nad środkiem owalu), kreska Ć/Ś nie może dotykać sąsiedniej
  litery, kropka Ż w osi litery. `build()` centruje akcent geometrycznie — w krojach pochyłych i
  przy wąskich literach poprawiaj ręcznie `g.references` (przesunięcie) albo kotwice.
- **Licencja**: dodanie glifów to modyfikacja kroju. OFL pozwala na nią, ale jeśli krój ma *Reserved Font
  Name*, wynik musi nosić inną nazwę (`f.familyname = "… PL"`, `f.fontname`, `f.fullname`). Kroje z licencją
  Fontshare FFL (np. Satoshi, Kohinoor — plik `FFL.txt` obok) **zabraniają modyfikacji** — wtedy tylko do
  wewnętrznej makiety, do klienta inny krój.

### Przepis 9 — naprawa konturów zgłoszonych przez walidację

```python
for g in f.glyphs():
    if g.validate(True) & (0x4 | 0x8 | 0x20):   # samoprzecięcie, zły kierunek, brak ekstremów
        g.removeOverlap(); g.correctDirection(); g.addExtrema(); g.round()
```
`removeOverlap()` usuwa samoprzecięcie, ale zostawia **niecałkowite współrzędne** (bit `0x80000`, sprawdzone
na „A” Kohinoor: `0x100004` → `0x180000`) — dlatego zawsze kończ `round()`. Przy TTF z hintingiem po naprawie
przelicz instrukcje (`autoHint()`, `autoInstr()` — przepis 5).

## 4b. Jak czytać wynik kontroli kroju

**Bity `glyph.validate(True)`** (zweryfikowane na tym serwerze naprawą konkretnych glifów):

| Bit | Znaczenie | Waga | Działanie |
|---|---|---|---|
| `0x2` | kontur otwarty | krytyczny — dziury w wypełnieniu | popraw kontur (GUI) |
| `0x4` | samoprzecięcie | średni: w OTF/CFF nakładające się kontury dają prześwity w niektórych rendererach | `removeOverlap()` + `round()` |
| `0x8` | zły kierunek konturu | krytyczny przy rasteryzacji niezerowej — „wywinięte” wnętrza | `correctDirection()` |
| `0x20` | brak punktów w ekstremach | niski, ale gorszy hinting i kontrola jakości Google Fonts | `addExtrema()` |
| `0x80000` | współrzędne niecałkowite | niski; po zapisie zaokrąglone, ale mogą przesunąć styki | `round()` |
| `0x100000` | glif bez części kotwic | informacyjny, gdy krój ma pozycjonowanie znaków (`mark`) | zwykle ignoruj |

**Metryki pionowe** (linia raportu `metryki:`): trzy zestawy — `typo` (OS/2), `hhea` (macOS, przeglądarki),
`win` (Windows, obcinanie). Dobry krój webowy: `USE_TYPO_METRICS=True`, typo i hhea równe (różne → inna
wysokość wiersza na Windows i macOS, „skaczący” layout), `winAscent/winDescent` ≥ najwyższy/najniższy punkt
glifów (inaczej Windows obcina ogonki „ą”, „ę” i kreski „Ś” w nagłówkach). Satoshi i Kohinoor na serwerze
spełniają warunek równości typo = hhea.

**Pokrycie**: brak glifu dla „Ć” bywa niewidoczny w podglądzie — HarfBuzz (`hb-view`, Chrome, Firefox) rozkłada
literę na `C + U+0301` i składa ją z bazy i akcentu, jeśli krój ma `acutecomb`. Sprawdzone 01.10.2026:
Kohinoor bez „Ć” renderuje się w `hb-view` poprawnie (`[C|acutecomb@-508,162]`), Styro bez kotwic stawia akcent
w złym miejscu (`acutecomb=0+0`), a „ą” daje `.notdef`. Generatory PDF, Word i starsze systemy takiego
składania nie robią — dlatego pokrycie sprawdzaj w `cmap` (przepis 1), a wzrok tylko uzupełnia.

## 5. Jakość studyjna, wydajność, limity i pułapki

- **`len(font)` zwraca liczbę slotów kodowania (np. 65 609), nie glifów** — przepis 1.
- **Ścieżki względne = najczęstsza przyczyna niepowodzeń** — patrz rozdz. 2 i przepisy 7. Zawsze buduj
  polecenia z `$(pwd)/...` albo z jawnymi ścieżkami bezwzględnymi.
- **`glyph.export()` unieważnia dalsze odczyty tego samego obiektu glifu** — odczytaj właściwości PRZED
  eksportem (przepis 4).
- **Nowe nazwane glify wymagają `createChar()` przed `selection.select()`** — patrz przepis 6.
- **Brak metody `hasChar()`** w tej wersji API — sprawdzaj pokrycie znaku operatorem `kod in font`, nie
  metodą (błąd `AttributeError` potwierdzony w testach przy próbie użycia nieistniejącej metody).
- **Ostrzeżenia o niezgodności nazwa↔Unicode** są informacyjne, nie blokują dalszej pracy — nie traktuj ich
  jako powód do przerwania skryptu.
- **Zawsze `font.close()` na końcu skryptu** — zwalnia zasoby, istotne przy wsadowym przetwarzaniu wielu
  plików w pętli (bez tego pamięć procesu rośnie z każdym kolejnym otwartym fontem).
- **Wydajność**: wszystkie testowane operacje to ułamki sekund —
  fontforge nie stanowi wąskiego gardła nawet przy przetwarzaniu wielu plików wsadowo.

## 6. Łączenie z innymi programami i weryfikacja wyniku

**Łańcuchy:**

1. `fontforge` (przepis 1: kontrola pokrycia znaków) → decyzja o zatwierdzeniu kroju do marki → `hb-subset`/
   `pyftsubset` (przycięcie do faktycznie używanych znaków) → wdrożenie na stronie.
2. `fontforge` (konwersja/eksport WOFF2) → `fonttools`/`ttx` (dodatkowa inspekcja tabel wynikowego fontu,
   jeśli trzeba potwierdzić poprawność struktury) → wdrożenie.
3. `fontforge` (eksport glifu do SVG, przepis 4) → `inkscape` (dalsza edycja wektorowa konturu litery jako
   bazy logotypu) → finalny znak marki.
4. `hb-view` (szybki podgląd wizualny PRZED i PO edycji fontforge) — sprawdzenie, że modyfikacja (nowy
   glif, autohinting) nie popsuła renderowania pozostałych znaków.

**Weryfikacja wyniku:**

- **Liczba glifów przed/po** (`sum(1 for _ in f.glyphs())`, nie `len(font)`) przy operacji dodającej/usuwającej
  glify (przepis 6, 8) — potwierdzenie oczekiwanej zmiany.
- **`hb-shape` zamiast samego `hb-view`** po dobudowaniu znaków: `[Cacute=0+533|oacute=1+508]` = gotowe glify;
  `[C=0+523|acutecomb=0@-508,162+0|…]` = krój ich nie ma, a HarfBuzz składa literę z bazy i akcentu (sekcja 4b).
- **`file wynik.ttf/.woff2`** — kontrola, że wygenerowany plik ma poprawny nagłówek formatu (np.
  `TrueType Font data`, `Web Open Font Format (Version 2)`).
- **Ponowne otwarcie wygenerowanego pliku przez `fontforge.open()`** w osobnym skrypcie kontrolnym —
  potwierdzenie, że plik wynikowy jest poprawny i wczytywalny (nie tylko że proces zakończył się bez błędu).
- **`hb-view`/`hb-shape` na wygenerowanym pliku** — ostateczna kontrola, że font faktycznie renderuje
  oczekiwany tekst poprawnie (fontforge może zapisać strukturalnie poprawny, ale wizualnie błędny plik przy
  nieostrożnej edycji konturów).

## 6b. Licencja kroju decyduje, czy wolno go zmieniać

Zanim uruchomisz przepis 2, 3, 6, 8 albo 9 na kroju klienta lub z `/danaco-nexus/danaco-programs/zasoby/kroje/`, sprawdź
plik licencji obok kroju i `nameID 13` (skill `dane`, przepis 7):
- **SIL OFL 1.1** (Google Fonts, Velvetyne, większość `fontsource/`): modyfikacja, konwersja i subset wolno;
  przy *Reserved Font Name* zmień nazwę rodziny w wyniku.
- **Fontshare FFL** (katalog `fontshare/`, plik `FFL.txt` — Satoshi, Clash, General Sans, Kohinoor…): sekcja 02
  zabrania bez zgody ITF **modyfikacji glifów, subsettingu, konwersji formatu i zmiany nazw/metadanych**.
  Wolno: używać kroju do logo, grafik i dokumentów oraz hostować go na własnej stronie. Na WWW bierz więc
  oficjalne pliki WOFF2 z Fontshare, a nie konwertuj OTF z serwera; przepisy 2–3 na Satoshi to wyłącznie
  próba techniczna. Logo z liter (przepis 4 → Inkscape) jest dozwolone — to „creative work”, nie font.
- **Krój komercyjny klienta**: zwykle EULA na konkretną liczbę stanowisk/odsłon; konwersja i subset często
  wymagają licencji webowej — zapytaj klienta, zanim cokolwiek wygenerujesz.

## 7. Licencja

FontForge jest wydawany na licencji **GNU GPL v3 lub nowszej, z częściami na licencji BSD** — wolne
oprogramowanie, pełne użycie komercyjne dozwolone. Kroje testowane w tym skillu (Satoshi, Fontshare) mają
własną licencję darmową do użytku komercyjnego z warunkami Fontshare — sprawdź
`/danaco-nexus/danaco-programs/zasoby/kroje/manifest.json` przed użyciem konkretnego kroju w materiale klienckim, zwłaszcza po
jego zmodyfikowaniu przez fontforge (zmieniony font wciąż podlega oryginalnej licencji kroju źródłowego).
