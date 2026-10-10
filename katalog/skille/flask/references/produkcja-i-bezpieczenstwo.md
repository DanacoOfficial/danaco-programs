---
skill: flask
danaco-id: danaco-id-1079
program: flask
plik: references/produkcja-i-bezpieczenstwo.md
temat: "Flask w produkcji i bezpieczeństwo: serwer WSGI w środowisku projektu, Caddy, ciasteczka sesji, CSRF, nagłówki"
---

# Flask w produkcji i bezpieczeństwo

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy aplikacja ma opuścić serwer deweloperski: wybór serwera WSGI, ustawienia
za reverse proxy, ciasteczka, ochrona formularzy i nagłówki odpowiedzi.

## Dlaczego nie `flask run`

`flask run` to serwer deweloperski Werkzeug: jeden proces, brak ochrony przed wolnymi klientami i
komunikat „This is a development server”. Środowisko Sereny nie ma serwera WSGI (`gunicorn`, `waitress`
nie są zainstalowane), a `uvicorn` z katalogu `bin` pochodzi z innego środowiska i nie widzi Flaska.
Produkcja ma więc własne środowisko projektu:

```bash
uv venv .venv
uv pip install flask gunicorn
.venv/bin/gunicorn 'app:create_app()' --bind 127.0.0.1:PORT --workers 2
```

Pamięć podręczna uv jest w `/danaco-nexus/danaco-cache`; katalog `.venv` zakładasz w katalogu projektu.
Aplikacja słucha tylko na `127.0.0.1`, a TLS i publiczny adres obsługuje `caddy` z `reverse_proxy`.

## Za reverse proxy

Gdy Caddy przekazuje `X-Forwarded-Proto` i `X-Forwarded-For`, dodaj:

```python
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
```

Liczby `x_*` odpowiadają liczbie zaufanych proxy. Zaufanie nagłówkom jest bezpieczne tylko wtedy, gdy
aplikacja słucha wyłącznie na `127.0.0.1`; inaczej klient podszyje się pod dowolny adres.

## Ciasteczka sesji

| Ustawienie | Wartość produkcyjna |
|---|---|
| `SECRET_KEY` | losowy, co najmniej 32 bajty, z zmiennej środowiska |
| `SESSION_COOKIE_SECURE` | `True` (tylko HTTPS) |
| `SESSION_COOKIE_HTTPONLY` | `True` (domyślnie) |
| `SESSION_COOKIE_SAMESITE` | `"Lax"` |
| `PERMANENT_SESSION_LIFETIME` | krótki czas wygaśnięcia, np. `timedelta(hours=8)` |

Sesja Flaska jest podpisana, nie zaszyfrowana: klient widzi jej treść, więc nie przechowuj w niej danych
poufnych. Zmiana `SECRET_KEY` unieważnia wszystkie sesje.

## CSRF

Flask nie ma ochrony CSRF w rdzeniu, a `Flask-WTF` nie jest zainstalowany. Formularz zmieniający stan
potrzebuje własnego tokenu: wygeneruj `secrets.token_urlsafe(32)`, zapisz w `session`, wstaw jako ukryte
pole i porównaj przez `hmac.compare_digest` przy `POST`. Trasy API z uwierzytelnieniem nagłówkiem
`Authorization` (a nie ciasteczkiem) nie są podatne na CSRF.

## Nagłówki odpowiedzi

Dodaj w `@app.after_request`: `X-Content-Type-Options: nosniff`, `Referrer-Policy: same-origin`,
`Content-Security-Policy` bez `unsafe-inline` dla skryptów, a przy HTTPS `Strict-Transport-Security`.
Nagłówki bezpieczeństwa sprawdź narzędziem `curl -I` na żywej trasie.

## Dziennik i błędy

- W produkcji `DEBUG=False`; wyjątek daje ogólną stronę 500, szczegóły trafiają do dziennika.
- Dziennik: `app.logger` pisze na stderr; proces pod systemd trafia do `journalctl`.
- Własne strony błędów: `@app.errorhandler(404)` i `@app.errorhandler(500)` z komunikatem po polsku
  bez ujawniania ścieżek i śladu stosu.
- Limit rozmiaru żądania: `MAX_CONTENT_LENGTH` w bajtach, inaczej serwer przyjmie dowolnie duże pliki.

## Lista kontrolna przed wdrożeniem

1. Brak `debug=True` w kodzie i brak sekretów w repozytorium.
2. `SECRET_KEY` i ustawienia ciasteczek z tabeli powyżej.
3. Serwer WSGI w środowisku projektu, proces pod usługą systemd z limitem restartów.
4. `caddy` z `reverse_proxy 127.0.0.1:PORT`, `ProxyFix` zgodny z liczbą proxy.
5. `MAX_CONTENT_LENGTH`, walidacja wejścia, ucieczkowanie w szablonach.
6. Test `proba-http.sh` na wolnym porcie przed podłączeniem proxy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flask` · danaco-id-1079 · plik `references/produkcja-i-bezpieczenstwo.md`
