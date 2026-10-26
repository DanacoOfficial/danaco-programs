---
skill: lhci
danaco-id: danaco-id-1033
program: lhci
plik: references/metryki-i-naprawy.md
temat: "Progi Core Web Vitals, wagi metryk, profile telefonu i komputera, mapa audyt → naprawa, laboratorium a teren, raport"
---

# Metryki Lighthouse i co z nimi robić

Kiedy czytać ten plik: gdy z raportu trzeba przejść do poprawek: co znaczą metryki i ich wagi, który audyt naprawia się czym, dlaczego profil telefonu i komputera dają różne wyniki, czego laboratorium nie widzi.

## 1. Core Web Vitals i metryki laboratoryjne

| Metryka | Dobra | Do poprawy | Zła | Co mierzy | W laboratorium |
|---|---|---|---|---|---|
| LCP (Largest Contentful Paint) | ≤ 2,5 s | ≤ 4 s | > 4 s | kiedy widać główną treść | mierzony |
| INP (Interaction to Next Paint) | ≤ 200 ms | ≤ 500 ms | > 500 ms | reakcja na interakcje | brak – przybliżenie: **TBT** (≤ 200 ms) |
| CLS (Cumulative Layout Shift) | ≤ 0,1 | ≤ 0,25 | > 0,25 | przesunięcia układu | tylko w czasie śladu (patrz §4) |
| FCP, Speed Index | ≤ 1,8 s / ≤ 3,4 s | | | pierwsze malowanie / tempo wypełniania | mierzone |

Wynik `performance` (Lighthouse 12) to ważona suma: TBT 30 %, LCP 25 %, CLS 25 %, FCP 10 %, SI 10 %.
Dlatego 500 ms długiego zadania po `load` obniżyło performance z 74 do 44.

## 2. Profil pomiaru

| | mobile (domyślny) | desktop (`settings.preset: desktop`) |
|---|---|---|
| ekran | 412×823, DPR 1,75 | 1350×940, DPR 1 |
| sieć/CPU | symulowane: RTT 150 ms, ~1,6 Mb/s, CPU ×4 | RTT 40 ms, 10 Mb/s, CPU ×1 |
| zastosowanie | strony publiczne (Google ocenia mobile) | panele, aplikacje biurowe |

Na tej samej stronie (wersja „przed” z 02.10.2026): mobile performance 44 / LCP 5256 ms / TBT 1841 ms;
desktop 75 / 963 ms / 412 ms. Raportuj zawsze profil.

## 3. Mapa: audyt → przyczyna → naprawa

| Audyt / okazja | Typowa przyczyna | Naprawa |
|---|---|---|
| `render-blocking-resources` | `<script>` bez `defer`, CSS z obcego hosta w `<head>` | `defer`/`type=module`, krytyczny CSS inline, reszta asynchronicznie; obce czcionki – lokalnie z `font-display: swap` |
| `modern-image-formats`, `uses-optimized-images`, `image-delivery-insight` | JPEG/PNG 2400 px, jakość 95 | WebP/AVIF (`cwebp`, `avifenc`), jakość 70–80, `-strip` |
| `uses-responsive-images` | jeden duży plik dla wszystkich ekranów | `srcset` z 600/800/1200w + `sizes` zgodne z CSS (pamiętaj o DPR 1,75–3) |
| `lcp-discovery-insight`, `prioritize-lcp-image` | obraz LCP odkrywany późno lub bez priorytetu | `fetchpriority="high"` na `<img>` I na `<link rel=preload>`; nigdy `loading="lazy"` dla LCP |
| `unsized-images`, CLS | obraz/iframe/reklama/baner bez zarezerwowanego miejsca | `width`/`height` lub `aspect-ratio`, `min-height` dla wstawianych banerów |
| `total-blocking-time`, `long-tasks`, `bootup-time` | ciężki JS na głównym wątku | podział zadań (`scheduler.yield`, `setTimeout`), mniej JS, praca w Web Workerze, code splitting |
| `unused-javascript`, `unused-css-rules` | biblioteki ładowane całe | tree-shaking, import dynamiczny, `knip`/`depcruise` do martwego kodu |
| `third-party-summary` | analityka, czaty, widżety | ładuj po interakcji/opóźniony, budżet `resource-summary:third-party:count` |
| `font-display` | tekst niewidoczny do załadowania fontu | `font-display: swap`, preload jednego kluczowego kroju, podzbiory (`narzedzia-krojow`) |
| `uses-long-cache-ttl`, `cache-insight` | brak nagłówków cache | `Cache-Control: max-age=31536000, immutable` dla zasobów z hashem (serwer/CDN, nie build) |
| `errors-in-console` | 404 (często `favicon.ico`), wyjątki JS | dodać brakujące zasoby, naprawić wyjątki |
| `image-alt`, `button-name`, `link-name`, `color-contrast`, `html-has-lang` | dostępność | atrybuty i kontrast ≥ 4,5:1; pełny audyt WCAG – program `pa11y` |
| `viewport`, `document-title`, `meta-description` | brak metadanych | `<meta name=viewport …>`, tytuł i opis |

## 4. Laboratorium a teren – granice wiarygodności

- **CLS:** przesunięcie 300 ms po `load` – mobile CLS 0,000, desktop 0,144, prawdziwa przeglądarka
  (PerformanceObserver, `$SKILL_DIR/scripts/cls-terenowy.mjs`) 0,186 (sprawdzone 02.10.2026). Lighthouse liczy
  CLS tylko w oknie śladu; przesunięcia po interakcji/przewinięciu widać dopiero w terenie (CrUX,
  biblioteka `web-vitals`).
- **INP** nie istnieje w laboratorium – TBT jest jego przybliżeniem przy ładowaniu.
- **Zmienność:** wyniki na współdzielonym serwerze wahają się; dlatego 3 przebiegi i mediana,
  progi z zapasem (np. LCP 2500 przy typowym 900 ms), porównania na tej samej maszynie.
- Strona lokalna ≠ produkcja: brak CDN, HTTP/2, kompresji, cache – audyty serwerowe (`uses-http2`,
  `cache-insight`, `uses-text-compression`) oceniaj na stagingu/produkcji.

## 5. Raport dla klienta

Profil (mobile/desktop), liczba przebiegów, kategorie, LCP/TBT/CLS/FCP, waga i liczba żądań, 3–5
największych okazji z szacunkiem ms, lista naprawionych i świadomie pominiętych audytów, porównanie
przed/po (`$SKILL_DIR/scripts/porownaj-raporty.py --markdown`), zastrzeżenie lab vs teren.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lhci` · danaco-id-1033 · plik `references/metryki-i-naprawy.md`
