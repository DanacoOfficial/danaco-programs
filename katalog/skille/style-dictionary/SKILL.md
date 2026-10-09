---
name: style-dictionary
description: "Style Dictionary — buduje tokeny projektowe (kolory, odstępy, typografia) zdefiniowane raz w JSON do wielu platform naraz (CSS, SCSS, JavaScript/ES6, iOS, Android). Sięgaj po ten skill, gdy trzeba scalić źródło prawdy dla kolorów/odstępów marki i wygenerować z niego zmienne CSS, moduł JS oraz zasoby natywne (iOS/Android) bez ręcznego przepisywania tych samych wartości w kilku miejscach — słowa kluczowe: „tokeny projektowe\", „design tokens\", „system projektowy\", „zmienne CSS z jednego źródła\", „spójne kolory między web i aplikacją mobilną\"."
license: Style Dictionary — Apache License 2.0; wolna, użycie komercyjne bez ograniczeń.
---

# style-dictionary — tokeny projektowe do wielu platform

## 1. Do czego służy i kiedy sięgać

`style-dictionary` to narzędzie Node.js (Amazon) do zarządzania **tokenami projektowymi**:
nazwanymi wartościami (kolor, odstęp, rozmiar fontu, promień zaokrąglenia) zdefiniowanymi raz w
plikach JSON i transformowanymi automatycznie do formatu natywnego dla każdej platformy docelowej
— zmienne CSS (`:root { --nazwa: wartość }`), zmienne SCSS, moduł JavaScript/TypeScript,
zasoby `.xml` dla Androida, pliki `.h`/`.m` dla iOS. Jedna zmiana wartości koloru marki w źródle
JSON propaguje się do wszystkich platform po ponownym `build`, bez ręcznego synchronizowania.

**Mocne strony:**
- **Wiele platform z jednego źródła** — web (CSS/SCSS/JS), iOS, Android jednym poleceniem
  `build`, zdefiniowane deklaratywnie w `config.json`.
- **Duży zestaw wbudowanych transformacji i formatów** — konwersja jednostek, nazewnictwo
  zmiennych (kebab-case, camelCase), zagnieżdżone referencje między tokenami
  (`{kolor.marka.podstawowy.value}`).
- **`init <typ>`** — gotowe szablony startowe (np. `complete` — pełny przykładowy projekt
  wielotoplatformowy z iOS/Android/web, przepis 1) przyspieszające start od zera.
- Format źródłowy (JSON) czytelny też dla narzędzi projektowych (Figma Tokens i podobne pluginy
  eksportują właśnie w tym albo bardzo zbliżonym formacie) — naturalny pomost między działem
  projektowym a kodem.

**Kiedy NIE używać / czym zastąpić:**
- **Tylko lint/formatowanie istniejącego CSS** (nie generowanie tokenów od zera) → `stylelint`.
- **Precyzyjna konwersja kolorów między przestrzeniami barw dla druku** (nie web/appek) →
  `transicc`/`gs` — `style-dictionary` operuje na wartościach jako tekstach/liczbach, nie zna się
  na profilach ICC.
- **Zarządzanie krojami pisma jako plikami binarnymi** (nie nazwami/wartościami) → `fonttools`/
  `hb-view` (skill `dane`/`hb-view`).
- Jeśli projekt ma tylko kilka zmiennych CSS i jedną platformę docelową, ręczne utrzymanie pliku
  `:root {}` bywa prostsze niż wdrażanie całego systemu budowania tokenów — narzut ma sens
  głównie przy **wielu platformach** albo **dużej liczbie tokenów** wspólnych dla całego systemu
  marki.

## 2. Uruchamianie na serwerze Nexusa

```
style-dictionary --version   →   5.5.5
```
Polecenie `style-dictionary` w `PATH` przez `/danaco-nexus/danaco-programs/bin/style-dictionary` — pakiet Node
zainstalowany fizycznie jako zależność w `/danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/
style-dictionary` (współdzielony z instalacją `mermaid` na tym serwerze; to nie błąd konfiguracji,
tylko sposób, w jaki menedżer pakietów serwera rozwiązał tę zależność) — **istotne przy pisaniu
własnych plików konfiguracyjnych `.js`/`.mjs` z `import StyleDictionary from 'style-dictionary'`**
(przepis 6): sam Node uruchomiony z dowolnego innego katalogu **nie znajdzie** pakietu przez
zwykłą rezolucję modułów ESM — trzeba albo uruchamiać taki skrypt z wnętrza katalogu z dostępem do
tego `node_modules` (dowiązanie `node_modules/style-dictionary` w katalogu projektu), albo importować
pakiet ścieżką bezwzględną (przepis 6). **`NODE_PATH` nie działa dla `import`** (ESM go ignoruje —
sprawdzone 01.10.2026). **CLI (`style-dictionary build`/`clean`/`init`) tego
problemu nie ma** — wrapper w `/danaco-nexus/danaco-programs/bin` sam wie, skąd wziąć zależności.

**Warunki pracy agenta w piaskownicy**: praca w pełni lokalna na plikach tekstowych (JSON źródłowy
→ pliki wyjściowe), zero sieci, zero bazy danych — mieści się trywialnie w limicie `run_program`,
budowanie trwa ułamki sekund nawet dla wielu platform naraz.

## 3. Przegląd poleceń i opcji istotnych w praktyce

| Polecenie | Działanie |
|---|---|
| `style-dictionary init <typ>` | generuje szablon startowy; `complete` = pełny przykład wieloplatformowy (web+iOS+Android, ok. 4 MB z assetami) |
| `style-dictionary build` | buduje wszystkie platformy z `config.json` w bieżącym katalogu; **jedna nieprawidłowa referencja w konfiguracji (np. zły filtr) przerywa CAŁY build — żaden plik żadnej platformy nie powstaje**, nie tylko ten z błędem (przepis 4, potwierdzone testem) |
| `style-dictionary clean` | usuwa pliki wygenerowane wcześniej wg tej samej konfiguracji |
| `-c, --config PLIK` | inny plik configu niż domyślny `config.json` |

**Struktura `config.json`:** `source` (wzorzec glob do plików JSON z tokenami), `platforms`
(mapa nazwa→ustawienia: `transformGroup` dobiera zestaw transformacji dla danej platformy —
`css`, `scss`, `js`, `android`, `ios`; `buildPath`; `files` — lista plików wyjściowych, każdy z
`destination`, `format` i opcjonalnym `filter` ograniczającym, które tokeny trafiają do tego
pliku).

**Format tokenu źródłowego:** zagnieżdżony JSON, liść z kluczem `value` (i opcjonalnie
`comment`/`type`/`attributes`); ścieżka zagnieżdżenia staje się nazwą zmiennej po transformacji
(`kolor.marka.podstawowy` → `--kolor-marka-podstawowy` w CSS, `KolorMarkaPodstawowy` w JS).
Wartość może odwoływać się do innego tokenu przez `{sciezka.do.innego.tokenu.value}`.

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

Katalog prób: `~/tmp/skille-proby/style-dictionary/projekt/`.

### Przepis 1 — szablon startowy `complete`

```bash
style-dictionary init complete
```
**Wynik potwierdzony testem:** wygenerował pełny przykładowy projekt: `tokens/` (kolor, rozmiar,
czas, zasoby, treść), `config.json` gotowy dla platform iOS i Android z filtrowaniem po
kategoriach, katalogi `ios/`/`android/` z prawdziwym szkieletem projektów Xcode/Gradle. Dobry
punkt startowy do nauki struktury konfiguracji, ale **zbyt ciężki (kilka MB) jako punkt startowy
dla prostego zadania webowego** — do samego web/CSS/JS wygodniej zacząć od zera (przepis 2).

### Przepis 2 — własne tokeny marki i budowa do CSS, SCSS, JS

```bash
mkdir tokens
cat > tokens/kolor.json <<'EOF'
{
  "kolor": {
    "marka": { "podstawowy": { "value": "#1a2b6d" }, "akcent": { "value": "#e0662a" } },
    "tlo": { "jasne": { "value": "#ffffff" }, "ciemne": { "value": "#0d1117" } }
  }
}
EOF
cat > tokens/odstep.json <<'EOF'
{ "odstep": { "mala": {"value":"8px"}, "srednia": {"value":"16px"}, "duza": {"value":"32px"} } }
EOF
cat > config.json <<'EOF'
{
  "source": ["tokens/**/*.json"],
  "platforms": {
    "css": {"transformGroup":"css","buildPath":"build/css/",
      "files":[{"destination":"zmienne.css","format":"css/variables"}]},
    "scss": {"transformGroup":"scss","buildPath":"build/scss/",
      "files":[{"destination":"_tokeny.scss","format":"scss/variables"}]},
    "js": {"transformGroup":"js","buildPath":"build/js/",
      "files":[{"destination":"tokeny.js","format":"javascript/es6"}]}
  }
}
EOF
style-dictionary build
```
**Wynik potwierdzony testem:** trzy pliki wygenerowane poprawnie i natychmiastowo:
```css
:root {
  --kolor-marka-podstawowy: #1a2b6d;
  --kolor-marka-akcent: #e0662a;
  --odstep-mala: 8px;
  ...
}
```
```js
export const KolorMarkaPodstawowy = "#1a2b6d";
export const OdstepMala = "8px";
```
```scss
$kolor-marka-podstawowy: #1a2b6d;
$odstep-mala: 8px;
```
Zwróć uwagę na **automatyczną, spójną konwencję nazewnictwa per platforma** — ta sama ścieżka
tokenu (`kolor.marka.podstawowy`) staje się `--kolor-marka-podstawowy` w CSS, `$kolor-marka-
podstawowy` w SCSS i `KolorMarkaPodstawowy` (PascalCase) w JS — nie trzeba pisać trzech
oddzielnych źródeł.

### Przepis 3 — pułapka: nazwa wbudowanego filtra zmieniła się między wersjami

```bash
cat > config.json <<'EOF'
{ "source": ["tokens/**/*.json"], "platforms": { "android": {
  "transformGroup":"android","buildPath":"build/android/",
  "files":[{"destination":"kolory.xml","format":"android/resources","filter":"isColor"}]
}}}
EOF
style-dictionary build
```
**Wynik potwierdzony testem:** `Error: Can't find filter: isColor` — twardy wyjątek Node.js
(nie łagodne ostrzeżenie), build przerwany całkowicie. `isColor` był nazwą wbudowanego filtra w
starszych wersjach (v3) Style Dictionary — w wersji **5.5.5** zainstalowanej na tym serwerze
wbudowane filtry stringowe dla platformy `android` mają inne nazwy (nie ustalono dokładnej listy w
tej sesji z braku czasu — sprawdź `style-dictionary build --verbose` albo dokumentację wersji
zainstalowanej, **nie kopiuj filtrów ze starych poradników bez weryfikacji na tym serwerze**).
**Praktyczne obejście: zamiast liczyć na wbudowany filtr stringowy, użyj filtra niestandardowego
zdefiniowanego funkcją w pliku konfiguracyjnym `.js`** (przepis 6) — działa niezależnie od tego,
jakie filtry są aktualnie wbudowane w daną wersję.

### Przepis 4 — kluczowe zachowanie: błąd JEDNEJ platformy kasuje wynik WSZYSTKICH

```bash
# config.json z trzema platformami: css, js (poprawne) + android (zly filtr z przepisu 3)
style-dictionary build
ls build/css/ build/js/ 2>&1
```
**Wynik potwierdzony testem:** mimo że konfiguracje `css` i `js` są całkowicie poprawne, po
awarii walidacji platformy `android` **katalog `build/` w ogóle nie powstaje** — `style-dictionary`
waliduje konfiguracje wszystkich platform, zanim zacznie cokolwiek zapisywać, więc jedna literówka
w nazwie filtra dla platformy nr 3 blokuje wygenerowanie plików dla platform 1 i 2, które same w
sobie są bezbłędne. **Wniosek dla agenta: przy debugowaniu configu z wieloma platformami, jeśli
`build` się nie powiedzie, brak PLIKÓW WYJŚCIOWYCH nie oznacza, że wszystkie platformy mają błąd —
usuń po kolei podejrzane platformy z configu, żeby zlokalizować tę jedną wadliwą.**

### Przepis 5 — `clean`: usunięcie wygenerowanych plików wg tej samej konfiguracji

```bash
style-dictionary build   # z poprawnym configiem css+scss+js (przepis 2)
style-dictionary clean
find build 2>&1
```
**Wynik potwierdzony testem:** po `clean` katalog `build/` (a właściwie pliki w nim wskazane przez
`files[].destination` per platforma) przestają istnieć — `clean` czyta ten sam `config.json` co
`build` i usuwa dokładnie te pliki, które `build` by wygenerował, nie cały katalog na oślep.
Przydatne przed przełączeniem się na inną wersję configu, żeby nie zostawić osieroconych, starych
plików wygenerowanych poprzednią konfiguracją.

### Przepis 6 — filtr niestandardowy przez plik konfiguracyjny JavaScript (obejście pułapki 3)

```javascript
// config.js — uruchamiane z katalogu, gdzie Node znajdzie pakiet (patrz sekcja 2)
import StyleDictionary from 'style-dictionary';
StyleDictionary.registerFilter({
  name: 'tylkoKolory',
  filter: (token) => token.attributes.category === 'kolor'
});
const sd = new StyleDictionary({
  source: ['tokens/**/*.json'],
  platforms: { android: { transformGroup: 'android', buildPath: 'build/android/',
    files: [{ destination: 'kolory.xml', format: 'android/resources', filter: 'tylkoKolory' }] } }
});
await sd.buildAllPlatforms();
```
**Wynik próby na tym serwerze:** uruchomienie samym `node config.js` z katalogu roboczego zadania
kończy się `Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'style-dictionary'` — potwierdza
pułapkę z sekcji 2. **`NODE_PATH` tu NIE pomaga** (sprawdzone 01.10.2026: z
`NODE_PATH=/danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules` błąd jest ten sam — ESM `import` ignoruje
`NODE_PATH`). Działają dwa sposoby: dowiązanie pakietu w katalogu projektu
(`mkdir -p node_modules && ln -s /danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/style-dictionary node_modules/`)
albo import bezwzględny
(`import StyleDictionary from '/danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/style-dictionary/lib/StyleDictionary.js'`) — sama składnia
API (`registerFilter`, konstruktor `new StyleDictionary({...})`, `buildAllPlatforms()`) jest
poprawna dla wersji 4/5 tego narzędzia (inna niż starsze API oparte na `extend()`/`.buildAllPlatforms()`
na obiekcie modułowym — jeśli kopiujesz przykłady z dokumentacji, upewnij się, że dotyczą wersji
4+, nie starszej).

### Przepis 7 — token z odwołaniem do nieistniejącego innego tokenu

```bash
echo '{ "kolor": { "zly": { "value": "{kolor.nieistnieje.value}" } } }' > tokens/zly.json
style-dictionary build
```
**Wynik potwierdzony testem:** build kończy się błędem (referencja niemożliwa do rozwiązania),
komunikat odsyła do `https://styledictionary.com/reference/logging/` po szczegóły diagnostyki —
kolejne potwierdzenie zasady z przepisu 4 (jeden wadliwy token/referencja psuje cały build) —
zawsze usuwaj plik z podejrzanym tokenem, jeśli szukasz źródła awarii w dużym zestawie plików
źródłowych.

### Przepis 8 — pułapka: mieszanie formatu DTCG (`$value`) z klasycznym (`value`) w jednym projekcie gubi tokeny po cichu

```bash
cat > tokens/dtcg.json <<'EOF'
{ "kolor": { "sukces": { "$value": "#2ea043", "$type": "color", "$description": "Kolor sukcesu" } } }
EOF
cat > tokens/klasyczny.json <<'EOF'
{ "kolor": { "blad": { "value": "#da3633", "comment": "Kolor bledu" } } }
EOF
style-dictionary build
grep -c ":" build/mix.css
```
**Wynik potwierdzony testem:** w wygenerowanym `mix.css` znalazł się **tylko** token
`--kolor-sukces` (format DTCG, z `$description` przeniesionym jako komentarz CSS `/** Kolor
sukcesu */`) — token `kolor.blad` w formacie klasycznym (`value`/`comment`) **zniknął całkowicie
bez żadnego komunikatu błędu**, mimo że oba pliki źródłowe zostały poprawnie znalezione przez
`source` (potwierdzone: `find tokens -name "*.json"` widzi oba pliki). To nie błąd składni — to
**cicha utrata danych** przy mieszaniu dwóch formatów tokenów (starszego `value`/`comment` i
nowszego, zgodnego ze specyfikacją W3C Design Tokens Community Group `$value`/`$type`/
`$description`) w tym samym projekcie w wersji 5.5.5. **Zalecenie praktyczne: trzymaj się
JEDNEGO formatu tokenów w całym projekcie** (najlepiej DTCG — to kierunek rozwoju specyfikacji i
formatu eksportu z narzędzi projektowych typu Figma) i **zawsze licz tokeny wyjściowe** (przepis
9) po dodaniu nowych plików źródłowych, żeby wychwycić podobne ciche pominięcia zanim trafią do
produkcji.

### Przepis 9 — format `json` jako narzędzie diagnostyczne (pełne metadane rozwiązanych tokenów)

```bash
cat > config-debug.json <<'EOF'
{ "source": ["tokens/**/*.json"], "platforms": { "debug": { "transformGroup":"css",
  "buildPath":"build/", "files":[{"destination":"rozwiazane.json","format":"json"}] } } }
EOF
style-dictionary build --config config-debug.json
cat build/rozwiazane.json
```
**Wynik potwierdzony testem:** pełny zrzut każdego tokenu z metadanymi: `key`, wartość
rozwiązaną, `filePath` (z którego pliku źródłowego pochodzi), `isSource`, `original` (wartość
przed transformacją), `attributes.category`/`attributes.type` (wyliczone automatycznie ze
ścieżki tokenu). **To najlepsze narzędzie do diagnozowania pułapki z przepisu 8** — jeśli token
nie pojawia się w oczekiwanym pliku CSS/JS, zbuduj platformę `json` i sprawdź, czy token w ogóle
istnieje w rozwiązanym zestawie (jeśli go tam nie ma, problem jest w źródle/formacie tokenu; jeśli
jest, problem leży w filtrze/formacie konkretnej platformy docelowej).

### Przepis 10 — brak pliku konfiguracyjnego w katalogu

```bash
cd katalog-bez-configu && style-dictionary build
```
**Wynik potwierdzony testem:** `Build failed; unable to find config file.`, kod wyjścia **1** —
czytelny, jednoznaczny komunikat (nie mylący ślad stosu jak w przepisach 3/7) — dobra, szybka
bramka do sprawdzenia przed próbą dalszej diagnostyki w nieznanym katalogu projektu: czy w ogóle
jest tam `config.json`/`config.js`, zanim założysz, że problem leży w samych tokenach.

### Przepis 11 — budowa tylko jednej platformy (`--platform`)

```bash
style-dictionary build --platform css
find build -type f
```
**Wynik potwierdzony testem:** z configu deklarującego dwie platformy (`css`, `js`) powstał
**wyłącznie** `build/css/v.css`, platforma `js` została pominięta całkowicie. Przydatne przy
iteracyjnej pracy nad jedną platformą (np. dostrajanie nazw zmiennych CSS) bez czekania na
przebudowanie pozostałych, zwłaszcza w większym systemie tokenów z wieloma platformami
wyjściowymi na raz.

### Przepis 12 — dwa powiązane tokeny tła jako podstawa prostego motywu jasny/ciemny

```bash
cat > tokens/motyw.json <<'EOF'
{ "tlo": { "jasne": { "value": "#ffffff" }, "ciemne": { "value": "#0d1117" } } }
EOF
style-dictionary build
grep "tlo" build/css/zmienne.css
```
**Wynik potwierdzony testem (na bazie danych z przepisu 2):** `--tlo-jasne: #ffffff;` i
`--tlo-ciemne: #0d1117;` w tym samym pliku `:root` — Style Dictionary **nie generuje** samo z
siebie bloku `@media (prefers-color-scheme: dark)` ani przełącznika `[data-theme]` — to zwykłe,
płaskie zmienne, obie widoczne naraz. **Do faktycznego motywu jasny/ciemny agent musi sam
dopisać** w szablonie/warstwie integracji odpowiednie reguły CSS korzystające z tych dwóch
zmiennych (np. `[data-theme="dark"] { --tlo-aktywne: var(--tlo-ciemne); }`) — Style Dictionary
dostarcza tylko nazwane wartości źródłowe, nie logikę przełączania motywu.

## 4b. Architektura tokenów: trzy warstwy i motyw ciemny (sprawdzone 01.10.2026)

Dobry zestaw tokenów ma **trzy warstwy**, a komponenty korzystają tylko z dwóch górnych:
1. **bazowe (prymitywy)** — surowa paleta i skale: `kolor.iris.500`, `kolor.szary.900`, `odstep.4`. Nazwa
   opisuje wartość, nie zastosowanie. Nie używaj ich w CSS komponentów.
2. **semantyczne** — rola: `tlo.strona`, `tekst.glowny`, `akcent`. Wartość to **odwołanie** do bazowego
   (`"{kolor.iris.700}"`). Motyw (jasny/ciemny, marka B) to inny zestaw tylko tej warstwy.
3. **komponentowe** (opcjonalnie) — `przycisk.tlo = {akcent}`; potrzebne, gdy komponent ma odstąpić
   od reguły ogólnej.
Typowe błędy: kolor hex wpisany wprost w warstwie semantycznej (motyw ciemny nie ma czego podmienić),
nazwy typu `fioletowy-przycisk` (zmiana marki = zmiana nazw w całym kodzie), komponent sięgający po
`kolor.iris.500` z pominięciem semantyki.

Przetestowany wzorzec: `references/motywy-trzy-warstwy/` (`tokens/baza`, `tokens/jasny`,
`tokens/ciemny`, `config.mjs`). Dwa przebiegi budowy — warstwa bazowa + semantyka jasna do `:root`,
sama semantyka ciemna do `[data-theme="ciemny"]` — z `outputReferences: true`:
```bash
cp -r /danaco-nexus/danaco-programs/katalog/skille/style-dictionary/references/motywy-trzy-warstwy/* .
mkdir -p node_modules && ln -s /danaco-nexus/danaco-programs/grafika/mermaid/program/node_modules/style-dictionary node_modules/
/danaco-nexus/danaco-programs/kod/node/bin/node config.mjs
```
Wynik (`dist/jasny.css`, `dist/ciemny.css`):
```css
:root { --kolor-iris-700: #4b3bff; …  --akcent: var(--kolor-iris-700); --przycisk-tlo: var(--akcent); }
[data-theme="ciemny"] { --tlo-strona: var(--kolor-szary-900); --akcent: var(--kolor-iris-500); --przycisk-tlo: var(--akcent); }
```
`outputReferences: true` zostawia w CSS łańcuch `var()` — przełączenie motywu zmienia tylko warstwę
semantyczną, a komponenty dziedziczą zmianę. Ostrzeżenie przy drugim pliku
`filtered out token references were found` jest tu zamierzone (tokeny bazowe są w `jasny.css`).
Kontrola wyniku: kontrast każdej pary tekst/tło w obu motywach (`apca-kontrast`, skill
`kontrola-jakosci-stron-web`) — np. `#E8E6F0` na `#0B0D14` i `#0B0D14` na `#F6F6FA`.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Poziom studyjny:** dla marki Nexus warto trzymać nazewnictwo tokenów w jednej, spójnej
  konwencji kategorii (`kolor.*`, `odstep.*`, `typografia.*`, `promien.*`) od początku projektu —
  zmiana struktury nazw później wymaga przebudowania wszystkich plików wyjściowych i miejsc, gdzie
  są używane.
- **Wydajność:** budowanie nawet kilkunastu tokenów na kilka platform to ułamki sekund — nie ma
  praktycznego ograniczenia wydajnościowego na typową skalę systemu tokenów marki.
- **Pułapka wersji wbudowanych filtrów** (przepis 3) — nazwy filtrów/formatów zmieniały się
  między wersjami 3/4/5; zawsze weryfikuj na zainstalowanej wersji (`--version`), nie na
  przykładach z internetu bez sprawdzenia zgodności.
- **Pułapka „wszystko albo nic" przy błędzie konfiguracji** (przepis 4) — kluczowa przy
  debugowaniu, opisana szczegółowo powyżej.
- **Pułapka rezolucji modułu Node dla własnych skryptów `.js`** (przepis 6) — dotyczy tylko
  zaawansowanych konfiguracji z niestandardowymi filtrami/transformacjami/formatami, nie zwykłego
  użycia CLI z `config.json`.
- **Pułapka cichej utraty tokenów przy mieszaniu formatów DTCG/klasycznego** (przepis 8) —
  najgroźniejsza z opisanych, bo nie daje żadnego komunikatu błędu; jedyna obrona to konsekwencja
  formatu i regularne liczenie tokenów przez platformę `json` (przepis 9).

## 6. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`stylelint`** — lint finalnego CSS/SCSS wygenerowanego przez `style-dictionary`, jeśli projekt
  ma dodatkowe reguły stylu poza samymi zmiennymi (patrz uzupełnienie w skillu `stylelint`
  wspominające `style-dictionary`/`terrazzo` jako źródło tokenów).
- **`transicc`** — precyzyjna weryfikacja kolorów tokenów względem profilu ICC przy materiałach
  drukowanych, gdy sam heksadecymalny kod RGB nie wystarcza do oceny zgodności z marką na
  wydruku.
- **`svgo`/`magick`** — jeśli tokeny obejmują też ikony/ilustracje jako zasoby (przepis 1, katalog
  `assets/` w szablonie `complete`), zoptymalizuj je osobno tymi narzędziami przed dołączeniem do
  systemu tokenów.
- **Weryfikacja wyniku**: obecność i niepusta zawartość plików w `buildPath` każdej platformy po
  `build` (kod wyjścia 0 nie gwarantuje treści — zawsze `cat`/`grep` finalny plik, patrz przepis
  4, gdzie kod wyjścia bywał niezerowy przy błędach); dla CSS/SCSS — `grep -c ":" plik` jako
  szybka miara liczby zdefiniowanych zmiennych; porównanie liczby tokenów źródłowych z liczbą
  linii w pliku wyjściowym jako prosta bramka „nic nie zniknęło po drodze".

## 7. Programy z kluczem API

`style-dictionary` nie łączy się z żadną usługą zewnętrzną i nie wymaga żadnego klucza API — cała
praca odbywa się lokalnie na plikach. Jeśli w przyszłości pipeline tokenów integruje się z
zewnętrznym źródłem (np. eksportem z Figmy przez jej REST API), klucz do TEGO API dostarczaj
zgodnie z ogólną zasadą serwera (zmienna środowiskowa, plik wskazany przez `<ZMIENNA>_FILE` albo
`/etc/danaco/klucze/<nazwa>`) — nie ma to jednak związku z samym `style-dictionary`, które w tej
sesji testowano w całości bez dostępu do sieci i bez żadnych poświadczeń.

## 8. Licencja

Style Dictionary: **Apache License 2.0** — wolna licencja open source, użycie komercyjne bez
ograniczeń, wymaga zachowania informacji o prawach autorskich przy redystrybucji kodu źródłowego
samego narzędzia; nie nakłada żadnych ograniczeń na tokeny/pliki wygenerowane przy jego pomocy.
