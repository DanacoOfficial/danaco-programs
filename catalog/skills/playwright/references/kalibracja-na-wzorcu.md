---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/kalibracja-na-wzorcu.md
temat: "Kalibracja oceny na wzorcowej stronie Nexus Home"
---

# Kalibracja oceny na wzorcowej stronie

## Kiedy czytać ten plik

Gdy wynik oceny budzi wątpliwość, czy wpis jest usterką strony, czy artefaktem środowiska.


Ocenę uruchomiono na stronie Nexus Home (`/danaco-nexus/danaco-projects/danaco-nexus-1.0/nexus-home/kod/strona`,
tylko odczyt, serwowana statycznie przez `petla-wzroku.sh`). Strona jest wzorcem jakości wizualnej, a mimo to raport
niczego nie „zalicza” na zero. Uczy to czytać raport, a nie ślepo go wykonywać.

| Wpis raportu | Rozstrzygnięcie |
|---|---|
| HTTP 404 `/api/konto/sesja`, `_o.js` | artefakt serwowania statycznego: zaplecze i skrypt serwerowe nie istnieją pod `http.server`. Nie usterka strony; do pomiaru ścieżek z API użyj `webServer` w konfiguracji albo mocka `page.route` |
| tekst poniżej 12 px (1 element) | drobny druk (przypis); decyzja projektowa do zapisania, na zrzucie czytelny — wyjątek świadomy, nie poprawka na ślepo |
| cele dotyku poniżej 24 px (`input`, `a`) | pole wyboru zgody i linki w tekście: linki w zdaniu są wyłączone z reguły WCAG 2.5.8, pole wyboru warto powiększyć obszarem klikalnym etykiety |
| elementy interaktywne bez nazwy (`a`) | linki ikon lub logo bez tekstu: realna usterka do dopisania `aria-label` |
| hierarchia pisma rozchwiana (16 rozmiarów) | pismo płynne `clamp()` daje wartości pośrednie; liczy się, że na zrzucie widać cztery poziomy |
| kolejność Tab cofa się | menu w stopce lub nagłówku; sprawdź wzrokiem, czy kolejność jest logiczna |

Dwie rzeczy, które ten wzorzec pokazuje na zrzucie 1280 px (pełna strona, 7266 px wysokości): jeden punkt
ciężkości na początku (ogromny tytuł, jedno zdanie, dwa przyciski), rytm pionowy powtarzany w każdej sekcji
(etykieta nad sekcją, nagłówek, akapit, treść) i jeden mocny kolor akcji na ciemnych przyciskach. To są cechy,
których pomiary nie wykryją — je wychwytujesz osiem pytaniami z `petla-wzroku.md`.

## Zasada kalibracji

Przed pierwszym użyciem progów na nowym typie strony (aplikacja, panel, strona marketingowa) uruchom ocenę na
najlepszym znanym wzorcu tego typu i zapisz, które wpisy są artefaktami środowiska, a które realnymi
usterkami. Dopiero potem oceniaj własny wynik tą samą miarą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/kalibracja-na-wzorcu.md`
