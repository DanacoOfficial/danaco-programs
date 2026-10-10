---
name: fonttools
description: "Pierwszy wybór przy logotypie słownym i napisie w logo: zamienia tekst z prawdziwego pliku kroju na krzywe SVG z kerningiem HarfBuzz, ligaturami, cechami OpenType, osią grubości i trackingiem (skrypt napis-na-krzywe.py, fontTools 4.66 z uharfbuzz), zamiast rysowania liter ręcznie w kodzie SVG albo wstawiania elementu text. Robi też instancje krojów zmiennych (varLib.instancer), podzbiory i WOFF2 na stronę, odczyt tabeli name, ttx, scalanie krojów. Używaj zawsze, gdy zlecenie dotyczy logo z napisem, nazwy marki w krzywych, wybranej grubości kroju zmiennego, webfontu z polskimi znakami albo odczytu metadanych kroju, także gdy użytkownik nie wymienia fontTools."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (fonttools, pyftsubset, ttx); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0562
  program: fonttools
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "fontTools 4.66.0"
---

# fonttools — napis na krzywe, kroje zmienne, podzbiory

`fonttools` to fontTools 4.66.0 w środowisku `/danaco-nexus/danaco-programs/kod/narzedzia/fonttools/srodowisko`
(Python 3.13, brotli, zopfli, unicodedata2, od 10.10.2026 także uharfbuzz 0.56.2). Polecenia `fonttools`,
`pyftsubset` i `ttx` w `/danaco-nexus/danaco-programs/bin` wskazują to środowisko, więc WOFF2 działa wprost.

## Miejsce w ścieżce logo

Krok 4 (logotyp słowny). Wejście: plik kroju wybrany w `kroje-szukaj` (`--pl --pliki`) i
porównany w `hb-view`. Wyjście: `napis.svg` — jedna ścieżka w krzywych, bez `<text>` i bez zależności od
kroju — do złożenia ze znakiem w `inkscape` (skrypt złożenia w tamtej paczce). Litery rysowane ręcznie w
kodzie SVG albo `<text>` z nazwą kroju nie zastępują tego kroku: nie mają kerningu, metryk kroju ani
polskich znaków projektanta, a `<text>` u klienta podmieni się na krój zastępczy.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| napis logo w krzywych z pliku kroju (kerning, ligatury, `ss01`, grubość, tracking) | **fonttools**: `scripts/napis-na-krzywe.py` |
| porównanie kilku krojów obok siebie, próbka PNG, podgląd cech | `hb-view` |
| lista glifów i przesunięć po kształtowaniu, diagnoza kerningu | `hb-shape` |
| statyczna grubość z kroju zmiennego (`wght=650`) | **fonttools** `varLib.instancer` |
| webfont WOFF2 z polskim podzbiorem | **fonttools** `subset` / `pyftsubset` |
| właściciel i metadane kroju | **fonttools** `ttx -t name` |
| wybór kroju z polskimi znakami | `kroje-szukaj` |
| edycja kształtu litery, dorysowanie brakującego glifu | `fontforge` |
| kompilacja kroju ze źródeł UFO | `fontmake` (w `python-druk`) |

## Najważniejsze polecenia

| Polecenie | Działanie |
|---|---|
| `$SKILL_DIR/scripts/napis-na-krzywe.py KROJ "Tekst" -o napis.svg` | napis jako jedna ścieżka; `--osie wght=700`, `--cechy ss01,-liga`, `--tracking 40` (‰ em), `--rozmiar 200` (em w px), `--kolor`, `--margines`, `--osobne` (ścieżka na glif) |
| `fonttools varLib.instancer KROJ wght=650 -o kroj-650.ttf` | instancja statyczna; `wght=400:700` zawęża oś |
| `fonttools subset KROJ --text-file=t.txt --flavor=woff2 --output-file=k.woff2` | podzbiór; `--unicodes=U+0020-007E,...`, `--layout-features+=tnum,ss01` |
| `fonttools ttx -q -t name -o - KROJ` | tabela na ekran (bez `-o -` zapisuje plik `.ttx` obok kroju) |
| `fonttools pens.svgPathPen KROJ tekst` | szybki SVG znaków bez kształtowania (bez kerningu — do logo nie) |
| `fonttools merge`, `fonttools diff`, `fonttools ttLib.woff2 compress` | scalanie, różnice, sama kompresja |

Wersję czytaj z `fonttools -h | head -1`; `fonttools --version` kończy się błędem importu modułu.

## Przepisy

Przepisy używają kroju zmiennego Space Grotesk (oś `wght` 300–700) z biblioteki serwera.

### 1. Logotyp słowny w krzywych

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
"$SKILL_DIR/scripts/napis-na-krzywe.py" "$K" "Zażółć Nexus" -o napis.svg --osie wght=700 --tracking 20 --kolor '#0f172a'
echo "text: $(grep -c '<text' napis.svg), ścieżek: $(grep -c '<path' napis.svg)"
# oczekiwane: kształtowanie uharfbuzz
# oczekiwane: text: 0, ścieżek: 1
```

Skrypt kształtuje tekst HarfBuzzem (ten sam silnik co przeglądarki), bierze kontury z `getGlyphSet(location=…)`
dla podanych osi i składa je w jedną ścieżkę z `viewBox` dopasowanym do kształtów. Tracking podawaj
w tysięcznych em jak w programach do składu: logotyp wersalikami zwykle +20…+80, małymi literami 0…−20.
Bez `--osie` krój zmienny daje instancję domyślną — w Space Grotesk jest to Light 300, nie Regular.

### 2. Kerning robi różnicę — sprawdź go liczbą

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
"$SKILL_DIR/scripts/napis-na-krzywe.py" "$K" AV -o z-kern.svg
"$SKILL_DIR/scripts/napis-na-krzywe.py" "$K" AV -o bez-kern.svg --cechy=-kern
grep -o 'width="[0-9.]*"' z-kern.svg bez-kern.svg
# oczekiwane: z-kern.svg:width="227.40"
# oczekiwane: bez-kern.svg:width="238.40"
```

Para AV jest ciaśniejsza o 11 px przy em 200 px. Ręcznie rozstawione litery (osobne `<text>` albo glify
wklejone obok siebie) gubią właśnie tę korektę — logotyp wygląda wtedy amatorsko.

### 3. Brak znaku w kroju zatrzymuje pracę

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
"$SKILL_DIR/scripts/napis-na-krzywe.py" "$K" "Łódź 日本" -o napis.svg || echo "kod: $?"
# oczekiwane: krój nie ma znaków: 日本
# oczekiwane: kod: 1
```

Bez tej kontroli w logo trafiłby pusty prostokąt `.notdef`. Polskie litery sprawdzaj zawsze w tekście marki.

### 4. Statyczna grubość z kroju zmiennego

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
fonttools ttx -q -t fvar -o - "$K" | grep -A3 '<AxisTag>wght' | tr -d ' \n'; echo
fonttools varLib.instancer "$K" wght=650 -o sg-650.ttf 2>&1 | grep usWeightClass
echo "osi po instancji: $(fonttools ttx -q -t fvar -o - sg-650.ttf | grep -c AxisTag)"
# oczekiwane: <MinValue>300.0</MinValue>
# oczekiwane: Setting OS/2.usWeightClass = 650
# oczekiwane: osi po instancji: 0
```

Instancję daj drukarni, Inkscape albo klientowi bez obsługi krojów zmiennych. Wartość spoza zakresu osi
jest po cichu przycinana, dlatego najpierw czytaj `fvar`.

### 5. Webfont WOFF2 z polskim podzbiorem

```bash przepis
K=/danaco-nexus/danaco-programs/zasoby/web/kroje/google/ofl/spacegrotesk/'SpaceGrotesk[wght].ttf'
printf 'AaĄąBbCcĆćDdEeĘęFfGgHhIiJjKkLlŁłMmNnŃńOoÓóPpQqRrSsŚśTtUuVvWwXxYyZzŹźŻż0123456789 .,:;!?-–—„”()%%' > pl.txt
fonttools subset "$K" --text-file=pl.txt --flavor=woff2 --output-file=sg-pl.woff2  # opcja-spoza-pomocy: --text-file, --flavor, --output-file — fonttools subset --help
echo "glifów: $(fonttools ttx -q -t maxp -o - sg-pl.woff2 | grep -o 'numGlyphs value="[0-9]*"')"; head -c 4 sg-pl.woff2; echo
# oczekiwane: wOF2
```

Z 137 KB zostaje kilkanaście KB, osie zostają. Cechy `tnum`, `case`, `ssNN` subset domyślnie wyrzuca —
dopisz `--layout-features+=tnum,ss01`, jeśli strona ich używa.

## Pułapki

- `fonttools --version` → `ImportError`; wersja: `fonttools -h | head -1`.
- Ścieżki krojów zmiennych mają nawiasy (`Kroj[wght].ttf`) — zawsze w cudzysłowie, inaczej powłoka
  potraktuje je jak wzorzec.
- Środowisko `python-dane` ma starszy fontTools bez brotli: `--flavor=woff2` kończy się
  `No module named brotli`. Używaj poleceń z `bin/`.
- `varLib.instancer` po subsecie zamiast przed — najpierw tnij osie, potem podzbiór.
- `pens.svgPathPen` z fontTools rysuje znaki bez kerningu i ligatur — do logo tylko skrypt z paczki.
- Napis w krzywych to grafika: zmiana treści wymaga ponownego uruchomienia skryptu, więc polecenie
  z parametrami (krój, osie, tracking) zapisz w notatce projektu.

## Pliki paczki

- `scripts/napis-na-krzywe.py` — napis z pliku kroju jako krzywe SVG (przepisy 1–3); sięgnij przy każdym
  logotypie, nagłówku w krzywych albo napisie do grawera, plotera i haftu.
- `references/podzbiory-i-webfonty.md` — pomiary wariantów WOFF2 (statyczny, zmienny, cechy), reguły
  doboru i wzorzec `@font-face`; czytaj przy przygotowaniu krojów na stronę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fonttools` · danaco-id-0562 · plik `SKILL.md`
