---
skill: openproject-run
danaco-id: danaco-id-1095
program: openproject-run
plik: references/produkcja-i-diagnoza.md
temat: "OpenProject u klienta: Puma, Caddy i HTTPS, zadania w tle, kopie, aktualizacje, diagnoza błędów"
---

# Produkcja i diagnoza

## Kiedy czytać ten plik

Gdy instancja ma działać u klienta albo zwraca błędy.

## Procesy

- Serwer WWW: `openproject-run rails server -u puma -b 127.0.0.1 -p PORT -P puma.pid`. Puma pracuje w trybie klastrowym (mistrz i pracownicy); `kill` mistrza przez PID z pliku zamyka wszystkich.
- Zadania w tle (e-maile, powiadomienia): `openproject-run good_job start` jako osobny proces nadzorowany przez jednostkę systemd projektu.
- Przed Pumą Caddy z `reverse_proxy 127.0.0.1:PORT` i TLS; wtedy `OPENPROJECT_HTTPS=true` i `OPENPROJECT_HOST__NAME` równe domenie bez portu.
- Jednostki systemd zakłada się tylko dla wdrożonego projektu klienta, nie dla próby.

## Kryteria gotowości

1. Baza i konto per projekt, hasło w pliku 600, kopia bazy i katalogu `files/` cyklicznie i przed aktualizacją, próba odtworzenia.
2. `SECRET_KEY_BASE` stały i przechowywany osobno; zmiana unieważnia sesje.
3. Poczta wychodząca skonfigurowana i sprawdzona (powiadomienia, reset hasła).
4. Hasło `admin` zmienione; konta własne klienta założone.
5. `good_job` działa; Caddy z TLS; aplikacja nasłuchuje wyłącznie na 127.0.0.1.

## Aktualizacje i wtyczki

Gemy są zamrożone (`BUNDLE_FROZEN=true`), więc dodanie wtyczki albo zmiana wersji gemu wymaga własnej kopii aplikacji z odmrożonym Bundlerem i osobnej weryfikacji. Aktualizacja wydania to nowa kopia wzorcowa, `rake db:migrate` na kopii bazy i dopiero przełączenie.

## Diagnoza

| Objaw | Przyczyna | Działanie |
|---|---|---|
| 400 na wszystkich stronach | host żądania różny od `OPENPROJECT_HOST__NAME` | ustaw host z portem; sprawdź `curl -H "Host: …"` |
| 401 w API | hasło zamiast tokenu | `apikey:TOKEN` |
| `PG::ConnectionBad` | baza nie działa albo zły port w `DATABASE_URL` | `pg_ctl status`, port i gniazdo |
| migracja kończy się błędem uprawnień | konto bazy bez praw na schemat | właściciel bazy = konto aplikacji |
| strona się nie ładuje po starcie | rozruch Rails ok. 16 s | poczekaj na `/login` kodem 200 |
| `Increasing database pool size to N` | informacja, nie błąd | pula dobiera się do liczby wątków |
| brak powiadomień e-mail | nie działa `good_job` albo brak SMTP | uruchom proces, sprawdź ustawienia poczty |
| błąd zapisu w `tmp/` lub `log/` | uruchomienie w wydaniu wzorcowym | kopia aplikacji |

Dziennik serwera: `log/production.log` kopii aplikacji i plik przekierowania wyjścia Pumy; błędy startu są w pierwszych wierszach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openproject-run` · danaco-id-1095 · plik `references/produkcja-i-diagnoza.md`
