---
skill: lhci
danaco-id: danaco-id-1033
program: lhci
plik: references/konfiguracja-i-asercje.md
temat: "Polecenia lhci, lighthouserc.json, zbieranie z serwerem i logowaniem, asercje, preset, budżet zasobów, assertMatrix, agregacja"
---

# Konfiguracja lighthouserc, asercje, presety, budżety

Kiedy czytać ten plik: gdy piszesz albo poprawiasz `lighthouserc.json`: zbieranie (adresy, serwer, logowanie), asercje i presety, budżet zasobów, różne progi dla podstron, agregację przebiegów.

Sprawdzone 28.09.2026 (przepisy podstawowe) i 02.10.2026 (lhci 0.15.1, Lighthouse 12.6.1 w środku).

## 1. Polecenia

| Polecenie | Działanie |
|---|---|
| `lhci autorun` | collect + assert + upload z `lighthouserc.json` w katalogu bieżącym – zwykły wybór |
| `lhci collect` | N przebiegów na URL → `.lighthouseci/lhr-*.json|html` |
| `lhci assert` | progi na wynikach z `.lighthouseci/` (bez ponownego audytu – szybkie strojenie progów) |
| `lhci upload` | `target: filesystem` (katalog z `manifest.json` i raportami), `temporary-public-storage` (publiczny link – NIE dla stron klientów), `lhci` (własny serwer) |
| `lhci healthcheck` | Chrome widoczny, katalog zapisywalny, konfiguracja znaleziona |
| `lhci open`, `wizard`, `server` | interaktywne/usługowe – poza pracą agenta |

Zawsze `env -u DISPLAY lhci …` (zmienna DISPLAY jest ustawiona na serwerze; wspólny ekran bywa
zawieszony). Wyniki w `.lighthouseci/` katalogu bieżącego – uruchamiaj w katalogu roboczym.

## 2. Struktura `lighthouserc.json`

```json
{"ci": {
  "collect": {
    "staticDistDir": "dist",                         // lhci sam wystawia katalog i znajduje *.html
    "url": ["http://127.0.0.1:19033/index.html"],   // albo konkretne adresy
    "startServerCommand": "python3 -u -m http.server 19033 --bind 127.0.0.1 --directory dist",
    "startServerReadyPattern": "Serving HTTP",      // -u: bez buforowania wyjścia, inaczej timeout 10 s
    "numberOfRuns": 3,                              // mediana z 3; 1 = szybki rekonesans
    "settings": {"preset": "desktop", "chromeFlags": "--headless=new --no-sandbox", "skipAudits": ["uses-http2"]}
  },
  "assert": { … §3 … },
  "upload": {"target": "filesystem", "outputDir": "wyniki/lhci"}
}}
```
- `staticDistDir` – najprostsze dla statycznych buildów (Vite/Astro/Hugo); port losowy, sprząta sam.
- `startServerCommand` – gdy strona wymaga serwera (SSR, `vite preview`, `next start`); lhci zabija
  proces po teście (sprawdzone: port wolny po zakończeniu).
- Strony za logowaniem: `puppeteerScript` (skrypt logujący przed audytem) + `settings.disableStorageReset: true`.
- `--collect.X` / `--assert.X` / `--upload.X` w wierszu poleceń nadpisują plik (używa tego
  `$SKILL_DIR/scripts/kontrola-lhci.sh`).

## 3. Asercje

```json
"assert": {
  "preset": "lighthouse:no-pwa",                  // lighthouse:recommended | lighthouse:no-pwa | lighthouse:all
  "assertions": {
    "categories:performance": ["error", {"minScore": 0.9}],
    "largest-contentful-paint": ["error", {"maxNumericValue": 2500, "aggregationMethod": "median-run"}],
    "resource-summary:image:size": ["error", {"maxNumericValue": 40960}],
    "resource-summary:third-party:count": ["error", {"maxNumericValue": 0}],
    "image-delivery-insight": ["warn", {"minScore": 0.5}],
    "uses-http2": "off"
  }
}
```
- Poziomy: `error` (kod 1), `warn` (tylko raport), `off`.
- Rodzaje: `minScore` (0–1), `maxNumericValue` (ms, bajty, CLS), `maxLength` (liczba elementów –
  np. nieoptymalnych obrazów).
- `aggregationMethod`: `median-run` (domyślnie dla liczb), `optimistic` (najlepszy przebieg),
  `pessimistic` (najgorszy – sprawdzone: LCP 901,7 ms z wartości 901,7/900,9/901,4), `median`.
- `assertMatrix` – różne progi dla różnych URL (`matchingUrlPattern`), np. strona główna ostrzej,
  panel klienta łagodniej (sprawdzone).
- **Budżet zasobów:** albo `"budgetsFile": "budzet.json"`, albo asercje – **nie oba**:
  `Error: Cannot use both budgets AND assertions` (sprawdzone). Zalecane: asercje
  `resource-summary:<typ>:size|count` (typy: `total`, `document`, `script`, `stylesheet`, `image`,
  `font`, `media`, `other`, `third-party`). `budgetsFile` samodzielnie działa (sprawdzone: `image.size`
  33027 > 20480 → kod 1).
- **Preset = lista decyzji.** Po pierwszym przebiegu każdy czerwony audyt: napraw albo obniż/wyłącz
  z komentarzem w PR, dlaczego.
- Identyfikatory audytów zmieniają się między wersjami Lighthouse (12.x: `viewport` = brak meta
  viewport; `meta-viewport` = blokowanie powiększania; nowe `*-insight`). Sprawdź listę:
  `python3 -c "import json;print(list(json.load(open('lhr.json'))['audits']))"`.

## 4. Kody wyjścia i pułapki konfiguracji

- `lhci assert`/`autorun`: 0 – progi spełnione, 1 – asercja `error` nieudana albo brak asercji
  (`Error: No assertions to use`).
- `assert` bez `--config` **sam wczytuje** `lighthouserc.json`/`.lighthouserc.json` z katalogu
  bieżącego – w testach używaj `--no-lighthouserc` albo czystego katalogu.
- `manifest.json` z `isRepresentativeRun` powstaje przy `upload` (filesystem), nie przy `collect`.
- Nie sprawdzaj kodu wyjścia przez potok (`lhci … | tail`) – dostaniesz kod `tail`.
- `--method psi` (PageSpeed Insights) wymaga publicznego URL i klucza API – nie dla buildów lokalnych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lhci` · danaco-id-1033 · plik `references/konfiguracja-i-asercje.md`
