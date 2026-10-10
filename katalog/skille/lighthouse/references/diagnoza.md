---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/diagnoza.md
temat: "objaw, przyczyna, naprawa dla LCP, CLS, TBT, wagi, dostępności, SEO i samego pomiaru"
---

# Diagnoza

Kiedy czytać ten plik: gdy `przyczyny.py` wskazał metrykę, a nie wiadomo, co z nią zrobić, albo gdy sam
pomiar zachowuje się dziwnie. Identyfikatory audytów w JSON: `audits[id]`.

## LCP (największy element, waga 25)

| Objaw w raporcie | Przyczyna | Naprawa |
|---|---|---|
| `lcp-discovery-insight`: brak `fetchpriority=high` | przeglądarka nie wie, że to zdjęcie ważne | `fetchpriority="high"` na elemencie LCP |
| ten sam audyt: `loading=lazy` na elemencie LCP | opóźnione żądanie | usuń `lazy` z pierwszego ekranu |
| `image-delivery-insight`: oszczędność w setkach KiB | obraz za duży lub zły format | WebP lub AVIF, `srcset`/`sizes`, wymiar docelowy; `cwebp`, `avifenc` |
| `lcp-breakdown-insight`: długie „element render delay” | skrypt lub CSS blokuje malowanie | `defer`, CSS krytyczny, mniej JS przed malowaniem |
| długie „time to first byte” | wolny serwer lub brak cache | kompresja i nagłówki cache na serwerze; to nie jest sprawa front-endu |
| elementem LCP jest obraz tła w CSS | przeglądarka odkrywa go późno | `<img>` z `fetchpriority` albo `<link rel="preload" as="image">` |
| `font-display-insight` | tekst LCP czeka na czcionkę | `font-display: swap`, preload czcionki, podzbiór WOFF2 |

## CLS (przesunięcia układu, waga 25)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `unsized-images` | obraz bez wymiarów | `width` i `height` lub `aspect-ratio` |
| `layout-shifts`: element wstrzyknięty skryptem | baner, pasek, reklama bez miejsca | `min-height` na kontenerze, renderowanie po stronie serwera |
| przesunięcie przy wczytaniu czcionki | inna szerokość czcionki rezerwowej | `size-adjust` i `font-display: optional` albo dobrana czcionka rezerwowa |
| przesunięcie po animacji | animacja `top`, `height`, `margin` | animuj `transform` i `opacity` |
| CLS wysoki tylko w teście, niski w realu | Lighthouse liczy do końca ładowania, nie sesji | `lhci` z `scripts/cls-terenowy.mjs` (skill `lhci`) |

## TBT (blokowanie, zastępnik INP, waga 30)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `long-tasks`: jedno zadanie setki ms | synchroniczne obliczenie, duży `JSON.parse`, hydracja | porcje po 8–10 ms (`setTimeout`, `scheduler.yield`), Web Worker |
| `bootup-time`: duży skrypt | pakiet z całą aplikacją | dzielenie kodu (`import()`), tree-shaking, usunięcie nieużywanych bibliotek |
| `third-parties-insight` | skrypty zewnętrzne (analityka, czat) | `--blocked-url-patterns` pokazuje koszt; ładowanie po interakcji, `defer` |
| TBT zero mimo ciężkiej aplikacji | praca zaczyna się po interakcji | zmierz INP w realnym ruchu albo skryptem Playwright |
| `legacy-javascript-insight`, `duplicated-javascript-insight` | niepotrzebne wypełnienia, powielone biblioteki | cel budowy `es2022`, jedna wersja biblioteki |

## Waga strony

`total-byte-weight` i `network-dependency-tree-insight`: łańcuch żądań zależnych. Najcięższe
zasoby najpierw (`image-delivery-insight`), potem skrypty. Obrazy z `ssimulacra2` ≥ 70 po kompresji
nie tracą widocznie jakości (skill `ssimulacra2`).

## Dostępność, SEO, dobre praktyki

| Audyt | Naprawa |
|---|---|
| `color-contrast` | tekst ≥ 4,5:1, duży ≥ 3:1; liczy `apca-kontrast` albo skill `tailwindcss` |
| `image-alt` | opis w `alt`; dekoracja `alt=""` |
| `html-has-lang`, `document-title`, `meta-description` | atrybut `lang`, tytuł, opis |
| `landmark-one-main`, `heading-order` | jeden `<main>`, nagłówki bez przeskoków |
| `errors-in-console` na prostej stronie | 404 na `/favicon.ico`: dodaj favikonę |
| `is-on-https` pominięty | na localhost normalne; audyt na produkcji |

## Sam pomiar

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Unable to connect to Chrome` | brak flag | `--chrome-flags="--headless --no-sandbox"` |
| wynik 31–48 dla tej samej strony | obciążony serwer | `mediana.py`, więcej przebiegów, pomiar poza szczytem |
| NO_FCP, NO_LCP | strona pusta lub treść pojawia się po zdarzeniu | sprawdź zrzut z raportu (`final-screenshot`) |
| kod 1, `Status code: 404` | zły adres | adres i port; `--ignore-status-code` tylko dla stron błędu |
| `-A` niezgodność ustawień | inny `--only-categories` niż przy `-G` | zawężaj zakres już przy zbieraniu |
| lhci i lighthouse dają różne liczby | wersje 12.6.1 i 13.4.1 | nie porównywać; ten sam program przed i po |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/diagnoza.md`
