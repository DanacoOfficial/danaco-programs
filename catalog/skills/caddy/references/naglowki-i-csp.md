---
skill: caddy
danaco-id: danaco-id-0254
program: caddy
plik: references/naglowki-i-csp.md
temat: "Nagłówki bezpieczeństwa i CSP w Caddy: wyliczanie polityki ze strony, HSTS, pomiar skanerami i kontrola nagłówków"
---

# Nagłówki bezpieczeństwa i CSP

**Kiedy czytać ten plik.** Gdy piszesz lub oceniasz blok `header` witryny, ustawiasz CSP albo HSTS, albo masz uzasadnić ocenę nagłówków. Wzorcem jest serwer Caddy Nexusa: `danaco-nexus.pl` ma w MDN Observatory A+ (115 pkt, 12 z 12 testów, `csp-implemented-with-no-unsafe`, sprawdzone 10.10.2026).

## Zestaw i po co każdy

| Nagłówek | Wartość startowa | Dlaczego |
|---|---|---|
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | przeglądarka nie próbuje HTTP; rok to próg ocen; `preload` dopiero po decyzji właściciela, bo trudno go cofnąć |
| `Content-Security-Policy` | patrz niżej | jedyny nagłówek, który realnie zatrzymuje wstrzyknięty skrypt |
| `X-Content-Type-Options` | `nosniff` | przeglądarka nie zgaduje typu; wymaga poprawnego `Content-Type` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | pełny adres nie wycieka do obcych |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | wyłącza funkcje, których strona nie używa; dopisz inne, jeśli używa |
| `Cross-Origin-Opener-Policy` | `same-origin` | izoluje okno od otwartych z obcych stron |
| usunięty `Server` | `-Server` w bloku `header` | mniej informacji dla skanera |
| `X-Frame-Options` | zbędny przy `frame-ancestors` w CSP | dodawaj tylko dla starych przeglądarek |

Caddy dodaje `Vary: Accept-Encoding` przy kompresji i `Alt-Svc: h3` przy HTTP/3 (UDP na tym samym porcie).

## CSP: wylicz, nie przepisuj

1. `scripts/inline-csp.sh KATALOG` zlicza skrypty inline, bloki `<style>`, atrybuty `style=` i `on…=` oraz obce domeny. Na stronie Nexus Home: 0, 0, 0, 0 i ani jednej obcej domeny w kodzie ładowanym przez stronę (odnośniki `<a>` są poza CSP).
2. Zero inline pozwala na politykę restrykcyjną:

```
default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self';
connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'
```

3. Obca domena (API, czcionki, analityka) trafia do jednej dyrektywy, której dotyczy: `connect-src 'self' https://api.przyklad.pl`. Nigdy `*`, nigdy `https:`.
4. Inline jest nieuniknione (stary widget)? W kolejności preferencji: przenieś do pliku; skrót `'sha256-…'` dla pojedynczego bloku; nonce generowany per żądanie (Caddy: `{http.request.uuid}` nie wystarcza do HTML statycznego, bo treść się nie zmienia). `'unsafe-inline'` w `script-src` pozbawia CSP sensu.
5. Wdrożenie ostrożne: najpierw `Content-Security-Policy-Report-Only` ze stroną otwartą w przeglądarce, potem zamiana na wersję wiążącą. Zablokowane zasoby widać w konsoli przeglądarki (`securitypolicyviolation`); `lighthouse` w kategorii bezpieczeństwa też je zgłasza.
6. Pomiar: `scripts/kontrola-naglowkow.sh URL` zwraca `OK`/`BRAK` dla siedmiu wymagań (HSTS, CSP, nosniff, Referrer-Policy, Permissions-Policy, COOP, `Vary`) oraz sprawdza brak `Server` i brak `unsafe-*`. Wynik `7/7` to próg, nie ocena końcowa.

## Pomiar skanerem

- **Observatory** (`mdn-http-observatory-scan domena.pl`): wymaga publicznej nazwy z domeną najwyższego poziomu i portu 443. Odrzuca `localhost` (`hostname must have at least a host and TLD`), a dla `strona.localhost:PORT` ignoruje port. Dlatego na stronie próbnej używasz `kontrola-naglowkow.sh`, a skaner uruchamiasz na domenie własnej po wdrożeniu, za zgodą właściciela. Wynik JSON: `scan.grade`, `scan.score`, `tests.<nazwa>.pass`.
- **testssl** (`testssl --quiet --color 0 --warnings batch -h host:port`): sekcja nagłówków pokazuje HSTS w dniach, brak banera `Server` i listę nagłówków bezpieczeństwa; działa także na porcie próbnym z certyfikatem wewnętrznym.
- **lighthouse**: ocena „best practices” i CSP z poziomu przeglądarki, skill `lighthouse`.

## Pułapki

- Nagłówek `header` w bloku `handle_errors` ustawiany osobno: odpowiedzi 404 też mają mieć nagłówki bezpieczeństwa (w szablonie `import naglowki` stoi poza `handle_errors`, więc obejmuje obie ścieżki; sprawdź `curl -s -D - /nie-ma`).
- `Content-Security-Policy` z cudzysłowami: w Caddyfile cały nagłówek w podwójnym cudzysłowie, pojedyncze cudzysłowy CSP w środku.
- `header` bez `defer` nie zadziała na nagłówek ustawiany przez zaplecze: Caddy najpierw wykonuje `header`, potem proxy może go nadpisać. Do wymuszenia nad zapleczem: `header >Nazwa wartość` (prefiks `>` odkłada ustawienie po odpowiedzi zaplecza) albo `reverse_proxy { header_down -Nazwa }`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `caddy` · danaco-id-0254 · plik `references/naglowki-i-csp.md`
