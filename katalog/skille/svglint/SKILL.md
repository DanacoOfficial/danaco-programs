---
name: svglint
description: "Sprawdza pliki SVG według reguł zapisanych w module JavaScript (svglint 4.2.1): wymagany viewBox o zadanej wartości, tytuł dla czytników ekranu, zakazane elementy (script, image, foreignObject) i atrybuty (style, class), kolory tylko z palety marki przez regułę własną, kod wyjścia 1 przy błędzie jako kontrola w CI. Używaj zawsze, gdy trzeba skontrolować zestaw ikon marki przed wydaniem, eksport SVG z Figmy, Inkscape lub Illustratora, ujednolicić atrybuty ikon albo wpiąć kontrolę SVG w skrypt, także gdy użytkownik nie wymienia svglint. Bez konfiguracji uznaje każdy plik za poprawny. Sam nic nie naprawia: zmniejszenie i czyszczenie SVG robi svgo, obrys na wypełnienie oslllo-svg-fixer, sprite svg-sprite, font ikon fantasticon."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0612
  program: svglint
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "4.2.1"
---

# svglint — kontrola plików SVG według reguł

`svglint` parsuje każdy plik SVG, stosuje reguły z modułu konfiguracji i wypisuje błędy z numerem
wiersza i kolumny oraz węzłem. Kod wyjścia 1 przy choćby jednym błędnym pliku, 0 gdy wszystkie
przechodzą — to wystarcza jako kontrola w skrypcie. Program niczego nie zmienia w plikach.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `svglint` → nakładka `/danaco-nexus/danaco-programs/bin/svglint` (Node, pakiet w `web/kontrola-stron/program/node_modules/svglint`) |
| wersja | 4.2.1 |
| konfiguracja domyślna | `.svglintrc.js` w bieżącym katalogu; inną podaje `-c plik.mjs` |
| kody wyjścia | 0 wszystkie poprawne; 1 co najmniej jeden błąd albo wyjątek w regule |

Kiedy co innego: zmniejszenie i czyszczenie plików — `svgo`; ikony rysowane obrysem zamienić na
wypełnienia — `oslllo-svg-fixer`; jeden plik ikon na stronę — `svg-sprite`; font ikon — `fantasticon`;
podgląd rastrowy do obejrzenia — `resvg`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-c`, `--config plik` | moduł reguł (`.mjs` z `export default`, `.js` z `module.exports`) |
| `--ci`, `-C` | jedno wyjście po zakończeniu, bez odświeżania ekranu — używaj zawsze w skryptach |
| `--stdin` | jeden plik ze standardowego wejścia |
| `--debug`, `-d` | dziennik reguł |
| `--git-changed` | tylko pliki zmienione według gita |

## Reguły

| Reguła | Zapis | Co sprawdza |
|---|---|---|
| `valid` | `valid: true` | czy plik jest poprawnym XML/SVG |
| `elm` | `{ "svg > title": 1, script: false }` | liczba elementów pasujących do selektora: liczba, `true` (co najmniej jeden), `false` (zakaz) |
| `attr` | lista obiektów z `"rule::selector"` | wymagane (`true` albo dokładna wartość) i zakazane (`false`) atrybuty |
| `custom` | lista funkcji `(reporter, $, ast) => {}` | dowolna logika; `$` to dokument Cheerio — szukaj przez `$.find(...)` |

Reguła `attr` bez `"rule::selector"` sprawdza każdy element drzewa, więc `viewBox: true` zgłosi błąd na
`<path>` i `<circle>`. Dodatkowe klucze: `"rule::whitelist": true` (błąd przy każdym atrybucie spoza
listy), `"rule::order": true` (wymagana kolejność atrybutów).

W regule `custom` obiekt `$` nie jest funkcją (`$("path")` kończy się `TypeError: $ is not a function`);
atrybuty czytaj z `el.attribs`, a błąd zgłaszaj `reporter.error(komunikat, el, ast)`.

## Przepisy

### 1. Bez konfiguracji wszystko przechodzi

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg"><script>x()</script></svg>' > zly.svg
svglint --ci zly.svg
# oczekiwane: 1 valid files
```

Domyślny zestaw reguł jest pusty — dlatego kontrola bez `-c` albo `.svglintrc.js` niczego nie pilnuje.

### 2. Kontrola zestawu ikon marki

Wzorzec `assets/reguly-ikon-marki.mjs` wymaga `viewBox="0 0 24 24"` i `<title>`, zakazuje `style`,
`class`, `script`, `image`, `foreignObject` i kolorów spoza palety. Kod wyjścia sprawdzaj bez potoku:
`svglint … | tail` zwraca kod `tail`, czyli zawsze 0.

```bash przepis
mkdir -p ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>Dom</title><path fill="currentColor" d="M3 11 12 3l9 8v10H3z"/></svg>' > ikony/dom.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#FF0000" d="M0 0h4v4z"/></svg>' > ikony/zla.svg
kod=0; svglint --ci -c "$SKILL_DIR/assets/reguly-ikon-marki.mjs" ikony/*.svg > raport.txt || kod=$?
grep -E "Found 0 elements for 'svg > title'|to be \"0 0 24 24\"|spoza palety" raport.txt | sed 's/^ *//'
echo "kod: $kod"
# oczekiwane: x elm Found 0 elements for 'svg > title', expected 1
# oczekiwane: Expected attribute 'viewBox' to be "0 0 24 24", was "0 0 32 32"
# oczekiwane: Kolor #FF0000 w atrybucie fill spoza palety marki
# oczekiwane: kod: 1
```

### 3. Reguła attr z zakresem i bez niego

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/></svg>' > kolo.svg
printf 'export default { rules: { attr: [{ viewBox: true }] } };\n' > bez-zakresu.mjs
printf 'export default { rules: { attr: [{ viewBox: true, "rule::selector": "svg" }] } };\n' > z-zakresem.mjs
svglint --ci -c bez-zakresu.mjs kolo.svg | grep -o "didn't find it" || true
svglint --ci -c z-zakresem.mjs kolo.svg | grep -o '1 valid files'
# oczekiwane: didn't find it
# oczekiwane: 1 valid files
```

### 4. Plik konfiguracji w katalogu i kontrola ze standardowego wejścia

`.svglintrc.js` w formacie CommonJS jest czytany automatycznie z bieżącego katalogu; `--stdin`
sprawdza SVG generowany w potoku bez zapisu na dysk.

```bash przepis
printf 'module.exports = { rules: { elm: { "svg > title": 1 } } };\n' > .svglintrc.js
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><title>Plus</title><path d="M11 5h2v14h-2z"/></svg>' | svglint --stdin --ci
kod=0; printf '<svg xmlns="http://www.w3.org/2000/svg"/>' | svglint --stdin --ci > brak.txt || kod=$?
echo "bez tytułu: kod $kod"
# oczekiwane: 1 valid files
# oczekiwane: bez tytułu: kod 1
```

## Kolejność w łańcuchu ikon

eksport z edytora → `svgo` → `oslllo-svg-fixer` (tylko ikony z obrysem) → **`svglint`** → `svg-sprite`
albo `fantasticon`. Sprawdzaj pliki, które naprawdę trafią do wydania, czyli po ostatnim kroku, który
je zmienia: konfiguracja `svgo` z wtyczką `removeTitle` usuwa `<title>`, więc lint przed optymalizacją
przepuściłby ikony, które stracą opis dostępności.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każdy plik „valid” | brak konfiguracji | `-c reguly.mjs` albo `.svglintrc.js` |
| błąd `viewBox` na `<path>` | `attr` bez `"rule::selector"` | `"rule::selector": "svg"` |
| `!!! custom-1 TypeError` | wyjątek w funkcji reguły | `$.find(...)`, `el.attribs`; wyjątek liczy się jako błąd pliku |
| kontrola zawsze przechodzi | kod wyjścia z potoku | sprawdzaj `$?` bez potoku albo `PIPESTATUS[0]` |
| znaki ramek w logu CI | tryb interaktywny | `--ci` |
| `export default` nie działa w `.js` | `.js` traktowany jako CommonJS | rozszerzenie `.mjs` albo `module.exports` |

## Pliki paczki

- `assets/reguly-ikon-marki.mjs` — wzorzec reguł zestawu ikon marki (viewBox, tytuł, zakazy,
  paleta); skopiuj do projektu i zmień paletę oraz viewBox, gdy przygotowujesz kontrolę dla nowej marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svglint` · danaco-id-0612 · plik `SKILL.md`
