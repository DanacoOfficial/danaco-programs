---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/site-verification.md
temat: "Kontrola jakości witryny złożonej z Kitu: budowa, HTML, linki, dostępność, wydajność, wygląd, typowe błędy"
---

# Kontrola jakości witryny z Danaco Web Kit

## Kiedy czytać ten plik

Czytaj go po złożeniu witryny skryptem `scripts/zloz-witryne.sh` albo ręcznym przepisem, przed oddaniem
witryny klientowi, gdy `pnpm build` albo kontrola HTML zgłasza błędy oraz gdy trzeba rozstrzygnąć, czy błąd
leży w projekcie czy w samym Kicie.

## Pomiar skryptem paczki

`scripts/kontrola-witryny.cjs` robi zrzuty w trzech szerokościach i mierzy przepełnienie, h1, `alt`, kontrast, zakazane napisy i konsolę w trybie jasnym i ciemnym; progi i sposób czytania wyniku: `references/quality-criteria.md`. Poniższa tabela to kontrole dodatkowe na całej witrynie.

## Pomiar na witrynie testowej

Sprawdzone 02.10.2026 na `danaco-nexus`: preset `saas` z motywem `saas-bright`. Wyszukiwanie natychmiastowe,
instalacja 3,2 s, budowa 9,8 s, 96 stron.

| Kontrola | Polecenie | Wynik na witrynie testowej |
|---|---|---|
| budowa bez błędów | `pnpm build; echo $?` | 0, 96 stron |
| poprawność HTML | `vnu --errors-only --skip-non-html dist 2>&1 \| grep -v 'CSS:'` | 866 zgłoszeń CSS to fałszywe alarmy; poza CSS: 12 zgłoszeń „h3 not allowed as child of span” na `/integracje` |
| linki wewnętrzne | `lychee --offline --root-dir "$PWD/dist" --no-progress dist` | 9024 linki, 0 błędów, 0,2 s |
| dostępność | `pa11y --standard WCAG2AA "file://$PWD/dist/index.html"` | „No issues found!” |
| resztki presetu | `grep -rli NAZWA_Z_PRESETU dist \| wc -l` | 0 po podmianie treści |
| wygląd | `shot-scraper` albo Playwright: zrzut 360 px i 1440 px, tryb jasny i ciemny | brak poziomego przewijania, czytelne CTA |
| wydajność | `lighthouse`, cel co najmniej 90 dla wydajności i dostępności | do sprawdzenia na witrynie klienta |

## Jak czytać wynik vnu

`vnu` nie zna nowoczesnych właściwości CSS (`animation-timeline`, `animation-range` używanych w animacjach
przewijania), więc zgłasza setki błędów CSS, które są fałszywymi alarmami. Filtruj wiersze zaczynające się
od `CSS:` i oceniaj tylko błędy HTML.

Znany błąd w samym Kicie: typ podstrony `integrations.astro` umieszcza `h3` wewnątrz `span` (12 zgłoszeń
na `/integracje`). Błędy znalezione w Kicie zgłaszaj koordynatorowi, bo Kit jest wspólny. W projekcie popraw
kopię.

## Kolejność kontroli

1. `pnpm build`: kod wyjścia 0 i liczba stron zgodna z `site.yaml`.
2. Treść: brak nazwy fikcyjnej firmy presetu w `content`, `site.yaml` i `dist`.
3. HTML: `vnu` z filtrem CSS.
4. Linki: `lychee` w trybie offline na `dist`.
5. Dostępność: `pa11y` na stronie głównej i kilku stronach reprezentatywnych.
6. Wygląd: zrzuty dla szerokości 360 i 1440 px, w trybie jasnym i ciemnym.
7. Wydajność: `lighthouse`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `szukaj` niczego nie znajduje | przeszukuje tylko Kit | `--kolekcja` albo `--rodzaj blok` |
| `pnpm install --offline`: `Failed to resolve ... package mirror` | brak metadanych w pamięci podręcznej | `pnpm install --prefer-offline` |
| budowa nie widzi sekcji albo motywu | niepoprawione ścieżki w `global.css`, `tsconfig.json`, `danaco.config.mjs` | przepis ze skryptu `zloz-witryne.sh` |
| strona wygląda jak kilka różnych stron | bloki z kolekcji bez przepisania na tokeny | przepisz na kontrakt Kitu |
| w witrynie klienta nazwa „Planora” | treść presetu nie podmieniona | `grep -ri` przed oddaniem |
| setki błędów CSS w `vnu` | nowoczesne właściwości CSS | filtruj `CSS:` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/site-verification.md`
