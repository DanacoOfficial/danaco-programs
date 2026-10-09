---
name: lhci
description: "Pakiet kompetencji: Lighthouse CI (lhci 0.15.1 z Lighthouse 12.6.1) na serwerze Danaco Nexus – powtarzalne audyty wydajności, dostępności, SEO i dobrych praktyk stron z medianą przebiegów, progami (assert) i budżetami zasobów jako bramka przed publikacją. Uczy czytać Core Web Vitals (LCP, TBT jako przybliżenie INP, CLS), dobierać profil mobile/desktop, stroić preset jako listę świadomych decyzji, naprawiać typowe przyczyny (obrazy, render-blocking, długie zadania, przesunięcia układu, priorytet LCP), porównywać przed/po i rozpoznawać granice laboratorium (CLS po załadowaniu). Zawiera bramkę z podsumowaniem i okazjami, wzorcowy lighthouserc, porównanie raportów z wykrywaniem regresji i terenowy pomiar CLS. Użyj przy „sprawdź stronę przed wdrożeniem”, „bramka wydajności/dostępności w CI”, „dlaczego strona jest wolna na telefonie”, „porównaj wersje strony”, „budżet wagi strony”. Cały serwis naraz – unlighthouse-ci; pełny audyt WCAG – pa11y; obciążenie API – k6."
---

# Lighthouse CI – bramka jakości stron

`lhci` uruchamia Lighthouse kilka razy na każdej stronie, wybiera przebieg reprezentatywny (mediana),
sprawdza progi (`assert`) i zapisuje raporty. Kod 1 przy nieudanej asercji `error` → gotowa bramka
publikacji. Na Nexusie: `lhci` 0.15.1 (Lighthouse **12.6.1** w środku), Chrome z `/danaco-nexus/danaco-programs/bin/chrome`,
zawsze `env -u DISPLAY`.

## 1. Kiedy i po co

| Zadanie | Narzędzie |
|---|---|
| Bramka przed publikacją: progi kategorii, CWV, budżet wagi, 1–20 wskazanych stron | **lhci** |
| Diagnoza „dlaczego wolno” z listą okazji i szacunkiem zysku | **lhci** (raport JSON/HTML) |
| Porównanie wersji strony (przed/po, gałąź vs main) | **lhci** + `scripts/porownaj-raporty.py` |
| Jednorazowy raport bez progów | `lighthouse` (13.4.1 samodzielnie) |
| Cały serwis (crawl dziesiątek/setek podstron) | `unlighthouse-ci` |
| Formalna zgodność WCAG 2.1/2.2 AA | `pa11y` (+ axe w `playwright`) |
| Zachowanie funkcjonalne, responsywność w 3 silnikach | `playwright` |
| Wydajność API pod obciążeniem | `k6` |
| Dane terenowe (prawdziwi użytkownicy) | CrUX / `web-vitals`; w laboratorium – `scripts/cls-terenowy.mjs` dla CLS |

## 2. Model mentalny specjalisty

1. **Liczy się użytkownik na telefonie.** Domyślny profil mobile (412 px, DPR 1,75, wolna sieć,
   CPU ×4) jest bliższy rzeczywistości klienta niż szybki komputer; desktop dla paneli biurowych.
2. **Wynik performance to wagi metryk:** TBT 30 %, LCP 25 %, CLS 25 %, FCP 10 %, SI 10 %. Naprawiaj
   to, co waży i co pokazują okazje z największym szacunkiem ms.
3. **Mediana, nie pojedynczy pomiar.** 3 przebiegi, progi z zapasem; współdzielony serwer szumi.
4. **Preset to lista decyzji.** Każdy czerwony audyt: naprawa albo świadome `warn`/`off`
   z uzasadnieniem (DPR, serwer testowy bez cache, sprawa CDN) – zapisane w konfiguracji.
5. **Laboratorium ma granice.** INP nie istnieje (TBT go przybliża), CLS liczony tylko w oknie
   śladu (przykład: mobile 0,000, desktop 0,144, przeglądarka 0,186). Wnioski ważne – potwierdź inaczej.
6. **Budżet zasobów zapobiega regresjom** lepiej niż sam wynik: „obrazy ≤ 40 KiB, 0 skryptów stron
   trzecich” łamie się w PR, zanim spadnie performance.

## 3. Środowisko Nexusa (sprawdzone 02.10.2026)

- `env -u DISPLAY lhci …` zawsze (DISPLAY ustawiona, wspólny ekran bywa zawieszony).
- Lighthouse w lhci (12.6.1) ≠ samodzielny `lighthouse` (13.4.1) – nie mieszaj wyników.
- Czas: 1 strona × 3 przebiegi mobile ≈ 40 s; to ciężki proces przeglądarkowy – jeden naraz, `nice`.
- Serwer przez lhci: `python3 -u -m http.server …` (bez `-u` wzorzec gotowości nie pada → 10 s czekania).
- Raporty tylko `upload.target: filesystem` – nigdy `temporary-public-storage` dla stron klientów.

## 4. Przepisy

### A. Bramka przed publikacją strony statycznej
1. Zbuduj (`vite build`, `astro build`, `hugo`) do `dist/`.
2. `scripts/bramka-lhci.sh --dist dist` (wzorcowe progi `scripts/lighthouserc-wzor.json`: performance
   ≥ 0,9, accessibility ≥ 0,95, SEO ≥ 0,9, LCP ≤ 2500 ms, CLS ≤ 0,1, TBT ≤ 200 ms, waga ≤ 500 KiB,
   alt, tytuł, lang, viewport, kontrast).
3. Kod 0 → publikuj; kod 1 → lista nieudanych asercji i okazji w podsumowaniu, raporty HTML w `wyniki/lhci`.
4. Dla stron z serwerem (SSR/preview) i wielu adresów – `lighthouserc.json` z `startServerCommand`
   i `url[]` (przykład 02), `env -u DISPLAY lhci autorun`.

### B. Diagnoza i naprawa wolnej strony
1. `bramka-lhci.sh --dist … --wyniki przed` (mobile) i `--profil desktop --przebiegi 1`.
2. Okazje z podsumowania → tabela `references/metryki-i-naprawy.md` §3 (obrazy → formaty/srcset;
   render-blocking → defer/inline; TBT → podział zadań; CLS → zarezerwowane miejsce; LCP → priorytet
   i preload z `fetchpriority`).
3. Po poprawkach `--wyniki po` i `scripts/porownaj-raporty.py przed po [--markdown]` – tabela do raportu,
   kod 1 przy regresji. Wzorzec: `examples/01-strona-przed-po` (performance 44 → 100, LCP −83 %, waga −96 %).
4. CLS: dodatkowo `node scripts/cls-terenowy.mjs URL 3000`.

### C. Strojenie presetu i budżetu dla projektu
`preset: lighthouse:no-pwa` + `assertions` nadpisujące; budżet jako `resource-summary:<typ>:size|count`
(nie razem z `budgetsFile`); `assertMatrix` dla różnych progów per URL; po każdym przebiegu decyzja
naprawa/uzasadnione obniżenie. Szybkie strojenie progów bez ponownych audytów: `lhci assert --config=…`
na istniejących `.lighthouseci/`. Wzorzec drogi do zielonej bramki: `examples/02-serwer-i-budzet` (5 przebiegów).

### D. Regresje w CI
W PR: `bramka-lhci.sh` na buildzie gałęzi; raport `main` jako punkt odniesienia →
`porownaj-raporty.py main pr` (kategoria −5 pkt albo LCP/TBT +10 % i +100 ms = regresja).

## 5. Kryteria jakości efektu

- Profil i liczba przebiegów podane; wynik z mediany 3 przebiegów.
- Strona publiczna: performance ≥ 90, accessibility ≥ 95 (mobile), LCP ≤ 2,5 s, TBT ≤ 200 ms, CLS ≤ 0,1
  – albo jawne uzasadnienie odstępstwa.
- Każdy wyłączony/obniżony audyt ma pisemne uzasadnienie w konfiguracji lub raporcie.
- Budżet zasobów zdefiniowany (obrazy, skrypty, razem, strony trzecie).
- Raport przed/po z liczbami i największymi okazjami; zastrzeżenie lab vs teren.

## 6. Lista kontrolna przed oddaniem pracy

- [ ] `env -u DISPLAY`, raporty w `filesystem`, kod wyjścia sprawdzony bez potoku.
- [ ] Wynik bieżącego przebiegu wklejony (kategorie, LCP/TBT/CLS/FCP, waga, nieudane asercje).
- [ ] Mobile (strony publiczne) i – gdy istotne – desktop; CLS potwierdzony terenowo przy podejrzeniu.
- [ ] Decyzje o wyłączonych audytach opisane.
- [ ] Serwery testowe zatrzymane (`ss -ltn`), `.lighthouseci/` i katalogi prób usunięte (`rm -r`).

## 7. Łańcuchy z innymi programami katalogu

- **Bramka web:** `eslint` → `vitest` → build (`vite`) → `playwright` → **lhci** → `pa11y` → `regresja-wizualna`.
- **Obrazy:** okazje obrazowe → `kompresja-obrazow`/`magick`/`cwebp`/`avifenc`/`sharp` → **lhci** ponownie.
- **Czcionki:** `font-display`, podzbiory → `narzedzia-krojow`.
- **Martwy kod JS/CSS:** `unused-javascript` → `knip`, `depcruise`, `vite` (code splitting).
- **Cały serwis:** `unlighthouse-ci` (crawl) → najgorsze strony → **lhci** z progami na nich.
- **SEO treści:** `seo-tresc`; **WCAG:** `pa11y`; **wydajność API:** `k6`.

## 8. Nawigacja po pakiecie

| Sytuacja | Plik |
|---|---|
| Polecenia, `lighthouserc.json`, collect/serwer/logowanie, asercje, preset, budżet, assertMatrix, agregacja, pułapki konfiguracji | `references/konfiguracja-i-asercje.md` |
| Progi CWV, wagi, profile mobile/desktop, mapa audyt → naprawa, lab vs teren, raport | `references/metryki-i-naprawy.md` |
| Wersje i czasy na Nexusie, objaw → przyczyna → naprawa | `references/srodowisko-i-bledy.md` |
| Bramka z podsumowaniem i okazjami | `scripts/bramka-lhci.sh (--dist D | --url U…) [--config C] [--profil mobile|desktop] [--przebiegi 3] [--wyniki W]` |
| Wzorcowe progi | `scripts/lighthouserc-wzor.json` |
| Porównanie przed/po, wykrywanie regresji | `python3 scripts/porownaj-raporty.py PRZED PO [--markdown]` |
| CLS w prawdziwej przeglądarce | `node scripts/cls-terenowy.mjs URL [ms]` |
| Strona przed/po: diagnoza, naprawy, liczby, lekcja CLS | `examples/01-strona-przed-po/` (zasoby: `przygotuj.sh`) |
| Dwie podstrony, serwer z lhci, preset + budżet, 5 kroków do zielonej bramki | `examples/02-serwer-i-budzet/` |

Licencja: Apache 2.0 (Lighthouse CI i Lighthouse) – bez ograniczeń komercyjnych.
