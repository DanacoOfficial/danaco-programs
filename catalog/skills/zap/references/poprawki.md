---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/poprawki.md
temat: "Z alertu do poprawki: nagłówki bezpieczeństwa, CSP, ciasteczka, XSS, SQL injection, wersja serwera"
---

# Z alertu do konkretnej poprawki

Kiedy czytać ten plik: gdy masz alert i piszesz poprawkę; po poprawce uruchom ten sam plan i porównaj.

## Zasada

Poprawiaj **przyczynę w kodzie lub konfiguracji**, nie objaw. Dodanie nagłówka `X-XSS-Protection` nie naprawia XSS;
zamiana apostrofu na pusty ciąg nie naprawia SQL injection. Po każdej poprawce: ten sam skan, alert ma zniknąć,
a funkcja nie może się zepsuć (CSP potrafi zablokować własne skrypty strony).

## Nagłówki — komplet dla strony HTML

| Nagłówek | Wartość | Alert, który znika |
|---|---|---|
| `Content-Security-Policy` | `default-src 'self'; frame-ancestors 'none'; form-action 'self'` | 10038 CSP not set, brak `form-action` i `frame-ancestors` |
| `X-Frame-Options` | `DENY` (lub `frame-ancestors 'none'` w CSP) | 10020 anty-clickjacking |
| `X-Content-Type-Options` | `nosniff` | 10021 |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` (tylko HTTPS) | 10035 |
| `Referrer-Policy` | `no-referrer` albo `strict-origin-when-cross-origin` | brak polityki odsyłacza |
| `Permissions-Policy` | `geolocation=(), camera=(), microphone=()` | 10063 |
| `Cross-Origin-Opener-Policy`, `Cross-Origin-Resource-Policy`, `Cross-Origin-Embedder-Policy` | `same-origin`, `same-origin`, `require-corp` | 90004 izolacja źródeł; EMBEDDER tylko, gdy wszystkie zasoby go wspierają |
| `Server`, `X-Powered-By` | usuń lub zostaw sama nazwa | 10036, 10037 |

Warstwę nagłówków ustawiaj **raz, na serwerze brzegowym** (Caddy: `header` i `-Server`; szczegóły i test: skill `caddy`),
a nie w każdej aplikacji osobno. Aplikacja ustawia tylko to, co zależy od treści (CSP z `nonce`).

## CSP bez łamania strony

1. Zacznij od `Content-Security-Policy-Report-Only` z docelową polityką i zbierz naruszenia.
2. Skrypty i style inline zamień na pliki zewnętrzne albo `nonce` generowany na żądanie (nie stały). `unsafe-inline` w `script-src` unieważnia większość ochrony.
3. Dopisz tylko źródła, których strona realnie używa (`script-src 'self' https://cdn…`), nie `*`.
4. `frame-ancestors`, `form-action`, `base-uri` nie mają odpowiednika w `default-src` — wpisz je jawnie (alert „Failure to Define Directive with No Fallback”).
5. Sprawdź stronę w przeglądarce po zmianie (`playwright`: zrzut i konsola bez błędów CSP).

## Ciasteczka sesji

`Set-Cookie: sesja=…; Path=/; HttpOnly; Secure; SameSite=Strict` (na HTTP lokalnym bez `Secure`). `HttpOnly` zamyka
kradzież przez XSS, `SameSite` ogranicza CSRF, `Secure` zabrania wysyłki po HTTP. Prefiks `__Host-` wymusza `Secure` i `Path=/`.
W Flasku: `SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE`, `SESSION_COOKIE_SAMESITE`.

## Formularz bez tokenu CSRF (10202)

Alert o pewności niskiej, ale dla formularzy zmieniających stan prawdziwy. Poprawka: losowy token na sesję w polu ukrytym
(`csrf_token`), sprawdzany po stronie serwera przy każdym żądaniu zmieniającym stan; uzupełnia go `SameSite=Strict` ciasteczka.
Formularz GET bez skutków ubocznych (wyszukiwarka) tokenu nie potrzebuje — to przykład alertu do odrzucenia z uzasadnieniem.

## XSS odbity (40012)

Przyczyna: dane z żądania trafiają do HTML bez kodowania. Poprawka: **kodowanie wyjścia zależne od kontekstu**
(HTML: `html.escape`; atrybut: cudzysłowy i kodowanie; URL: `quote`; JS: `json.dumps` do bloku danych), najlepiej
silnikiem szablonów z automatycznym escapowaniem. Zła poprawka: usuwanie słowa `script` (omijalne), filtr czarnej listy.
Defensywnie: CSP bez `unsafe-inline`.

```python
# złe:  f"<p>Wyniki dla: {q}</p>"
# dobre:
import html
f"<p>Wyniki dla: {html.escape(q)}</p>"
```

## SQL injection (40018)

Przyczyna: dane z żądania sklejone z zapytaniem. Poprawka: **zapytania parametryzowane**, nie escapowanie.

```python
# złe:  db.execute("select * from zamowienia where id = %s" % id)
# dobre:
db.execute("select * from zamowienia where id = ?", (id,))
```

Dodatkowo: konto bazy tylko z potrzebnymi uprawnieniami, ogólny komunikat błędu klientowi (szczegóły do dziennika),
walidacja typu (`id` jako liczba całkowita). Nazwy tabel i kolumn z danych wejściowych nie da się parametryzować —
użyj listy dozwolonych wartości.

## Wersja serwera i błędy

`Server: SimpleHTTP/0.6 Python/3.12` (10036) pomaga dobrać exploit — ukryj. Ślad stosu i komunikat bazy w
odpowiedzi (90022) zastąp ogólnym tekstem i identyfikatorem błędu w dzienniku.

## Skan potwierdzający

```bash
python3 "$SKILL_DIR/scripts/alerty.py" --porownaj przed/zap-raport.json po/zap-raport.json
```

Wynik: lista naprawionych, nowych i pozostałych. „Nowe” po poprawce to zwykle skutek uboczny (CSP odkrywa
kolejne dyrektywy) albo głębsze pokrycie — sprawdź każdy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/poprawki.md`
