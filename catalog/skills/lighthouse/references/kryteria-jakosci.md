---
skill: lighthouse
danaco-id: danaco-id-1034
program: lighthouse
plik: references/kryteria-jakosci.md
temat: "progi liczbowe Core Web Vitals i kategorii, budżet wydajności, lista kontrolna przed oddaniem"
---

# Kryteria jakości

Kiedy czytać ten plik: gdy trzeba ustalić, czy wynik jest dobry, ustawić budżet w zleceniu albo w CI,
przygotować listę kontrolną oddania.

## Progi metryk (profil telefon, Lighthouse 13)

| Metryka | Dobry | Wymaga poprawy | Zły | Waga w wyniku wydajności |
|---|---|---|---|---|
| LCP | ≤ 2500 ms | 2500–4000 ms | > 4000 ms | 25 |
| CLS | ≤ 0,1 | 0,1–0,25 | > 0,25 | 25 |
| TBT (zastępnik INP) | ≤ 200 ms | 200–600 ms | > 600 ms | 30 |
| FCP | ≤ 1800 ms | 1800–3000 ms | > 3000 ms | 10 |
| Speed Index | ≤ 3400 ms | 3400–5800 ms | > 5800 ms | 10 |

Wagi wynikają z raportu 13.4.1 (sprawdzone na JSON). TBT i LCP ważą razem 55 punktów, dlatego
pierwszych poprawek szuka się w JavaScripcie i największym elemencie, nie w minifikacji CSS.
INP w realnym ruchu: ≤ 200 ms dobry, > 500 ms zły; Lighthouse w trybie nawigacji go nie mierzy.

## Budżet wydajności

Wzór w `assets/budzet.json`, czytany przez `scripts/roznica.py --budzet`:

| Klucz | Próg | Uzasadnienie |
|---|---|---|
| `wydajnosc` | 90 (minimum) | pasmo „dobry” Lighthouse |
| `lcp_ms` | 2500 | próg Google |
| `cls` | 0,1 | próg Google |
| `tbt_ms` | 200 | próg Google |
| `fcp_ms` | 1800 | próg Google |
| `si_ms` | 3400 | próg Lighthouse |
| `waga_b` | 500000 | strona informacyjna; sklep ze zdjęciami 1,5 MB, aplikacja 1 MB: ustal z klientem |

Progi stawia się z zapasem względem pomiaru na obciążonym serwerze (rozrzut 5–10 punktów), a nie
na samej granicy, bo kontrola w CI będzie wtedy migotać. Dla `lhci assert` te same liczby wpisuje się
jako `categories:performance` ≥ 0,9 i `largest-contentful-paint` ≤ 2500 (patrz `integracje.md`).

## Kategorie deterministyczne

| Kategoria | Cel oddania | Uwaga |
|---|---|---|
| dostępność | 100 | Lighthouse sprawdza podzbiór reguł axe; wynik 100 nie jest zgodnością z WCAG, pełny audyt: `pa11y`, `axe`, skill `playwright` |
| SEO | ≥ 95 | `document-title`, `meta-description`, `canonical`, `hreflang` dla wersji językowych |
| dobre praktyki | ≥ 95 | HTTPS i nagłówki wymagają produkcji; na localhost audyt HTTPS jest pomijany |
| agentic-browsing | informacyjnie | tylko dwa audyty mają wagę (drzewo dostępności, CLS) |

## Po czym poznać wynik słaby mimo dobrej liczby

- Wynik 100 dla strony z pustym `<body>` albo przekierowaniem na logowanie.
- LCP świetny, bo największym elementem jest tekst, a zdjęcie główne ładuje się po ośmiu sekundach
  (patrz audyt `lcp-discovery-insight` i zrzut oglądany oczami).
- TBT zero, bo ciężki skrypt uruchamia się dopiero po interakcji, której Lighthouse nie wykonuje.
- Wynik zdobyty przez ukrycie treści (`display:none` do `load`).

## Lista kontrolna przed oddaniem

1. Zmierzono wersję produkcyjną, profil telefon i komputer, mediana 3–5 przebiegów.
2. Każda metryka w budżecie albo wyjątek opisany z przyczyną.
3. `roznica.py` pokazuje poprawę większą niż szum; brak regresji innych metryk.
4. Zrzut strony po zmianach obejrzany w 3 szerokościach (`playwright`).
5. Lista nieudanych audytów (`nieudane-audyty.py`) przejrzana; pozostałe mają uzasadnienie.
6. Raport HTML dołączony; informacja o charakterze syntetycznym pomiaru.
7. Kontrola w CI (`lhci assert`) z tymi samymi progami.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `references/kryteria-jakosci.md`
