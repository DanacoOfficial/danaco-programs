# Metodyka testów wydajności – jak myśli specjalista

## 1. Rodzaje testów i pytania, na które odpowiadają

| Typ (`-e TYP=` w `scripts/scenariusz.js`) | Kształt ruchu | Pytanie | Typowy czas |
|---|---|---|---|
| `dym` | 5/s × 10 s | czy scenariusz i cel w ogóle działają? | 10 s, przy każdym PR |
| `obciazenie` | rampa do RPS, stałe RPS | czy przy spodziewanym ruchu spełniamy SLO? | 5–30 min |
| `stres` | RPS, potem 2×RPS | co się dzieje powyżej planu – degradacja łagodna czy zapaść? | 10–30 min |
| `skok` | nagle 3×RPS na 20 s i powrót | czy usługa wraca do normy po skoku (kampania, mailing)? | 1–5 min |
| `wytrzymalosc` (soak) | stałe RPS długo | wycieki pamięci, rosnące kolejki, rotacja logów, pule połączeń | 1–8 h |
| `przelom` (breakpoint) | rampa liniowa aż do załamania | jaka jest pojemność i gdzie jest „kolano”? | do załamania |

Kolejność przy nowej usłudze: dym → przełom (pojemność) → obciążenie przy 50–70 % pojemności (SLO) →
stres/skok (zachowanie powyżej) → wytrzymałość przed dużym wdrożeniem.

## 2. Model otwarty vs zamknięty

- **Zamknięty** (`vus`/`duration`, `ramping-vus`): N użytkowników robi pętlę; gdy usługa zwalnia,
  użytkownicy czekają i **tempo samo spada** – test zaniża problem („koordynowane pomijanie”).
- **Otwarty** (`constant-arrival-rate`, `ramping-arrival-rate`): żądania przychodzą w zadanym
  tempie niezależnie od czasu odpowiedzi – jak prawdziwi klienci z internetu. Gdy usługa nie nadąża,
  k6 dokłada VU, a gdy ich brakuje – rejestruje `dropped_iterations` (przykład 03:
  1365 pominiętych, `Insufficient VUs, reached 600`). Do SLO i pojemności używaj modelu otwartego.
- Zamknięty ma sens dla ruchu „wewnętrznego” o stałej liczbie klientów (np. 20 kas w sklepie).

## 3. Dobór liczby VU (prawo Little’a)

`VU ≈ tempo [żądań/s] × czas iteracji [s]`. Przy 150/s i 20 ms → 3 VU; przy 300/s i 3 s (zatkana
usługa) → 900 VU. `preAllocatedVUs` ustaw na spodziewane, `maxVUs` na 2–3× – rosnąca liczba VU
w raporcie jest objawem kolejki w usłudze (przykład 02: 3 → 51 → 154 → 339 VU przy ~200/s).

## 4. Progi = SLO zapisane w kodzie

```js
thresholds: {
  'http_req_duration{expected_response:true}': ['p(95)<300', 'p(99)<800'],   // tylko udane odpowiedzi!
  http_req_failed: ['rate<0.01'],
  checks: ['rate>0.99'],                         // poprawność TREŚCI, nie tylko status
  dropped_iterations: ['count<10'],              // generator nadążał – inaczej wynik niewiarygodny
  'http_req_duration{name:/api/koszyk}': ['p(95)<500'],   // osobne SLO dla operacji
}
```
- Percentyle, nie średnia: średnia 20 ms może ukrywać 5 % żądań po 3 s.
- Czas TYLKO udanych odpowiedzi: przy „connection refused” czasy wynoszą 0 ms i próg czasu przechodzi
  (sprawdzone 02.10.2026) – złapie to wyłącznie `http_req_failed`.
- `abortOnFail` + `delayAbortEval` w długich testach: nie męcz usługi, która już przegrała.
- Wartości progów z wymagań biznesowych (umowa SLA, budżet Core Web Vitals po stronie API), nie
  z „tego, co wyszło wczoraj”.

## 5. Realizm scenariusza

- **Mieszanka ruchu** jak w produkcji (np. 80 % katalog, 15 % szczegóły, 5 % koszyk) – osobne
  scenariusze (`exec`) z własnymi tempami; dane z logów (`mitmproxy`, logi serwera).
- **Dane testowe zróżnicowane** (`SharedArray` z CSV) – ten sam produkt w kółko testuje pamięć
  podręczną, nie bazę.
- **Myślenie użytkownika** (`sleep` 1–5 s) tylko w modelu zamkniętym; w otwartym tempo daje executor.
- **Rozgrzewka** – pierwsze 10–30 s (JIT, pule połączeń, cache) nie wchodzi do oceny (rampa, `delayAbortEval`).
- **Nagłówki jak przeglądarka/aplikacja** (kompresja, `Accept`), logowanie w `setup()` (token raz,
  nie w każdej iteracji – chyba że testujesz logowanie).

## 6. Wiarygodność pomiaru

- Generator i usługa na tym samym hoście konkurują o CPU (Nexus: 32 rdzenie dzielone przez 8
  agentów) – wyniki porównawcze tylko z tych samych warunków; duże testy uzgodnij.
- Sprawdź generator: `dropped_iterations` = 0, CPU k6 < 70 % (`top`), `--discard-response-bodies`
  przy dużych odpowiedziach.
- Powtórz 3× i podaj rozrzut; różnica < 10 % między wersjami to zwykle szum.
- Monitoruj usługę równolegle (CPU, pamięć, połączenia DB, kolejki) – k6 mówi „że” zwalnia,
  metryki usługi mówią „dlaczego” (dalej: `profilery-wydajnosci`).

## 7. Interpretacja wykresu „tempo vs czas”

| Obraz | Znaczenie |
|---|---|
| tempo rośnie, p95 płaskie | zapas pojemności |
| tempo przestaje rosnąć, p95 rośnie lawinowo, błędów 0 | nasycenie, kolejka (przykład 02: ~200/s) – pojemność znaleziona |
| p95 rośnie, pojawiają się 5xx/timeouty | przeciążenie bez kontroli przyjęć – dodać limit/429, autoskalowanie |
| błędy natychmiast przy małym ruchu | błąd funkcjonalny/konfiguracji – to nie test wydajności, wróć do `hurl` |
| p95 rośnie powoli w teście wytrzymałości | wyciek (pamięć, połączenia, pliki) |
| po skoku czasy nie wracają do normy | brak odbudowy (kolejki, wyczerpana pula) |

Pojemność robocza do deklaracji: 70–80 % ostatniego zdrowego tempa przed kolanem.

## 8. Raport dla klienta

Cel i typ testu, środowisko (wersja, sprzęt, dane), kształt ruchu, wynik vs progi (p95/p99, błędy,
tempo osiągnięte vs zadane, pominięte iteracje), wykres/tabela okien, pojemność i kolano, wąskie
gardło (jeśli zdiagnozowane), rekomendacje. Liczby z bieżącego przebiegu, nie z pamięci.
