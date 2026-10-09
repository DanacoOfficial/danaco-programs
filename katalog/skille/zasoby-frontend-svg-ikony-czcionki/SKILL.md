---
name: zasoby-frontend-svg-ikony-czcionki
description: Paczka trzech narzędzi Node do przygotowania zasobów graficznych strony/aplikacji web — svgr (pliki SVG jako komponenty React/TypeScript), pwa-asset-generator (pełny komplet ikon PWA, favicon i ekranów startowych iOS z jednego źródła) i glyphhanger (wykrycie znaków faktycznie użytych na stronie i obcięcie kroju do podzbioru WOFF2). Sięgaj po ten skill, gdy pada „zamień te ikony SVG na komponenty React", „wygeneruj komplet ikon aplikacji PWA/favicon", „zrób ekrany startowe pod iPhone'a", „obetnij czcionkę do tylko używanych znaków" — czyli ostatni etap przygotowania zasobów graficznych/typograficznych przed wdrożeniem frontendu.
license: Trzy niezależne licencje open source — szczegóły przy każdym programie w sekcji 5. Wszystkie MIT, użycie komercyjne bez ograniczeń.
---

# Zasoby frontendu: svgr, pwa-asset-generator, glyphhanger

## 0. Dlaczego te trzy programy razem

Wszystkie trzy przygotowują **zasoby statyczne** dla frontendu webowego z jednego źródła do wielu plików
wynikowych: `svgr` zamienia surowe pliki SVG na gotowe komponenty kodu (React/TypeScript), `pwa-asset-
generator` z jednego logo generuje **cały komplet** ikon i ekranów startowych wymaganych przez
specyfikacje PWA i Apple Human Interface Guidelines, `glyphhanger` analizuje realnie użyte znaki na
stronie i tnie krój pisma do niezbędnego minimum. Różne wejścia (SVG, obraz źródłowy logo, żywa strona
HTML) i wyjścia (kod TSX, obrazy PNG/JPG, plik WOFF2), ale wspólny motyw: **automatyzacja żmudnego,
powtarzalnego przygotowania zasobów**, które ręcznie zajęłoby godziny (dziesiątki rozmiarów ikon,
dziesiątki wariantów ekranu startowego na różne iPhone'y).

## 0a. Decyzje jakościowe — pomiary 02.10.2026

### Ikony PWA: margines a strefa bezpieczna ikony maskowalnej
`pwa-asset-generator` domyślnie daje `--padding "10%"` i **deklaruje ikony jako maskowalne**
(`--maskable true`: w manifeście ten sam plik jako `purpose: any` i `purpose: maskable`). Android
przycina ikonę maskowalną do koła o promieniu 40% boku. Logo kwadratowe (pełne tło + napis), 512 px:

| `--padding` | Udział logo poza kołem r = 40% (zostanie obcięty) |
|---|---|
| `10%` (domyślnie) | **25,5%** — narożniki i brzegi napisu znikną na Androidzie |
| `20%` | 0,9% — praktycznie bezpiecznie |

Reguła: ikona maskowalna = `--padding "20%"` (treść w środkowych 60–80%) z pełnym tłem
`--background "#KOLOR"`; ikona `any` może mieć mniejszy margines — wtedy generuj dwa komplety albo
`--maskable false` dla wariantu bez marginesu. Kontrola (python-kolor/PIL): odsetek pikseli logo poza
kołem r = 0,4·szer. ≤ 1%.

Pułapki sprawdzone przy tej próbie:
- `--manifest PLIK` musi wskazywać **istniejący** plik — inaczej obrazy powstają, ale program kończy
  się błędem (kod 1) w `addIconsToManifest`. Utwórz wcześniej `{"name":"…","icons":[]}`.
- Ścieżki w `manifest.json` są takie, jak katalog wyjściowy w wywołaniu (`out_20/manifest-icon-…`) —
  ustaw `--path`/`--path-override` na ścieżkę publiczną strony.

### Kroje: podzbiór dokładny czy zakres językowy
Figtree[wght] (OFL), strona z polskim nagłówkiem i akapitem (35 różnych znaków):

| Wariant WOFF2 | Rozmiar | Kiedy |
|---|---|---|
| dokładny podzbiór z `glyphhanger --subset` | **6,5 KB** | tekst stały (logo, landing z zamkniętą treścią, nagłówki) |
| zakres łacina + PL (`pyftsubset --unicodes=U+0000-00FF,U+0104-0107,…`) | 19,8 KB | treść zmienna (CMS, formularze, wyszukiwarka) |
| pełny | 26,1 KB | wiele języków |

Dokładny podzbiór przy treści zmiennej = brakujące litery w nowych tekstach (przeglądarka podstawi inny
krój — widoczna „łata”). Dla treści zmiennej bierz zakres językowy; zysk 3× z dokładnego podzbioru
opłaca się tylko przy treści, której nikt nie zmieni. `glyphhanger` na kroju statycznym i zmiennym:
1,8 s; jedno z wywołań na kroju zmiennym zawisło (przerwane po 120 s, powtórka 1,8 s) — zawsze
`timeout 60` i ponów. Ten sam podzbiór bez przeglądarki: `pyftsubset … --unicodes="$(glyphhanger
strona.html)"` (0,1 s).

### svgr: dostępność ikony
SVGO w `svgr` **usuwa `<title>`** z pliku źródłowego (sprawdzone: wynik ma `viewBox` i `width="1em"`,
tytułu brak). Ikona niosąca znaczenie (przycisk bez tekstu) potrzebuje nazwy dostępnej:
`svgr --typescript --icon --title-prop …` dodaje propsy `title`/`titleId` i `aria-labelledby`;
ikona dekoracyjna — przekaż `aria-hidden="true"` w propsach. `viewBox` zostaje (skalowanie przez `1em` działa).

## 1. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
svgr --version                    # svgr 8.x
pwa-asset-generator --help | head -3
glyphhanger --version
```

Wszystkie trzy: `/danaco-nexus/danaco-programs/bin/<nazwa>` (Node, owijka ustawia `CHROME_PATH`/
`PLAYWRIGHT_BROWSERS_PATH` albo `PUPPETEER_EXECUTABLE_PATH` na Chrome zainstalowany na serwerze —
`pwa-asset-generator` i `glyphhanger` **uruchamiają headless Chromium** wewnętrznie (przez puppeteer), w
przeciwieństwie do `svgr`, który jest czystą transformacją tekstu bez przeglądarki. Praca bezokienna
(Chromium w trybie headless), wyłącznie CPU, bez potrzeby `xvfb-run` (headless Chromium nie potrzebuje
ekranu X). `svgr` i `glyphhanger` nie łączą się z siecią przy pracy na **lokalnych** plikach;
`pwa-asset-generator` też pracuje lokalnie, jeśli źródłem jest plik na dysku (przyjmuje też URL jako
źródło — wtedy potrzebuje sieci przez pośrednika `127.0.0.1:3128`); `glyphhanger` może też crawlować
**zdalny** adres URL zamiast lokalnego pliku (`glyphhanger https://...`) — wtedy analogicznie potrzebuje
sieci przez pośrednika.

**Warunki pracy agenta:** katalog roboczy zadania to jedyne miejsce zapisu; `/danaco-nexus/danaco-programs`, `/usr`,
`/etc` tylko do odczytu; limity `run_program` (600 s domyślnie — **istotne** dla `pwa-asset-generator` przy
generowaniu pełnego kompletu ekranów startowych, patrz sekcja 3 i pułapka w sekcji 4; 40 plików wyniku —
pełny komplet ikon+splash to **kilkadziesiąt** plików, blisko limitu, rozważ `jako_zip`; 1,5 GB — bez
znaczenia, pojedyncze obrazy).

## 2. svgr — SVG jako komponenty React/TypeScript

### Do czego i kiedy

`svgr` zamienia plik(i) `.svg` na gotowe komponenty React — z automatycznym oczyszczeniem przez SVGO,
opcjonalnym podmienieniem sztywnych kolorów na `currentColor` (ikony dziedziczące kolor z CSS rodzica),
generowaniem TypeScript i pliku `index.ts` zbiorczo eksportującego wszystkie ikony z katalogu.

**Kiedy NIE używać:** statyczne osadzenie SVG na stronie bez frameworka komponentowego → zwykły `<img
src>`/inline SVG w HTML wystarczy, `svgr` ma sens tylko w projekcie React/podobnym; optymalizacja samego
SVG bez zamiany na kod → `svgo` samodzielnie (które `svgr` i tak wywołuje wewnętrznie, chyba że
`--no-svgo`).

### Przepisy (przetestowane)

**1. Pojedyncza ikona z podmianą koloru na `currentColor`**
```
svgr --typescript --icon --replace-attr-values "#000000=currentColor" -d wyjscie ikona.svg
```
Wynik próby: `ikona.svg -> wyjscie/Ikona.tsx` — komponent gotowy do importu, `stroke="#000"` w źródle
podmienione na dziedziczony kolor, `width`/`height` ustawione na `"1em"` (flaga `--icon` bez wartości =
domyślnie `1em`), typy `SVGProps<SVGSVGElement>` z automatycznym `{...props}` do przekazania dalszych
atrybutów (np. `className`).

**2. Cały katalog ikon z automatycznym indeksem**
```
svgr --typescript -d wyjscie_katalog ikony/
```
Wynik próby: dwa pliki źródłowe (`strzalka.svg`, `zegar.svg`) → `Strzalka.tsx`, `Zegar.tsx` **oraz**
`index.ts` z automatycznym `export { default as Strzalka } from "./Strzalka";` dla każdego — jeden import
zbiorczy (`import { Strzalka, Zegar } from "./wyjscie_katalog"`) zamiast osobnej ścieżki do każdej ikony.

**3. Konwencja nazewnictwa plików (kebab-case zamiast PascalCase)**
```
svgr --typescript --filename-case kebab --icon 1em -d wyjscie_kebab ikony/
```
Wynik próby: pliki `strzalka.tsx`/`zegar.tsx` (małe litery) zamiast domyślnego `Strzalka.tsx`/`Zegar.tsx` —
dopasowanie do konwencji nazewnictwa plików projektu (nazwa **eksportowanego komponentu** w środku pliku
pozostaje w PascalCase niezależnie od nazwy pliku, zgodnie z konwencją React).

**4. Stały rozmiar liczbowy zamiast `1em` i memoizacja komponentu**
```
svgr --typescript --icon 32 --memo -d wyjscie_memo ikona.svg
```
Wynik próby: `width={32} height={32}` (wartość liczbowa zamiast łańcucha `"1em"` — `svgr` sam dobiera
poprawny typ JSX), oraz dodatkowy `import { memo } from "react"` z `const Memo = memo(SvgIkona); export
default Memo;` — komponent opakowany w `React.memo`, przydatne dla ikon renderowanych wielokrotnie w
listach (np. tabela z wieloma wierszami, każdy z tą samą ikoną statusu), gdzie ponowne renderowanie
identycznych propsów nie powinno przerysowywać SVG.

## 3. pwa-asset-generator — komplet ikon PWA i ekranów startowych

### Do czego i kiedy

Z **jednego** pliku źródłowego (SVG, PNG albo nawet URL) generuje **cały wymagany komplet**: ikony
`manifest.json` (w tym warianty maskable dla Androida), `apple-touch-icon`, favicon, kafelki Windows
(mstile), i — najbardziej pracochłonne ręcznie — **ekrany startowe iOS** w wymiarach dla każdego modelu
iPhone'a/iPada osobno, jasne i ciemne, portret i landscape. Umie od razu dopisać wygenerowane ścieżki do
istniejącego `manifest.json` i `index.html`.

**Kiedy NIE używać:** pojedyncza ikona faviconu bez pełnego kompletu PWA → wystarczy `magick logo.png
-resize 32x32 favicon.png`, pełny aparat `pwa-asset-generator` (headless Chromium, dziesiątki wariantów) to
nadmiar dla tak wąskiego zadania; źródło **już** jest zestawem gotowych, ręcznie zaprojektowanych ikon w
różnych rozmiarach (np. dostarczonych przez dział brandingu klienta) → nie przepuszczaj ich przez
generator na nowo, tylko dopisz istniejące pliki bezpośrednio do `manifest.json`, inaczej stracisz ręcznie
dopracowane detale (np. inny dobór kadru dla bardzo małych rozmiarów).

### Pełny wykaz generowanych rozmiarów (potwierdzony wynikami prób)

| Kategoria | Rozmiary/warianty |
|---|---|
| Ikony manifest (Android/ogólne) | 192×192, 512×512 (oba też jako `maskable`) |
| Apple touch icon | 180×180 |
| Favicon | 196×196 (plus dodatkowe przy `--favicon`, wielorozmiarowe `.ico` nie generowane — tylko PNG) |
| Windows tile (`--mstile`) | zestaw kafli wg specyfikacji Microsoft (nie testowany w tej serii, potwierdzony `--help`) |
| Ekrany startowe iOS | pełna macierz modeli iPhone/iPad (potwierdzone testem: warianty 1242×2208, 750×1334, 640×1136 i więcej), portret **i** landscape, jasne **i** ciemne (`--dark-mode`) — łącznie kilkadziesiąt plików przy pełnym zakresie |

### Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-c, --icon-only` | tylko ikony (manifest + apple-touch), bez ekranów startowych |
| `-h, --splash-only` | tylko ekrany startowe iOS |
| `-l, --landscape-only`, `-r, --portrait-only` | ogranicz orientację ekranów startowych |
| `-d, --dark-mode` | dodatkowe warianty ciemne z media query `prefers-color-scheme: dark` |
| `-f, --favicon`, `-w, --mstile` | dodatkowe formaty (favicon, kafelek Windows) |
| `-m, --manifest ŚCIEŻKA`, `-i, --index ŚCIEŻKA` | dopisz wygenerowane wpisy do istniejących plików |
| `-b, --background`, `-p, --padding` | tło i margines wokół loga (gdy źródło nie wypełnia całego kwadratu) |
| `-t, --type png\|jpg`, `-q, --quality N` | format i jakość |
| `-e, --maskable` | oznacz ikony jako maskable w manifest (domyślnie włączone) |
| `-n, --no-sandbox` | wyłącz piaskownicę Chromium (patrz sekcja 4 — nie jest jedynym lekarstwem na niestabilność) |

### Przepisy (przetestowane)

**1. Tylko ikony z favicon i wpisem do manifest/index**
```
env -u DISPLAY pwa-asset-generator logo.png pwa_ikony --icon-only --favicon -m manifest.json -i index.html -n
```
Wynik próby: **62 s** (przy obciążonym serwerze — patrz sekcja 4), cztery pliki (`manifest-icon-192`,
`manifest-icon-512`, `apple-icon-180`, `favicon-196`), `manifest.json` wzbogacony o tablicę `icons` z
poprawnymi `src`/`sizes`/`type`/`purpose`, `index.html` z dopisanym `<link rel="apple-touch-icon" ...>`.

**2. Pełny komplet (ikony + ekrany startowe) jednym poleceniem, serwer nieobciążony**
```
env -u DISPLAY pwa-asset-generator logo.png pwa_pelny -n
```
Wynik próby: **4,7 s**, **49 plików** — pełny zestaw ikon manifest + apple-touch + favicon + mstile oraz
komplet ekranów startowych iOS (portret/landscape, wszystkie obsługiwane modele urządzeń Apple) bez
żadnych dodatkowych flag ograniczających zakres. Domyślne wywołanie bez `--icon-only`/`--splash-only`
generuje **wszystko naraz**.

**3. Tylko ekrany startowe, tryb ciemny, tylko portret**
```
env -u DISPLAY pwa-asset-generator logo.png pwa_splash --splash-only --portrait-only --dark-mode --background "#0B0D14" -n
```
Struktura potwierdzona (flagi zawężające zakres do jednego typu zasobu); `--background` wypełnia tło
wokół loga kolorem marki, gdy źródłowy obraz nie jest pełnym kwadratem bez marginesu.

## 4. Pułapka potwierdzona testem: `Page.captureScreenshot timed out` — i jej rozwiązanie

**Obserwacja z realnych prób w tej sesji:** trzy kolejne wywołania `pwa-asset-generator` (wszystkie z `-n`,
identyczne flagi, `DISPLAY` odziedziczone ze środowiska powłoki jako `:99`) — **zakończyły się błędem**:
```
ProtocolError: Page.captureScreenshot timed out. Increase the 'protocolTimeout' setting...
```
**Przyczyna potwierdzona przez zespół obsługujący serwer (nie tylko domysł z testu):** serwer ma
**współdzielony, systemowy wirtualny ekran X `:99`** (uruchomiony jako usługa, niezależny od
`xvfb-run -a` uruchamianego doraźnie per zadanie) — zmienna `DISPLAY=:99` jest domyślnie obecna w
środowisku powłoki. Ten wspólny ekran bywa zawieszony pod obciążeniem wielu równoległych autorów, a
narzędzia oparte na puppeteer/Chromium, które **nie wymuszają jawnie trybu headless niezależnego od X**,
mogą wtedy próbować z nim się skomunikować i zawiesić się na etapie renderowania/zrzutu ekranu zamiast
zgłosić czytelny błąd. **Rozwiązanie potwierdzone testem — uruchamiaj narzędzia oparte na headless
Chromium bez zmiennej `DISPLAY`:**
```
env -u DISPLAY pwa-asset-generator logo.png wyjscie --icon-only -n
env -u DISPLAY glyphhanger ./strona.html
```
Wynik próby: oba polecenia z `env -u DISPLAY` zakończyły się **w 1,7–2,2 s**, bez żadnego błędu protokołu —
wyraźnie szybciej i pewniej niż warianty z odziedziczonym `DISPLAY=:99`. **Stosuj `env -u DISPLAY` jako
standardową praktykę przy KAŻDYM wywołaniu narzędzia opartego na headless Chromium/puppeteer/Playwright na
tym serwerze** (dotyczy też `glyphhanger`, `pwa-asset-generator`, a z innych skilli tej partii —
`designlang`, `photopea`, `tone-render`, `anim-klatki`, `html-validate`, `lhci`, `shot-scraper`) — nie
czekaj, aż coś się zawiesi, dodawaj ten prefiks od razu. Jeśli mimo to pojawi się podobny błąd, dopiero
wtedy rozważ rywalizację o zasoby CPU/pamięć z innymi równoległymi zadaniami na współdzielonym serwerze i
prostą ponowną próbę po krótkiej przerwie.

## 5. glyphhanger — znaki użyte na stronie i obcięcie kroju

### Do czego i kiedy

`glyphhanger` otwiera stronę (lokalny plik HTML albo URL) w headless Chrome, zbiera **faktycznie użyte**
punkty kodowe Unicode per rodzina fontu, i opcjonalnie **automatycznie tnie** plik czcionki (`.ttf`/`.otf`)
do tego podzbioru przez `pyftsubset` (fonttools) — wynik to znacznie mniejszy plik WOFF2 zawierający tylko
znaki realnie potrzebne tej konkretnej stronie, z gotowym blokiem CSS `@font-face`/`unicode-range`.

**Kiedy NIE używać:** krój ma być używany na **wielu, nieprzewidywalnych** podstronach z bardzo różną
treścią (blog z dowolnymi wpisami użytkowników) → podzbiór dopasowany do jednej próbki treści (np. tylko
strony głównej) będzie brakował znaków na innych podstronach; w takim wypadku albo generuj podzbiór z
próbki obejmującej reprezentatywny przekrój całej treści, albo zostaw pełny krój (ewentualnie tylko z
`pyftsubset` ograniczonym do zakresu Latin Extended-A dla polskiego, bez analizy per-strona); statyczna
analiza samego kodu źródłowego szablonu bez faktycznego renderowania strony → `glyphhanger` **renderuje**
stronę w przeglądarce (wykrywa też tekst wstawiony przez CSS `content:`/JavaScript przy pierwszym
załadowaniu), co jest zaletą względem prostego `grep` po plikach źródłowych, ale wymaga uruchomienia
Chromium (koszt czasowy, sekcja 6).

### Przepisy (przetestowane)

**1. Analiza lokalnego pliku HTML z polskimi znakami**
```
env -u DISPLAY glyphhanger ./strona.html
```
Wynik próby: `U+20,U+44,U+4E,U+50,U+61,U+63-65,U+67,U+69-6B,U+6E-70,U+72-75,U+78-7A,U+D3,U+F3,U+104-
107,U+118,U+119,U+141-144,U+15A,U+15B,U+179-17C,U+2014` — zwarty zapis zakresów Unicode (format
`unicode-range` gotowy do CSS), poprawnie obejmujący polskie znaki diakrytyczne (`Ą Ć Ę Ł Ń Ó Ś Ź Ż` i
odpowiedniki małe) użyte w treści testowej.

**2. Odczyt w postaci czytelnych znaków zamiast kodów + dodatkowe znaki wymagane**
```
env -u DISPLAY glyphhanger ./strona.html --whitelist=XYZ123 --string
```
Wynik próby: ` 123DNPXYZacdegijknoprstuxyzÓóĄąĆćĘęŁłŃńŚśŹźŻż—` — ta sama treść co przepis 1, ale w postaci
realnych znaków (`--string`) z dodatkowymi wymuszonymi znakami z `--whitelist` (przydatne, gdy strona ma
dynamicznie wstawianą treść nieobecną w statycznym HTML w chwili analizy — np. cyfry z licznika, znaki
z pola formularza).

**3. Wynik JSON per rodzina fontu**
```
env -u DISPLAY glyphhanger ./strona.html --json
```
Wynik próby: `{ "*": "U+20,...", "Times New Roman": "U+20,..." }` — słownik z osobnym zakresem per
`font-family` wykryta na stronie (tu tylko domyślna, bo test nie deklarował własnego fontu w CSS);
przydatne przy stronie z wieloma krojami, gdzie każdy ma być obcięty osobno do własnego zakresu znaków.

**4. Automatyczne obcięcie prawdziwego kroju do WOFF2 (pyftsubset)**
```
env -u DISPLAY glyphhanger ./strona.html --subset=./zrodlo.ttf --formats=woff2
```
Wynik próby: `Subsetting zrodlo.ttf to zrodlo-subset.woff2 (was 759.72 kB, now 6.78 kB)` —
**redukcja o 99,1%** (DejaVu Sans, krój ogólnego przeznaczenia z tysiącami glifów, obcięty do
kilkudziesięciu znaków realnie użytych na testowej stronie). Ostrzeżenie `WARNING: FFTM NOT subset;
don't know how to subset; dropped` jest nieszkodliwe — dotyczy tabeli czcionki bez wpływu na renderowanie
tekstu (metadane twórcy kroju w formacie FontLab), `pyftsubset` świadomie ją pomija.

**Crawlowanie wielu podstron naraz (`--spider`, dokumentowane, nie przetestowane w tej sesji):**
```
glyphhanger https://przyklad.pl --spider --spider-limit=20
```
`--spider` (potwierdzone treścią `--help`) zbiera lokalne adresy URL ze strony głównej i odwiedza je
kolejno (do `--spider-limit`, domyślnie 10), sumując użyte znaki ze wszystkich odwiedzonych podstron w
jeden wspólny wynik — dobra podstawa do podzbioru kroju obejmującego reprezentatywny przekrój całej
witryny zamiast pojedynczej strony (patrz pułapka „kiedy nie używać" wyżej). Wymaga adresu **publicznego**
albo dostępnego przez pośrednika sieciowego agenta — nie przetestowano w tej sesji (brak publicznie
dostępnej witryny testowej pod ręką), ale mechanizm jest udokumentowany wprost w `--help` narzędzia i
spójny z resztą jego działania na pojedynczym URL.

## 6. Jakość studyjna, wydajność, limity, pułapki (całej paczki)

- **`pwa-asset-generator` na obciążonym serwerze może zająć minuty zamiast sekund** (sekcja 4) — nie
  ustawiaj krótkiego `timeout` w skrypcie agenta bez zapasu; pełny komplet 49 plików w spokojnych
  warunkach to 4,7 s, ale przy rywalizacji o zasoby czas rośnie nieliniowo i może przekroczyć nawet minutę.
- **Limit 40 plików wyniku `run_program`** — pełny komplet PWA (przepis 2, 49 plików) **przekracza** ten
  limit; użyj `--icon-only` (mniej plików) albo `jako_zip` dla pełnego kompletu.
- **`glyphhanger --subset` wymaga fonttools/`pyftsubset` w PATH** — obecne na serwerze (patrz skill
  `python-druk`/`fonttools` gdzie indziej), ostrzeżenia o niepodzielnych tabelach (FFTM i podobne) są
  normalne i nieszkodliwe.
- **`svgr` nie wie nic o semantyce ikony** — `--replace-attr-values` to podmiana **tekstowa** wartości
  atrybutu, nie analiza SVG; upewnij się, że źródłowy SVG faktycznie używa dokładnie tej wartości koloru
  (`#000000` a nie `#000` czy `black`), inaczej podmiana po cichu nic nie zmieni.
- **`glyphhanger` na stronie z treścią wstawianą dynamicznie przez JavaScript** (np. dane z API po
  załadowaniu) może nie wykryć znaków pojawiających się dopiero po interakcji — `--spider`/`--timeout`
  pomagają przy stronach z opóźnionym ładowaniem, ale świadomie rozważ `--whitelist` dla treści
  generowanej w sposób nieprzewidywalny dla prostego przejścia strony.
- **Wydajność w spokojnych warunkach:** `svgr` (transformacja tekstowa, bez przeglądarki) — poniżej 1 s
  nawet dla katalogu kilkunastu ikon; `glyphhanger` na pojedynczym lokalnym pliku HTML — kilka sekund
  (start headless Chrome dominuje czas); `pwa-asset-generator` pełny komplet — patrz przepis 2.

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Pełny potok ikon marki:** logo źródłowe (SVG z `inkscape`/`figma`) → `pwa-asset-generator` (komplet
  PWA) → `svgo`/`oxipng`/`caesiumclt` jako dodatkowy krok dociśnięcia rozmiaru wygenerowanych PNG, jeśli
  potrzebne.
  - **Ikony jako komponenty:** SVG źródłowe → `svgr` (komponenty TSX) do wpięcia bezpośrednio w kod
  frontendu Danaco Console/strony klienta.
- **Krój webowy zoptymalizowany pod konkretną treść:** `glyphhanger` (przepis 4) → gotowy plik `.woff2`
  wpięty przez `@font-face` z `unicode-range` z przepisu 1/3 — przeglądarka pobierze podzbiór tylko dla
  znaków faktycznie potrzebnych na danej podstronie, jeśli strona ma wiele podzbiorów per-page.
- **Weryfikacja wyniku:** `identify plik.png` (wymiary zgodne ze specyfikacją PWA/Apple — np. 192×192,
  512×512 dla manifest, 180×180 dla apple-touch-icon), walidacja `manifest.json` przez `jsonschema`/ręczny
  przegląd pól wymaganych przez specyfikację Web App Manifest, otwarcie wygenerowanego `.woff2` w
  `fonttools`/`ttx` (konwersja do XML) do potwierdzenia, że podzbiór faktycznie zawiera oczekiwane glify.
- **Test end-to-end ikon PWA:** `lighthouse`/`lhci` (skill osobny) ma wbudowany audyt „Installable"/
  „PWA Optimized", sprawdzający m.in. obecność wymaganych rozmiarów ikon w manifest — dobra automatyczna
  bramka po wygenerowaniu kompletu tym skillem.

## 8. Licencje

- **svgr**: projekt open source (gregberge/svgr), licencja **MIT** — użycie komercyjne bez ograniczeń.
- **pwa-asset-generator**: projekt open source (onderceylan/pwa-asset-generator), licencja **MIT**.
- **glyphhanger**: projekt open source (filamentgroup/glyphhanger), licencja **MIT**. Wewnętrznie
  wykorzystuje `fonttools`/`pyftsubset` (licencja MIT) do właściwego cięcia plików czcionek.

Żaden z trzech programów nie zawiera modeli AI ani danych z osobną licencją — czyste narzędzia
programistyczne operujące na plikach/stronach przekazanych przez użytkownika. Krój pisma podawany na
wejście `glyphhanger --subset` (np. DejaVu Sans w przepisie 4) ma **własną, niezależną licencję** —
zawsze sprawdź warunki licencyjne konkretnego kroju źródłowego przed dystrybucją obciętego pliku WOFF2 na
stronie klienta; obcięcie liczby glifów nie zmienia ani nie unieważnia licencji samego kroju — kroje z katalogu
`/danaco-nexus/danaco-programs/zasoby/kroje` mają manifest z jawnymi warunkami użycia, więc to naturalny punkt startowy przy
doborze materiału wejściowego dla `glyphhanger --subset` w pracy dla klienta.
