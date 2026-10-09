---
name: dane
description: "fontTools na serwerze Nexusa (polecenia fonttools/pyftsubset/ttx — fontTools 4.66 z brotli, WOFF2 działa; API także w środowisku Pythona „dane\", fontTools 4.65 bez brotli) — subsetting krojów pisma do rzeczywiście używanych znaków (polskie diakrytyki, konkretny tekst), konwersja TTF/OTF do WOFF/WOFF2 pod stronę WWW, wyciąganie statycznej wagi z fontu zmiennego (variable font instancing), inspekcja struktury fontu przez ttx (nazwy, licencja, osie), weryfikacja renderowania przez hb-view. Sięgaj po ten skill zawsze, gdy trzeba przygotować krój pisma na stronę WWW, zmniejszyć wagę fontu, wyciąć jeden statyczny wariant z fontu zmiennego (variable font), sprawdzić metadane/licencję czcionki albo gdy pada „font\", „krój pisma\", „WOFF2\", „subsetting\", „fonttools\", „pyftsubset\" — częste zadanie przy każdym nowym projekcie web Danaco, bo obcięcie fontu jest obowiązkowe przed publikacją (patrz pole `obowiazkowy_dla` = `web` w rejestrze programów)."
---

# Środowisko „dane" (fontTools) na serwerze Nexusa

## Do czego służy i kiedy sięgać

To nie jeden program, tylko **środowisko Pythona z pakietem fontTools** udostępniające dwa polecenia w PATH
(`fonttools` — cały zestaw narzędzi, `pyftsubset` — skrót do samego subsettingu) plus pełne API Pythona do
programowej pracy z fontami. Rejestr programów serwera oznacza `pyftsubset` jako **obowiązkowy dla projektów
web** — każdy font trafiający na stronę Danaco powinien przejść przez subsetting, bo pełne rodziny fontów
zmiennych (variable fonts) w `/danaco-nexus/danaco-programs/zasoby/kroje` mają po kilkaset KB do ponad 1 MB, a strona potrzebuje
zwykle tylko ułamka glifów (łacinka + polskie znaki, bez cyrylicy/greki/CJK, które te fonty też zawierają).

Sięgaj po to środowisko, gdy zadanie to:
- **subsetting** — obcięcie fontu do faktycznie używanych znaków przed wysłaniem na stronę (obowiązkowe),
- **konwersja do WOFF/WOFF2** — format webowy zamiast surowego TTF/OTF,
- **wyciągnięcie statycznego wariantu z fontu zmiennego** (np. „chcę tylko Inter Bold 700", a mam plik
  zmienny z osią `wght` 100–900) — `varLib.instancer`,
- **inspekcja fontu** — nazwa, foundry, licencja, lista osi zmiennych, liczba glifów — przez `ttx` albo
  bezpośrednio przez API `fontTools.ttLib.TTFont` w Pythonie,
- **weryfikacja renderowania** po obróbce — czy font nadal poprawnie składa polskie znaki diakrytyczne.

### Kiedy NIE używać i czym zastąpić

- **Edycja kształtu liter, rysowanie nowego kroju** — to `fontforge`, nie fontTools (fontTools operuje na
  strukturze danych fontu, nie ma edytora graficznego konturów).
- **Test jakości typograficznej / zgodności ze standardami** (kontrast, hinting, kompletność tabel OpenType)
  — środowisko `srodowiska/druk` ma `fontbakery` (audyt jakości fontu) obok tego samego `fontTools`.
- **Sam podgląd, jak wygląda tekst danym krojem, bez modyfikacji pliku** — `hb-view` (HarfBuzz) jest prostszy
  do samego renderu; fontTools użyj, gdy trzeba faktycznie zmienić plik fontu.
- **Fonty w dokumentach PDF/DOCX** (ekstrakcja, osadzanie) — to `pdftotext`/`pikepdf`/LibreOffice, nie
  fontTools, który pracuje na samych plikach fontów (`.ttf`/`.otf`/`.woff`).

## Uruchamianie na serwerze Nexusa

```
/danaco-nexus/danaco-programs/bin/fonttools -h | head -1
→ fonttools v4.66.0
```

**Pułapka:** `fonttools --version` **nie działa** — rzuca `ImportError: No module named fontTools.--version`,
bo `fonttools` bez podkomendy próbuje zinterpretować pierwszy argument jako nazwę modułu-podkomendy. Wersję
odczytaj z pierwszej linii `fonttools -h` albo `fonttools help`, albo programowo:
`python3 -c "import fontTools; print(fontTools.__version__)"`.

Polecenia `fonttools`, `pyftsubset` i `ttx` są w PATH przez `/danaco-nexus/danaco-programs/bin` — od 2026-09-29 to
dowiązania do środowiska `/danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko` (fontTools 4.66.0 z `brotli`,
`zopfli` i `unicodedata2`), więc **`--flavor=woff2` działa wprost** (próba: Lato-Regular.ttf 656 568 B →
podzbiór polski WOFF2 40 136 B). Samo środowisko `/danaco-nexus/danaco-programs/kod/python/srodowiska/dane`
(`python-dane`, fontTools 4.65) nadal **nie ma `brotli`**: `python-dane -m fontTools.subset … --flavor=woff2`
kończy się `ImportError: No module named brotli` i nie tworzy pliku — do WOFF2 używaj poleceń z `bin/`.

**Druga droga do WOFF2 (starsza):** środowisko `python-druk` (pikepdf, fontmake, fontbakery) też ma `brotli`
— przepisy niżej, które wołają jego interpreter, działają nadal:
```bash
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python -m fontTools.subset font.ttf \
  --text-file=tekst.txt --output-file=wynik.woff2 --flavor=woff2
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python -m fontTools.ttLib.woff2 compress font.ttf -o wynik.woff2
```
Alternatywnie, jeśli WOFF2 nie jest twardym wymogiem: **`--flavor=woff`** (starszy format, kompresja zlib
zamiast brotli) działa od razu w środowisku `dane`, bez przełączania interpretera — różnica w wadze pliku
jest zauważalna, ale WOFF nadal jest wspierany przez wszystkie używane dziś przeglądarki (patrz przepis 4).

## Przegląd poleceń istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `pyftsubset FONT --text-file=PLIK --output-file=WYNIK` | subsetting do znaków z pliku tekstowego |
| `pyftsubset FONT --unicodes=U+XXXX,U+YYYY-ZZZZ --output-file=WYNIK` | subsetting do zakresów Unicode |
| `pyftsubset FONT --flavor=woff\|woff2` | ustawia format wyjściowy (patrz pułapka wyżej dla woff2) |
| `fonttools varLib.instancer FONT oś=wartość ... -o WYNIK` | statyczna instancja z fontu zmiennego |
| `fonttools ttx -t TABELA -o WYNIK.ttx FONT` | zrzut wybranej tabeli fontu do czytelnego XML |
| `fonttools ttx WYNIK.ttx` | odwrotnie: XML z powrotem do binarnego fontu |
| `fonttools ttLib.woff2 compress FONT -o WYNIK.woff2` | konwersja całego fontu (bez subsettingu) do WOFF2 |
| `fonttools merge FONT1 FONT2 -o WYNIK` | scalenie dwóch fontów (np. dogranie symboli) |

## Przepisy krok po kroku (przetestowane na tym serwerze)

Pliki próbne: `IBMPlexMono-Regular.ttf` (135 580 B, statyczny) i `Inter[opsz,wght].ttf` (876 576 B, zmienny,
osie `opsz` 14–32 i `wght` 100–900) z `/danaco-nexus/danaco-programs/zasoby/kroje`.

### 1. Subsetting do polskiego alfabetu (plik tekstowy ze wszystkimi potrzebnymi znakami)

```bash
echo -n "AaĄąBbCcĆćDdEeĘęFfGgHhIiJjKkLlŁłMmNnOoÓóPpQqRrSsŚśTtUuVvWwXxYyZzŹźŻż0123456789 .,!?-–—:;()%/@#&" \
  > alfabet-pl.txt
pyftsubset IBMPlexMono-Regular.ttf --text-file=alfabet-pl.txt --output-file=wynik.ttf
```
Wynik próby: **0,08 s**, z 135 580 B do **22 948 B** (spadek o 83%), liczba glifów spadła z 1033 do **138**
(zweryfikowano przez `TTFont(...)['maxp'].numGlyphs`). Ostrzeżenie `meta NOT subset; don't know how to
subset; dropped` jest nieszkodliwe — tabela `meta` (metadane językowe OpenType 1.8+) jest rzadko używana i
bezpiecznie ją pominąć.

### 2. Subsetting + WOFF2 przez środowisko `druk` (docelowy format webowy)

```bash
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python -m fontTools.subset IBMPlexMono-Regular.ttf \
  --text-file=alfabet-pl.txt --output-file=wynik.woff2 --flavor=woff2
```
Wynik próby: **0,11 s**, **8 340 B** — spadek o **94% względem oryginału** (135 580 B) i wciąż o 64%
względem samego subsetu TTF (22 948 B) dzięki kompresji brotli. To docelowy przepis do produkcji.

### 3. Subsetting + WOFF (zlib) bez przełączania środowiska — szybka alternatywa

```bash
pyftsubset IBMPlexMono-Regular.ttf --text-file=alfabet-pl.txt --output-file=wynik.woff --flavor=woff
```
Wynik próby: **0,07 s**, **11 292 B** (spadek o 91,7% względem oryginału). Gorzej niż WOFF2 (8 340 B), ale
o ok. 35% gorzej, nie o rząd wielkości — akceptowalne, gdy nie chce się przełączać interpretera Pythona
między dwoma środowiskami w jednym skrypcie wsadowym.

### 4. Subsetting przez jawne zakresy Unicode zamiast pliku tekstowego

```bash
pyftsubset IBMPlexMono-Regular.ttf \
  --unicodes="U+0020-007E,U+0104,U+0105,U+0106,U+0107,U+0118,U+0119,U+0141,U+0142,U+0143,U+0144,U+00D3,U+00F3,U+015A,U+015B,U+0179,U+017A,U+017B,U+017C" \
  --output-file=wynik-unicode.ttf
```
Wynik próby: **0,08 s**, **24 820 B**. Metoda przez `--unicodes` jest wygodniejsza, gdy nie ma jeszcze
gotowego tekstu strony (np. na etapie przygotowania biblioteki fontów „na zapas") — powyższy zakres to
pełna podstawowa łacinka (U+0020–007E) plus wszystkie polskie znaki diakrytyczne spoza tego zakresu.
Metoda z przepisu 1 (`--text-file`) daje mniejszy plik, jeśli faktyczna treść strony używa węższego zestawu
znaków niż „cały możliwy polski alfabet".

### 5. Wyciągnięcie jednej statycznej wagi z fontu zmiennego (variable font instancing)

```bash
fonttools varLib.instancer "Inter[opsz,wght].ttf" wght=700 opsz=14 -o inter-bold-14.ttf
```
Wynik próby: **1,23 s** (zauważalnie wolniejsze niż subsetting — instancer przelicza całą geometrię konturów
dla zadanych współrzędnych osi), z 876 576 B do **343 104 B** (spadek o 61%, bo font zmienny niesie dane dla
całego zakresu obu osi naraz). Log potwierdza wykonane kroki: `Dropping avar table`, `Instantiating STAT
table`, `Dropping fvar table`, `Setting OS/2.usWeightClass = 700`. Komunikat `Attempting to fix
OTLOffsetOverflowError` jest częścią normalnej naprawy tabel OpenType po instancjacji, nie błędem — sprawdź
wynik: obecność `fvar` w wynikowym pliku musi być **zerowa** (`fonttools ttx -t fvar -o - inter-bold-14.ttf`
powinno zwrócić pusty/brak wyniku — font statyczny nie ma już osi).

### 6. Sprawdzenie dostępnych osi fontu zmiennego przed instancjacją

```bash
fonttools ttx -t fvar -o osie.ttx "Inter[opsz,wght].ttf"
```
Wynik próby na pliku Inter z `/danaco-nexus/danaco-programs/zasoby/kroje`: dwie osie — `opsz` (Optical size) zakres **14,0–32,0**,
domyślna 14,0; `wght` (Weight) zakres **100,0–900,0**, domyślna 400,0. Zawsze sprawdzaj to **przed**
przepisem 5 — wartość spoza zakresu osi (np. `wght=950`) zostanie po cichu przycięta (clamp) do maksimum
bez błędu, co może dać nieoczekiwany, zbyt lekki/ciężki wynik bez żadnego ostrzeżenia.

### 7. Inspekcja tabeli `name` — właściciel, licencja, wersja fontu

```bash
fonttools ttx -t name -o nazwy.ttx font.ttf
```
albo programowo (szybsze do jednorazowego sprawdzenia w skrypcie):
```python
from fontTools.ttLib import TTFont
f = TTFont("IBMPlexMono-Regular.ttf")
print(f["name"].getDebugName(13))   # tekst licencji
print(f["name"].getDebugName(0))    # copyright
```
Wynik próby dla IBM Plex Mono: nameID 13 (tekst licencji) = *„This Font Software is licensed under the SIL
Open Font License, Version 1.1...”*, nameID 0 (copyright) = *„Copyright 2017 IBM Corp. All rights reserved.”*
— to jedyny pewny sposób, żeby **przed użyciem fontu w projekcie klienta** sprawdzić jego rzeczywistą
licencję zamiast polegać na nazwie katalogu; rób to jako pierwszy krok dla każdego nowego kroju
z nieznanym pochodzeniem trafiającego do `/danaco-nexus/danaco-programs/zasoby/kroje`.

### 8. Weryfikacja liczby glifów przed/po (kontrola, że subsetting nie ucięło za dużo)

```python
from fontTools.ttLib import TTFont
pelny = TTFont("IBMPlexMono-Regular.ttf")["maxp"].numGlyphs
subset = TTFont("wynik.ttf")["maxp"].numGlyphs
print(pelny, "→", subset)
```
Wynik próby: **1033 → 138** glifów. Jeśli liczba po subsettingu jest **mniejsza niż liczba unikatowych
znaków w pliku wejściowym `--text-file`** (uwzględniając, że jeden znak może wymagać kilku glifów przez
ligatury/składanie), coś w tekście źródłowym się nie zmapowało — sprawdź ostrzeżenia na stderr
(`pyftsubset` wypisuje `WARNING` dla każdego pominiętego znaku, jeśli jakiś kod punktu nie istnieje w foncie
źródłowym).

### 9. Weryfikacja renderowania po obróbce (czy diakrytyki nadal się poprawnie składają)

```bash
hb-view wynik.ttf --text="Zażółć gęślą jaźń" -o podglad.png
```
Wynik próby: **0,01 s**, PNG 2643×365 px, 27 248 B — realny obraz z wyrenderowanym tekstem testowym
zawierającym wszystkie polskie znaki diakrytyczne. To jedyny pewny sposób sprawdzenia „na oko" (przez
`magick identify`/otwarcie pliku), że subsetting nie urwał żadnego glifu potrzebnego do złożenia polskiego
tekstu — sam brak błędu w `pyftsubset` tego nie gwarantuje, jeśli lista `--unicodes`/`--text-file` była
niepełna względem faktycznej treści strony.

### 10. Konwersja całego fontu (bez subsettingu) do WOFF2 — gdy potrzebna jest pełna rodzina znaków

```bash
/danaco-nexus/danaco-programs/grafika/python-druk/srodowisko/bin/python -m fontTools.ttLib.woff2 compress \
  IBMPlexMono-Regular.ttf -o pelny.woff2
```
Wynik próby: **0,24 s**, z 135 580 B do **39 176 B** (spadek o 71% samą kompresją brotli, bez usuwania
żadnych glifów) — dla projektów wielojęzycznych, gdzie subsetting do jednego języka nie wchodzi w grę.

### 11. Kontrola pokrycia: czy subset ma wszystkie znaki z treści strony

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/dane/references/pokrycie.py
$S inter-pl-400.woff2 dist/index.html dist/oferta.html teksty/*.txt; echo $?
```
Skrypt wycina `<script>`/`<style>` i znaczniki z HTML, zbiera znaki i wypisuje te, których nie ma w `cmap`
fontu; kod 1 = braki. Sprawdzone 01.10.2026 na stronie z „Cena: 1 299,00 zł — „promocja” → 50% taniej™ ☺”:
subset z polskim alfabetem zgłosił `U+2122 ™`, `U+2192 →`, `U+263A ☺`; pełny Inter — tylko `☺` (krój go
nie ma: taki znak trzeba zastąpić ikoną SVG albo zostawić fontowi systemowemu). Uruchamiaj w CI po każdej
zmianie treści — to tańsze niż wizualny przegląd każdej podstrony.

## Decyzje przy przygotowaniu kroju na stronę (z pomiarami)

Pomiar 01.10.2026, `Inter[opsz,wght].ttf` (876 576 B), lista znaków = polski alfabet + cyfry + interpunkcja
typograficzna („ ” – — … « » ’ € © ® ° ×), wszystko jako WOFF2 przez `pyftsubset` z `bin/`:

| Wariant | WOFF2 | Kiedy wybrać |
|---|---|---|
| zmienny, pełne osie, domyślne cechy | 38 812 B | strona używa 3+ grubości albo animuje `font-weight` |
| zmienny zawężony `wght=400:700` (`varLib.instancer`), potem subset | 26 968 B | 3+ grubości, ale w wąskim zakresie — tnij oś przed subsettingiem |
| statyczny Regular (`wght=400 opsz=14`) | 10 088 B | 1–2 grubości: dwa statyczne pliki (≈ 20 KB) są lżejsze niż jeden zmienny |
| statyczny Bold (`wght=700 opsz=14`) | 10 444 B | jw. |
| zmienny + `--layout-features='*'` | 68 592 B | prawie nigdy — +77% wagi za cechy, których strona nie używa |
| zmienny + `--layout-features+=tnum,case,ss01` | 42 932 B | gdy CSS używa tych cech (tabele cen, wersaliki, wariant marki) |
| `--no-hinting` / `--desubroutinize` | 38 896 B (bez zysku) | nie warto dla TTF zmiennego; hinting zostaw dla Windows |

Reguły, które z tego wynikają:
1. **Najpierw policz grubości i style faktycznie użyte w CSS** (`grep -o 'font-weight:[^;]*' -r src | sort -u`).
   1–2 grubości → statyczne instancje; 3+ → zmienny, z osią zawężoną do używanego zakresu.
2. **Lista znaków = tekst strony + interpunkcja typograficzna + znaki z CMS-a.** Dla stron z treścią
   redakcyjną bierz cały polski alfabet z interpunkcją (jak wyżej), dla statycznego landingu — `--text-file`
   z wyrenderowanego HTML. Sprawdź pokrycie skryptem `references/pokrycie.py` (przepis 11).
3. **Cechy OpenType: domyślny subset WYRZUCA `tnum`, `case`, `ss01…`, `cv01…`, `zero`** (sprawdzone: po
   subsecie Inter zostają tylko `calt frac numr dnom`). Jeśli CSS ma `font-variant-numeric: tabular-nums`,
   `font-feature-settings: "ss01"` albo wersaliki z `case` — dodaj je `--layout-features+=…`, inaczej
   kolumny cyfr przestaną się wyrównywać bez żadnego błędu.
4. **Nie dziel polskiego tekstu na `unicode-range` latin / latin-ext.** Ą, ć, ę, ł, ń, ś, ź, ż leżą w
   latin-ext (U+0100–017F), więc polska strona i tak ściągnie oba pliki — jeden plik z polskim zestawem
   jest lżejszy (mniej żądań). Podział ma sens dopiero dla stron wielojęzycznych (cyrylica, greka osobno).
5. **Budżet**: dobry subset tekstowego kroju to **10–30 KB na plik WOFF2**, cały zestaw fontów strony
   najlepiej < 100 KB. Plik > 50 KB po subsecie zwykle oznacza nieprzycięte cechy albo pełne osie.

### Wzorzec `@font-face` dla wyniku

```css
@font-face {
  font-family: "Inter";
  src: url("/fonty/inter-pl-400.woff2") format("woff2");
  font-weight: 400; font-style: normal;
  font-display: swap;            /* tekst od razu fontem zastępczym, bez „niewidocznego tekstu” */
}
/* zmienny: jeden plik, zakres grubości zgodny z osią po instancer */
@font-face { font-family: "Inter"; src: url("/fonty/inter-pl-var.woff2") format("woff2");
  font-weight: 400 700; font-display: swap; }
```
Krój pierwszego ekranu dołącz z wyprzedzeniem: `<link rel="preload" href="/fonty/inter-pl-400.woff2"
as="font" type="font/woff2" crossorigin>` (bez `crossorigin` przeglądarka pobierze plik dwa razy).

## Jakość na poziomie studia i wydajność

- **Zawsze subsetting przed publikacją** — to nie jest opcjonalna optymalizacja, to wymóg oznaczony w
  rejestrze programów (`obowiazkowy_dla: web` dla `pyftsubset`). Pełne rodziny fontów zmiennych w
  `/danaco-nexus/danaco-programs/zasoby/kroje` (setki KB–ponad 1 MB) ładowane bez subsettingu realnie psują metrykę LCP strony.
- Docelowy format produkcyjny to **WOFF2** (od 2026-09-29 wprost przez `pyftsubset`/`fonttools` z `bin/`),
  nie WOFF — różnica rzędu 25–35% wagi pliku między nimi na realnych próbkach powyżej.
- Czas subsettingu jednego pliku to dziesiątki–setki milisekund; instancjacja fontu zmiennego jest o rząd
  wielkości wolniejsza (sekunda+) — przy pracy wsadowej po wielu wagach jednego kroju licz z tym w budżecie
  czasu.
- Dla stron z wieloma wariantami (Regular/Bold/Italic × kilka rodzin) subsetting każdego pliku osobno tym
  samym zestawem `--unicodes` daje spójną, przewidywalną wagę całego zestawu — trzymaj jedną wspólną listę
  znaków (np. w pliku `alfabet-pl.txt` w repozytorium projektu) zamiast ustalać ją ręcznie za każdym razem.

## Pułapki i typowe błędy

- **`fonttools --version` rzuca ImportError** — patrz sekcja Uruchamianie; używaj `fonttools -h` albo API Pythona.
- **`--flavor=woff2` przez `python-dane` = `ImportError: No module named brotli`** — środowisko `dane` nie ma
  `brotli`; użyj `pyftsubset`/`fonttools` z `/danaco-nexus/danaco-programs/bin` (środowisko `kod/narzedzia/fonttools`
  z brotli, od 2026-09-29) albo interpretera `python-druk`.
- **Wartość osi poza zakresem przy `varLib.instancer` jest po cichu przycinana** — zawsze sprawdź zakres
  przez `ttx -t fvar` przed instancjacją (przepis 6).
- **Cechy `tnum`/`case`/`ssNN` znikają po subsecie bez ostrzeżenia** — patrz reguła 3 wyżej.
- **`varLib.instancer` po subsecie zamiast przed** — instancjonuj (tnij osie) najpierw, subset potem; w odwrotnej
  kolejności tracisz czas na przeliczanie glifów, które i tak zostaną usunięte.
- **Ostrzeżenie `meta NOT subset` przy każdym subsettingu** — nieszkodliwe, tabela `meta` (metadane
  językowe) nie jest krytyczna dla renderowania ani dla większości przeglądarek.
- **Zbyt wąski `--text-file`/`--unicodes`** ucina znaki, których strona faktycznie używa (np. myślnik
  półpauzy „–” zamiast łącznika „-”, cudzysłowy typograficzne „” zamiast prostych) — zawsze testuj wynik
  przez `hb-view` z realną treścią strony, nie tylko z alfabetem (przepis 9), i uwzględniaj w liście znaków
  całą interpunkcję typograficzną używaną w projektach Danaco (cudzysłowy „ ”, myślniki – —, wielokropek …).

## Łączenie z innymi programami i sprawdzanie wyniku

- **`hb-view`/`hb-shape`** (HarfBuzz) — render/inspekcja kształtowania tekstu po obróbce fontu (przepis 9).
- **`fontforge`** — dalsza edycja kształtu, gdy fontTools (operacje na strukturze danych) to za mało.
- **`srodowiska/druk` (fontmake, fontbakery)** — `fontbakery` audytuje font pod kątem zgodności z
  wymogami Google Fonts/OpenType po obróbce fontTools; `fontmake` kompiluje źródła UFO/Glyphs do gotowych
  binarnych fontów, zanim trafią do subsettingu.
- **`svgo`/`inkscape`** — jeśli krój ma być użyty jako `<text>` w SVG (nie jako plik fontu), rozważ zamianę
  tekstu na ścieżki w Inkscape zamiast dociągania całego pliku fontu na stronę.
- **Weryfikacja wagi pliku w CI/skrypcie budowania strony** — `stat -c %s wynik.woff2` i porównanie z
  budżetem wagi ustalonym dla projektu (typowo pojedyncze–kilkanaście KB na wariant przy dobrym subsettingu).

## Licencja

Sam pakiet **fontTools — MIT** (wolne oprogramowanie, bez ograniczeń). Licencja **konkretnego kroju pisma
jest osobną sprawą** — sprawdzaj ją zawsze przez tabelę `name` (przepis 7) przed użyciem w projekcie
komercyjnym. Fonty w `/danaco-nexus/danaco-programs/zasoby/kroje` pochodzą głównie z Fontshare, Velvetyne i Google Fonts —
w większości SIL Open Font License 1.1 (wolna, komercyjne użycie dozwolone, zakaz sprzedaży samego fontu
osobno) — ale to reguła ogólna, nie zwalnia z weryfikacji per plik.

**Wyjątek ważny dla subsettingu — Fontshare FFL** (katalog `kroje/fontshare/`, plik `FFL.txt` obok kroju:
Satoshi, Clash, General Sans, Cabinet Grotesk…): sekcja 02 licencji zabrania bez pisemnej zgody ITF
**subsettingu, konwersji formatu** i zmiany metadanych (sprawdzone 01.10.2026 w `fontshare/satoshi/FFL.txt`).
Własną stronę wolno nimi składać i hostować pliki samemu, ale tylko w postaci oficjalnej (WOFF2 pobrane z
Fontshare). Przepisy 1–5 i 10 stosuj więc do krojów OFL (`fontsource/`, Google Fonts, Velvetyne, Inter, IBM
Plex), a dla Fontshare — oficjalne pliki webowe bez obróbki.
