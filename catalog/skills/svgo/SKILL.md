---
name: svgo
description: "Zmniejsza pliki SVG bez widocznej zmiany (SVGO 4.1.0): usuwa metadane, komentarze i dane edytorów (Illustrator, Figma, Inkscape), zaokrągla liczby, skraca ścieżki i kolory, przetwarza całe katalogi (-f, -r), zwraca Data URI do CSS; konfiguracja svgo.config.mjs zachowuje identyfikatory, viewBox i warstwy logo. Używaj zawsze, gdy plik SVG trafia na stronę WWW (program obowiązkowy dla web), gdy trzeba odchudzić eksport z edytora, katalog ikon albo SVG z qrencode czy potrace, wstawić ikonę jako Data URI, albo ustalić, dlaczego po optymalizacji coś zniknęło, także gdy użytkownik nie wymienia SVGO. Nie jest sanitizerem: script i onclick zostają. Render do PNG robi resvg, kontrolę reguł svglint, sprite svg-sprite."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez sieci; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0613
  program: svgo
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "4.1.0"
---

# svgo — optymalizacja plików SVG

SVGO przepuszcza drzewo XML pliku przez zestaw wtyczek (`preset-default`, 35 wtyczek) i zapisuje
równoważny, krótszy SVG. Pliki z edytorów tracą zwykle 55–80% objętości; mały plik trwa kilkanaście
milisekund. Program nie tworzy pamięci podręcznej ani plików tymczasowych.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `svgo` → `/danaco-nexus/danaco-programs/bin/svgo` → `kod/node/lib/node_modules/svgo/bin/svgo.js` |
| wersja | 4.1.0 |
| konfiguracja | `svgo.config.mjs`, `.js` albo `.cjs` w bieżącym katalogu (wczytywana sama) albo `--config plik`; JSON nie działa |
| kody wyjścia | 0 sukces, także dla pustego pliku (`NaN%`); 1 błąd parsera (`SvgoParserError`) |

Kiedy co innego: render do PNG i porównanie z oryginałem — `resvg`; PDF lub EPS — `rsvg-convert`;
kontrola zestawu ikon regułami — `svglint`; sprite — `svg-sprite`; bitmapa do wektora — `potrace`;
oczyszczenie SVG z niezaufanego źródła — sanitizer po stronie aplikacji, nie SVGO.

## Opcje

| Opcja | Działanie |
|---|---|
| `plik.svg` bez `-o` | **nadpisuje plik w miejscu**, bez kopii |
| `-o plik\|katalog\|-` | wynik; `-` to stdout |
| `-i -`, `-s '<svg…>'` | wejście ze stdin albo z argumentu |
| `-f katalog`, `-r`, `--exclude wzorzec` | cały katalog, rekurencyjnie, z pominięciem plików pasujących do wyrażenia |
| `--multipass` | powtarza przebiegi do stanu stałego |
| `-p N` | liczba miejsc po przecinku dla wszystkich wtyczek |
| `--datauri base64\|enc\|unenc` | wynik jako Data URI |
| `--pretty --indent 2` | czytelny zapis do przeglądu (większy plik) |
| `-q` | tylko błędy — konieczne przy `-o -` |
| `--show-plugins` | lista wtyczek z oznaczeniem `(preset-default)` |

Flag `--enable` i `--disable` nie ma: wtyczki włącza i wyłącza wyłącznie plik konfiguracji.

## Konfiguracja: dwie drogi

- Wtyczka **z** `preset-default` (np. `cleanupIds`, `mergePaths`, `removeDesc`) — wyłączasz przez
  `overrides`: `{ name: "preset-default", params: { overrides: { cleanupIds: false } } }`.
- Wtyczka **spoza** presetu (`removeViewBox`, `removeDimensions`, `removeScripts`, `removeTitle`,
  `removeStyleElement`, `prefixIds`) — dopisujesz jako osobny element tablicy `plugins`. Wpis w
  `overrides` daje ostrzeżenie „not part of preset-default” i jest ignorowany.

Domyślnie zostają `viewBox`, `width`/`height`, `<title>`, `<script>` i atrybuty `on*`; `id` używane
w pliku są skracane (`ikona-strzalka` → `a`) razem z odwołaniami wewnątrz pliku.

## Przepisy

### 1. Eksport z edytora do nowego pliku

```bash przepis
cat > logo.svg <<'KONIEC'
<?xml version="1.0"?>
<!-- Generator: Adobe Illustrator -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="100" height="100" viewBox="0 0 100 100"><metadata>x</metadata><g id="Warstwa_1"><circle cx="50.000000" cy="50.000000" r="40.123456789" fill="#003366"/></g></svg>
KONIEC
svgo -q logo.svg -o logo.min.svg
cat logo.min.svg; echo
echo "$(wc -c < logo.svg) -> $(wc -c < logo.min.svg) B"
# oczekiwane: <svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40.123" fill="#036"/></svg>
# oczekiwane: 330 -> 141 B
```

### 2. Katalog ikon rekurencyjnie z pominięciem gotowych plików

```bash przepis
mkdir -p ikony/pod
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><!-- x --><rect x="4.0000" y="4.0000" width="16" height="16"/></svg>\n' > ikony/a.svg
cp ikony/a.svg ikony/pod/b.svg; cp ikony/a.svg ikony/c-min.svg
svgo -q -f ikony -r --exclude '.*-min\.svg$' -o ikony-min --multipass
find ikony-min -type f | sort
# oczekiwane: ikony-min/a.svg
# oczekiwane: ikony-min/pod/b.svg
```

Struktura podkatalogów przechodzi do katalogu wynikowego; `c-min.svg` został pominięty.

### 3. Identyfikatory potrzebne z zewnątrz i konfiguracja z katalogu

Sprite, animacja CSS lub skrypt odwołujący się do `id` z innego pliku przestanie działać po skróceniu
identyfikatora. `svgo.config.mjs` w bieżącym katalogu działa bez `--config` — po próbach usuń go,
żeby nie zmieniał wyników kolejnych uruchomień.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg"><defs><path id="ikona-strzalka" d="M0 0h4v4z"/></defs><use href="#ikona-strzalka"/></svg>' > sprite.svg
svgo -q sprite.svg -o - | grep -o 'id="[^"]*"'
printf 'export default { plugins: [{ name: "preset-default", params: { overrides: { cleanupIds: false } } }] };\n' > svgo.config.mjs
svgo -q sprite.svg -o - | grep -o 'id="[^"]*"'
# oczekiwane: id="a"
# oczekiwane: id="ikona-strzalka"
```

### 4. Wtyczki spoza presetu: viewBox, wymiary, skrypty

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 10 10"><script>alert(1)</script><rect onclick="x()" width="10" height="10" fill="#ff0000"/></svg>' > z.svg
svgo -q z.svg -o - | grep -o '<script>\|onclick' | sort -u
printf 'export default { plugins: ["preset-default", "removeDimensions", "removeScripts"] };\n' > bezpieczniej.mjs
svgo -q z.svg -o - --config bezpieczniej.mjs
echo
printf 'export default { plugins: [{ name: "preset-default", params: { overrides: { removeViewBox: false } } }] };\n' > zle.mjs
svgo z.svg -o /dev/null --config zle.mjs 2>&1 | grep -o 'not part of preset-default'
# oczekiwane: <script>
# oczekiwane: onclick
# oczekiwane: <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><path fill="red" d="M0 0h10v10H0z"/></svg>
# oczekiwane: not part of preset-default
```

`removeDimensions` zostawia `viewBox`, więc SVG skaluje się w CSS; `removeViewBox` robi odwrotnie
i psuje skalowanie — nie włączaj go dla ikon i logo.

### 5. Logo z zachowaniem warstw i Data URI do CSS

`assets/svgo-logo.config.mjs` wyłącza skracanie `id`, łączenie ścieżek i spłaszczanie grup — logo
zachowuje warstwy `znak` i `napis` do animacji i podmiany kolorów.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 40"><g id="znak"><circle cx="20" cy="20" r="15.000001" fill="#6d5ce8"/></g><g id="napis"><path d="M45 10 L 110 10 L 110 30 L 45 30 Z"/></g></svg>' > logo.svg
svgo -q logo.svg -o logo.min.svg --config "$SKILL_DIR/assets/svgo-logo.config.mjs"
grep -o 'id="[a-z]*"' logo.min.svg
svgo -q -i logo.min.svg -o - --datauri enc | cut -c1-36
# oczekiwane: id="znak"
# oczekiwane: id="napis"
# oczekiwane: data:image/svg+xml,%3Csvg%20xmlns
```

### 6. Błędy: uszkodzony i pusty plik

```bash przepis
echo 'to nie svg' > zly.svg
kod=0; svgo zly.svg -o z.svg > log.txt 2>&1 || kod=$?
grep -o 'SvgoParserError' log.txt | sed -n 1p; echo "kod: $kod"
: > pusty.svg
svgo pusty.svg -o p.svg | grep -o 'NaN%'
# oczekiwane: SvgoParserError
# oczekiwane: kod: 1
# oczekiwane: NaN%
```

Pusty plik nie jest błędem (kod 0) — w skryptach odrzucaj pliki o rozmiarze 0 przed wsadem.

## Kontrola wyniku

Przy pierwszym pliku z nowego źródła porównaj render przed i po: `resvg we.svg a.png`,
`resvg wy.svg b.png`, `magick compare -metric AE a.png b.png null:` — 0 oznacza identyczne piksele.
Gdy coś zniknęło, wyłączaj po kolei `mergePaths`, `collapseGroups`, `convertPathData`, `inlineStyles`
i podnieś `-p`. Szczegóły wtyczek: `references/plugins-and-pitfalls.md`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| oryginał nadpisany | brak `-o` | zawsze `-o` przy pierwszym kontakcie z plikiem |
| `<use href="plik.svg#id">` z innego pliku nie działa | `cleanupIds` skrócił `id` | `overrides: { cleanupIds: false }` (przepis 3) |
| „not part of preset-default” | wtyczka spoza presetu w `overrides` | osobny wpis w `plugins` (przepis 4) |
| `<script>`, `onclick` zostały | SVGO nie sanityzuje | `removeScripts`, a dla uploadu dedykowany sanitizer |
| wynik zależy od katalogu | `svgo.config.mjs` wczytany sam | usuń plik albo pracuj w czystym katalogu |
| `--config plik.json` nie działa | JSON nieobsługiwany | `.mjs` z `export default` |
| kolor `#ff0000` zmienił się w `red` | `convertColors` wybiera krótszy zapis | to ten sam kolor |

## Pliki paczki

- `references/plugins-and-pitfalls.md` — kategorie wtyczek `preset-default`, ryzyko wizualne każdej
  grupy i procedura szukania wtyczki, która zepsuła plik; czytaj, gdy wynik różni się od oryginału
  albo piszesz własną konfigurację.
- `assets/svgo-logo.config.mjs` — konfiguracja dla gotowego logo (warstwy, `id`, precyzja 3);
  użyj przy optymalizacji logo i znaków marki.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svgo` · danaco-id-0613 · plik `SKILL.md`
