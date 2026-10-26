---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/pomiar-i-zaawansowane.md
temat: "Core Web Vitals, profile i dławienie, powtarzalność, strony za logowaniem, blokowanie skryptów, wspólny Chrome, Node API, agentic-browsing, SEO"
---

# Lighthouse — pomiar i techniki zaawansowane

Kiedy czytać ten plik: gdy trzeba zrozumieć metryki Core Web Vitals i co je psuje, porównać profil
telefonu i komputera, ocenić rozrzut wyników, zbadać stronę za logowaniem, zmierzyć koszt skryptów
zewnętrznych, użyć jednego Chrome dla kilku narzędzi, uruchomić Lighthouse z kodu Node albo
wyjaśnić klientowi kategorię agentic-browsing i audyty SEO.

## 1. Core Web Vitals

- **LCP** (Largest Contentful Paint) — wyrenderowanie największego widocznego elementu. Psują go:
  wolny serwer, ciężkie obrazy bez priorytetu, skrypty i style blokujące w `<head>`, czcionki
  blokujące tekst. Leczenie: obrazy WebP/AVIF z `srcset` (`cwebp`, `avifenc`, `oxipng`), `<picture>`,
  krytyczny CSS, `defer` dla skryptów.
- **CLS** (Cumulative Layout Shift) — przesunięcia układu. Psują: obrazy i ramki bez `width`/`height`
  lub `aspect-ratio`, podmiana czcionek o innej szerokości, treść wstrzykiwana nad widoczną.
- **INP** (Interaction to Next Paint) — odpowiedź na interakcję; Lighthouse w trybie nawigacji go nie
  mierzy, przybliżeniem jest **TBT** (Total Blocking Time). Leczenie: dzielenie długich zadań JS,
  dzielenie kodu (`vite`), mniej JS na starcie.

Surowe wartości: `audits["largest-contentful-paint"].numericValue` (ms) i `displayValue` (tekst z jednostką).

## 2. Profile i dławienie

| Tryb | Opcje | Uwagi |
|---|---|---|
| telefon (domyślny) | `--form-factor=mobile`, dławienie `simulate` | wolne łącze i słabszy procesor — wynik niższy |
| komputer | `--preset=desktop` | ta sama strona dostaje zwykle wyraźnie więcej punktów |
| bez symulacji | `--throttling-method=provided` | warunki serwera (localhost bez opóźnień) — wyniki nierealnie dobre |

Porównuj tylko wyniki z tym samym profilem; raport dla klienta podawaj dla telefonu i komputera.
Opcje `--emulated-form-factor` i `--budget-path` zniknęły z Lighthouse 13 — nieznane flagi są
**po cichu ignorowane** (kod 0), więc stara konfiguracja może nic nie robić. Progi zasobów ustawia
się asercjami `lhci`.

## 3. Powtarzalność

Tryb `simulate` (model lantern) jest dość stabilny, ale na współdzielonym serwerze wynik wydajności
waha się o kilka punktów między przebiegami (np. 0,69 i 0,72 dla tej samej strony 10.10.2026).
Do decyzji bierz medianę z 3–5 przebiegów (`lhci collect --numberOfRuns=5`) i porównuj wersje
strony, a nie pojedyncze liczby. Audyty uruchamiaj po kolei — równoległe Chrome'y zaburzają pomiar.

## 4. Strony za logowaniem i skrypty zewnętrzne

```bash
lighthouse URL --extra-headers=./naglowki.json --chrome-flags="--headless --no-sandbox" --quiet      # {"Cookie":"sesja=…"}, plik 0600
lighthouse URL --blocked-url-patterns='*google-analytics*' --blocked-url-patterns='*hotjar*' --chrome-flags="--headless --no-sandbox" --quiet
```

Blokowanie pokazuje koszt skryptu: po zablokowaniu skryptu blokującego w `<head>` FCP spada, a LCP
zostaje, jeśli zależy od obrazu. Ciasteczka sesji nie wpisuj w historię poleceń.

## 5. Wspólny Chrome dla kilku narzędzi

```bash
chrome-debug --port=9222 --headless=new --no-sandbox &      # wypisuje faktyczny port debugowania
lighthouse URL --port=PORT --output=json --output-path=./z-portu.json --quiet
```

`chrome-debug` startuje przeglądarkę także przy `--help`; po pracy zakończ proces Chrome po PID.

## 6. Node API

```javascript
import lighthouse from '/danaco-nexus/danaco-programs/code/node/lib/node_modules/lighthouse/core/index.js';
import * as chromeLauncher from '/danaco-nexus/danaco-programs/code/node/lib/node_modules/lighthouse/node_modules/chrome-launcher/dist/index.js';
const chrome = await chromeLauncher.launch({chromeFlags: ['--headless', '--no-sandbox']});
try {
  const wynik = await lighthouse(url, {port: chrome.port, output: 'json', logLevel: 'error', onlyCategories: ['performance']});
  console.log(Math.round(wynik.lhr.categories.performance.score * 100));
} finally {
  await chrome.kill();
}
```

Pakiet jest modułem ESM w globalnym `node_modules`, więc importuje się go ścieżką bezwzględną.
Przy wielu podstronach wygodniejszy jest `unlighthouse`.

## 7. Kategoria agentic-browsing

W 13.4.1 wynik zależy tylko od dwóch audytów z wagą: `agent-accessibility-tree` (dobrze zbudowane
drzewo dostępności) i `cumulative-layout-shift`. Audyty `llms-txt`, `webmcp-registered-tools`,
`webmcp-form-coverage` i `webmcp-schema-validity` mają wagę 0 i są informacyjne — strona bez
`llms.txt` może dostać 100. Traktuj kategorię jako wskazówkę kierunkową.

## 8. Audyty SEO warte uwagi

`document-title`, `meta-description`, `hreflang` (wersje językowe), `canonical` (duplikaty treści),
`structured-data` (Schema.org, rozszerzone wyniki), `robots-txt` (składnia pliku dla całej domeny —
sprawdzaj raz na domenę, nie przy każdej podstronie).

## 9. Wynik syntetyczny a odczucia użytkownika

Lighthouse to jedno symulowane wczytanie w kontrolowanych warunkach — wiarygodny wskaźnik względny
(czy wersja B jest szybsza od A), nie gwarancja czasu ładowania u realnego użytkownika. Dane z ruchu
rzeczywistego wymagają osobnej telemetrii z przeglądarek odwiedzających.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/pomiar-i-zaawansowane.md`
