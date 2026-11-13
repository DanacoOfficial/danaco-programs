---
skill: openproject-run
danaco-id: danaco-id-1095
program: openproject-run
plik: references/api-i-administracja.md
temat: "Token API, API v3 OpenProject, konsola rails i konta administratora"
---

 
# API i administracja

## Kiedy czytać ten plik

Gdy automatyzujesz OpenProject skryptem, zakładasz projekty i konta albo musisz zmienić stan bazy poleceniem aplikacji.

## Token API

Tworzy go `scripts/token-api.sh KATALOG`. Mechanika: `openproject-run rails runner 'u = User.find_by!(login: "admin"); File.write(ENV.fetch("TOKEN_PLIK"), Token::API.create!(user: u).plain_value)'` z bezwzględną ścieżką w `TOKEN_PLIK` i `umask 077`. Runner pracuje w katalogu aplikacji: ścieżka względna zapisałaby token w `openproject/`. Wartość tokenu trzymaj w pliku 600 i podawaj poleceniom z pliku (`$(cat op.token)`), nie wypisuj.

## API v3

Adres: `http://HOST:PORT/api/v3`. Uwierzytelnianie Basic z nazwą użytkownika `apikey` i tokenem jako hasłem; konto i hasło dają 401.

```bash
T=$(cat op.token)
curl -s -u "apikey:$T" http://127.0.0.1:PORT/api/v3/users/me | jq '{_type, login, language}'
curl -s -u "apikey:$T" -X POST http://127.0.0.1:PORT/api/v3/projects \
  -H 'Content-Type: application/json' -d '{"name":"Wdrożenie CRM","identifier":"wdrozenie-crm"}'
curl -s -u "apikey:$T" http://127.0.0.1:PORT/api/v3/projects | jq '.total, [._embedded.elements[].identifier]'
```

Sprawdzone: `users/me` zwraca `User` z kontem `danaco-official` i językiem `pl`, `POST /projects` zwraca `Project`, lista po seedzie ma 3 projekty (dwa demonstracyjne i nowy). Odpowiedzi to HAL JSON: pola `_type`, `_links`, `_embedded`.

## Konsola i zadania

- `openproject-run rails runner 'KOD'` wykonuje kod w kontekście aplikacji (ok. 13 s na rozruch Rails).
- `openproject-run rails console` uruchamia konsolę interaktywną; w automatyzacji używaj `runner`.
- `openproject-run rake -T` wypisuje dostępne zadania (działa bez bazy), `rake -T db` zawęża do bazy.

## Konta

Konto `danaco-official` z seeda: zmień hasło po pierwszym logowaniu (aplikacja wymusza zmianę). Nowe konta zakładaj w panelu administracji. Haseł nie wpisuj w polecenia powłoki; podawaj je w panelu albo przez zmienną środowiska czytaną w kodzie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openproject-run` · danaco-id-1095 · plik `references/api-i-administracja.md`
