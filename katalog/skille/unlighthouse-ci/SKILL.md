---
name: unlighthouse-ci
description: "Audytuje wydajność, dostępność, dobre praktyki i SEO CAŁEJ witryny naraz (Unlighthouse 0.18.0) — sam wykrywa wszystkie podstrony przez robots.txt/sitemap/pełzanie linków i uruchamia Lighthouse na każdej równolegle, dając zbiorczy raport JSON/CSV/HTML zamiast ręcznego audytu strona po stronie. Sięgaj po ten skill, gdy trzeba ocenić jakość techniczną wielostronicowej witryny Danaco przed wdrożeniem, ustawić twardy próg jakości jako bramkę CI (`--budget`), albo porównać SEO/dostępność wielu podstron jednym przebiegiem. Wyzwalacze: „audyt Lighthouse całej witryny\", „raport wydajności/SEO/dostępności strony\", „bramka jakości frontendu w CI\", „ile stron witryny spełnia próg\". Polecenie `unlighthouse` (panel na żywo) i `unlighthouse-ci` (headless raport) — oba w tym skillu."
---

# unlighthouse-ci — audyt Lighthouse całej witryny naraz

## 1. Do czego służy i kiedy sięgać, a kiedy NIE

`unlighthouse-ci` to wariant Unlighthouse do automatyzacji/CI (bez interaktywnego panelu, który ma
zwykłe `unlighthouse` na `localhost:5678`). **Odkrywa i audytuje wszystkie podstrony witryny jednym
poleceniem**: czyta `robots.txt`/`sitemap.xml`, a gdy ich nie ma (albo są wyłączone) — **pełza po
linkach** ze strony startowej. Na każdej stronie uruchamia pełny audyt Lighthouse (wydajność,
dostępność, dobre praktyki, SEO) i zwraca jeden zbiorczy raport (JSON/CSV/statyczny HTML). To
odpowiedź na audyt witryny wielostronicowej (Danaco: ~30 projektów, witryny 200+ podstron) bez
ręcznego odpalania `lighthouse` na każdy adres.

**Mocne strony (zweryfikowane):**
- **Skala bez ręcznej pracy** — druga strona próbki została odkryta przez sam link `<a href>` na
  stronie głównej, bez podawania listy adresów.
- **`--budget` jako twarda bramka CI** — kod wyjścia `1`, gdy którakolwiek strona spadnie poniżej
  progu w dowolnej kategorii (zweryfikowane: `--budget 95` → exit 1 przy SEO 0,9).
- **Systemowy Chrome bez pobierania** — overlay wskazuje `/danaco-nexus/danaco-programs/bin/chrome` (sekcja 2),
  więc audyt startuje od razu, bez ściągania 400 MB Chromium.

**Kiedy NIE używać i czym zastąpić na tym serwerze:**
- **Audyt JEDNEJ strony z pełną interakcją/logowaniem** → `lighthouse` (pojedyncze polecenie) daje
  więcej kontroli nad jednym przebiegiem; `unlighthouse-ci` jest pod WIELE stron naraz.
- **Test funkcjonalny/E2E (kliknięcia, formularze)** → `playwright-mcp`; ten mierzy jakość techniczną
  w stanie początkowym, nie wykonuje scenariuszy.
- **Sama dostępność WCAG** → `pa11y` (węższy, szybszy) gdy nie interesuje wydajność/SEO.
- **Walidacja poprawności HTML** → `vnu` (Nu Html Checker) do samej struktury znaczników.
- **Złożona autoryzacja (SSO, wieloetapowa)** → przygotuj sesję `playwright-mcp` albo pojedyncze
  `lighthouse` z profilem; proste przypadki obsłużą `--cookies`/`--auth`/`--extra-headers`.

## 2. Ścieżki na serwerze i mechanizm nakładki (KLUCZOWE)

| Element | Ścieżka |
|---|---|
| `unlighthouse-ci` / `unlighthouse` | nakładka `/danaco-nexus/danaco-programs/bin/unlighthouse-ci` → `/danaco-nexus/danaco-programs/kod/node/bin/unlighthouse-ci` |
| Przeglądarka | `/danaco-nexus/danaco-programs/bin/chrome` → Google Chrome for Testing 153.0.8010.36 |
| Prywatny HOME | `/danaco-nexus/danaco-cache/konta/<konto>/unlighthouse` (ustawiany przez nakładkę) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/testy.json`, dział `testy` |

**Nakładka rozwiązuje dwa problemy serwera** (zweryfikowane w logu i przez podgląd nakładki):
1. Ustawia `CHROME_PATH`/`PUPPETEER_EXECUTABLE_PATH` na `/danaco-nexus/danaco-programs/bin/chrome` — bez tego
   Unlighthouse POBIERA własnego Chrome (~400 MB) do `~/.unlighthouse` przy każdym koncie. Log
   potwierdza: `Using system Chrome located at: /danaco-nexus/danaco-programs/bin/chrome`.
2. Ustawia `HOME=/danaco-nexus/danaco-cache/konta/<konto>/unlighthouse` TYLKO dla tego procesu — bo zapasowe
   pobranie idzie do `os.homedir()/.unlighthouse`, a `~` jest zamknięty do zapisu (0750 od
   29.09.2026). Zweryfikowano: proces użył `/danaco-nexus/danaco-cache/konta/admin/unlighthouse`.

Dlatego wołaj `unlighthouse-ci` (nakładkę), NIGDY twardej ścieżki `node/bin/...` — inaczej stracisz
oba obejścia i program albo pobierze 400 MB, albo padnie na zapisie do `~`.

## 3. Pliki tymczasowe, cache i rozmiar wyniku

- **Raporty i statyczne panele kieruj do `$TMPDIR`** = `/danaco-nexus/danaco-cache/konta/admin/tmp` (przez
  `--output-path`), albo do katalogu projektu. Domyślnie wynik ląduje w podkatalogu `.unlighthouse`
  katalogu bieżącego — na współdzielonym serwerze świadomie ustawiaj `--output-path`.
- **Cache/HOME Unlighthouse** to `/danaco-nexus/danaco-cache/konta/admin/unlighthouse` (nakładka). Nie kieruj go
  do `~`.
- **`--build-static` waży dużo** — 2 strony dały 2,5 MB (zrzuty ekranu + panel). Na 200+ podstronach
  to setki MB–GB. Na dysku zajętym w 91–92% POMIJAJ `--build-static` w rutynowych audytach (sam
  `--reporter json`/`csv`); statyczny panel generuj tylko na żądanie do przeglądu wizualnego, do
  `$TMPDIR`, i sprzątaj.
- **`--no-cache`** (domyślnie włączone) wymusza świeży audyt; `--cache` przyśpiesza powtórki.

## 4. Przegląd opcji istotnych w praktyce

**Cel i zakres:** `--site <adres>` (wymagane), `--urls /,/a,/b` (jawna lista — WYŁĄCZA
pełzacz/sitemap/robots/próbkowanie), `--exclude-urls`/`--include-urls` (regex/ścieżki),
`--disable-robots-txt`/`--disable-sitemap` (czyste pełzanie po linkach), `--disable-dynamic-sampling`.
**Profil i realizm:** `--desktop`/`--mobile`, `--throttle` (symulacja słabszej sieci/CPU),
`--samples N` (uśrednienie pomiaru), `--enable-javascript` (czeka na JS — konieczne dla SPA, by
pełzacz znalazł linki wstawiane skryptem). **Dostęp:** `--auth user:pass`, `--cookies foo=bar`,
`--extra-headers k=v`, `--default-query-params`. **Wynik:** `--budget 1-100` (bramka, exit 1 poniżej),
`--reporter csv|csvExpanded|json|jsonExpanded|false` (domyślnie json), `--output-path`,
`--build-static <katalog>` (przeglądalny panel HTML), `--lhci-host`/`--lhci-build-token` (wysyłka do
serwera LHCI).

## 5. Przepisy krok po kroku (przetestowane na serwerze)

Przed pracą: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
Witryna testowa: mały statyczny serwis serwowany `python3 -m http.server 8097 --directory site`.
**Zawsze `timeout`** — audyt dużej witryny trwa minuty.

### Przepis 1 — audyt z automatycznym odkryciem podstron (JSON) — ZWERYFIKOWANE
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --no-cache --reporter json \
  --disable-robots-txt --disable-sitemap --output-path "$TMPDIR/out"
```
Zweryfikowano: `Using system Chrome located at: /danaco-nexus/danaco-programs/bin/chrome`, `finished scanning ...:
1 routes in 14s`. Raport JSON zawiera per stronę `path, score, performance, accessibility,
best-practices, seo` (np. `score 0.95, performance 1, accessibility 0.94, seo 0.9`). Przy witrynie
z linkami druga strona zostaje znaleziona przez sam pełzacz (zweryfikowano na próbce 2-stronicowej).
`--disable-robots-txt --disable-sitemap` wymuszają czyste pełzanie po linkach — przydatne na witrynie
roboczej/deweloperskiej, która nie ma jeszcze `sitemap.xml`. Na witrynie produkcyjnej z gotowym
`sitemap.xml` zostaw te pliki włączone (bez tych flag) — sitemap jest kompletniejszy i szybszy niż
pełzanie, bo zawiera też strony bez wzajemnych linków. Wynik `.unlighthouse/ci-result.json`
(albo katalog z `--output-path`) to płaska tablica obiektów, gotowa do `jq` (przepis w sekcji 6).

### Przepis 2 — eksport CSV z jawną listą adresów — ZWERYFIKOWANE
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --no-cache --urls /,/o-nas.html \
  --disable-robots-txt --disable-sitemap --reporter csv --output-path "$TMPDIR/csv"
```
Log potwierdza: „The url config has been provided ... Disabling sitemap, robots, sampling and
crawler." CSV: `URL,Score,Performance,Accessibility,Best Practices,SEO` + wiersze per strona (0–100)
— gotowe do arkusza/raportu dla klienta. `--urls` używaj, gdy znasz dokładny zestaw stron.

### Przepis 3 — bramka jakości CI (`--budget`) — ZWERYFIKOWANE
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --no-cache --budget 95 \
  --disable-robots-txt --disable-sitemap --reporter json > "$TMPDIR/log.txt" 2>&1
echo "kod wyjscia: $?"
```
Zweryfikowano: `Running score budgets. 95`, potem `ERROR / has invalid score 0.9 for category seo`
i **kod wyjścia 1**. **Pułapka:** sprawdzaj `$?` BEZPOŚREDNIO po poleceniu — `... | tail` zwróciłby
kod `tail` (0), nie `unlighthouse-ci`. W bramce CI: niezerowy kod = wstrzymaj wdrożenie. Dobierz
próg realistycznie do witryny: `--budget 90` jest osiągalne dla większości dobrze zbudowanych stron,
`--budget 95`+ bywa surowe dla SEO/dostępności bez dedykowanej pracy. Ustaw próg na poziomie, który
witryna już spełnia, i podnoś go stopniowo — inaczej bramka będzie stale czerwona i zespół zacznie ją
ignorować. Log wypisuje KAŻDĄ stronę i kategorię poniżej progu, więc od razu wiesz, co poprawić i na
której podstronie, zamiast zgadywać z ogólnego „build failed".

### Przepis 4 — statyczny, przeglądalny raport (`--build-static`) — ZWERYFIKOWANE
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --no-cache --build-static "$TMPDIR/panel" \
  --disable-robots-txt --disable-sitemap --output-path "$TMPDIR/out"
```
Generuje panel HTML (`index.html` + `reports/lighthouse.html` per strona ze zrzutami ekranu) —
2 strony dały 2,5 MB. Do przeglądu wizualnego/wysłania klientowi. **Na dużych witrynach pomijaj** ze
względu na rozmiar (sekcja 3); do `$TMPDIR`, sprzątaj po użyciu.

### Przepis 5 — profil desktop vs mobile — ZWERYFIKOWANE (wzorzec)
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --desktop --urls / --reporter json --output-path "$TMPDIR/d"
unlighthouse-ci --site http://127.0.0.1:8097 --mobile  --urls / --reporter json --output-path "$TMPDIR/m"
```
Lighthouse mobilny jest bardziej wymagający wydajnościowo (symuluje słabsze urządzenie) — dla witryny
responsywnej testuj OBA profile; wynik desktop bywa znacznie wyższy niż mobile na tej samej stronie.

### Przepis 6 — realistyczne warunki sieci (`--throttle`, `--samples`) — WZORZEC
```bash
unlighthouse-ci --site http://127.0.0.1:8097 --throttle --samples 3 --urls / \
  --reporter json --output-path "$TMPDIR/real"
```
`--throttle` symuluje ograniczoną sieć/CPU (bliżej realnego użytkownika na słabym łączu); `--samples 3`
uśrednia 3 pomiary na stronę, redukując szum wydajności — kosztem 3× dłuższego czasu. Używaj, gdy
wynik ma być wiarygodną oceną „jak to widzi użytkownik", nie tylko szybkim przeglądem.

### Przepis 7 — zawężanie zakresu dużej witryny (`--exclude-urls`) — WZORZEC
```bash
unlighthouse-ci --site https://przyklad.pl --exclude-urls '/admin.*,/api.*' \
  --reporter json --output-path "$TMPDIR/zakres"
```
`--exclude-urls` (regex/ścieżki po przecinku) pomija panel administracyjny, API, sekcje bez znaczenia
dla audytu — na 200+ podstronach to oszczędza minuty i zmniejsza szum w raporcie. `--include-urls`
działa odwrotnie (tylko wybrana sekcja).

### Przepis 8 — witryna SPA (`--enable-javascript`) — WZORZEC
```bash
unlighthouse-ci --site http://127.0.0.1:3000 --enable-javascript \
  --reporter json --output-path "$TMPDIR/spa"
```
Dla frameworków renderujących nawigację po stronie klienta (React/Vue SPA) bez `--enable-javascript`
pełzacz czyta surowy HTML i NIE znajdzie linków wstawianych skryptem — wtedy audyt obejmie tylko
stronę startową. `--enable-javascript` każe czekać na wykonanie JS przed odczytem.

### Przepis 9 — strona za prostą autoryzacją (`--auth`/`--cookies`) — WZORZEC
```bash
unlighthouse-ci --site https://staging.przyklad.pl --auth login:haslo \
  --cookies 'session=abc123' --reporter json --output-path "$TMPDIR/auth"
```
`--auth` (Basic), `--cookies`, `--extra-headers` dają dostęp do środowiska staging za prostym
zabezpieczeniem. Dla wieloetapowego logowania to nie wystarczy — przygotuj sesję inaczej (sekcja 1).

### Przepis 10 — panel na żywo (`unlighthouse`, nie `-ci`) do eksploracji — WZORZEC
```bash
unlighthouse --site http://127.0.0.1:8097 --desktop --no-cache      # panel na localhost:5678
```
Interaktywny panel (drugie polecenie tego skilla) do ręcznego przeglądania wyników strona po stronie
podczas pracy nad witryną — komplementarny do headless `unlighthouse-ci` w CI. Na serwerze bez okna
panel jest dostępny przez port; do automatyzacji zawsze `unlighthouse-ci`. Panel pokazuje wyniki na
żywo w miarę skanowania, z możliwością rozwinięcia szczegółów każdej reguły Lighthouse i zrzutem
ekranu strony — dobre do eksploracji „dlaczego ta podstrona ma niski wynik", zanim ustawisz twardy
`--budget` w wariancie CI. Oba polecenia dzielą tę samą nakładkę i mechanizm Chrome/HOME z sekcji 2.

### Zakres skanu: ile stron naprawdę zbadano (sprawdzone 02.10.2026)

Witryna próbna na `127.0.0.1:17010`: strona główna z linkami do 25 produktów `/sklep/p1.html…p25.html`
(p7 nie istnieje, `robots.txt` blokuje p2) i listy `/sklep/strona1.html`.

| Wywołanie | Zbadane strony | Czas |
|---|---|---|
| `--site http://127.0.0.1:17010/sklep/strona1.html` | **1** — `WARN You are providing a site with a path, disabling sitemap, robots and dynamic sampling` (i bez pełzania) | 11 s |
| `--site http://127.0.0.1:17010/` (domyślnie) | **9**: `/` + 8 stron `/sklep/p*.html`; `Skipping route based on robots.txt rule /sklep/p2.html` | 15 s |
| to samo z `--disable-dynamic-sampling` | **25** (wszystkie istniejące poza p2) | 25 s |

- **Próbkowanie dynamiczne** bada tylko kilka stron o tym samym wzorcu adresu (tu 8 z 24 kart
  produktu) — szybki przegląd szablonów, ale nie „cała witryna”. Do odbioru przed wdrożeniem lub
  gdy strony tego samego szablonu różnią się treścią (obrazy, długość opisu) — `--disable-dynamic-sampling`.
- `--site` podawaj jako korzeń serwisu; ścieżka w adresie wyłącza odkrywanie stron.
- `robots.txt` jest respektowany — strony zablokowane dla robotów nie są audytowane
  (`--disable-robots-txt`, jeśli trzeba).
- Liczbę zbadanych stron sprawdzaj zawsze w logu (`finished scanning …: N routes`) i w
  `ci-result.json` (`routes`), zanim napiszesz „wszystkie strony spełniają próg”.
- Bramka: `--budget 90` przy ocenie dostępności 0,73 → `ERROR /sklep/strona1.html has invalid score
  0.73 for category accessibility`, **kod wyjścia 1**.

## 5a. Interpretacja wyników audytu

Lighthouse ocenia każdą stronę w czterech kategoriach w skali 0–100 (w JSON jako 0–1): **performance**
(wydajność — czas do interaktywności, LCP, CLS itd.), **accessibility** (dostępność — kontrast,
etykiety ARIA, kolejność nagłówków), **best-practices** (dobre praktyki — HTTPS, brak błędów konsoli,
poprawne obrazy) i **seo** (meta opisy, `robots`, linki, `hreflang`). `score` w raporcie
`unlighthouse-ci` to zbiorcza ocena strony. `--budget N` porównuje z progiem KAŻDĄ kategorię z osobna,
nie tylko `score` ogólny — dlatego strona ze `score 0,96` potrafi oblać `--budget 95`, gdy jej SEO ma
0,90 (zweryfikowano na próbce). To celowe: pojedyncza słaba kategoria (np. dostępność) nie może
„schować się" za wysoką średnią.

Wartości są POWTARZALNE dla dostępności/SEO/dobrych praktyk (to reguły audytu HTML, deterministyczne),
ale WYDAJNOŚĆ waha się między przebiegami (zależy od obciążenia serwera i sieci w chwili pomiaru) —
stąd `--samples N` do uśrednienia, gdy performance jest krytyczny. Przy audycie porównawczym „przed
i po zmianie" traktuj różnicę wydajności w granicach kilku punktów jako szum, a różnice w dostępności/
SEO jako realne (bo wynikają z konkretnych, policzalnych reguł na stronie).

Typowy błąd interpretacji: SEO poniżej 100 na prostej, poprawnej stronie testowej (nasza próbka: 0,90)
NIE znaczy, że narzędzie się myli — Lighthouse wymaga np. meta description, poprawnego `robots`,
opisowych linków; brak tych elementów obniża wynik zgodnie z regułami, nawet gdy strona „działa
dobrze". To wskazówka, co dodać, nie usterka audytu.

## 6. Łączenie z innymi programami serwera

- **`bramka`** — bramka jakości KODU (Python/JS/TS/Go/Rust: lint, typy, testy dotknięte zmianą).
  `unlighthouse-ci` to bramka jakości WYNIKU (zbudowanej, uruchomionej witryny). Wzorzec: `bramka`
  w pętli podczas kodowania, `unlighthouse-ci --budget` na zbudowanej witrynie przed wdrożeniem.
  Jej `kiedy_NIE` jawnie wyłącza „testy E2E przeglądarki" — audyt Lighthouse jest właśnie poza nią.
- **`chrome`** — silnik audytu (Google Chrome for Testing), wskazywany przez nakładkę.
- **`playwright-mcp`** — testy funkcjonalne/E2E i przygotowanie sesji logowania, których Unlighthouse
  nie robi.
- **`pa11y`** (dostępność), **`vnu`** (walidacja HTML), **`lighthouse`** (pojedyncza strona) — węższe
  narzędzia, gdy nie potrzeba pełnego audytu całej witryny.
- **`jq`** — obróbka raportu JSON (`--reporter json`), np. wyciągnięcie stron poniżej progu.
- **serwer statyczny** (`python3 -m http.server`, `node`) — do audytu lokalnej wersji roboczej.
- **Weryfikacja wyniku:** kod wyjścia (0/1 przy `--budget`), obecność raportu JSON/CSV, log
  `finished scanning ... N routes`.

## 7. Wydajność

- **Koszt to audyt Lighthouse per strona**, nie pełzacz — ~11–14 s na małą stronę lokalnie
  (zweryfikowane). Unlighthouse audytuje strony RÓWNOLEGLE (do limitu współbieżności), więc czas
  rośnie wolniej niż liczba stron × czas jednej, ale na 200+ podstronach to i tak minuty.
- **Planuj pełny audyt jako zadanie w tle** z `timeout` liczonym w minutach; na pierwszy raz ogranicz
  zakres (`--urls`/`--samples 1`/`--exclude-urls`).
- **`--build-static` dokłada zrzuty ekranu** (rozmiar, sekcja 3) i czas — pomijaj w rutynie.
- **`--samples N` mnoży czas przez N** — używaj tylko, gdy potrzebna wiarygodna średnia.
- **`--throttle` wydłuża** (symulacja wolnej sieci) — realistyczniejszy, ale wolniejszy.
- **Współbieżność a serwer.** Unlighthouse uruchamia kilka instancji Chrome równolegle — na
  współdzielonym serwerze produkcyjnym to realne obciążenie CPU i pamięci. Dla dużego audytu w porze
  aktywności innych usług rozważ ograniczenie zakresu (`--urls`/`--exclude-urls`) albo odłożenie na
  spokojniejszy moment; sam Chrome headless × kilka stron potrafi chwilowo obciążyć maszynę.
- **Audytuj wersję, która pójdzie na produkcję** — audyt lokalnej wersji deweloperskiej (z mapami
  źródeł, bez minifikacji) da GORSZY wynik wydajności niż wersja produkcyjna; audytuj build
  produkcyjny serwowany lokalnie, żeby liczby odpowiadały temu, co zobaczy użytkownik.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pobiera ~400 MB Chromium / pisze do `~` | wołano twardą ścieżkę `node/bin/...`, pominięto nakładkę | wołaj `unlighthouse-ci` (nakładka ustawia `CHROME_PATH` i `HOME`) |
| `$?` = 0 mimo stron poniżej progu | kod wyjścia zgubiony w potoku (`\| tail`) | sprawdzaj `$?` bezpośrednio; przekieruj do pliku (przepis 3) |
| audyt znalazł tylko stronę startową | witryna SPA, linki wstawiane JS | `--enable-javascript` (przepis 8) |
| brakuje stron w raporcie | strony bez linków/sitemap; `--urls` wyłączył odkrywanie | uzupełnij `sitemap.xml` albo podaj `--urls` z pełną listą |
| wynik mobile dużo niższy niż desktop | mobilny profil symuluje słabsze urządzenie | to normalne; testuj oba profile (przepis 5) |
| audyt bardzo wolny / timeout | duża witryna, `--samples`, `--throttle`, `--build-static` | ogranicz zakres; zadanie w tle z długim `timeout` |
| dysk się zapełnia | `--build-static` na wielu stronach (setki MB) | pomiń `--build-static`; kieruj wynik do `$TMPDIR`, sprzątaj |
| `403/401` na stronach staging | brak autoryzacji | `--auth`/`--cookies`/`--extra-headers` (przepis 9) |
| SEO < 100 na prostej, poprawnej stronie | brak meta/robots/hreflang wg reguł Lighthouse | to ocena Lighthouse, nie błąd narzędzia; popraw stronę lub dostrój `--budget` per kategoria |

## 9. Checklista przed audytem/bramką CI

1. Środowisko: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh; export TMPDIR=/danaco-nexus/danaco-cache/konta/admin/tmp`.
2. Wołasz nakładkę `unlighthouse-ci` (nie twardą ścieżkę) — log pokazuje `Using system Chrome`.
3. Witryna osiągalna z serwera (lokalna na `127.0.0.1` albo zewnętrzna przez pośrednika).
4. Zakres świadomy: `--urls`/`--include`/`--exclude`; SPA → `--enable-javascript`.
5. `--output-path` do `$TMPDIR`; `--build-static` tylko na żądanie (rozmiar).
6. Bramka: `--budget N`; kod wyjścia sprawdzany BEZPOŚREDNIO (nie po `| tail`).
7. Realizm audytu: `--throttle`/`--samples`/`--mobile` gdy wynik ma być wiarygodny.
8. `timeout` liczony w minutach dla dużych witryn; audyt w tle.
9. Autoryzacja staging: `--auth`/`--cookies`.
10. Sprzątanie wyników po audycie (dysk 91–92%).

## 10. Ścieżka nauki

1. **Nakładka i Chrome.** Sekcja 2: dlaczego wołasz `unlighthouse-ci`, a nie ścieżkę — `CHROME_PATH`
   i prywatny `HOME`. Sprawdź log `Using system Chrome`.
2. **Pierwszy audyt.** Przepis 1: JSON, odkrywanie podstron; przeczytaj score/performance/seo.
3. **Bramka CI.** Przepis 3: `--budget`, kod wyjścia, pułapka potoku. To główne zastosowanie w CI.
4. **Zakres.** Przepisy 2, 7, 8: `--urls` vs pełzacz, `--exclude-urls`, SPA `--enable-javascript`.
   Na dużej witrynie zakres decyduje o czasie i sensowności raportu.
5. **Realizm.** Przepisy 5–6: desktop vs mobile, `--throttle`, `--samples`. Kiedy szybki przegląd,
   a kiedy wiarygodna średnia.
6. **Raport.** Przepis 4 (`--build-static`) do przeglądu, `--reporter csv`/`json` + `jq` do danych.
   Świadomość rozmiaru (sekcja 3).
7. **Miejsce w procesie.** Sekcja 6: `bramka` (kod) vs `unlighthouse-ci` (wynik) vs `playwright-mcp`
   (E2E) vs `pa11y`/`vnu` (węższe). Audyt witryny to ostatnia bramka przed wdrożeniem.

## Licencja

Unlighthouse: **MIT** — bez ograniczeń użycia komercyjnego. Uruchamiany pod spodem Lighthouse
(Google, Apache-2.0) i Chrome for Testing również pozwalają na swobodne użycie w audycie.
