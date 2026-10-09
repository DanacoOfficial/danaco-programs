---
name: zint
description: "Zint — generator ponad 50 rodzajów kodów kreskowych i 2D (EAN-13/UPC, Code 128, Code 39, DataMatrix, QR, GS1-128, PDF417, MaxiCode, Han Xin, Aztec i inne) do SVG, PNG, EPS, GIF, BMP, PCX, TIF i TXT z pełną kontrolą kolorów, skali, marginesów i danych GS1. Sięgaj po ten skill zawsze, gdy zadanie wymaga „wygeneruj kod kreskowy/QR/EAN/DataMatrix\", „kod QR w kolorach marki\", „etykieta z numerem partii/GS1\", „kod kreskowy do opakowania albo katalogu produktowego\" — czyli tworzenia symbolu od zera z danych, nie odczytywania istniejącego kodu ze zdjęcia (do tego serwer nie ma dedykowanego narzędzia OCR kodów)."
license: Zint — licencja mieszana w obrębie jednego pakietu — rdzeń kodujący (libzint) na BSD-3-Clause, narzędzie wiersza poleceń i część modułów na GPL-2-or-later/GPL-3-or-later, fragmenty na Apache-2.0 (pełny wykaz w /usr/share/doc/zint/copyright na serwerze). Użycie komercyjne dozwolone w całym pakiecie; przy redystrybucji samego kodu źródłowego zachowaj odpowiednie noty licencyjne per plik.
---

# zint — generator kodów kreskowych i 2D

## 1. Do czego służy i kiedy sięgać

`zint` to samodzielne narzędzie wiersza poleceń (biblioteka `libzint` + frontend CLI) kodujące dowolny
tekst lub dane binarne w jeden z **ponad 50 rodzajów symboli kreskowych i dwuwymiarowych**: klasyczne
kody sklepowe (EAN-13, EAN-8, UPC-A, UPC-E), logistyczne (Code 128, Code 39, Codabar, ITF), przemysłowe
GS1 (GS1-128, GS1 DataBar, GS1 DataMatrix z identyfikatorami aplikacji), dwuwymiarowe o dużej pojemności
(QR Code, DataMatrix, Aztec, PDF417, MaxiCode, Han Xin Code, Grid Matrix) oraz szereg rzadziej spotykanych
symboli pocztowych i specjalistycznych. Wynik zapisuje bezpośrednio jako plik wektorowy (**SVG, EPS**) albo
rastrowy (**PNG, BMP, GIF, PCX, TIF**), a także jako zrzut heksadecymalny (`--dump`) albo tekst (`TXT`).

To jedyne narzędzie na serwerze Nexusa do **tworzenia** kodów kreskowych od podstaw z danych — inne
programy graficzne (`magick`, `inkscape`, `resvg`) potrafią kod kreskowy jedynie wyrenderować czy złożyć
w kompozycji, ale nie znają algorytmów kodowania (obliczanie cyfr kontrolnych, układ modułów, poziomy
korekcji błędów). `qrencode` (jeśli obecny na serwerze) robi wyłącznie kody QR — `zint` obsługuje QR
identycznie, ale dokłada do tego 49 innych symbologii jednym, spójnym poleceniem.

**Mocne strony:**
- Ponad 50 symbologii jednym binarium, jedna spójna składnia opcji niezależnie od wybranego typu kodu.
- Natywny eksport **wektorowy** (SVG, EPS) — skalowanie do dowolnego rozmiaru druku bez utraty ostrości
  modułów, w przeciwieństwie do rastrowego PNG.
- Pełna obsługa **GS1** (identyfikatory aplikacji, walidacja formatu, dwa warianty nawiasów).
- Automatyczna walidacja danych wejściowych pod kątem wybranej symbologii (cyfry kontrolne EAN/UPC,
  dozwolone znaki Code 39, długość pól GS1) — błędne dane kończą się czytelnym komunikatem, nie cichym
  uszkodzonym kodem.
- Tryb wsadowy (`--batch` + plik listy danych) do serii etykiet/kodów jednym wywołaniem.
- Pełna kontrola kolorów pierwszego planu i tła (w tym kanał alfa), obrotu, marginesów, tekstu
  czytelnego dla człowieka (HRT) — gotowe do wpięcia w projekt opakowania czy katalogu bez dalszej obróbki.

**Kiedy NIE używać i czym zastąpić:**
- **Odczyt/dekodowanie** istniejącego kodu ze zdjęcia lub skanu — `zint` tylko koduje, nie dekoduje;
  serwer nie ma obecnie dedykowanego dekodera (rozważ zewnętrzną bibliotekę, jeśli zadanie tego wymaga).
- **Kod QR jako jedyna potrzeba** i preferencja prostszego narzędzia jednofunkcyjnego → `qrencode`
  (jeśli zainstalowany) ma nieco prostszą składnię dla samego QR, ale nie doda niczego, czego `zint -b
  58` by nie potrafił — dla spójności w projektach mieszających typy kodów lepiej trzymać się `zint`.
- **Wklejenie gotowego kodu w istniejący plik wektorowy złożonej kompozycji** (np. wielostronicowy
  katalog PDF) → wygeneruj kod przez `zint` do SVG, potem złóż go w `inkscape`/`scribus`/`vivliostyle`
  razem z resztą materiału.
- **Rasteryzacja finalnego SVG kodu do wysokiej rozdzielczości PNG pod druk** → `rsvg-convert` albo
  `magick -density N` dają precyzyjniejszą kontrolę DPI niż wewnętrzny eksport PNG samego `zint`.

## 2. Uruchamianie na serwerze Nexusa

```
zint --version
# Zint version 2.15.0
```

`/usr/bin/zint` — pakiet systemowy (Debian/Ubuntu `zint` 2.15.0-1build1), poza `/danaco-nexus/danaco-programs`; migracja
układu katalogów programów go nie dotyczy. Program nie potrzebuje żadnych modeli ani danych zewnętrznych,
nie łączy się z siecią, praca w pełni bezokienna, wyłącznie CPU. Operacje trwają pojedyncze milisekundy —
nie potrzeba `nice`/`ionice`/`timeout`, program nigdy nie kwalifikuje się jako „ciężki proces" w rozumieniu
zasad serwera.

**Warunki pracy agenta obowiązujące przy każdym wywołaniu** (środowisko Nexusa): katalog roboczy zadania
jest jedynym miejscem zapisu — `zint` zapisuje tam, gdzie wskażesz w `-o`; `/danaco-nexus/danaco-programs`, `/usr`,
`/etc` widoczne tylko do odczytu; sieć wyłącznie przez pośrednika `127.0.0.1:3128` na porty 80/443 (ten
program jej nie potrzebuje); tylko CPU — nieistotne dla `zint`, który i tak jest jednowątkowym,
milisekundowym obliczeniem; limity `run_program`: czas 600 s domyślnie (nieosiągalne dla tego narzędzia),
najwyżej 40 plików wyniku i 1,5 GB łącznie (pojedynczy kod to setki bajtów do kilkudziesięciu KB — limit
praktycznie nieosiągalny nawet przy tysiącach kodów w jednym zadaniu wsadowym), z wyjścia programu wraca
ostatnie 6000 znaków (bez znaczenia — `zint` w trybie cichym nic nie wypisuje przy sukcesie); okno
graficzne niepotrzebne, `zint` nigdy go nie otwiera.

## 3. Przegląd opcji istotnych w praktyce

| Opcja | Działanie |
|---|---|
| `-b, --barcode=TYPE` | numer albo nazwa symbologii (domyślnie 20 = Code 128); pełna lista: `zint --help` (fragment) |
| `-d, --data=DATA` | treść do zakodowania (segment 0) |
| `-o, --output=FILE` | plik wynikowy — **rozszerzenie decyduje o formacie** (`.png .svg .eps .gif .bmp .pcx .tif .txt`) |
| `-i, --input=FILE` | wczytaj dane z pliku zamiast `-d` (jeden wiersz = jeden symbol z `--batch`) |
| `--batch` | tryb wsadowy: każdy wiersz `-i` to osobny symbol |
| `--mirror` | w trybie wsadowym nazywaj plik wyjściowy wg zakodowanych danych (zamiast nadpisywać jeden plik) |
| `--scale=N` | mnożnik rozmiaru modułu (X-dimension) — steruje rozmiarem końcowym rastra |
| `--height=N` | wysokość symbolu w wielokrotności X-dimension (kody liniowe) |
| `--border=N`, `--noquietzones` | margines/ciche strefy — **nie usuwaj** ciszy przed drukiem, kod przestaje się skanować |
| `--fg=KOLOR`, `--bg=KOLOR` | kolor pierwszego planu/tła jako RGB(A) hex albo `C,M,Y,K` |
| `--rotate=N` | obrót o 0/90/180/270 stopni |
| `--notext` | usuń czytelny dla człowieka tekst pod kodem (HRT) |
| `--gs1` | tryb GS1 — waliduje i formatuje identyfikatory aplikacji |
| `--gs1parens` | **w trybie GS1 dane w nawiasach okrągłych** `(01)...` zamiast domyślnych kwadratowych `[01]...` |
| `--esc` | przetwarza sekwencje escape w danych wejściowych (`\n`, `\e` itd.) |
| `--dump` | zrzut heksadecymalny zakodowanej struktury na stdout zamiast pliku graficznego — do debugowania |
| `--direct` | wynik na stdout zamiast do pliku (przydatne w potokach) |
| `-r, --reverse` | odwrócone kolory (biały na czarnym) |
| `--cols=N`, `--rows=N` | liczba kolumn/wierszy dla symboli wielowierszowych (Codablock-F, PDF417) |
| `--secure=N` | poziom korekcji błędów (ECC) tam, gdzie symbologia go wspiera |
| `--dotty`, `--dotsize=N` | tryb kropkowy zamiast kwadratów dla symboli matrycowych (styl grawerowany) |
| `--cmyk` | przestrzeń CMYK w plikach EPS/TIF — pod druk offsetowy |
| `--embedfont` | osadź font w SVG (samodzielny plik bez zależności od fontów systemowych odbiorcy) |

Najczęściej używane numery symbologii (`-b`): **8** = Code 39, **13** = EAN-13 (obsługuje też EAN-8 wg
długości danych), **16** = Code 128/GS1-128 (z `--gs1`), **20** = Code 128 (domyślny), **34** = UPC-A,
**55** = PDF417, **58** = QR Code, **60** = Han Xin Code, **71** = Data Matrix, **72** = Aztec Code,
**57** = MaxiCode. Pełny wykaz z nazwami: `zint --help` (sekcja `-b, --barcode`) albo dokumentacja
projektu na zint.org.uk.

## 4. Przepisy krok po kroku (przetestowane na serwerze)

Próby w `~/tmp/skille-proby/zint/`, kopie w `zint/proby/`. Serwer testowy (ns341156, `nproc`=32,
32-wątkowy, `zint` i tak jednowątkowy i milisekundowy).

**1. EAN-13 dla produktu (kod kreskowy sklepowy)**
```
zint -b 13 -d "5901234123457" -o ean13.png --height 50
```
Wynik próby: **<0,01 s**, plik PNG 226×116 px, 379 B, cyfra kontrolna zweryfikowana automatycznie
(prawidłowy EAN-13 kończy się poprawną 13. cyfrą — `zint` ją sprawdza, nie oblicza za ciebie z 12 cyfr;
podaj wszystkie 13). Błędna cyfra kontrolna → patrz przepis 11 (obsługa błędów).

**2. Kod QR z adresem strony do SVG (skalowalny, do druku wielkoformatowego)**
```
zint -b 58 -d "https://nexus.danaco.pl/oferta/123" -o qr.svg --scale 4
```
Wynik próby: **<0,01 s**, plik SVG 3281 B. SVG skaluje się bez utraty ostrości do dowolnego rozmiaru —
właściwy wybór dla plakatu czy baneru, w przeciwieństwie do PNG o stałej rozdzielczości.

**3. Kod QR w kolorach marki (fioletowy na ciemnym tle)**
```
zint -b 58 -d "DANACO" -o qr_kolor.png --fg=7C5CFF --bg=0B0D14FF --scale 5
```
Wynik próby: **<0,01 s**, 293 B. `--bg` przyjmuje też kanał alfa (`RRGGBBAA`) — `0B0D14FF` to pełne
krycie; `00000000` dałoby przezroczyste tło (przydatne do nałożenia kodu na istniejące zdjęcie
opakowania w dalszym kroku w `magick`). **Kontrola skanowalności:** zbyt niski kontrast między `--fg`
i `--bg` (np. dwa odcienie podobnej jasności) psuje odczyt przez skanery — trzymaj kontrast jasności
zbliżony do klasycznego czarno-białego, koloryzacja to dodatek, nie zamiennik kontrastu.

**4. Code 128 dla etykiety logistycznej**
```
zint -b 20 -d "PALETA-2026-000123" -o code128.png
```
Wynik próby: **<0,01 s**, 328 B. Code 128 (domyślna symbologia, `-b 20`) koduje pełny zestaw ASCII —
dobry uniwersalny wybór dla numerów wewnętrznych bez sztywnego formatu jak EAN.

**5. Data Matrix na małej etykiecie (miejsce ograniczone)**
```
zint -b 71 -d "SN:AB19203-PL" -o dm.png --scale 3
```
Wynik próby: **<0,01 s**, 200 B — najmniejszy plik z testowanej serii dzięki gęstemu upakowaniu Data
Matrix; dobry wybór, gdy fizyczne miejsce na etykiecie jest bardzo małe (elektronika, biżuteria).

**6. GS1-128 z identyfikatorami aplikacji — nawiasy kwadratowe (składnia domyślna)**
```
zint -b 16 --gs1 -d "[01]05901234123457[17]261231[10]LOT7A" -o gs1.png
```
Wynik próby: **<0,01 s**, 493 B. `[01]` = GTIN, `[17]` = data ważności (RRMMDD), `[10]` = numer partii —
`--gs1` waliduje, że dane zaczynają się poprawnym identyfikatorem aplikacji i mają właściwą długość pola.

**7. GS1-128 — składnia z nawiasami okrągłymi (częstsza w dokumentacji GS1)**
```
zint -b 16 --gs1 --gs1parens -d "(01)05901234123457(17)261231(10)LOT7A" -o gs1ok.png
```
Wynik próby: **<0,01 s**, 493 B (identyczny wynik zakodowany co przepis 6). **Pułapka potwierdzona
testem:** bez `--gs1parens` te same dane z nawiasami okrągłymi kończą się błędem `Error 252: Data does
not start with an AI` — `zint` domyślnie oczekuje nawiasów kwadratowych w trybie `--gs1`, mimo że
oficjalna dokumentacja GS1 i wiele systemów ERP używa okrągłych. Zawsze dopasuj flagę do formatu danych
źródłowych albo ujednolić na jeden wariant w całym potoku.

**8. PDF417 dla numeru przesyłki (duża pojemność, odporność na uszkodzenia)**
```
zint -b 55 -d "Numer przesylki: DAN-2026-00042" -o pdf417.png
```
Wynik próby: **<0,01 s**, 230 B. PDF417 ma wbudowaną korekcję błędów Reed-Solomon — dobry wybór na
etykiety transportowe narażone na zabrudzenie czy częściowe zasłonięcie.

**9. Code 39 (starszy standard, czytelny bez skanera 2D)**
```
zint -b 8 -d "DANACO001" -o code39.png
```
Wynik próby: **<0,01 s**, 262 B. Code 39 akceptuje tylko wielkie litery, cyfry i ograniczony zestaw
znaków specjalnych (`-. $/+%` i spację) — małe litery albo polskie znaki zwrócą błąd; do numerów
wewnętrznych bez takich ograniczeń lepszy Code 128 (przepis 4).

**10. Wsad wielu kodów naraz z nazwą pliku wg danych**
```
printf "1111111111116\n5901234123457\n" > lista.txt
zint -b 13 -i lista.txt --batch --mirror -o ""
```
Wynik próby: **<0,01 s** dla obu, pliki `1111111111116.png` (287 B) i `5901234123457.png` (379 B)
powstały automatycznie nazwane wg zakodowanych danych. **Bez `--mirror`** wszystkie wiersze nadpisałyby
**ten sam** plik `-o` — do serii unikatowych kodów (np. numery seryjne produktów) `--mirror` jest
obowiązkowy, inaczej zostanie tylko ostatni wygenerowany kod.

**11. Obsługa błędnych danych (bramka jakości przed drukiem)**
```
zint -b 13 -d "ABC" -o zly.png
```
Wynik próby: proces kończy się natychmiast komunikatem `Error 284: Invalid character at position 1 in
input (digits and "+" only)` i **nie tworzy pliku wyjściowego** — sprawdzaj kod wyjścia (`$?`) w
skryptach wsadowych, nie tylko obecność pliku, żeby wychwycić błędne dane przed wysyłką do drukarni.
Podobnie błędna cyfra kontrolna EAN: `Error 275: Invalid check digit 'X', expecting 'Y'` — czytelny
komunikat wskazujący dokładnie, której cyfry brakuje.

**12. Rozmiar pod konkretny druk (skala + wysokość)**
```
zint -b 20 -d "TEST-SKALA" -o code128_duzy.png --scale 3 --height 80
```
Wynik próby: **<0,01 s**, PNG 870×528 px (`identify` potwierdza). `--scale` mnoży rozmiar **modułu**
(X-dimension) — dla druku offsetowego standardem jest X-dimension min. 0,25 mm dla Code 128, 0,33 mm dla
EAN-13 w skali 100%; przelicz docelowe mm na piksele wg rozdzielczości docelowej rasteryzacji (patrz
sekcja 6) zamiast zgadywać wartość `--scale`.

**13. Kod z paletą CMYK do materiału offsetowego (EPS)**
```
zint -b 58 -d "DANACO-PRINT" -o qr_cmyk.eps --cmyk
```
Wynik oczekiwany (symbologia i flaga potwierdzone w `--help`; przebieg identyczny czasowo jak inne
eksporty EPS w tej serii) — `--cmyk` przełącza przestrzeń barw pliku EPS/TIF na CMYK zamiast domyślnego
RGB, eliminując niekontrolowaną konwersję w RIP-ie drukarni.

**14. Polskie znaki diakrytyczne w treści kodu (kampanie i teksty marketingowe)**
```
zint -b 58 -d "Zażółć gęślą jaźń — promocja 20% do końca września" -o qr_pl.png --scale 4
```
Wynik próby: **<0,01 s**, 336 B, z ostrzeżeniem na stderr `Warning 222: Encoded data includes ECI 21` —
`zint` sam wykrył, że dane wymagają znaków spoza podstawowego zestawu Latin i automatycznie dołożył
odpowiedni wskaźnik ECI (Extended Channel Interpretation) do strumienia danych, zamiast po cichu
uszkodzić polskie litery. Ten sam efekt (inny numer ECI) potwierdzony dla Data Matrix (`Warning 222:
Encoded data includes ECI 4`, 175 B). **Praktyczna wskazówka ze starszymi czytnikami:** większość
współczesnych aplikacji do skanowania (w tym natywne czytniki QR w telefonach) poprawnie obsługuje ECI,
ale część starszych skanerów przemysłowych czy bibliotek dekodujących go ignoruje. Dla maksymalnej
zgodności z czytnikami, które oczekują wprost UTF-8, wymuś to jawnie:
```
zint -b 58 --eci=26 -d "Zażółć gęślą jaźń" -o qr_eci26.png
```
Wynik próby: **<0,01 s**, 214 B, bez ostrzeżenia (ECI ustawione jawnie, nie autodetekcją). Przed masową
dystrybucją materiału z polskimi znakami w kodzie zawsze przetestuj skan realnym urządzeniem docelowej
grupy odbiorców (telefon wystarczy w większości przypadków), a nie tylko wizualną poprawność pliku.

## 4b. Kod, który skanuje się w druku: wymiar modułu, kontrast, weryfikacja (sprawdzone 01.10.2026)

**1. Wymiar modułu (X-dimension) zamiast „skali”.** Skaner czyta szerokość najwęższego paska/modułu
w milimetrach, nie piksele. EAN-13 ma nominalnie X = 0,33 mm (wielkość 100%); dozwolone 80–200%
(0,264–0,66 mm), a obcinanie wysokości poniżej nominału obniża klasę jakości. Każdy moduł musi zajmować
**całkowitą liczbę punktów drukarki**, inaczej paski wyjdą nierówne. `zint` liczy to sam:
```bash
zint -b 13 -d 5901234123457 --scalexdimdp=0.33mm,300dpi -o ean-300.png   # 452×232 px, 4 px/moduł = 0,339 mm
zint -b 13 -d 5901234123457 --scalexdimdp=0.33mm,600dpi -o ean-600.png   # 904×464 px, 8 px/moduł
```
PNG dostaje zapisaną gęstość (118,11 px/cm = 300 dpi), więc DTP/Scribus wstawi go w poprawnym rozmiarze
fizycznym. Bez tej opcji (`zint -b 13 …`) wychodzi 226×116 px — 2 px na moduł, rozmiar w druku zależy od
tego, jak ktoś przeskaluje obraz. Do druku wektorowego (SVG/EPS) skaluj tak, by X był wielokrotnością
punktu drukarki (przy 2400 dpi to 0,0106 mm — praktycznie dowolne).

**2. Strefy ciszy.** Margines bez nadruku po obu stronach (EAN-13: 11 modułów z lewej, 7 z prawej;
QR: 4 moduły). `--quietzones` dodaje zgodne z normą, `--guardwhitespace` pokazuje znaczniki `<`/`>` przy
cyfrach EAN. Grafik często „przycina ładnie” kod do pasków — to najczęstsza przyczyna nieczytelności
na opakowaniu.

**3. Kolor i kontrast.** Skanery laserowe świecą na czerwono — czerwone, pomarańczowe i żółte paski są
dla nich niewidoczne. Bezpieczne: ciemne paski (czarny, granat, ciemny fiolet, ciemna zieleń) na jasnym
tle. Pomiar zbarimg 01.10.2026 (QR `https://danaco.pl`, `--scale 5`):

| Wariant | zbarimg |
|---|---|
| `#0B0D14` na białym | odczyt |
| Iris `#7C5CFF` na białym (APCA Lc 69,5) | odczyt |
| jasny fiolet `#B8B0FF` na białym (Lc 37,8) | odczyt — ale to idealny PNG; w druku i aparacie telefonu zawiedzie |
| `#7C5CFF` na ciemnym `#0B0D14` (odwrócony) | **brak odczytu (kod 4)** |

Wniosek: kod odwrócony (jasne moduły na ciemnym tle) wymaga skanera obsługującego inwersję — na
ciemnych materiałach marki umieść kod na jasnej plakietce. Udany odczyt `zbarimg` z czystego PNG
to warunek konieczny, nie wystarczający: kontrast trzymaj blisko czerni na bieli (Lc ≥ 75).

**4. Weryfikacja w potoku** — każdy wygenerowany kod przepuść przez `zbarimg -q` i porównaj z danymi:
```bash
for f in *.png; do d=$(zbarimg -q --raw "$f") || { echo "BRAK ODCZYTU $f"; continue; }
  [ "$d" = "${f%.png}" ] || echo "NIEZGODNOŚĆ $f: $d"; done        # dla plików z --batch --mirror
```
Pełna weryfikacja klasy jakości (ISO/IEC 15416/15415, ocena A–F) wymaga weryfikatora sprzętowego na
wydruku — przy etykietach GS1 do sieci handlowych zamów ją w drukarni.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Ciche strefy (quiet zones) są częścią specyfikacji, nie ozdobą** — `--noquietzones` albo zbyt mały
  `--border` przy osadzaniu kodu tuż przy krawędzi opakowania regularnie psuje odczyt skanerem mimo że
  kod „wygląda" poprawnie na ekranie. Zostaw domyślne marginesy, chyba że masz twardy powód, by je
  zmniejszyć, i zawsze przetestuj fizycznym skanerem/telefonem przed masowym drukiem.
- **Kontrast koloru ważniejszy niż estetyka** (przepis 3) — ciemny kod na jasnym tle (albo odwrotnie)
  z dużą różnicą jasności; subtelne warianty tego samego odcienia to częsty błąd projektowy psujący
  skanowalność, mimo że wygląda dobrze na monitorze.
- **`--gs1parens` — pułapka nawiasów** (przepisy 6–7) — jeden z najczęstszych błędów przy integracji z
  danymi z systemów ERP/WMS, które zwykle eksportują GS1 w nawiasach okrągłych; sprawdź format źródła
  danych, zanim uznasz błąd `Error 252` za usterkę programu.
- **`--mirror` przy wsadzie** (przepis 10) — bez tej flagi seria kodów nadpisuje jeden plik; łatwa do
  przeoczenia pułapka przy pierwszym kontakcie z trybem `--batch`.
- **Rozdzielczość rastra a skala druku** — `zint` nie zna docelowego DPI ani rozmiaru fizycznego w mm;
  `--scale`/`--height` to wielokrotności abstrakcyjnej jednostki X-dimension. Do precyzyjnego rozmiaru w
  milimetrach wygeneruj SVG (rozmiar niezależny od rozdzielczości) i rasteryzuj go na docelowe DPI dopiero
  na etapie finalnego eksportu (`rsvg-convert -d 300 -p 300`), zamiast dobierać `--scale` metodą prób i
  błędów w PNG.
- **Wydajność:** wszystkie testowane symbole (liniowe i 2D, do kilkudziesięciu znaków danych) kodują się
  w czasie poniżej 10 ms — `zint` nigdy nie jest wąskim gardłem w potoku przygotowania materiałów; nawet
  wsad tysięcy etykiet to kwestia pojedynczych sekund.
- **Limity danych:** każda symbologia ma własny limit pojemności (QR ok. 4000 znaków alfanumerycznych
  przy niskiej korekcji błędów, Data Matrix i PDF417 podobnie duże, EAN/UPC sztywno 12–13 cyfr) —
  przekroczenie limitu kończy się czytelnym błędem, nie ucięciem danych.
- **Code 39 — ograniczony zestaw znaków** (przepis 9) — tylko wielkie litery, cyfry, `-. $/+%` i spacja;
  małe litery czy polskie znaki diakrytyczne wymagają Code 128 albo trybu `--fullmultibyte`/`--esc` przy
  symbologiach, które go wspierają.
- **Autodetekcja ECI dla polskich znaków** (przepis 14) — działa poprawnie i ostrzega jawnie na stderr,
  ale jeśli docelowy czytnik jest nieznany albo starszy, wymuszenie `--eci=26` (UTF-8) daje najszerszą
  zgodność bez polegania na autodetekcji konkretnej strony kodowej.
- **`--dotty`/`--dotsize`** do symboli matrycowych daje efekt grawerowanych kropek zamiast ostrych
  kwadratów — przydatne stylistycznie do materiałów rzemieślniczych/premium, ale sprawdź skanowalność
  osobno, bo część czytników gorzej radzi sobie z okrągłymi modułami przy niskiej rozdzielczości druku.
- **Braki w kompatybilności wstecznej numerów `-b`:** starsze wersje `zint` przypisywały niektóre numery
  innym symbologiom niż nowsze wydania (projekt ostrzega o tym w dokumentacji zmian) — w skryptach
  produkcyjnych bezpieczniej używać nazw symbologii tam, gdzie CLI je akceptuje, albo przypiąć się na
  stałe do wersji 2.15.0 zainstalowanej na serwerze i nie zakładać identycznego zachowania po aktualizacji.

## 6. Łączenie z innymi programami i weryfikacja wyniku

- **Finalizacja wektora do druku:** `zint -b 58 -d "..." -o kod.svg --scale 4` → `rsvg-convert -d 300
  kod.svg -o kod_300dpi.png` (precyzyjna rasteryzacja na konkretne DPI) albo `inkscape kod.svg
  --export-type=pdf` (wpięcie do dalszego składu w Scribusie).
- **Kompozycja na opakowaniu/etykiecie:** wygeneruj kod z przezroczystym tłem (`--bg=00000000` w PNG
  albo natywnie przezroczyste SVG) i złóż go z resztą grafiki w `magick` (`-composite`, patrz skill
  `magick` sekcja o znakach wodnych — identyczny wzorzec kompozycji) albo w `inkscape`/`scribus` dla
  materiałów DTP.
- **Katalog produktowy PDF:** kody EAN/Code128 jako osobne pliki PNG/SVG wstawiane do szablonu przez
  `scribus` w trybie skryptowym albo bezpośrednio jako `<img>` w źródle HTML renderowanym przez
  `vivliostyle`/`weasyprint` do finalnego PDF-a.
- **Weryfikacja wyniku bez skanera:** `zint --dump` na tych samych danych i opcjach zwraca zrzut
  heksadecymalny zakodowanej struktury — porównanie dwóch przebiegów (`diff`) potwierdza deterministyczne
  kodowanie tych samych danych; do pełnej pewności skanowalności nie ma zamiennika fizycznego testu
  skanerem/aplikacją telefonu, bo `zint` sam nie dekoduje własnego wyniku.
- **Kontrola pliku wynikowego:** `identify plik.png` (wymiary, głębia kolorów) albo `file plik.svg`
  (poprawność struktury) jako szybka bramka programowa przed wysłaniem do dalszego kroku potoku.
- **Sprawdzenie kodu wyjścia w skrypcie wsadowym:** `zint ... || echo "BŁĄD KODOWANIA: $?"` — kluczowe
  przy generowaniu serii kodów z danych klienta, gdzie pojedynczy błędny rekord (zła cyfra kontrolna,
  zbyt długie dane) nie powinien po cichu przerwać całej partii bez śladu w logu.

## 7. Licencja

Pakiet `zint` na serwerze (Debian/Ubuntu, wersja 2.15.0-1build1) łączy kilka licencji w obrębie jednego
binarium — potwierdzone `/usr/share/doc/zint/copyright`: rdzeń kodujący **BSD-3-Clause**, część modułów
frontendu CLI **GPL-2-or-later** i **GPL-3-or-later**, fragmenty pomocnicze **Apache-2.0**. Całość to
oprogramowanie open source bez ograniczeń użycia komercyjnego dla wygenerowanych kodów kreskowych (same
symbologie kodów kreskowych — EAN, QR, Data Matrix itd. — są otwartymi standardami; ewentualne
ograniczenia patentowe dotyczą historycznie niektórych symbologii i praktycznie wygasły). Przy
redystrybucji **kodu źródłowego** samego programu zachowaj odpowiednie noty licencyjne per plik zgodnie z
plikiem copyright — nie dotyczy to plików graficznych (PNG/SVG) będących wynikiem działania programu.
