---
name: generatory-i-kontrola-ikon-svg
description: "Pięć narzędzi Node.js tworzących pełny łańcuch produkcji ikon z plików SVG — poprawa ikon rysowanych obrysem do wypełnień (`oslllo-svg-fixer`), kontrola jakości SVG wg reguł (`svglint`), sprite SVG do jednego pliku (`svg-sprite`), font ikon WOFF2/CSS/HTML (`fantasticon`) i komplet ikon/ekranów startowych aplikacji Android/iOS/PWA z jednego logo (`capacitor-assets`). Sięgaj po ten skill przy: „mam ikony liniowe (Lucide/Tabler), trzeba z nich zrobić font ikon\", „sprawdź zestaw ikon marki przed wydaniem\", „jeden plik sprite zamiast dziesiątek SVG na stronie\", „ikony aplikacji Capacitor/Ionic/PWA z jednego logo 1024 px\"."
license: oslllo-svg-fixer, svglint, svg-sprite, fantasticon, capacitor-assets — wszystkie MIT, wolne komercyjnie.
---

# Generatory i kontrola ikon SVG

## 1. Do czego służy ta paczka i kiedy sięgać

Pięć narzędzi Node.js obsługujących pełny cykl pracy z ikonami wektorowymi, od surowego SVG
wyeksportowanego z Figmy/biblioteki ikon liniowych, przez kontrolę jakości, po cztery różne formaty
dostawy końcowej:

```
ikony SVG (stroke) → oslllo-svg-fixer (fill) → svglint (kontrola jakości)
                                                        │
                        ┌───────────────────────────────┼───────────────────────────────┐
                        ▼                               ▼                               ▼
                  svg-sprite                      fantasticon                  capacitor-assets
             (jeden plik <symbol>,          (font WOFF2+CSS+HTML,          (ikony/splash Android,
              nowoczesna strona)             CMS/starsza strona)            iOS, PWA z 1 logo)
```

| Narzędzie | Funkcja | Kiedy sięgnąć zamiast innego |
|---|---|---|
| `oslllo-svg-fixer` | Zamienia obrys (`stroke`) na wypełnienie (`fill`) | Ikony z Lucide/Tabler/Feather (rysowane obrysem) przed fontem ikon lub sprite'em wymagającym wypełnień |
| `svglint` | Kontrola SVG wg reguł (`.svglintrc.js`) | Bramka jakości przed wydaniem zestawu ikon — wymagany `viewBox`, `<title>`, zakazane atrybuty |
| `svg-sprite` | Sprite SVG (symbol/stack/css/view) | Nowoczesna strona z `<svg><use href="#id">` — jeden plik zamiast N żądań HTTP |
| `fantasticon` | Font ikon WOFF2/WOFF/TTF/EOT + CSS + podgląd HTML | CMS/starsza strona bez wsparcia dla inline SVG, albo wymóg klienta „font ikon" |
| `capacitor-assets` | Ikony + ekrany startowe Android/iOS/PWA z jednego logo | Aplikacja Capacitor/Ionic albo PWA — kompletny zestaw rozmiarów jednym poleceniem |

**Kiedy NIE używać i czym zastąpić:**
- Optymalizacja/minimalizacja SVG (nie kontrola reguł, nie zmiana stroke→fill) → `svgo` (osobny
  skill) — zawsze jako **ostatni** krok łańcucha, po `svg-sprite`/przed publikacją.
- Favicon i ikony zwykłej strony WWW (nie aplikacji mobilnej) → generator faviconów dedykowany
  stronie, nie `capacitor-assets` (ten celuje w Capacitor/Ionic/PWA, nie w klasyczny `favicon.ico`).
- Aplikacja Flutter → `flutter_launcher_icons` (ekosystem Fluttera), nie `capacitor-assets`.
- Ikony już rysowane wypełnieniem (nie obrysem) → pomiń `oslllo-svg-fixer`, przejdź od razu do
  `svglint`/`svg-sprite`/`fantasticon` — uruchomienie fixera na już wypełnionych kształtach jest
  niepotrzebne (nie zaszkodzi, ale nic nie zmieni).
- Diagram/schemat SVG (nie ikona) → `svgo` do optymalizacji wystarczy, reszta tej paczki celuje
  specyficznie w **zestawy małych, powtarzalnych ikon**, nie pojedyncze ilustracje.

**Zamienniki na serwerze:** `svgo` (optymalizacja, nie kontrola/transformacja strukturalna), `potrace`
(bitmapa→wektor, zupełnie inny punkt startowy niż „mam już SVG"), `danaco-ikona`/`iconify-api`
(gotowe ikony z zestawów Iconify zamiast rysowania/generowania własnych).

## 2. Uruchamianie na serwerze Nexusa

```
svglint --version           # 4.2.1
svg-sprite --version        # 2.0.4
fantasticon --version       # (raportuje 0.0.0 — metadane pakietu bez ustawionego pola version;
                             #  nieszkodliwe, narzędzie działa poprawnie mimo mylącego numeru)
capacitor-assets --version  # 3.0.5
oslllo-svg-fixer --help     # (brak własnej flagi --version w tej wersji CLI; --help potwierdza obecność)
```

Wszystkie pięć poleceń w `PATH` przez `/danaco-nexus/danaco-programs/bin/<nazwa>` (nakładki uruchamiające interpreter
`node` z `/danaco-nexus/danaco-programs/kod/node/bin/node`, a sam pakiet/skrypt leży w projekcie, do którego należy:
`svglint` w `web/kontrola-stron/program/node_modules/.bin/`, `capacitor-assets`/`oslllo-svg-fixer`/
`fantasticon` w `grafika/ikony-eksport/program/node_modules/.bin/`, `favicons` we własnym skrypcie
`grafika/favicons/program/favicons-cli.mjs`).
Praca w pełni lokalna na plikach z katalogu roboczego zadania — bez sieci, bez GPU, czas wykonania
rzędu ułamków sekundy dla typowych zestawów kilkudziesięciu ikon (potwierdzone w przepisach niżej).
`capacitor-assets` przy pełnym trybie `--pwa`/`--android` z prawdziwym projektem może dodatkowo
skalować obrazy źródłowe do kilkunastu rozmiarów — nadal kwestia ułamków sekund dla logo 1024–2732 px.

## 3. svglint — kontrola jakości SVG wg reguł

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `svglint plik.svg...` | Lint z domyślną konfiguracją (bardzo permisywna — patrz przepis 1). |
| `-c, --config PLIK` | Własny plik reguł `.js`/`.cjs` (eksport obiektu `{ rules: {...} }`). |
| `--ci` | Format wyjścia i kod wyjścia dostosowany do potoków CI (mniej interaktywnego formatowania). |

**Składnia reguły `attr` — pułapka potwierdzona testem.** Reguła `attr` bez jawnego selektora
sprawdza **każdy** element w drzewie SVG, nie tylko korzeń `<svg>`:
```js
// BŁĘDNE — sprawdza "viewBox" na KAŻDYM elemencie (circle, path...), nie tylko na <svg>
module.exports = { rules: { attr: [{ viewBox: true }] } };
```
Wynik próby z tą (błędną) konfiguracją: `3 invalid files`, z błędem `Expected attribute 'viewBox',
didn't find it. At node <circle> (1:0)` — mylące, bo plik **ma** `viewBox` na `<svg>`, tylko reguła
sprawdziła go też na `<circle>`, gdzie z definicji nie występuje. **Poprawna składnia** wymaga klucza
specjalnego `'rule::selector'`:
```js
module.exports = {
  rules: {
    elm: { "svg > title": 1 },
    attr: [{ viewBox: true, "rule::selector": "svg" }],
  },
};
```
Wynik próby z poprawioną konfiguracją: błąd `attr` **zniknął całkowicie**, pozostał tylko oczekiwany
błąd `elm` (`Found 0 elements for 'svg > title', expected 1`) — dokładnie zgodny ze stanem testowych
plików (rzeczywiście bez `<title>`). Po dodaniu `<title>Ikona plus</title>` do pliku testowego lint
tego pliku przeszedł z kodem wyjścia **0**. Pełny wzorzec z oficjalnej dokumentacji (obejmujący też
kolejność atrybutów i białą listę) — patrz `references/svglint-i-warianty.md`.

### Przepisy przetestowane

**1. Lint z konfiguracją domyślną (brak `.svglintrc.js`).**
```bash
svglint ikony-stroke/*.svg
```
Wynik próby: **3 valid files** — domyślny zestaw reguł svglint (bez własnego configu) jest bardzo
permisywny i nie wymusza ani `viewBox`, ani `<title>`; przechodzi niemal każdy poprawny XML-SVG. Do
realnej bramki jakości **zawsze** potrzebny własny `.svglintrc.js`.

**2. Lint z regułami marki (viewBox na `<svg>` + wymagany `<title>`), kod wyjścia realny (bez maskowania przez potok).**
```bash
svglint --config .svglintrc-poprawiony.js ikony-stroke/*.svg >/dev/null 2>&1; echo $?
```
Wynik próby: **kod 1** dla trzech plików bez `<title>`, **kod 0** po dodaniu `<title>` do jednego z
nich i przetestowaniu go osobno. **Pułapka warta zapamiętania**: `svglint ... | head -40` (albo
`| tail`) **maskuje** prawdziwy kod wyjścia narzędzia kodem `head`/`tail` (zawsze `0`) — w skryptach
agenta sprawdzających bramkę CI **nigdy nie kieruj** wyjścia `svglint` przez potok bez
`${PIPESTATUS[0]}`, albo sprawdzaj `$?` w osobnym poleceniu bez potoku, dokładnie jak w tym przepisie.

## 4. oslllo-svg-fixer — obrys na wypełnienie

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-s, --source ŚCIEŻKA` | Katalog z SVG wejściowymi (wymagany). |
| `-d, --destination ŚCIEŻKA` | Katalog wyjściowy (wymagany). |
| `--strict-destination, --sd` | Rzuca błąd, gdy katalog docelowy nie istnieje (domyślnie `true`). |
| `--trace-resolution, --tr` | Rozdzielczość rastrowania pośredniego przy trasowaniu (domyślnie 600) — wyżej = dokładniej i wolniej. |
| `--show-progress, --sp` | Pasek postępu w konsoli. |

Mechanizm: narzędzie **rastruje** kształt obrysu do bitmapy pośredniej przy zadanej rozdzielczości
(`--trace-resolution`), po czym **trasuje** ją z powrotem do wektora wypełnienia (podobny mechanizm
do `potrace`, ale wyspecjalizowany pod ikony liniowe) — stąd parametr rozdzielczości wpływa na
gładkość krawędzi wynikowego kształtu.

### Przepis przetestowany

**1. Zamiana trzech ikon liniowych (strzałka, koło, plus) na wypełnienia.**
```bash
oslllo-svg-fixer -s ikony-stroke -d ikony-wypelnione
```
Wynik próby: **0,45 s** dla 3 plików. Przed: `<path d="M12 5v14M5 12h14"/>` z `stroke="currentColor"
stroke-width="2" fill="none"` na `<svg>`. Po: pojedyncza ścieżka zamknięta regułą `fill-rule="evenodd"`,
`stroke="none" fill="black"` — kształt „plusa" poprawnie zamieniony z dwóch przecinających się linii
na jedną wypełnioną figurę z otworem środkowym wyliczonym przez `evenodd`.

**Pułapka potwierdzona testem — utrata `currentColor`.** Element `<svg>` **nadal** niesie atrybut
`stroke="currentColor"` (pozostałość, bez efektu wizualnego, bo `stroke="none"` na samej ścieżce), a
nowy `fill` jest **zakodowany na sztywno jako `black`**, nie `currentColor`. Dla toru **fontu ikon**
(sekcja 5) to bez znaczenia — fantasticon i tak patrzy tylko na kształt ścieżki, nie na kolor. Dla
toru **sprite'u SVG** użytego przez `<use href="#id">` w CSS z zamiarem dziedziczenia koloru przez
`color: ...; fill: currentColor` w arkuszu stylów — **podmień `fill="black"` na `fill="currentColor"`**
ręcznie albo przez `sd 'fill="black"' 'fill="currentColor"' plik.svg` (skill `sd`) zaraz po fixerze,
inaczej ikona w sprite'cie zawsze będzie czarna niezależnie od CSS.

**2. Wpływ `--trace-resolution` na jakość i czas — test na prostej ikonie liniowej.**
```bash
oslllo-svg-fixer -s ikony-stroke -d wyniki-tr --trace-resolution 100 --show-progress false
oslllo-svg-fixer -s ikony-stroke -d wyniki-tr-wysokie --trace-resolution 2000 --show-progress false
```
Wynik próby: **1,17 s** przy rozdzielczości 100 vs **1,97 s** przy 2000 (ok. 68% wolniej) — ale plik
wynikowy **identyczny co do bajta** (546 B w obu przypadkach) dla tej prostej ikony „plus" złożonej z
dwóch prostych linii. **Wniosek uczciwy**: dla ikon o prostych, prostoliniowych kształtach domyślna/
niska rozdzielczość trasowania w zupełności wystarcza — wyższa wartość `--trace-resolution` ma
znaczenie dopiero dla ikon ze **zaokrąglonymi/krzywymi** konturami (gdzie zbyt niska rozdzielczość
rastra pośredniego prowadzi do widocznie postrzępionych/kanciastych krzywych po trasowaniu z
powrotem do wektora) — nie podnoś tego parametru odruchowo dla całego zestawu, tylko selektywnie dla
ikon z łukami, jeśli wizualna kontrola (sekcja 9) wykaże utratę gładkości.

## 5. svg-sprite — sprite SVG do jednego pliku

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `--symbol` | Tryb `<symbol>` — jeden plik z wieloma `<symbol id="...">`, użycie przez `<svg><use href="#id"></svg>`. Najczęstszy wybór dla nowoczesnej strony. |
| `--stack` | Tryb „stack" — warianty ukryte przez CSS, starsza technika bez `<use>`. |
| `--css` | Tryb sprite rastrowo-podobny z pozycjonowaniem `background-position` (CSS). |
| `--view` | Tryb z fragmentami `<view>` adresowanymi przez `#id` w URL. |
| `--symbol-dest KATALOG` | Katalog wyjściowy dla trybu symbol. |
| `--symbol-sprite NAZWA` | Nazwa pliku sprite wynikowego. |
| (wbudowane SVGO) | `svg-sprite` **optymalizuje** ścieżki przez SVGO wewnętrznie — nie trzeba osobnego kroku `svgo` przed nim, choć finalny sprite i tak warto przepuścić przez `svgo` po (redukuje jeszcze deklaracje `xmlns:xlink` zbędne w nowszych przeglądarkach). |

### Przepis przetestowany

**1. Sprite trybu symbol z trzech wypełnionych ikon.**
```bash
svg-sprite --symbol --symbol-dest sprite-wyjscie --symbol-sprite ikony.svg ikony-wypelnione/*.svg
```
Wynik próby: **0,094 s**. **Korekta względem przykładu w rejestrze programów**: plik wynikowy ląduje
**bezpośrednio pod `sprite-wyjscie/ikony.svg`**, **nie** pod zagnieżdżoną ścieżką
`sprite-wyjscie/symbol/svg/ikony.svg`, jakiej można by się spodziewać po nazwach flag — zawsze
sprawdź faktyczną lokalizację przez `find KATALOG -name "*.svg"` zamiast zakładać strukturę z nazw
opcji. Zawartość: poprawny `<svg><symbol viewBox="0 0 24 24" ... id="kolko">...</symbol>...</svg>`
— gotowe do wklejenia inline na stronie (raz, na początku `<body>`) i użycia wielokrotnego przez
`<svg class="ikona"><use href="#kolko"/></svg>` w dowolnym miejscu.

**2. Tryb `--stack` (alternatywa starszego typu, bez `<use>` między dokumentami).**
```bash
svg-sprite --stack --stack-dest sprite-stack --stack-sprite ikony-stack.svg ikony-wypelnione/*.svg
```
Wynik próby: **0,41 s**, jeden plik `sprite-stack/ikony-stack.svg`. Struktura potwierdzona podglądem:
`<style>:root>svg{display:none}:root>svg:target{display:block}</style>` na początku, potem każda
ikona jako osobny zagnieżdżony `<svg id="kolko">...</svg>` — widoczność sterowana czystym CSS
(`:target`) zamiast JavaScriptowego/atrybutowego `<use>`. Przydatne wyłącznie tam, gdzie docelowe
środowisko (stary CMS klienta, e-mail HTML) nie gwarantuje wsparcia dla `<use xlink:href="plik#id">`
między osobnymi plikami SVG.

**3. Tryb `--css` (sprite w stylu rastrowym, `background-position`).**
```bash
svg-sprite --css --css-dest sprite-css --css-sprite ikony-css.svg ikony-wypelnione/*.svg
```
Wynik próby: **0,28 s**, dwa pliki: `sprite-css/sprite.css` i `sprite-css/ikony-css-<hash>.svg`.
**Pułapka potwierdzona testem**: nazwa pliku CSS wyjściowego to zawsze `sprite.css` (nazwa podana
przez `--css-sprite` dotyczy **tylko** samego pliku SVG, nie CSS — do zmiany nazwy CSS służy osobna
flaga, sprawdź `svg-sprite --help` per wersja), a plik SVG dostaje **automatycznie dopisany skrót
skrótu (hash) zawartości** do nazwy (`ikony-css-c5c0e308.svg`) dla cache-bustingu — nie zakładaj
dokładnej nazwy pliku z wiersza poleceń, zawsze odczytaj rzeczywistą nazwę z wygenerowanego CSS.
Zawartość CSS poprawna i gotowa do użycia: `.svg-kolko { background: url("...") 0 0 no-repeat; }` +
towarzysząca klasa `.svg-kolko-dims { width: 24px; height: 24px; }` z wymiarami z oryginalnego
`viewBox` — wzorzec dla starszych systemów CMS opartych na klasycznych sprite'ach CSS.

## 6. fantasticon — font ikon z podglądem

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-o, --output KATALOG` | Katalog wyjściowy. |
| `-n, --name NAZWA` | Nazwa bazowa rodziny fontu i plików. |
| `-t, --font-types LISTA` | Formaty do wygenerowania: `eot woff2 woff ttf svg` (domyślnie `eot,woff2,woff`). |
| `-g, --asset-types LISTA` | Dodatkowe zasoby: `css scss sass html json ts` (domyślnie `css,html,json,ts`). |
| `-p, --prefix TEKST` | Prefiks klas CSS (domyślnie `icon` → `.icon-nazwa`). |
| `--selector TEKST` | Własny selektor CSS zamiast domyślnego `tag + prefix`. |
| `--tag TEKST` | Znacznik HTML bazowy (domyślnie `i`, jak w starszych frameworkach ikon typu Font Awesome). |
| `-h, --font-height N` | Wysokość fontu w jednostkach — ikony skalowane do najwyższej. |
| `-r, --round [bool]` | Zaokrąglanie precyzji ścieżek SVG. |
| `-u, --fonts-url URL` | Publiczny URL katalogu fontów (wpisywany do wygenerowanego CSS). |

### Przepis przetestowany

**1. Font ikon WOFF2 z CSS i podglądem HTML z trzech wypełnionych ikon.**
```bash
fantasticon ikony-wypelnione -o font-ikon -n ikony-marki -t woff2 -g css -g html
```
Wynik próby: **0,12 s**, trzy pliki: `ikony-marki.woff2`, `ikony-marki.css`, `ikony-marki.html`. CSS
wygenerowany poprawnie z `@font-face` (hash w query string dla cache-busting), regułą bazową
`i[class^="icon-"]:before, i[class*=" icon-"]:before` i trzema klasami mapowanymi na obszar Private
Use Area Unicode: `.icon-strzalka:before { content: "\f101"; }` itd. — standardowy, sprawdzony
wzorzec fontów ikon (Font Awesome/Glyphicons). Użycie na stronie: `<i class="icon-strzalka"></i>` z
załadowanym `ikony-marki.css`. **Uwaga o wersji**: `fantasticon --version` zwraca `0.0.0` (metadane
pakietu bez wypełnionego pola) — mylące, ale nie wpływa na działanie narzędzia; nie traktuj tego jako
sygnału awarii.

**2. Własny prefiks klas i znacznik HTML (dopasowanie do istniejącego CSS klienta).**
```bash
fantasticon ikony-wypelnione -o font-ikon-prefiks -n danaco-ikony -t woff2 -g css --prefix "dn" --tag "span"
```
Wynik próby: **0,43 s**. CSS wygenerowany z dokładnie żądanym prefiksem i znacznikiem:
`span[class^="dn-"]:before, span[class*=" dn-"]:before {...}` oraz klasy `.dn-strzalka:before`,
`.dn-plus:before`, `.dn-kolko:before` — pełna kontrola nad konwencją nazewnictwa, przydatna, gdy
projekt klienta już ma własny system prefiksów klas CSS (np. `dn-` jako skrót marki) i trzeba
uniknąć konfliktu z domyślnym `icon-`/`i`.

## 7. capacitor-assets — ikony i ekrany startowe aplikacji

### Opcje istotne w praktyce

`capacitor-assets generate [opcje]` — w tej instalacji `--help` zwraca tylko skrót (`--help`,
`--version`), pełna lista flag ujawnia się przez rzeczywiste użycie i komunikaty o błędach/ostrzeżenia
(potwierdzone testem — patrz przepis niżej). Kluczowe flagi z praktyki:

| Opcja | Działanie |
|---|---|
| `--assetPath ŚCIEŻKA` | Katalog z logo źródłowym (domyślnie `assets` albo `resources`). |
| `--iconBackgroundColor KOLOR` | Kolor tła pod ikonę (dla platform wymagających nieprzezroczystego tła, np. maskowalne ikony Android). |
| `--splashBackgroundColor KOLOR` | Kolor tła ekranu startowego. |
| `--android` / `--ios` / `--pwa` | Które platformy generować — bez flagi platformy narzędzie **nie generuje nic** (zawsze podawaj jawnie co najmniej jedną). |
| `--iconBackgroundColorDark` / `--splashBackgroundColorDark` | Warianty ciemnego motywu. |

**Wymagania strukturalne potwierdzone testem**: `--android` oczekuje istniejącego katalogu
`android/` (prawdziwy projekt Gradle wygenerowany przez Capacitor/Ionic — `npx cap add android`); bez
niego narzędzie **ostrzega i pomija** tę platformę (`[warn] Android platform not found ..., skipping`),
**nie przerywa całego polecenia**. `--pwa` oczekuje istniejącego `www/manifest.json` do zaktualizowania
w miejscu; bez niego zgłasza **błąd** `ENOENT ... www/manifest.json`.

### Przepis przetestowany

**1. Generowanie z logo 1024 px bez pełnego projektu Capacitor/PWA (przypadek najczęstszy w piaskownicy agenta).**
```bash
capacitor-assets generate --assetPath assets --iconBackgroundColor "#12112a" \
  --splashBackgroundColor "#12112a" --android --pwa
```
Wynik próby: ostrzeżenie o braku `android/` (pominięte, jak opisano wyżej) i błąd o braku
`www/manifest.json` dla PWA. **Odkrycie kluczowe dla uczciwej dokumentacji**: mimo zgłoszonego błędu
PWA, narzędzie **i tak zapisało** katalog `./icons/` z **siedmioma** plikami WebP w standardowych
rozmiarach PWA: `icon-48.webp` … `icon-512.webp` (48/72/96/128/192/256/512 px) — błąd dotyczy
wyłącznie kroku **wpisania odnośników do `manifest.json`**, nie generowania samych obrazów. Kontrola
koloru tła: `magick identify -format "%[pixel:p{5,5}]" icons/icon-192.webp` → `srgb(18,17,42)`,
dokładnie `#12112a` przeliczone na RGB dziesiętne (18/17/42) — potwierdzone, że
`--iconBackgroundColor` faktycznie zadziałał, mimo że polecenie zakończyło się komunikatem błędu.

**Wniosek praktyczny dla agenta**: **nie traktuj niezerowego/błędnego komunikatu `capacitor-assets`
jako całkowitej porażki** — zawsze sprawdź `find . -newer <znacznik-czasu-sprzed-wywołania> -type d`
albo po prostu `ls icons/` po wywołaniu; realne pliki graficzne (to, co faktycznie interesuje klienta)
często i tak powstają.

**2. Przebieg w pełni bezbłędny z minimalnym prawdziwym szkieletem Android (`android/app/src/main/res/`).**
```bash
mkdir -p android/app/src/main/res
capacitor-assets generate --assetPath assets --iconBackgroundColor "#12112a" \
  --splashBackgroundColor "#12112a" --android
```
Wynik próby: **1,27 s**, **43 wygenerowane pliki, 528,1 KB łącznie**, zero ostrzeżeń/błędów. Komplet:
ikony `ic_launcher`/`ic_launcher_round`/`ic_launcher_foreground` w każdej gęstości ekranu
(`mipmap-ldpi` … `mipmap-xxxhdpi`), adaptacyjne ikony Android 8+ (`mipmap-anydpi-v26/ic_launcher.xml`
+ `ic_launcher_round.xml`), oraz **12 wariantów ekranu startowego** (pion/poziom × 6 gęstości,
`drawable-land-*`/`drawable-port-*`). Wystarczyło, żeby katalog `android/app/src/main/res/` **istniał
pusty** — `capacitor-assets` sam tworzy pełną strukturę podkatalogów gęstości wewnątrz niego. To
**jedyny** warunek konieczny do pełnego sukcesu (nie trzeba prawdziwego projektu Gradle z
`AndroidManifest.xml` do samego wygenerowania plików graficznych — manifest potrzebny dopiero do
faktycznego zbudowania aplikacji, poza zakresem tego narzędzia).

**3. Przebieg w pełni bezbłędny dla PWA z prawdziwym `www/manifest.json` do zaktualizowania.**
```bash
mkdir -p www
echo '{"name":"Nazwa Aplikacji","short_name":"Nazwa","icons":[]}' > www/manifest.json
capacitor-assets generate --assetPath assets --iconBackgroundColor "#12112a" --pwa
```
Wynik próby: **0,77 s**, **7 ikon WebP** (48–512 px) w `icons/`, **27,91 KB** łącznie. Kluczowa różnica
względem przepisu 1: `www/manifest.json` został **zaktualizowany w miejscu** — pole `icons` wypełnione
siedmioma poprawnymi wpisami (`src: "../icons/icon-N.webp"`, `sizes`, `type: "image/png"` mimo
rozszerzenia `.webp` pliku — **niespójność warta odnotowania**: pole `type` w manifeście nie zgadza
się z rzeczywistym formatem pliku, przeglądarki nowoczesne i tak poprawnie wykrywają WebP z
zawartości, ale przy ścisłej walidacji manifestu PWA to potencjalny błąd do ręcznej korekty
`"type": "image/webp"`), `purpose: "any maskable"` (ikony maskowalne, zgodne ze specyfikacją PWA).
**Wniosek**: wystarczy **dowolny, choćby minimalny, poprawny JSON** pod `www/manifest.json` (nawet
`{}` powinno teoretycznie zadziałać, choć nietestowane w tej dokładnej formie) — narzędzie dopisuje
brakujące pola `icons`, nie wymaga pełnego, gotowego manifestu od początku.

Do **pełnego, bezbłędnego** przebiegu w prawdziwym projekcie klienta: dostarcz minimalny szkielet
katalogów przed wywołaniem (`android/app/src/main/res/` dla Androida, `www/manifest.json` z
poprawnym JSON dla PWA) — jak pokazują przepisy 2–3, próg wejścia jest niski, dużo niższy niż pełny
projekt Capacitor/Ionic.

## 8. Jakość studyjna, wydajność, limity, pułapki — zbiorczo

- **Kolejność w łańcuchu ma znaczenie**: `oslllo-svg-fixer` (jeśli ikony rysowane obrysem) → kontrola
  `svglint` → dopiero potem `svg-sprite`/`fantasticon`. Odwrócenie kolejności (lint przed fixerem)
  sprawdzi niewłaściwą wersję plików (przed transformacją).
- **Wydajność**: wszystkie pięć narzędzi to operacje rzędu **dziesiątek do kilkuset milisekund** dla
  typowych zestawów kilku–kilkudziesięciu ikon — bez potrzeby `nice`/`timeout` nawet dla całego
  zestawu ikon marki (setki plików nadal mieszczą się w pojedyncze sekundy).
- **Pułapka `svglint` + potok** (sekcja 3, przepis 2): `| head`/`| tail` maskuje kod wyjścia — częsty,
  cichy błąd w skryptach CI, gdzie bramka jakości „zawsze przechodzi", bo nikt nie sprawdza prawdziwego
  kodu narzędzia.
- **Pułapka reguły `attr` w `svglint`** (sekcja 3): brak `'rule::selector'` sprawdza atrybut na
  wszystkich elementach, nie tylko na wskazanym — mylące komunikaty błędów wskazujące zły węzeł.
- **Pułapka `currentColor` po `oslllo-svg-fixer`** (sekcja 4): kolor zapisywany na sztywno jako
  `black` — krytyczne dla sprite'u/inline SVG z dziedziczeniem koloru przez CSS, bez znaczenia dla
  fontu ikon.
- **Pułapka lokalizacji wyniku `svg-sprite`** (sekcja 5): nie zakładaj zagnieżdżonej struktury
  katalogów z nazw flag — zawsze zweryfikuj `find`.
- **Pułapka komunikatów błędów `capacitor-assets`** (sekcja 7): błąd nie zawsze oznacza brak wyniku —
  zawsze sprawdź faktyczną zawartość katalogów wyjściowych.
- **Poziom studyjny**: dla ikon marki Nexusa zawsze uruchom `svglint` z regułami wymagającymi
  `<title>` (dostępność — czytniki ekranu) i spójnego `viewBox` **przed** wysłaniem zestawu do
  klienta albo scaleniem z resztą systemu ikon; dla `capacitor-assets` zawsze zweryfikuj wizualnie
  przynajmniej jeden wygenerowany rozmiar (`magick identify`/podgląd) zamiast ufać samemu brakowi
  komunikatu błędu.

## 9. Łączenie z innymi programami i weryfikacja wyniku

**Pełny łańcuch ikon marki do wielu formatów**: eksport SVG z Figmy/Inkscape → `svgo` (wstępna
optymalizacja) → `oslllo-svg-fixer` (jeśli obrys) → `svglint --config reguly-marki.js` (bramka
jakości, kod wyjścia jako warunek dalszego kroku) → równolegle: `svg-sprite --symbol` (nowoczesna
strona) i/lub `fantasticon` (CMS/starsza strona) → finalny `svgo` na wyniku `svg-sprite` (dodatkowa
kompresja sprite'u).

**Łańcuch aplikacji mobilnej/PWA**: logo marki 1024 px (`magick`/eksport z Illustratora) →
`capacitor-assets generate --android --ios --pwa` (w realnym projekcie Capacitor z istniejącym
`android/`/`ios/`/`www/manifest.json`) → weryfikacja wizualna wygenerowanych ikon w kilku rozmiarach.

**Weryfikacja wyniku**:
- `svglint --config reguly.js *.svg; echo $?` (bez potoku!) — bramka automatyczna kod 0/1.
- Podgląd wizualny dowolnego SVG/sprite'u: `rsvg-convert plik.svg -o podglad.png` albo `resvg`.
- Sprite SVG: otwórz w headless Chrome ze stroną testową używającą `<use href="#id">`, zrzut ekranu
  do potwierdzenia poprawnego renderowania wszystkich symboli.
- Font ikon: otwórz wygenerowany `ikony-marki.html` (podgląd fantasticon) w headless Chrome,
  zrzut ekranu — szybkie potwierdzenie, że wszystkie glify renderują się jako zamierzone kształty,
  nie kwadraciki „brak glifu".
- `capacitor-assets`: `magick identify -format "%wx%h %[pixel:p{5,5}]" plik.webp` na próbce
  wygenerowanych rozmiarów — potwierdza wymiar i kolor tła zgodnie z parametrami wywołania.

## 10. Licencja

Wszystkie pięć narzędzi (`oslllo-svg-fixer`, `svglint`, `svg-sprite`, `fantasticon`,
`capacitor-assets`) — licencja **MIT**, wolne do użytku komercyjnego bez ograniczeń. Brak modeli AI,
brak wymaganych kluczy API, praca w pełni offline na plikach lokalnych.
