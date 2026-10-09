---
name: vite
description: "Serwer deweloperski i bundler produkcyjny `vite` (Vite 8, silnik Rolldown) na serwerze Danaco Nexus — do aplikacji SPA React/Vue/Svelte/Solid i zwykłych stron statycznych z modułami JS. Użyj tego skilla, gdy trzeba: uruchomić serwer developerski z podglądem na żywo (`vite`), zbudować aplikację produkcyjną (`vite build`), sprawdzić lokalnie zbudowaną paczkę (`vite preview`), skonfigurować `vite.config.js` (ścieżka bazowa dla podstrony, proxy do API backendu, zmienne środowiskowe `VITE_*`, alias importów, `outDir`), zdiagnozować błąd budowania (`UNRESOLVED_IMPORT`, `ERR_MODULE_NOT_FOUND` w configu) albo zoptymalizować wynikową paczkę (code splitting, sourcemapy, rozmiar chunków). Sięgaj po ten skill przy każdym nowym projekcie web Danaco wymagającym bundlowania — `w_bramce`/`obowiazkowy_dla: web` w rejestrze programów — a NIE przy prostym generowaniu statycznego HTML bez importów modułowych (tam wystarczy zwykły serwer plików)."
---

# Vite na serwerze Danaco Nexus

## 1. Do czego to służy

Vite to narzędzie budowania frontendu dwuczęściowe: (1) **serwer deweloperski** oparty o natywne
moduły ES w przeglądarce — nie bundluje kodu podczas developmentu, tylko serwuje pliki bezpośrednio i
transformuje je na żądanie, dzięki czemu start jest natychmiastowy niezależnie od rozmiaru projektu;
(2) **bundler produkcyjny** (od Vite 6+/8 oparty o Rolldown — bundler napisany w Rust, następcę
Rollup) do budowy zoptymalizowanej, podzielonej na chunki paczki do wdrożenia.

**Mocne strony:** start dev servera w dziesiątkach milisekund (zweryfikowano: 85 ms) niezależnie od
wielkości projektu (bo nie bundluje na starcie), build produkcyjny bardzo szybki nawet dla małych/
średnich projektów (zweryfikowano: 36–250 ms dla przykładu testowego), wbudowana obsługa TypeScript,
JSX, CSS/SCSS, zmiennych środowiskowych `VITE_*`, proxy do backendu w developmencie, code splitting i
gzip-size reporting od razu z pudełka.

**Kiedy NIE używać / czym zastąpić:**
- Do aplikacji, która nie ma żadnych importów modułowych JS do bundlowania (czysty statyczny HTML/CSS
  bez logiki) — niepotrzebny narzut konfiguracji; wystarczy serwer plików (np. `caddy`) albo nawet
  `python -m http.server` do podglądu.
- Do renderowania po stronie serwera (SSR) pełnego frameworka typu Next.js — Vite ma tryb SSR, ale
  jeśli projekt klienta już korzysta z frameworka o własnym systemie budowania (Next.js, Nuxt), nie
  dubluj go osobnym configiem Vite — framework zwykle opakowuje Vite (Nuxt) albo ma własny bundler
  (Next.js/Turbopack) i konfiguruje się przez jego własne pliki, nie `vite.config.js` bezpośrednio.
- Do renderowania wideo z kodu (animacje, kompozycje wideo) — to `remotion`, mimo że Remotion też
  wewnętrznie korzysta z bundlingu podobnego do Vite, nie konfiguruje się go tym samym poleceniem.
- Do samego sprawdzania typów TypeScript — `vite build` transpiluje TS, ale (w typowej konfiguracji)
  **nie zatrzymuje się** na błędach typów tak rygorystycznie jak osobny `tsc --noEmit`; zawsze trzymaj
  `tsc --noEmit` jako osobny krok w bramce, nie polegaj wyłącznie na tym, że `vite build` się udał.

## 2. Wersja i uruchamianie na serwerze Nexusa

Ścieżka na serwerze testowym: `/danaco-nexus/danaco-programs/kod/node/bin/vite`. Zweryfikowana wersja (28.09.2026):
**vite/8.3.0** (`vite --version` → `vite/8.3.0 linux-x64 node-v26.8.2`). Domyślny `--configLoader` to
`bundle` (config ładowany przez Rolldown); dostępne są też tryby eksperymentalne `runner` i `native`.

**Katalog:** razem z ekosystemem node, pod `/danaco-nexus/danaco-programs/kod/node/bin/vite`.

**Krytyczna pułapka zweryfikowana na tym serwerze:** `vite` na serwerze jest zainstalowane
**globalnie** (jeden `node/bin/vite` dla wszystkich zadań). Jeśli `vite.config.js` projektu zawiera
`import { defineConfig } from "vite"` (standardowy wzorzec z dokumentacji Vite), a projekt **nie ma**
paczki `vite` we własnym `node_modules`, budowanie kończy się błędem `[UNRESOLVED_IMPORT] Could not
resolve 'vite' in vite.config.js` i dalej `ERR_MODULE_NOT_FOUND` — bo ładowanie configu odbywa się w
kontekście modułów **projektu**, nie globalnej instalacji CLI. **Zawsze instaluj `vite` lokalnie w
projekcie** (`npm install -D vite`) przed użyciem configu importującego `defineConfig` — sama globalna
binarka `vite` na serwerze wystarcza do uruchamiania bez configu albo z configem bez importu z
pakietu `vite`, ale każdy realny projekt z `vite.config.js` w standardowym stylu tego wymaga.
Zweryfikowano: instalacja lokalna zajęła 4,2 s i 34 MB w `node_modules` dla samego `vite` z
zależnościami (Rolldown wbudowany w paczkę).

**Warunki pracy:** bez okna (dev server działa jako proces w tle nasłuchujący na porcie, bez
przeglądarki po stronie serwera), tylko CPU, sieć tylko lokalna (proxy do backendu na `127.0.0.1`) —
serwer dev/preview trzeba **zawsze** kończyć jawnie (`kill`) po zakończeniu testu, inaczej zostaje
jako proces-widmo blokujący port na współdzielonym serwerze; używaj `timeout` przy uruchamianiu w
tle w zadaniach nieinteraktywnych.

## 3. Przegląd poleceń i opcji istotnych w praktyce

| Polecenie/flaga | Działanie |
|---|---|
| `vite` | Uruchamia serwer deweloperski w bieżącym katalogu (szuka `index.html`). |
| `vite build` | Buduje produkcyjną paczkę do `dist/` (albo `build.outDir` z configu). |
| `vite preview` | Serwuje lokalnie **już zbudowaną** paczkę z `dist/` — do sprawdzenia, jak zachowa się produkcyjny build przed wdrożeniem (dev server i preview używają różnego kodu wewnętrznie, więc coś działającego w dev nie zawsze działa identycznie w preview/produkcji). |
| `--port N` | Konkretny port zamiast domyślnego 5173. |
| `--strictPort` | Błąd zamiast automatycznego szukania kolejnego wolnego portu, gdy podany port jest zajęty — ważne w automatyzacji, żeby wiedzieć na pewno, na jakim porcie serwer wystartował. |
| `--host [adres]` | Nasłuchiwanie na wszystkich interfejsach (nie tylko `localhost`) — potrzebne, jeśli coś z zewnątrz kontenera/piaskownicy ma się połączyć; domyślnie serwer dev jest widoczny tylko lokalnie. |
| `-c, --config plik` | Wymusza konkretny plik configu zamiast domyślnego szukania `vite.config.*`. |
| `-m, --mode nazwa` | Tryb (`development`/`production`/własny) — wpływa na to, który plik `.env.<mode>` jest wczytywany i jaką wartość ma `import.meta.env.MODE`. |
| `--base ścieżka` | Publiczna ścieżka bazowa (np. `/podstrona/`) — wpływa na wszystkie odwołania do zasobów w zbudowanym `index.html`. |
| `--force` | Ignoruje cache pre-bundlowania zależności i buduje je od nowa — pomocne przy dziwnych błędach po zmianie wersji zależności bez wyczyszczenia cache. |
| `-l, --logLevel` | `info`/`warn`/`error`/`silent` — przydatne do wyciszenia hałaśliwego wyjścia w logach automatyzacji. |
| `vite build --watch` | Przebudowuje przy każdej zmianie pliku, bez serwera — do integracji z zewnętrznym watcherem plików. |

## 4. Konfiguracja: `vite.config.js`

```js
import { defineConfig } from "vite";

export default defineConfig({
  base: "/podstrona/",           // ścieżka bazowa przy wdrożeniu w podkatalogu domeny
  server: {
    proxy: { "/api": "http://127.0.0.1:9999" }, // przekierowanie żądań API w developmencie
  },
  build: {
    outDir: "dist-prod",
    sourcemap: true,             // mapy źródeł do debugowania produkcji
  },
});
```

Zmienne środowiskowe dostępne w kodzie klienta muszą mieć przedrostek `VITE_` (bezpieczeństwo —
zapobiega przypadkowemu wyciekowi sekretów serwerowych do kodu przeglądarki): plik `.env` z
`VITE_API_URL=...` trafia do `import.meta.env.VITE_API_URL` w kodzie. Zmienne **bez** przedrostka
`VITE_` (np. sekrety serwerowe) nie są nigdy dołączane do zbudowanej paczki klienckiej.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026)

Katalog prób: `.../skille/vite/proby/projekt/`, minimalny projekt: `index.html` + `src/main.js` +
`src/powitanie.js`, `"type": "module"` w `package.json`.

**1. Wersja.**
```bash
vite --version
```
Wynik: `vite/8.3.0 linux-x64 node-v26.8.2`.

**2. Build produkcyjny bez configu (ustawienia domyślne).**
```bash
vite build
```
Wynik próby: `✓ 5 modules transformed`, `dist/index.html` 0,17 kB, `dist/assets/index-*.js` 0,75 kB
(gzip 0,43 kB), czas **109 ms**. Sprawdzaj po buildzie: kod wyjścia `0`, obecność `dist/index.html`,
rozmiary w podsumowaniu (gwałtowny wzrost rozmiaru chunka między buildami to sygnał przypadkowego
zaciągnięcia dużej zależności).

**3. Serwer deweloperski, sprawdzenie odpowiedzi i modułów ES na żywo.**
```bash
timeout 15 vite --port 5182 --strictPort &
sleep 2
curl -s http://127.0.0.1:5182/
curl -s http://127.0.0.1:5182/src/main.js
```
Wynik: `VITE v8.3.0 ready in 85 ms`; strona zawiera wstrzyknięty `<script src="/@vite/client">`
(klient HMR — hot module replacement); żądanie `src/main.js` zwraca kod z **przetransformowanymi**
ścieżkami importu (`./powitanie.js` → `/src/powitanie.js`) — potwierdza, że dev server serwuje moduły
ES bezpośrednio z transformacją w locie, bez wstępnego bundlowania całości.

**4. Podgląd zbudowanej paczki produkcyjnej (przed wdrożeniem).**
```bash
timeout 10 vite preview --port 5183 --strictPort &
sleep 1.5
curl -s http://127.0.0.1:5183/
```
Wynik: HTML z odnośnikami do zbudowanych, zminifikowanych plików w `assets/` (z hashem w nazwie dla
cache-bustingu: `index-B5qHQmr5.js`) — **zawsze** sprawdzaj przez `preview`, nie tylko przez `dev`,
przed uznaniem builda za gotowy do wdrożenia — dev server i produkcyjny build to różne ścieżki kodu.

**5. Konfiguracja z bazową ścieżką (wdrożenie w podkatalogu, np. `danaco.pl/klient/`).**
```bash
npm install -D vite   # KONIECZNE dla configu z import { defineConfig } from "vite" — patrz sekcja 2
cat > vite.config.js << 'EOF'
import { defineConfig } from "vite";
export default defineConfig({ base: "/podstrona/", build: { outDir: "dist-prod", sourcemap: true } });
EOF
vite build
```
Wynik próby: instalacja lokalna `vite` — **4,2 s**, 34 MB w `node_modules`; build z configem —
wygenerował `dist-prod/index.html` z odnośnikami `/podstrona/assets/index-*.js` i `.css` zamiast
domyślnego `/assets/...` — potwierdza poprawne zastosowanie `base`. Dodatkowo powstał plik
`.map` (sourcemap) obok `.js` dzięki `sourcemap: true`.

**6. Zmienne środowiskowe `VITE_*` dostępne w kodzie klienta.**
```bash
echo "VITE_API_URL=https://api.danaco.local" > .env
echo 'console.log("API:", import.meta.env.VITE_API_URL, "MODE:", import.meta.env.MODE);' > src/env.js
echo 'import "./env.js";' >> src/main.js
vite build --mode production
```
Wynik: wartość `VITE_API_URL` wpisana bezpośrednio (jako literał) do zbudowanego JS — sprawdź
`grep VITE_API_URL dist-prod/assets/*.js`, żeby potwierdzić, że wartość faktycznie trafiła do paczki
(a nie że plik `.env` był w złym katalogu i zmienna wyszła jako `undefined`).

**7. Import CSS bezpośrednio w JS (Vite automatycznie wydziela arkusz stylów do osobnego pliku przy
buildzie).**
```bash
echo 'body { font-family: sans-serif; color: #222; }' > src/style.css
echo 'import "./style.css";' >> src/main.js
vite build
```
Wynik: dodatkowy plik `dist-prod/assets/index-*.css` w wyjściu obok `.js` — w developmencie CSS
wstrzykiwany jest przez `<style>` w locie (bez osobnego pliku), w buildzie produkcyjnym zawsze
wydzielony do osobnego pliku `.css` linkowanego w `index.html`.

**8. Proxy do lokalnego API w developmencie (uniknięcie problemów CORS podczas pracy nad frontendem).**
```js
// vite.config.js
server: { proxy: { "/api": "http://127.0.0.1:9999" } }
```
```bash
timeout 8 vite --port 5184 --strictPort &
sleep 1.5
curl -s http://127.0.0.1:5184/api/test
```
Wynik: `{"ok":true,"path":"/api/test"}` — żądanie do `/api/test` na porcie dev servera zostało
przezroczyście przekazane do backendu na porcie 9999. Standardowy wzorzec przy pracy nad frontendem i
backendem Danaco jednocześnie na tym samym serwerze — unika CORS bez modyfikacji kodu backendu.

**9. Wymuszenie konkretnego portu i błąd przy zajętości (bezpieczne dla automatyzacji).**
```bash
vite --port 5184 --strictPort
```
Bez `--strictPort` Vite przy zajętym porcie **automatycznie** szuka kolejnego wolnego i uruchamia się
tam — dobre dla dewelopera przy klawiaturze, złe dla skryptu automatyzacji, który musi wiedzieć na
pewno, gdzie serwer nasłuchuje. Zawsze używaj `--strictPort` w zadaniach nieinteraktywnych agenta.

**10. Wygaszenie hałaśliwego logowania w automatyzacji.**
```bash
vite build --logLevel error
```
Zostawia w wyjściu tylko realne błędy, pomijając podsumowanie rozmiarów i informacje — przydatne, gdy
skrypt agenta i tak parsuje wynik strukturalnie (kod wyjścia + zawartość `dist/`), nie tekst logu.

**11. Wymuszenie przebudowy cache zależności po problemach z pre-bundlowaniem.**
```bash
vite build --force
```
Użyj, gdy po zmianie wersji zależności albo dodaniu nowego pakietu build zachowuje się nieoczekiwanie
(np. używa starej wersji modułu) — czyści cache pre-bundlowania (`node_modules/.vite`) i buduje od
zera.

**12. Zamknięcie procesów dev/preview po zakończeniu zadania (obowiązkowe na współdzielonym serwerze).**
```bash
kill $DPID 2>/dev/null; wait 2>/dev/null
```
**Zawsze rób to jawnie** po każdym teście z serwerem w tle — proces Vite nasłuchujący na porcie, który
nie dostanie sygnału zamknięcia, zajmuje port dla kolejnych zadań na tym samym serwerze
współdzielonym. `timeout N vite ...` jako dodatkowe zabezpieczenie na wypadek, gdyby `kill` się nie
powiódł.

## 6. Jakość, wydajność, pułapki

**Wydajność na CPU:** start dev servera ~85 ms niezależnie od wielkości projektu (bo Vite nie
bundluje na starcie — kluczowa różnica względem starszych bundlerów typu webpack). Build produkcyjny
dla małego projektu testowego: 36–250 ms; dla dużych systemów web Danaco (200+ podstron, wiele
komponentów) czas rośnie proporcjonalnie do liczby modułów, ale silnik Rolldown (Rust) w Vite 8 jest
zauważalnie szybszy niż starszy Rollup (JS) używany w Vite ≤ 5 — jeśli projekt klienta ma
`"vite": "^5"` w `package.json`, licz się z różnicą wydajności i (rzadko) drobnymi różnicami w
zachowaniu wobec lokalnie zainstalowanej wersji 8 na serwerze.

**Typowe błędy i naprawa:**
- `[UNRESOLVED_IMPORT] Could not resolve 'vite'` w `vite.config.js` — brak lokalnej instalacji `vite`
  w projekcie mimo globalnej binarki na serwerze (patrz sekcja 2, krytyczna pułapka). Napraw:
  `npm install -D vite`.
- Strona działa w `vite` (dev) ale nie w `vite preview`/na produkcji — częsty powód to kod zależny od
  zachowania dev servera (np. import bez rozszerzenia pliku działający tylko dzięki transformacji na
  żywo) albo brak `base` dopasowanego do rzeczywistej ścieżki wdrożenia. Zawsze testuj przez
  `preview` przed uznaniem za gotowe.
- Zmienna środowiskowa `undefined` w kodzie klienta — brak przedrostka `VITE_` (bezpieczeństwo,
  celowe ograniczenie) albo plik `.env` w złym katalogu (musi być w katalogu głównym projektu, tam
  gdzie `vite.config.js`/`package.json`, nie w `src/`).
- Port zajęty przy starcie serwera na współdzielonym serwerze — użyj `--strictPort`, złap błąd,
  wybierz inny port zamiast pozwalać Vite cicho przeskoczyć na kolejny (utrudnia to potem
  przewidywalne łączenie się z serwerem ze skryptu).
- Osierocony proces dev/preview po zakończonym zadaniu — sprawdź `ps aux | grep vite`, zakończ ręcznie
  (patrz przepis 12).

**Poziom jakości:** dla wdrożeń Danaco zawsze buduj z `sourcemap: true` w środowisku testowym (ułatwia
debugowanie zgłoszeń błędów z produkcji), ale rozważ wyłączenie/ukrycie sourcemapów w finalnym
wdrożeniu publicznym, jeśli kod źródłowy nie ma być jawnie dostępny. Ustawiaj `base` świadomie zgodnie
z docelową ścieżką URL — błędny `base` to najczęstsza przyczyna „strona działa lokalnie, nie działa po
wdrożeniu" (brakujące/złe ścieżki do assetów).

## 6a. Kryteria dobrego builda i trzy sprawdzone pułapki Vite 8 (02.10.2026)

**Kryteria**: kod wyjścia 0; `tsc --noEmit` osobno (Vite nie zatrzymuje się na błędach typów);
rozmiary chunków porównane z poprzednim buildem (gwałtowny wzrost = przypadkowo dociągnięta
zależność); duże, rzadko zmieniane biblioteki w osobnym chunku; leniwe ładowanie ekranów
(`import()` → osobny plik, w próbie `panel-*.js` 0,05 kB); `base` zgodne z adresem wdrożenia;
żadnych sekretów w paczce; sprawdzenie przez `vite preview`, nie `vite`.

**1. Zmienne środowiskowe — co trafia do paczki.** Próba: `.env` z `VITE_API_URL=https://api.klient.pl`
i `TAJNE=nie-powinno-wyciec`, kod `console.log(import.meta.env.VITE_API_URL, import.meta.env.TAJNE,
import.meta.env.MODE)`:

```bash
vite build                  # w paczce: console.log(`https://api.klient.pl`, void 0, `production`)
vite build --mode staging   # z .env.staging: console.log(`https://staging.api.klient.pl`, void 0, `staging`)
grep -c nie-powinno-wyciec dist/assets/*.js      # 0
```

Zmienne `VITE_*` są **wklejane jako tekst do publicznego JS** — to konfiguracja, nie sekrety.
Klucze API, hasła, tokeny trzyma backend; `envPrefix` zmieniaj tylko świadomie (np. `PUBLIC_`).

**2. Podział kodu: `rolldownOptions` i `codeSplitting`.** W Vite 8.3 `build.rollupOptions` jest
przestarzałe (`@deprecated Use rolldownOptions instead` w typach, jeszcze działa), a `manualChunks`
w formie obiektu kończy budowę błędem `TypeError: manualChunks is not a function`. Aktualna forma:

```js
build: { rolldownOptions: { output: { codeSplitting: { groups: [{ name: "vendor", test: /node_modules/ }] } } } }
```

Szczegóły i przykład: `references/wzorce-konfiguracji.md`.

**3. Globalny `vite` a config z `import { defineConfig } from "vite"`** — bez lokalnej instalacji
w projekcie budowa kończy się `[UNRESOLVED_IMPORT] Could not resolve 'vite'` (sprawdzone ponownie).
`npm install -D vite` w projekcie (cache npm w `/danaco-nexus/danaco-cache`).

## 7. Łączenie z innymi programami i weryfikacja wyniku

Typowa kolejność: `npm ci` → `tsc --noEmit` (kontrola typów, niezależna od builda Vite) → `eslint .` →
`vite build` → `vite preview` (ręczna/automatyczna kontrola wzrokowa albo `playwright` na serwerze
preview) → `lighthouse`/`pa11y` na adresie z `vite preview` (audyt wydajności/dostępności zbudowanej,
realnej paczki, nie kodu źródłowego z dev servera — wyniki na dev serverze byłyby niemiarodajne, bo
brak minifikacji/code splittingu). Weryfikacja wyniku builda: kod wyjścia `0`, obecność
`dist/index.html`, rozsądne rozmiary chunków w podsumowaniu (`vite build` samo raportuje kB i gzip),
`curl` do serwera `preview` zwraca `200` i poprawny HTML.

## 8. Licencja

Vite: licencja MIT (zespół Vite/VoidZero) — wolna do użytku komercyjnego. Rolldown (bundler
wewnętrzny): licencja MIT.

## 9. Materiały uzupełniające

`references/wzorce-konfiguracji.md` — konfiguracje dla React/Vue/Svelte (wtyczki `@vitejs/plugin-*`),
code splitting ręczny w Vite 8 (`build.rolldownOptions.output.codeSplitting`), optymalizacja zależności
(`optimizeDeps`), oraz wdrożenie wielu aplikacji Vite pod różnymi podścieżkami jednej domeny Danaco.
