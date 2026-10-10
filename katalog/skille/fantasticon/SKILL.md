---
name: fantasticon
description: "Buduje font ikon z katalogu plików SVG (fantasticon 4.1.0): WOFF2, WOFF, TTF, EOT albo font SVG, do tego arkusz CSS, SCSS lub Sass z klasami .icon-nazwa, podgląd HTML dla klienta, mapę kodów JSON i typy TypeScript; stałe kody znaków z pliku .fantasticonrc.json, własny prefiks klas i znacznik. Używaj zawsze, gdy zestaw ikon marki ma działać jako font w CMS, starszej stronie, WordPressie albo systemie, który nie przyjmuje SVG inline, gdy klient zamawia font ikon albo trzeba podmienić ikony w istniejącym foncie bez zmiany kodów, także gdy użytkownik nie wymienia programu. Nowoczesna strona: sprite svg-sprite; ikony z obrysem najpierw przez oslllo-svg-fixer; kontrola zestawu svglint."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0553
  program: fantasticon
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "4.1.0"
---

# fantasticon — font ikon z plików SVG

Każdy plik SVG z katalogu wejściowego staje się glifem w obszarze prywatnym Unicode (od U+F101),
a nazwa pliku — nazwą klasy CSS. Font ikon jest jednobarwny: liczy się tylko kształt wypełnień.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `fantasticon` → nakładka `/danaco-nexus/danaco-programs/bin/fantasticon` (Node, pakiet w `grafika/ikony-eksport/program/node_modules/fantasticon`) |
| wersja | 4.1.0 według pakietu; `fantasticon --version` wypisuje `0.0.0` (brak pola w metadanych, nie awaria) |
| czas | ułamek sekundy dla kilkudziesięciu ikon |
| kody wyjścia | 0 sukces; 1 błąd opcji, np. brak katalogu wynikowego |

Kiedy co innego: nowoczesna strona i system projektowy — `svg-sprite` (wielobarwne ikony, brak
problemów z wygładzaniem fontu); ikony rysowane obrysem — najpierw `oslllo-svg-fixer`; kontrola
zestawu — `svglint`; font z emoji lub kolorowymi glifami — `nanoemoji`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-o katalog` | katalog wynikowy — musi istnieć |
| `-n nazwa` | nazwa rodziny fontu i plików (domyślnie `icons`) |
| `-t typy…` | `woff2 woff ttf eot svg` (domyślnie `eot woff2 woff`); dla stron wystarcza `woff2` |
| `-g typy…` | `css scss sass html json ts` (domyślnie `css html json ts`) |
| `-p prefiks`, `--tag znacznik` | klasy `.prefiks-nazwa` i selektor `znacznik[class^="prefiks-"]` (domyślnie `icon`, `i`) |
| `--selector s` | własny selektor zamiast znacznika i prefiksu |
| `-u adres` | publiczny adres katalogu fontów wpisany do CSS |
| `-h wysokość`, `--normalize` | wysokość fontu (domyślnie 300) i skalowanie ikon do najwyższej |
| `-c plik` | konfiguracja; bez `-c` czytany jest `.fantasticonrc.json` (i warianty) z bieżącego katalogu |
| `--silent` | bez komunikatów — w skryptach |

Opcja `-g` przyjmuje kilka wartości po spacji, więc katalog wejściowy podawaj **przed** opcjami
(`fantasticon ikony -o font -g css html`), inaczej zostanie wzięty za kolejny typ zasobu.

## Przepisy

### 1. Font WOFF2 z CSS, podglądem i mapą kodów

```bash przepis
mkdir -p ikony font
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > ikony/dom.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M11 5h2v6h6v2h-6v6h-2v-6H5v-2h6z"/></svg>' > ikony/plus.svg
fantasticon ikony -o font -n ikony-marki -t woff2 -g css html json --silent
ls font
grep -o '\.icon-dom:before' font/ikony-marki.css
grep -o '"dom": 6[0-9]*' font/ikony-marki.json
# oczekiwane: ikony-marki.woff2
# oczekiwane: ikony-marki.html
# oczekiwane: .icon-dom:before
# oczekiwane: "dom": 61
```

Użycie na stronie: `<link rel="stylesheet" href="ikony-marki.css">` i `<i class="icon-dom" aria-hidden="true"></i>`
plus tekst dostępny obok (font ikon nie ma tytułu dla czytników ekranu).

### 2. Stałe kody znaków przy rozbudowie zestawu

Kody nadawane są po kolei według kolejności plików, więc dodanie ikony potrafi przesunąć kody
istniejących i zepsuć treści, które wstawiały znak wprost. Zapisz mapę z pierwszego wydania jako
`codepoints` w `.fantasticonrc.json` — nowe ikony dostaną wolne kody, stare zostaną.

```bash przepis
mkdir -p ikony font
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > ikony/dom.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>' > ikony/akapit.svg
printf '{ "codepoints": { "dom": 61800 } }\n' > .fantasticonrc.json
fantasticon ikony -o font -n stale -t woff2 -g json --silent
grep -o '"dom": [0-9]*' font/stale.json
# oczekiwane: "dom": 61800
```

### 3. Prefiks i znacznik zgodne z CSS klienta

```bash przepis
mkdir -p ikony font
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M3 11 12 3l9 8v10H3z"/></svg>' > ikony/dom.svg
fantasticon ikony -o font -n dn -t woff2 -g css scss -p dn --tag span --silent
grep -o 'span\[class^="dn-"\]:before' font/dn.css
grep -o '\.dn-dom:before' font/dn.css
ls font | grep -c scss
# oczekiwane: span[class^="dn-"]:before
# oczekiwane: .dn-dom:before
# oczekiwane: 1
```

### 4. Ikona z obrysem traci kształt — porównanie glifów

Okrąg narysowany obrysem trafia do fontu jako pełne koło (jeden kontur), bo font nie zna `stroke`.
Po `oslllo-svg-fixer` ten sam okrąg ma dwa kontury — pierścień.

```bash przepis
mkdir -p liniowe wypelnione font-a font-b
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="2"><circle cx="12" cy="12" r="9"/></svg>' > liniowe/kolo.svg
oslllo-svg-fixer -s liniowe -d wypelnione --sp false > /dev/null
fantasticon liniowe -o font-a -n a -t svg -g json --silent
fantasticon wypelnione -o font-b -n b -t svg -g json --silent
for f in font-a/a.svg font-b/b.svg; do
  python3 -c "import re,sys; d=re.search(r'glyph-name=\"kolo\".*?d=\"([^\"]*)\"', open(sys.argv[1]).read(), re.S).group(1); print(sys.argv[1], 'konturów:', d.count('M'))" "$f"
done
# oczekiwane: font-a/a.svg konturów: 1
# oczekiwane: font-b/b.svg konturów: 2
```

### 5. Błąd braku katalogu wynikowego

```bash przepis
mkdir -p ikony
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M4 4h16v16H4z"/></svg>' > ikony/kw.svg
kod=0; fantasticon ikony -o brak -n x > log.txt 2>&1 || kod=$?
grep -o 'brak is not a directory' log.txt; echo "kod: $kod"
# oczekiwane: brak is not a directory
# oczekiwane: kod: 1
```

## Przygotowanie ikon

- Kolory, gradienty, przezroczystość i maski giną — font ma jeden kolor ustawiany przez CSS `color`.
- Wszystkie ikony powinny mieć ten sam `viewBox` (np. 24×24); inaczej mniejsze zostaną przeskalowane
  względem najwyższej przy `--normalize` albo będą różnej wielkości bez niego.
- Kształty zachodzące na siebie łącz w edytorze; nakładające się kontury o przeciwnym kierunku
  wycinają dziury.
- Nazwy plików małymi literami ASCII z myślnikami — trafiają do klas CSS.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Invalid option outputDir: … is not a directory`, kod 1 | brak katalogu | `mkdir -p` przed wywołaniem |
| linia zamiast ikony znika, okrąg jest pełnym kołem | obrys w SVG | `oslllo-svg-fixer` przed budową (przepis 4) |
| ikony zamieniły się miejscami po dodaniu nowej | kody nadawane po kolei | `codepoints` w `.fantasticonrc.json` (przepis 2) |
| nieoczekiwane ustawienia | `.fantasticonrc.json` z bieżącego katalogu | uruchamiaj w katalogu projektu albo `-c` |
| katalog wejściowy potraktowany jako typ zasobu | wejście po `-g` | wejście jako pierwszy argument |
| `--version` daje `0.0.0` | metadane pakietu | wersja 4.1.0 według `package.json` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fantasticon` · danaco-id-0553 · plik `SKILL.md`
