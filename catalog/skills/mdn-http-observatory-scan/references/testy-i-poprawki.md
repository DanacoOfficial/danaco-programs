---
skill: mdn-http-observatory-scan
danaco-id: danaco-id-1309
program: mdn-http-observatory-scan
plik: references/testy-i-poprawki.md
temat: "Dwanaście testów MDN HTTP Observatory: kary i premie punktowe, kody wyników, zalecane nagłówki, poprawki w Caddy, kolejność wdrażania"
---

# Testy MDN HTTP Observatory i poprawki

## Kiedy czytać ten plik

Czytaj, gdy wynik skanu wskazuje test niezaliczony (`pass: false`) albo niską ocenę i trzeba dobrać nagłówek, jego
wartość oraz kolejność poprawek, a także gdy planujesz konfigurację nagłówków w Caddy lub aplikacji.

## Jak liczone są punkty

Wynik zaczyna się od 100 i zmienia się o modyfikatory testów (pole `scoreModifier` w wyniku). Premie dodatnie
(do +10) wchodzą do sumy tylko wtedy, gdy suma kar nie spadła poniżej 90 punktów — premia nie naprawia wielu poważnych
braków. Ocena: 100 i więcej A+, 90–99 A, 85 A−, 80 B+, 70–79 B, 65 B−, 60 C+, 50–59 C, 45 C−, 40 D+, 30–39 D, 25 D−,
niżej F. Kod przyczyny testu stoi w `tests.<nazwa>.result`.

## Testy, kary i poprawki

| Test | Najcięższe kary (kod wyniku) | Co ustawić |
|---|---|---|
| `content-security-policy` | −25 brak (`csp-not-implemented`), −25 tylko `Report-Only` (`csp-not-implemented-but-reporting-enabled`), −25 błędna składnia, −20 `unsafe-inline` lub `data:` w `script-src`, −20 zasoby po HTTP, −10 `unsafe-eval` | `Content-Security-Policy` z `default-src 'none'`/`'self'`, `script-src` bez `unsafe-inline`, `form-action 'self'`, `frame-ancestors`, `base-uri 'self'`; premia +10 przy `default-src 'none'` bez `unsafe-*` |
| `cookies` | −40 sesja bez `Secure`, −30 sesja bez `HttpOnly`, −20 brak `Secure`, −20 błędny lub brak `SameSite` przy ciasteczku anty-CSRF | `Secure; HttpOnly; SameSite=Lax` (lub `Strict`) dla ciasteczek sesji; brak ciasteczek daje 0 |
| `cross-origin-resource-sharing` | −50 dostęp uniwersalny (`Access-Control-Allow-Origin: *` z danymi uwierzytelnionymi) | konkretne źródła zamiast `*` w API z uwierzytelnianiem |
| `redirection` | −20 brak przekierowania na HTTPS, −20 nie na HTTPS, −20 nieprawidłowy certyfikat, −10 pierwsze przekierowanie nie na HTTPS, −5 przekierowanie na inny host | `http://host` → `https://host` jednym skokiem na ten sam host |
| `referrer-policy` | −5 niebezpieczna wartość lub błąd | `Referrer-Policy: strict-origin-when-cross-origin` (albo `no-referrer`); premia +5 za wartości prywatne |
| `strict-transport-security` | −20 brak, −20 błędny nagłówek, −10 `max-age` krótszy niż 6 miesięcy | `Strict-Transport-Security: max-age=31536000; includeSubDomains`; `preload` po zgłoszeniu domeny; premia +5 przy liście preload |
| `subresource-integrity` | −50 zewnętrzne skrypty po HTTP bez SRI, −20 SRI, ale skrypty zewnętrzne po HTTP, −5 zewnętrzne skrypty po HTTPS bez SRI | atrybut `integrity` i `crossorigin` na skryptach z cudzych domen albo skrypty tylko z własnej domeny |
| `x-content-type-options` | −5 brak lub błąd | `X-Content-Type-Options: nosniff` |
| `x-frame-options` | −20 brak lub błąd | `X-Frame-Options: DENY` lub `SAMEORIGIN`, albo `frame-ancestors` w CSP; premia +5 |
| `cross-origin-resource-policy` | −5 błędna wartość | `Cross-Origin-Resource-Policy: same-origin` lub `same-site`; premia +10 |
| `cross-origin-opener-policy` | −5 błędna wartość | `Cross-Origin-Opener-Policy: same-origin`; premia +10 |
| `cross-origin-embedder-policy` | −5 błędna wartość | `Cross-Origin-Embedder-Policy: require-corp` lub `credentialless`; premia +10; wymaga zgodności osadzonych zasobów |

Brak nagłówka CORP, COOP i COEP nie jest karany (0 punktów), ale wdrożenie daje premie. Gdy strona główna nie
daje się sparsować jako HTML, biblioteka odejmuje dodatkowo 20 punktów (wynik „html not parseable”).

## Kolejność wdrażania

1. **Przekierowanie i HSTS** — HTTP → HTTPS jednym skokiem oraz `Strict-Transport-Security`. Najtańsze, bez ryzyka dla aplikacji.
2. **Proste nagłówki** — `X-Content-Type-Options`, `X-Frame-Options` lub `frame-ancestors`, `Referrer-Policy`.
3. **Ciasteczka** — flagi `Secure`, `HttpOnly`, `SameSite` ustawiane w aplikacji.
4. **CSP** — najpierw `Content-Security-Policy-Report-Only` z raportowaniem, potem egzekwowanie; wymaga usunięcia skryptów
   i stylów w treści albo nonce/hash. To zmiana z największym ryzykiem złamania strony — wdrażaj etapami.
5. **COOP, CORP, COEP** — po stabilizacji CSP; COEP potrafi zablokować osadzone zasoby i reklamy.

## Przykład nagłówków w Caddy

```
header {
  Strict-Transport-Security "max-age=31536000; includeSubDomains"
  X-Content-Type-Options "nosniff"
  X-Frame-Options "SAMEORIGIN"
  Referrer-Policy "strict-origin-when-cross-origin"
  Content-Security-Policy "default-src 'self'; frame-ancestors 'self'; base-uri 'self'; object-src 'none'"
}
```

Nagłówki ustawiaj w konfiguracji serwera przez repozytorium konfiguracji, nie przez ręczną edycję pliku na serwerze. Po
wdrożeniu powtórz skan, porównaj `score` i listę niezaliczonych testów, a w raporcie podaj ocenę przed i po.

## Porównanie przed i po

```bash
mdn-http-observatory-scan host > przed.json
# po wdrożeniu poprawek
mdn-http-observatory-scan host > po.json
python3 -c "
import json
for plik in ('przed.json', 'po.json'):
    s = json.load(open(plik))['scan']
    print(plik, s['grade'], s['score'], 'niezaliczone', s['testsFailed'])"
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mdn-http-observatory-scan` · danaco-id-1309 · plik `references/testy-i-poprawki.md`
