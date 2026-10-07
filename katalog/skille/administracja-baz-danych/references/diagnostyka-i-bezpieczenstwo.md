# administracja-baz-danych — diagnostyka błędów, bezpieczeństwo poświadczeń

## Typowe błędy połączenia i ich rzeczywiste przyczyny

| Komunikat błędu | Najbardziej prawdopodobna przyczyna |
|---|---|
| `connection refused` | Serwer bazy nieuruchomiony na wskazanym porcie/hoście, albo (potwierdzona pułapka SKILL.md 4.9) narzędzie zignorowało podany port i próbuje domyślnego |
| `no such file or directory` (gniazdo Unix) | Ścieżka do katalogu gniazda (`-k` przy `pg_ctl`) nie zgadza się z tą podaną klientowi, albo serwer jeszcze nie skończył startu |
| `password authentication failed` | Klaster testowy z `--auth=trust` (SKILL.md sekcja 2) nie powinien tego zwracać wcale — na PRAWDZIWYM serwerze klienta oznacza błędne hasło/użytkownika w `DATABASE_URL` |
| `database does not exist` | Brak `dbmate up`/`createdb` przed pierwszym połączeniem — `dbmate up` zakłada bazę automatycznie (SKILL.md 4.2), samo `usql`/`psql` tego nie robi |
| `SSL is not enabled on the server` | Klaster bez konfiguracji SSL (domyślne dla testów lokalnych) + DSN klienta BEZ `sslmode=disable` — dodaj ten parametr dla połączeń lokalnych/testowych |

## `--auth=trust` — WYŁĄCZNIE do testów jednorazowych w piaskownicy

Flaga `--auth=trust` użyta w każdym przepisie SKILL.md (sekcja 2) wyłącza CAŁKOWICIE uwierzytelnianie
hasłem — dowolny użytkownik systemowy z dostępem do gniazda/portu klastra łączy się bez podawania
hasła. To jest ABSOLUTNIE niedopuszczalne poza tymczasowym klastrem testowym w piaskownicy zadania,
niszczonym zaraz po użyciu (SKILL.md, każdy przepis kończy się `pg_ctl stop` + `rm -rf pgdata`). Dla
JAKIEGOKOLWIEK klastra, który przetrwa dłużej niż pojedynczy test (nawet lokalnie, nawet na
tymczasowym porcie), zawsze `--auth=scram-sha-256` (silne uwierzytelnianie hasłem, domyślne od
nowszych wersji PostgreSQL) z prawdziwym hasłem ustawionym przy `initdb -W` albo `ALTER USER ...
PASSWORD`.

## Poświadczenia w `DATABASE_URL` — nigdy w repozytorium

`DATABASE_URL` zawiera CAŁOŚĆ poświadczeń (użytkownik, hasło, host, baza) w jednym łańcuchu — dla
projektu klienta ta wartość ZAWSZE pochodzi ze zmiennej środowiskowej ustawionej poza repozytorium
(sekret CI/CD, plik `.env` w `.gitignore`, menedżer sekretów), nigdy wpisana wprost w skrypt
migracji czy plik konfiguracyjny commitowany do repozytorium — identyczna zasada jak przy każdym
innym poświadczeniu bazy danych/API omawianym w innych skillach tego serwera (np. `mail.options.
auth.pass` w `node24-i-ghost`).

## Weryfikacja integralności migracji przed wdrożeniem na produkcję klienta

Przed zastosowaniem `dbmate up` na środowisku PRODUKCYJNYM klienta (poza zakresem tej piaskownicy,
ale istotna wiedza do przekazania), dobra praktyka to:

1. Uruchom `dbmate up` na KOPII bazy produkcyjnej (albo świeżym klastrze z realnymi danymi
   testowymi) — dokładnie wzorzec z SKILL.md, tylko z danymi bliższymi rzeczywistym.
2. `dbmate status` PRZED i PO (sekcja "Migracje w pipeline CI/CD" w tym pliku) jako log audytowy.
3. Dla migracji NIEODWRACALNYCH w praktyce (np. `DROP COLUMN` z utratą danych, nawet jeśli
   `-- migrate:down` formalnie "cofa" schemat, dane z usuniętej kolumny są stracone bezpowrotnie) —
   zawsze pełny `dbmate dump`/`pg_dump` bazy PRZED wdrożeniem jako realna kopia zapasowa, nie
   poleganie wyłącznie na odwracalności schematu.

## `pgbadger` — dane osobowe w dziennikach zapytań, uwaga na treść raportu

Dziennik PostgreSQL z `log_min_duration_statement=0` (SKILL.md sekcja 2) zapisuje PEŁNĄ TREŚĆ
każdego zapytania SQL — jeśli aplikacja klienta wysyła dane osobowe/wrażliwe jako literały w
zapytaniach (np. `WHERE email = 'jan@example.com'` zamiast parametryzowanego zapytania), te dane
TRAFIAJĄ do dziennika, a stamtąd do wygenerowanego raportu HTML/tekstowego `pgbadger`. Przy
przekazywaniu takiego raportu komukolwiek POZA bezpośrednim zespołem technicznym uprawnionym do
danych produkcyjnych klienta, zawsze rozważ: czy aplikacja używa zapytań PARAMETRYZOWANYCH (dane
osobowe NIE trafiają wtedy do samego tekstu zapytania w dzienniku, tylko jako osobne parametry poza
logowanym poleceniem SQL) i czy odbiorca raportu w ogóle POWINIEN widzieć treść zapytań produkcyjnych
klienta, nie tylko zagregowane statystyki czasu wykonania. Zasada ta obowiązuje identycznie przy
przekazywaniu dowolnego innego artefaktu diagnostycznego zawierającego surowe dane klienta.
