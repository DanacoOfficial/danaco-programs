---
name: svg-sprite
description: "Łączy wiele ikon SVG w jeden sprite (svg-sprite 2.0.4) w trybach symbol (użycie przez svg use href), stack (widoczność przez :target), css (tło z background-position i gotowy arkusz CSS), view i defs, z wbudowaną optymalizacją SVGO, wersją do wklejenia inline i przykładową stroną HTML. Używaj zawsze, gdy ikony strony mają trafić do jednego pliku zamiast dziesiątek żądań, gdy trzeba zbudować sprite ikon do systemu projektowego albo zamienić stary sprite rastrowy CSS na wektorowy, także gdy użytkownik nie wymienia svg-sprite. Font ikon to fantasticon, kontrola reguł svglint, optymalizacja pojedynczych plików svgo, zamiana obrysów na wypełnienia oslllo-svg-fixer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0611
  program: svg-sprite
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.0.4"
---

# svg-sprite — jeden plik ikon na stronę

`svg-sprite` czyta pliki SVG, przepuszcza każdy przez wbudowane SVGO i składa je w sprite według
wybranego trybu. Identyfikator ikony powstaje z nazwy pliku (`dom.svg` → `#dom`). Program pracuje
lokalnie, zestaw kilkudziesięciu ikon trwa około pół sekundy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `svg-sprite` → nakładka `/danaco-nexus/danaco-programs/bin/svg-sprite` (Node, pakiet w `grafika/ikony-eksport/program/node_modules/svg-sprite`) |
| wersja | 2.0.4 |
| kody wyjścia | 0 sukces; błąd pliku wejściowego kończy się komunikatem i kodem różnym od 0 |

Kiedy co innego: font ikon dla CMS lub starszej strony — `fantasticon`; kontrola reguł zestawu —
`svglint`; zmniejszenie pojedynczych plików — `svgo`; ikony rysowane obrysem przed fontem —
`oslllo-svg-fixer`; gotowe ikony z zestawów Iconify — `iconify-api`.

## Wybór trybu

| Tryb | Opcja | Wynik | Użycie w HTML |
|---|---|---|---|
| symbol | `-s`, `--symbol` | `<symbol id viewBox>` w jednym `<svg>` | `<svg><use href="ikony.svg#dom"/></svg>` albo sprite wklejony inline i `#dom` |
| stack | `--stack` | zagnieżdżone `<svg id>` ukryte stylem `:target` | `<img src="stos.svg#dom">` |
| css | `-c`, `--css` | jeden SVG z ikonami obok siebie + `sprite.css` | `<span class="svg-dom svg-dom-dims">` |
| view | `-v`, `--view` | jak css, z elementami `<view>` | tło CSS albo `stos.svg#dom` |
| defs | `-d`, `--defs` | ikony w `<defs>` | `<use href="#dom">` |

Na nowoczesnej stronie wybieraj **symbol**: kolor dziedziczy się przez `currentColor`, a rozmiar ustala
CSS. Tryb css zostaw dla systemów, które już używają klas z `background-position`.

## Opcje

| Opcja | Działanie |
|---|---|
| `--symbol-dest k`, `--symbol-sprite plik` | katalog i nazwa sprite'a (analogicznie `--stack-*`, `--css-*`) |
| `--si`, `--symbol-inline` | wersja do wklejenia w `<body>` (`<svg width="0" height="0" style="position:absolute">`, bez deklaracji XML) |
| `--sx`, `--symbol-example` | przykładowa strona `sprite.symbol.html` z wszystkimi ikonami |
| `--ccss`, `--css-render-css` | arkusz `sprite.css` w trybie css (bez tej opcji powstaje tylko SVG) |
| `--shape-id-generator "ikona-%s"` | szablon identyfikatora |
| `--shape-transform-svgo plik.json` | własna konfiguracja wbudowanego SVGO |
| `--shape-transform ""` | wyłącza wbudowane SVGO |
| `-C plik.json` | cała konfiguracja w JSON |

## Przepisy

### 1. Sprite symbol z ikon w katalogu

Plik ląduje dokładnie pod `--symbol-dest`/`--symbol-sprite`, bez podkatalogów z nazwy trybu.

```bash przepis
mkdir -p ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > ikony/dom.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/></svg>' > ikony/kolo.svg
svg-sprite --symbol --symbol-dest sprite --symbol-sprite ikony.svg ikony/*.svg
find sprite -type f
grep -o '<symbol viewBox="0 0 24 24"[^>]*id="[a-z]*"' sprite/ikony.svg | grep -o 'id="[a-z]*"'
# oczekiwane: sprite/ikony.svg
# oczekiwane: id="dom"
# oczekiwane: id="kolo"
```

### 2. Wersja inline, przykład HTML i prefiks identyfikatorów

Prefiks chroni przed kolizją z innymi `id` na stronie. Nazwa pliku ze spacją daje `_` w
identyfikatorze, a polskie litery zostają — nazywaj pliki małymi literami ASCII z myślnikami.

```bash przepis
mkdir -p ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > "ikony/strzałka w prawo.svg"
svg-sprite -s --symbol-dest www --symbol-sprite ikony.svg --symbol-inline --symbol-example --shape-id-generator "ikona-%s" ikony/*.svg
head -c 60 www/ikony.svg; echo
grep -o 'id="[^"]*"' www/ikony.svg
ls www
# oczekiwane: <svg width="0" height="0" style="position:absolute">
# oczekiwane: id="ikona-strzałka_w_prawo"
# oczekiwane: sprite.symbol.html
```

### 3. Tytuł ikony zostaje dopiero z własną konfiguracją SVGO

Wbudowane SVGO usuwa `<title>`. Gdy ikony mają nieść opis dla czytników ekranu w samym sprite'cie,
wyłącz wtyczkę `removeTitle`; w przeciwnym razie dodawaj `aria-label` w HTML.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>Dom</title><path d="M3 11 12 3l9 8v10H3z"/></svg>' > dom.svg
svg-sprite -s --symbol-dest a --symbol-sprite s.svg dom.svg
echo '{"plugins":[{"name":"preset-default","params":{"overrides":{"removeTitle":false}}}]}' > svgo-tytul.json
# opcja-spoza-pomocy: --shape-transform-svgo — pomoc wymienia wzorzec --shape-transform-*, „svgo” to nazwa domyślnego przekształcenia
svg-sprite -s --symbol-dest b --symbol-sprite s.svg --shape-transform-svgo svgo-tytul.json dom.svg
echo "domyślnie: $(grep -c '<title>' a/s.svg || true), z konfiguracją: $(grep -c '<title>' b/s.svg)"
# oczekiwane: domyślnie: 0, z konfiguracją: 1
```

### 4. Tryb css z arkuszem i tryb stack

Nazwa SVG w trybie css dostaje skrót zawartości (`ikony-css-5beba879.svg`), więc adres odczytuj
z `sprite.css`, nie z wiersza poleceń.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > dom.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg>' > kolo.svg
svg-sprite --css --css-dest css --css-sprite ikony-css.svg --css-render-css dom.svg kolo.svg
grep -o 'url("ikony-css-[0-9a-f]*\.svg")' css/sprite.css | sort -u | sed 's/-[0-9a-f]*\.svg/-SKROT.svg/'
grep -c '^\.svg-[a-z]*-dims' css/sprite.css
svg-sprite --stack --stack-dest stos --stack-sprite stos.svg dom.svg kolo.svg
grep -o ':root>svg:target{display:block}' stos/stos.svg
# oczekiwane: url("ikony-css-SKROT.svg")
# oczekiwane: 2
# oczekiwane: :root>svg:target{display:block}
```

## Kolor i kolejność kroków

- Sprite nie zmienia kolorów: ikona z `fill="#000"` zostaje czarna mimo `color` w CSS. Przed budową
  zamień kolory na `currentColor` (albo zrób to `svgo` z wtyczką `convertColors` z `currentColor: true`).
- `oslllo-svg-fixer` zapisuje wynik z `fill="black"` — po nim też podmień kolor.
- Kolejność: `svgo` → `oslllo-svg-fixer` (tylko obrysy) → `svglint` → `svg-sprite`. Sprite
  z `<use href="plik#id">` działa tylko z tej samej domeny (CORS), a `file://` w przeglądarce go blokuje.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `<title>` zniknął | wbudowane SVGO | przepis 3 albo `aria-label` w HTML |
| `<use>` nie pokazuje ikony | zły `id` (spacje, polskie litery) albo inna domena | nazwy plików ASCII z myślnikami; sprite z tej samej domeny |
| CSS nie znalazł pliku | skrót w nazwie SVG trybu css | adres z `sprite.css`; `--css-bust false` wyłącza skrót |
| w trybie css brak arkusza | arkusz jest opcjonalny | `--css-render-css` |
| ikona zawsze czarna | kolor zapisany w ścieżce | `currentColor` przed budową |
| deklaracja XML w HTML | sprite nie-inline | `--symbol-inline` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svg-sprite` · danaco-id-0611 · plik `SKILL.md`
