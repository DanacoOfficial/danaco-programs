---
name: shot-scraper
description: "shot-scraper 1.12 (Playwright/Chromium) — zrzuty stron i elementów (PNG/JPEG/WebP, retina, całe strony), serie z pliku YAML (`multi`, z własnym serwerem), PDF (A4, tło, orientacja), HTML po renderze JS, wynik wyrażenia JavaScript (także Promise), drzewo dostępności, HAR. Uczy zrzutów powtarzalnych co do piksela (wyłączone animacje, ukryte banery i dane zmienne, czekanie na stan zamiast na czas) i regresji wizualnej z `odiff`/`dssim` z dobranym progiem. Sięgaj po ten skill przy „zrzut strony/komponentu”, „zrzuty w trzech szerokościach”, „porównaj wygląd przed i po zmianie”, „strona do PDF”, „wyciągnij dane z wyrenderowanej strony”. Interakcja krok po kroku → `playwright-mcp`; poprawność HTML → `vnu`; wydajność → `lighthouse`."
license: shot-scraper — Apache-2.0; Playwright — Apache-2.0.
---

# shot-scraper — zrzuty, PDF i dane ze stron

## 1. Do czego służy

`shot-scraper` (Simon Willison) to jedno polecenie na typowe zadania przeglądarki bez pisania
skryptu Playwright: zrzut strony lub elementu, seria zrzutów z YAML, PDF, wyrenderowany HTML,
wartość z JavaScriptu, drzewo dostępności, zapis ruchu (HAR).

| Zadanie | Narzędzie |
|---|---|
| zrzut, seria zrzutów, PDF, wartość z JS | `shot-scraper` |
| scenariusz z warunkami (zaloguj, kliknij, sprawdź) | `playwright-mcp` |
| porównanie zrzutów | `odiff`, `dssim`, `reg-cli`, `backstop` |
| audyt wydajności i dostępności z wynikiem | `lighthouse`, `pa11y`, `achecker` |

Na serwerze: `/danaco-nexus/danaco-programs/bin/shot-scraper` (środowisko `/danaco-nexus/danaco-programs/web/shot-scraper`,
przeglądarki z `PLAYWRIGHT_BROWSERS_PATH=/danaco-nexus/danaco-programs/web/playwright` ustawia nakładka),
wersja 1.12. Zrzut lokalnej strony z uruchomieniem Chromium: 0,6 s.

## 2. Kryteria dobrego zrzutu

1. **Powtarzalny**: dwa zrzuty tej samej wersji strony są identyczne (`odiff` → `Images are
   identical`). Bez tego porównania „przed/po” pokazują szum, nie zmiany.
2. **Pokazuje stan docelowy**: dociągnięte treści, załadowane fonty i obrazy leniwe, zamknięte
   banery, bez kursora i animacji w połowie.
3. **Właściwy kadr**: cała strona (domyślnie — wysokość = wysokość strony), konkretny element
   (`-s`, `--padding`), albo zadana wysokość okna (`-h`) dla widoku „nad zgięciem”.
4. **Właściwe szerokości**: telefon 390, tablet 768, komputer 1280–1440; `--retina` do materiałów
   na ekrany o dużej gęstości i druku.
5. **Nazwa pliku mówi, co jest na zrzucie** (`oferta-390.png`, `oferta-1440@2x.png`).

## 3. Przepisy (sprawdzone 02.10.2026, strona próbna 127.0.0.1:18080)

Strona próbna: nagłówek z bieżącym czasem, animowany pasek, 12 kart z obrazami `loading=lazy`,
baner cookie `position:fixed`, akapit dopisywany skryptem po 1,5 s.

### Przepis 1. Problem: dwa zrzuty tej samej strony się różnią

```bash
shot-scraper http://127.0.0.1:18080/ -o a1.png --silent
shot-scraper http://127.0.0.1:18080/ -o a2.png --silent
odiff a1.png a2.png roznica.png          # Found 279 different pixels (0.02%) — kod 22
```

Przyczyny: czas w nagłówku, animacja w innej klatce, treść dopisana później lub jeszcze nie.

### Przepis 2. Zrzut powtarzalny: skrypt stabilizujący + czekanie na stan

```js
// stabilizuj.js
const s = document.createElement('style');
s.textContent = `*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}
#cookie,[id*="cookie" i],[class*="cookie" i]{display:none!important}
[data-zmienne],#czas{visibility:hidden!important}`;
document.head.appendChild(s);
document.querySelectorAll('img[loading="lazy"]').forEach(i => i.loading = 'eager');
window.scrollTo(0, 0);
```

```bash
shot-scraper http://127.0.0.1:18080/ -o b1.png --silent --js-file stabilizuj.js \
  --wait-for "document.querySelector('#pozno') && document.fonts.status === 'loaded'" --timeout 10000
# drugi raz → b2.png; odiff b1.png b2.png → Images are identical (kod 0); compare -metric AE → 0
```

Zasady: ukrywaj dane zmienne (`visibility:hidden` zachowuje układ, `display:none` go zmienia),
banery chowaj tylko na zrzutach do porównań — na zrzutach „jak widzi klient” zostaw je;
`--wait-for` z wyrażeniem stanu zamiast `--wait` z liczbą milisekund. Niespełnione `--wait-for`
kończy się po `--timeout`: `Error: Page.wait_for_function: Timeout 3000ms exceeded.`, kod 1.
`--reduced-motion` pomaga tylko stronom, które obsługują `prefers-reduced-motion` w CSS.

### Przepis 3. Seria w kilku szerokościach z własnym serwerem (`multi`)

```yaml
# zestaw.yml
- server: exec python3 -m http.server 18082 --bind 127.0.0.1 --directory www
- output: telefon.png
  url: http://127.0.0.1:18082/
  width: 390
  wait_for: document.querySelector('#pozno')
  javascript: |
    const s = document.createElement('style');
    s.textContent = '*{animation:none!important;transition:none!important} #cookie{display:none!important} #czas{visibility:hidden!important}';
    document.head.appendChild(s);
- output: tablet.png
  url: http://127.0.0.1:18082/
  width: 768
- output: karta.png
  url: http://127.0.0.1:18082/
  selector: .siatka .karta
  padding: 8
- output: karty-wszystkie.png
  url: http://127.0.0.1:18082/
  selector_all: .karta
```

```bash
shot-scraper multi zestaw.yml --retina --silent </dev/null     # 5,7 s, kod 0
# telefon 780×6128, tablet 1536×2976, karta 506×394, karty-wszystkie 2496×1150 (wymiary ×2 przez --retina)
```

**Pułapka sprawdzona:** wpis `server:` bez `exec` zostawia działający serwer (shot-scraper kończy
powłokę, a `python3` żyje dalej i trzyma port; w potoku polecenie czekało 2 min, aż serwer zabito
ręcznie). Z `exec` serwer kończy się razem z serią i port jest wolny. `-n/--no-clobber` pomija
istniejące pliki, `-o plik.png` robi tylko wskazane pozycje. `selector_all` składa jeden obraz
obejmujący wszystkie pasujące elementy.

### Przepis 4. Regresja wizualna: przed/po i dobór progu

```bash
shot-scraper http://127.0.0.1:18080/v2.html -o v2.png --silent --js-file stabilizuj.js --wait-for "document.querySelector('#pozno')"
odiff b1.png v2.png diff.png --threshold 0.1      # Found 480 different pixels (0.03%)
odiff b1.png v2.png diff.png --threshold 0.02     # Found 424172 different pixels (25.67%)
odiff b1.png v2.png diff.png --threshold 0.005 --ignore 0:70-1280:570   # 615 px po wyłączeniu banera hero
dssim b1.png v2.png                               # 0.00118619
```

Zmiana w wersji 2: odcień gradientu w banerze (subtelny) i dopisek „NOWOŚĆ” na jednej karcie.
Domyślny próg `0.1` widzi tylko dopisek — **subtelne zmiany kolorów są poniżej progu**. Próg
`0.02` wychwytuje zmianę gradientu (¼ obrazu). Dobór: do wykrywania błędów układu i treści —
domyślny `0.1` z `--antialiasing`; do kontroli kolorów marki — `0.01–0.02`; obszary celowo
zmienne wyłączaj `--ignore x1:y1-x2:y2`. `--fail-on-layout` przerywa przy innych wymiarach
(kod 21). `dssim` daje jedną liczbę podobieństwa (0 = identyczne) — do progów w bramce.
Plik `diff.png` (z `--diff-mask` tylko zmienione piksele) dołącz do raportu dla człowieka.

### Przepis 5. PDF

```bash
shot-scraper pdf http://127.0.0.1:18080/ -o strona.pdf --format a4 --silent
shot-scraper pdf http://127.0.0.1:18080/ -o strona-tlo.pdf --format a4 --print-background --js-file stabilizuj.js
pdfinfo strona.pdf | grep -E 'Pages|Page size'      # Pages: 2, Page size: 595.92 x 842.88 pts (A4)
```

PDF używa stylów **druku** (`@media print`); `--media-screen` — stylów ekranowych.
Bez `--print-background` tła i kolorowe sekcje znikają. `--landscape`, `--scale`, `--width/--height`
(`10cm`) dla nietypowych formatów. Dokument do druku dla klienta lepiej złożyć z HTML+CSS stron
(skill `pagedjs-cli`) niż drukować stronę WWW.

### Przepis 6. Dane z wyrenderowanej strony

```bash
shot-scraper javascript http://127.0.0.1:18080/ \
  "({tytul: document.title, karty: document.querySelectorAll('.karta').length, h1: document.querySelectorAll('h1').length})"
# {"tytul": "Kawa i Spółka", "karty": 12, "h1": 0}    ← brak H1 to ustalenie
shot-scraper javascript http://127.0.0.1:18080/ "new Promise(r => setTimeout(() => r(document.querySelector('#pozno')?.textContent), 2000))"
shot-scraper javascript http://127.0.0.1:18080/ "document.title" | jq -r .        # Kawa i Spółka
shot-scraper html http://127.0.0.1:18080/ --wait 2000 > po-renderze.html
shot-scraper accessibility http://127.0.0.1:18080/ > drzewo.json
```

Wynik jest JSON-em z ucieczką polskich znaków (`ó`) — dekoduj `jq -r`. Wyrażenie może zwrócić
Promise (czeka na wynik). `return` na najwyższym poziomie to błąd składni — owiń w
`(() => { …; return x; })()`. `html` nie ma `--wait-for` — użyj `--wait` albo `-j`. `--log-console`
przepisuje `console.log` strony na stderr.

### Przepis 7. Strony za logowaniem i bramka HTTP

```bash
shot-scraper http://127.0.0.1:18080/nie-ma.html -o x.png --fail     # Error: 404 error for …, kod 1
shot-scraper auth https://panel.klient.pl/login stan.json            # logowanie przez człowieka (okno), zapis ciasteczek
shot-scraper https://panel.klient.pl/raport -o raport.png -a stan.json
```

`--fail` (kod 1 przy błędzie HTTP) albo `--skip` (pomija) — zawsze w seriach do raportu, inaczej
na obrazku ląduje strona błędu. `stan.json` to sesja klienta: prawa 600, usunąć po pracy.
`--auth-username/--auth-password` dla Basic Auth.

## 4. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zrzuty tej samej strony się różnią | animacje, czas, treść dociągana | przepis 2 |
| pusty kadr, brak obrazów w dole strony | `loading=lazy` | skrypt stabilizujący (eager) |
| baner cookie zasłania stopkę | `position:fixed` | ukryj w JS (do porównań) |
| `TypeError: … reading 'getBoundingClientRect'` | selektor nic nie znalazł | sprawdź `-s` w `shot-scraper javascript` |
| `Timeout … exceeded` | `--wait-for` nigdy prawdziwe | popraw wyrażenie, zwiększ `--timeout` |
| port zajęty po `multi` | `server:` bez `exec` | `server: exec …` |
| porównanie „bez różnic”, a kolor się zmienił | próg `odiff` 0.1 | `--threshold 0.02` |
| na zrzucie strona 404 | brak `--fail` | `--fail` / `--skip` |
| PDF bez tła | domyślnie bez grafiki tła | `--print-background` |
| `ą` w wyniku | JSON | `jq -r` |

## 5. Łączenie z innymi programami

| Program | Rola |
|---|---|
| `odiff`, `dssim`, `reg-cli`, `backstop` | porównania zrzutów, raport regresji |
| `oxipng`, `cwebp`, `magick` | optymalizacja i obróbka zrzutów do dokumentacji |
| `vite preview`, `astro preview`, `storybook build` | źródło stron do serii zrzutów |
| `playwright-mcp` | gdy przed zrzutem potrzebna logika (warunki, formularze) |
| `vnu`, `achecker` | poprawność i dostępność tych samych stron |

## 6. Licencja

shot-scraper — Apache-2.0; Playwright — Apache-2.0. Zrzuty cudzych stron niosą prawa autorskie
ich właścicieli — do analizy i dokumentacji, nie do publikacji bez zgody.
