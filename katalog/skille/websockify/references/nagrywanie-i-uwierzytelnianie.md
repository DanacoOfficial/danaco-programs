---
skill: websockify
danaco-id: danaco-id-0363
program: websockify
plik: references/nagrywanie-i-uwierzytelnianie.md
temat: "Nagrywanie sesji (--record) i uwierzytelnianie podstawowe (--auth-plugin, --web-auth): format pliku, zakres ochrony, sprawdzone odpowiedzi HTTP"
---

# Nagrywanie sesji i uwierzytelnianie w websockify

## Kiedy czytać ten plik

Czytaj go, gdy trzeba zachować zapis ruchu mostu do analizy, gdy most ma wymagać nazwy użytkownika i hasła albo
gdy strona noVNC serwowana przez `--web` nie może być dostępna bez logowania. Zapisy sprawdzono na serwerze
(websockify 0.13.0) na moście do usługi `echo-tcp.py`, z klientem Pythona wysyłającym uzgodnienie ręcznie.

## Nagrywanie: --record

`websockify --record=nagr 127.0.0.1:PORT 127.0.0.1:CEL` zapisuje każdą sesję do osobnego pliku `nagr.NUMER`
(pierwsza sesja to `nagr.1`); w dzienniku pojawia się wiersz `Recording to '…/nagr.*'`. Plik jest fragmentem
JavaScriptu z tablicą ramek, każda ramka ma prefiks z kierunkiem i czasem:

```
var VNC_frame_data = [
'}1}abc',
'{2{ABC',
'EOF'];
```

`}` oznacza ramkę od klienta do celu (`abc`), `{` ramkę od celu do klienta (`ABC`), liczba to czas w milisekundach.
Nagranie zawiera surowe dane sesji, więc przy VNC obejmuje też odpowiedź na wyzwanie hasła i zawartość ekranu;
przechowuj je jak dane poufne (plik 0600) i usuń po analizie.

## Uwierzytelnianie podstawowe: --auth-plugin

`websockify --auth-plugin BasicHTTPAuth --auth-source jan:haslo 127.0.0.1:PORT 127.0.0.1:CEL` wymaga nagłówka
`Authorization: Basic …` przy uzgodnieniu WebSocket. Sprawdzone odpowiedzi:

| Żądanie | Odpowiedź |
|---|---|
| uzgodnienie WebSocket bez nagłówka | `401 Unauthorized` i `WWW-Authenticate: Basic realm="Websockify"` |
| uzgodnienie ze złym hasłem | `401 Unauthorized` |
| uzgodnienie z poprawnym hasłem | `101 Switching Protocols` |

Przeglądarka z noVNC nie dołącza nagłówka `Authorization` do uzgodnienia WebSocket sama; ten tryb nadaje się dla
klientów, które nagłówek ustawiają (skrypty), albo za pośrednikiem HTTP (Caddy), który dodaje uwierzytelnianie
przed websockify.

## Strona z --web nie jest chroniona domyślnie

Wtyczka uwierzytelniania obejmuje tylko uzgodnienie WebSocket. Przy `--web KATALOG` bez dodatkowej opcji pliki
serwowane z katalogu są dostępne bez logowania (`/index.html` i `/sekret.txt` dały `200` bez nagłówka). Opcja
`--web-auth` obejmuje także serwer plików:

| Żądanie | Odpowiedź z `--web-auth` |
|---|---|
| `/index.html` i `/sekret.txt` bez nagłówka | `401 Unauthorized` |
| te same ścieżki z poprawnym nagłówkiem | `200 OK` |
| uzgodnienie WebSocket z poprawnym nagłówkiem | `101 Switching Protocols` |

Nie umieszczaj w katalogu `--web` niczego poza klientem noVNC; nieistniejąca ścieżka daje `404`.

## Uwagi do stosowania

- Uwierzytelnianie podstawowe wysyła hasło w nagłówku bez szyfrowania; bez `--cert`/`--key` (TLS) albo bez
  tunelu SSH nie wychodzi poza `127.0.0.1`.
- Dane uwierzytelniające `--auth-source` są widoczne w liście procesów; w skrypcie trzymaj je w zmiennej z
  pliku 0600 i nie zapisuj w historii.
- `--heartbeat`, `--ssl-only` i `--verify-client` są w pomocy programu (`websockify --help`), ale nie były
  sprawdzane na tym serwerze.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `websockify` · danaco-id-0363 · plik `references/nagrywanie-i-uwierzytelnianie.md`
