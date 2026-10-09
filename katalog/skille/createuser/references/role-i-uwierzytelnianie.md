---
skill: createuser
danaco-id: danaco-id-0115
program: createuser
plik: references/role-i-uwierzytelnianie.md
temat: "Role PostgreSQL: opcje createuser, hasła w skryptach, uwierzytelnianie peer i scram-sha-256, członkostwo, uprawnienia GRANT"
---

# Role i uwierzytelnianie

## Kiedy czytać ten plik

Czytaj go, gdy zakładasz konto dla aplikacji, gdy rola ma mieć hasło (zwłaszcza w skrypcie bez terminala),
gdy konto nie może się zalogować przez TCP, gdy rola ma należeć do roli grupowej albo gdy trzeba nadać
uprawnienia do danych.

## Rola w PostgreSQL

W PostgreSQL użytkownik i grupa to ta sama rzecz: rola. Rola z prawem logowania (`LOGIN`) jest kontem,
a rola bez niego służy jako grupa uprawnień. `createuser` wykonuje `CREATE ROLE` bez pisania SQL.
Domyślnie rola nie jest superużytkownikiem.

## Opcje `createuser`

| Opcja | Znaczenie |
|---|---|
| `-h KATALOG` | katalog gniazda (lub nazwa komputera) serwera |
| `-p PORT` | port serwera |
| `-U ROLA` | rola, jako która `createuser` się łączy |
| `--login` | rola ma prawo logowania |
| `-P` | zapytaj o hasło nowej roli |
| `-d` | rola może tworzyć bazy |
| `-g ROLA` | nowa rola zostaje członkiem wskazanej roli |
| `--version` | wersja programu |

Wywołanie z rejestru: `createuser -h /danaco-nexus/danaco-projects/sklep/pg -p 55432 --login -P sklep_app`.

## Hasło

- Bez `-P` rola nie ma hasła. Przez TCP z uwierzytelnianiem `scram-sha-256` się nie zaloguje; lokalnie przez
  gniazdo działa uwierzytelnianie `peer`.
- `-P` bez terminala czyta puste hasło ze standardowego wejścia i zakłada rolę bez hasła: pojawia się tylko
  `NOTICE`, a kod wyjścia to 0. W skrypcie nie polegaj na `-P`.
- W skrypcie ustaw hasło osobnym poleceniem: `psql -c "ALTER ROLE sklep_app PASSWORD '...'"`. Hasło pobieraj
  ze zmiennej środowiskowej lub menedżera sekretów, nie z pliku w repozytorium.
- Obecność hasła sprawdź bez wypisywania wartości: `select rolpassword is not null from pg_authid where
  rolname = 'sklep_app'`.

## Uwierzytelnianie

| Metoda | Znaczenie |
|---|---|
| `peer` | lokalnie przez gniazdo; nazwa roli musi zgadzać się z kontem systemowym |
| `scram-sha-256` | przez TCP; wymaga hasła roli |
| `trust` | bez weryfikacji; tylko klaster próbny z prywatnym gniazdem |

Reguły dla klastra produkcyjnego są w `pg_hba.conf`. W klastrze próbnym (`initdb` bez `--auth`) obowiązuje
`trust`.

## Członkostwo w roli

`-g rola_grupowa` dodaje nową rolę do grupy. Typowy układ:

1. Rola grupowa tylko do odczytu (bez `LOGIN`), z nadanymi `GRANT SELECT`.
2. Konta ludzi i raportów jako członkowie tej roli (`createuser -g raporty raport_jan`).

Sprawdzenie członkostwa:

```sql
select r.rolname from pg_auth_members m
join pg_roles r on r.oid = m.roleid
join pg_roles u on u.oid = m.member
where u.rolname = 'raport_jan';
```

## Uprawnienia

`createuser` nie nadaje uprawnień do schematów, tabel i funkcji. To zadanie `GRANT` w `psql`. Konto aplikacji
nie powinno być superużytkownikiem ani mieć `-d`, jeśli nie zakłada baz.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `role "..." already exists` | rola istnieje | inna nazwa albo `ALTER ROLE` |
| konto nie loguje się przez TCP | brak hasła | `ALTER ROLE ... PASSWORD` |
| rola bez hasła mimo `-P` | brak terminala, puste hasło | hasło osobnym poleceniem |
| brak serwera pod `/var/run/postgresql` | bez `-h` i `-p` | `-h KATALOG_GNIAZDA -p PORT` |
| `permission denied to create role` | łączący się nie ma prawa tworzenia ról | połącz jako superużytkownik klastra |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `createuser` · danaco-id-0115 · plik `references/role-i-uwierzytelnianie.md`
