---
skill: openproject-run
danaco-id: danaco-id-1095
program: openproject-run
plik: references/instancja-i-baza.md
temat: "Instancja OpenProject: kopia, klaster PostgreSQL, zmienne środowiska, migracje i seed, sprzątanie"
---

# Instancja i baza

## Kiedy czytać ten plik

Gdy stawiasz instancję ręcznie (bez `scripts/postaw-instancje.sh`) albo przenosisz ją na serwer klienta.

## Kopia aplikacji

`nice -n 19 ionice -c3 cp -a /danaco-nexus/danaco-programs/applications/openproject/program/openproject PROJEKT/openproject` (1,3 GB, ok. 3 s). Oryginał jest tylko do odczytu i nie jest uruchamiany. Aplikacja pisze do `tmp/`, `log/` i `files/` w kopii.

## Baza PostgreSQL

OpenProject działa tu wyłącznie z PostgreSQL. Klaster próbny w katalogu zadania (gniazdo w katalogu, nasłuch tylko 127.0.0.1):

```bash
initdb -D pg -U postgres --auth=trust -E UTF8 --locale=C.UTF-8
pg_ctl -D pg -l pg.log -o "-p 20901 -c listen_addresses=127.0.0.1 -c unix_socket_directories=''" -w start
createdb -h 127.0.0.1 -p 20901 -U postgres openproject
```

`--auth=trust` tylko dla klastra próbnego. W projekcie klienta: osobna baza i konto z hasłem (`scram-sha-256`), kopie bazy cyklicznie. Gniazdo Unix w głębokim katalogu przekracza limit 107 bajtów ścieżki, więc klaster próbny nasłuchuje tylko po TCP (`unix_socket_directories=''`).

## Zmienne środowiska

| Zmienna | Znaczenie |
|---|---|
| `OPENPROJECT_DIR` | katalog kopii aplikacji (domyślnie bieżący) |
| `DATABASE_URL` | `postgres://UŻYTKOWNIK[:HASŁO]@HOST:PORT/BAZA` |
| `SECRET_KEY_BASE` | klucz sesji, 128 znaków hex; stały między restartami, w pliku 600 |
| `OPENPROJECT_DEFAULT__LANGUAGE` | język domyślny, np. `pl` (podwójne podkreślenie koduje zagnieżdżenie ustawienia) |
| `OPENPROJECT_HOST__NAME` | host wraz z portem, pod którym przychodzą żądania; niezgodność daje 400 |
| `OPENPROJECT_HTTPS` | `true` za serwerem z TLS, `false` w próbie |
| `RAILS_ENV` | domyślnie `production` ustawia nakładka |

Wartości sekretów nie wypisuj w logach ani poleceniach: zmienną `DATABASE_URL` pokazuj z zamaskowanym hasłem.

## Migracje i dane startowe

```bash
openproject-run rake db:migrate     # ok. 10 s, 241 migracji z pustej bazy
openproject-run rake db:seed        # ok. 12 s: konto `danaco-official`, projekty demonstracyjne, pakiety prac, język pl
```

Zawsze dwa osobne wywołania. Seed tworzy konto `danaco-official` z hasłem z ustawienia `seed_admin_user_password` (domyślnie `admin`) i wymuszoną zmianą przy pierwszym logowaniu; w instancji dla klienta zmień hasło od razu i usuń projekty demonstracyjne, jeśli nie są potrzebne.

## Sprzątanie próby

Zatrzymaj Pumę (`kill $(cat puma.pid)`), klaster (`pg_ctl -D pg -m fast stop`) i usuń kopię aplikacji (1,3 GB) razem z klastrem. Nie zostawiaj procesów serwera bez właściciela.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `openproject-run` · danaco-id-1095 · plik `references/instancja-i-baza.md`
