---
skill: danaco-web-catalog
danaco-id: danaco-id-0099
program: danaco-web-catalog
plik: references/quality-criteria.md
temat: "Kryteria jakości witryny z gotowców: progi liczbowe pomiaru, rubryka wzrokowa i lista kontrolna przed oddaniem"
---

# Kryteria jakości witryny z gotowców

Kiedy czytać ten plik: przed oddaniem witryny albo sekcji i za każdym razem, gdy oceniasz wynik po zrzucie. „Wygląda dobrze”
nie jest kryterium; poniżej progi, które da się zmierzyć `kontrola-witryny.cjs` albo policzyć na zrzucie.

## Progi pomiaru (skrypt)

| Cecha | Próg | Skąd w pomiarze |
|---|---|---|
| przepełnienie poziome | 0 w szerokościach 375, 768, 1280 | `przepełnienie=nie` |
| nagłówek h1 | dokładnie 1 na stronę | `h1=1` |
| obrazy bez atrybutu `alt` | 0 | `alt-brak=0` |
| kontrast tekstu | ≥ 4,5:1, dla tekstu ≥ 24 px (albo ≥ 18,66 px i grubość ≥ 700) ≥ 3:1; w trybie jasnym i ciemnym | `kontrast<AA=0` |
| najmniejszy krój | ≥ 13 px (treść ≥ 16 px poza etykietami i metadanymi) | `min-krój` |
| napisy zakazane | 0 (nazwa fikcyjnej marki, „lorem”) | `zakazane=0` |
| atrybut `lang` | `pl` dla polskiej witryny | `lang=pl` |
| błędy konsoli i nieudane żądania | 0 | `konsola=0` |

Ostrzeżenie bez wpływu na kod wyjścia: `cele<40px` (liczba samotnych linków i przycisków mniejszych niż 40 × 40 px; ikony w nagłówku
i stopce są zwykle poprawne przez obszar klikalny, ale sprawdź je na telefonie).

Kontrast liczony skryptem pomija elementy z tłem w postaci obrazu lub gradientu (nie da się go zmierzyć z samego DOM). Takie miejsca
oceń wzrokiem na zrzucie: tekst na zdjęciu wymaga przyciemnienia nakładką (≥ 40%), nie cienia tekstu.

## Progi wzrokowe (zrzut, Read)

| Cecha | Próg |
|---|---|
| skala | największy element pierwszego ekranu ≥ 6 × treść na 1280 px (strona marki z hasłem typograficznym ≥ 7 ×) i ≥ 2,5 × na 375 px |
| akcent | 1–3 elementy na ekran, poniżej 5% powierzchni; drugi kolor tylko w jednej roli |
| promienie i cienie | trzy promienie i dwa cienie na stronie (tokeny motywu to zapewniają; nie dokładaj własnych) |
| rytm odstępów | odstępy między sekcjami równe (`--space-section`); wyjątek tylko dla sekcji odwróconej |
| odstęp sekcji w pionie | 64–128 px na telefonie, 96–160 px na komputerze |
| długość linii | 45–75 znaków w akapicie |
| pierwszy ekran | marka, jedno zdanie o rdzeniu i jedno główne CTA zaczynające się w obrębie ekranu 375 × 667 px (na 1280 × 800 px najlepiej też) |
| puste miejsca | brak pustych pól większych niż 200 px bez treści (typowy objaw sekcji bez danych) |

## Osiem pytań do zrzutu

1. Co widać najpierw i czy to właściwy element?
2. Czy po zasłonięciu nazwy da się odgadnąć branżę i ton?
3. Czy jest dokładnie jeden akcent koloru?
4. Czy na telefonie hero mieści nagłówek, zdanie i CTA w pierwszym ekranie?
5. Czy któryś element wygląda na atrapę (szary prostokąt, linie zamiast tekstu, ikona bez znaczenia)?
6. Czy tekst jest po polsku, bez angielskich resztek (menu, stopka, formularze, komunikaty)?
7. Czy tryb ciemny jest zaprojektowany, a nie odwrócony (obrazy, cienie, kolor akcentu)?
8. Czy rytm odstępów jest równy, a sekcje są oddzielone tłem albo odstępem, nie ramką?

Odpowiedź „nie” na pytania 1, 3 lub 5 to powód do kolejnej iteracji.

## Lista kontrolna przed oddaniem

- [ ] karta koncepcji w pięciu polach i zdanie na pierwszy ekran
- [ ] `pnpm build` kod 0, liczba stron zgodna z `site.yaml`
- [ ] `kontrola-witryny.cjs`: 0 błędów w trybie jasnym i ciemnym, na stronie głównej i 3 podstronach reprezentatywnych
- [ ] zrzuty 375, 768 i 1280 px obejrzane (Read na PNG), osiem pytań odpowiedzianych
- [ ] brak nazwy fikcyjnej marki: `grep -rli NAZWA content site.yaml dist | wc -l` daje 0
- [ ] strona główna z własnych sekcji (`replace: true`), bez tekstu domyślnego typu `home`
- [ ] kolor marki z `blok-marki.py` (kontrast na wszystkich tłach motywu)
- [ ] obrazy klienta z `alt`, żaden `Placeholder` w oddanej wersji
- [ ] `vnu` (z filtrem `CSS:`), `lychee`, `pa11y`, `lighthouse` (≥ 90 wydajność i dostępność) według `references/site-verification.md`
- [ ] raport: identyfikatory sekcji, motyw, preset, wynik pomiaru, lista zmian względem presetu

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-catalog` · danaco-id-0099 · plik `references/quality-criteria.md`
