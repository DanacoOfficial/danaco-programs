---
skill: dropuser
danaco-id: danaco-id-0129
program: dropuser
plik: references/audyt-roli.md
temat: "Audyt roli przed usunięciem: właściciel baz, obiekty w bazach, członkostwo w grupach, sesje, klaster próbny do ćwiczeń"
---

# Audyt roli przed usunięciem

## Kiedy czytać ten plik

Czytaj go przed usunięciem roli, żeby wiedzieć, co ona posiada i do czego ma dostęp, oraz gdy chcesz bezpiecznie
przećwiczyć usuwanie na klastrze próbnym. Samą procedurę usuwania opisuje `references/usuwanie-roli.md`.

## Pytania audytu i zapytania

Zapytania wykonuj w `psql` z tymi samymi parametrami `-h` i `-p`, z jakimi użyjesz `dropuser`.

| Pytanie | Zapytanie |
|---|---|
| czy rola istnieje i czy może się logować | `SELECT rolname, rolcanlogin, rolsuper FROM pg_roles WHERE rolname = 'stara_rola'` |
| które bazy należą do roli | `SELECT datname FROM pg_database WHERE datdba = (SELECT oid FROM pg_roles WHERE rolname = 'stara_rola')` |
| kto jest podłączony jako rola | `SELECT pid, datname, state FROM pg_stat_activity WHERE usename = 'stara_rola'` |
| do jakich grup należy rola | `SELECT g.rolname FROM pg_auth_members m JOIN pg_roles g ON g.oid = m.roleid JOIN pg_roles r ON r.oid = m.member WHERE r.rolname = 'stara_rola'` |
| jakie tabele posiada w bieżącej bazie | `SELECT schemaname, tablename FROM pg_tables WHERE tableowner = 'stara_rola'` |

Wynik ostatniego zapytania sprawdzaj w każdej bazie klastra, bo widok `pg_tables` pokazuje tylko bieżącą bazę.
Wynik drugiego zapytania wyjaśnia typowy powód odmowy `dropuser` („owner of database ...”).

## Lista baz klastra

Aby przejść po wszystkich bazach, wypisz je i wykonaj sprawdzenie w każdej:

```bash
psql -d postgres -Atc "SELECT datname FROM pg_database WHERE datallowconn ORDER BY 1"
```

Pętla po wyniku z `psql -d $baza` pozwala wykonać `DROP OWNED BY stara_rola` w każdej z baz.

## Co zapisać w raporcie

| Pole | Treść |
|---|---|
| Rola | nazwa, czy mogła się logować |
| Bazy należące do roli | lista z zapytania |
| Obiekty w bazach | liczba lub opis |
| Sesje | czy były aktywne |
| Decyzja | usunięcie, `NOLOGIN` albo przekazanie obiektów |
| Weryfikacja | wynik zapytania do `pg_roles` po operacji |

## Klaster próbny do ćwiczeń

Procedurę usuwania roli ćwicz na klastrze próbnym w `$TMPDIR`. Skrypt `scripts/klaster-probny.sh` zakłada klaster z
superużytkownikiem `test`, uruchamia go na gnieździe w katalogu `klaster/sock` bez TCP i na losowym porcie zapisanym
w `klaster/port`, a po pracy go zatrzymuje. Zmienne `PGHOST`, `PGPORT` i `PGUSER` pozwalają wołać `psql`,
`createuser`, `createdb` i `dropuser` bez dalszych flag. Pamiętaj o limicie długości ścieżki gniazda uniksowego
(około 107 znaków).

## Zasady

1. Nie usuwaj roli, której nie wskazał zleceniodawca ani która nie jest oczywistą rolą próbną.
2. Nie usuwaj ról administracyjnych ani superużytkownika klastra.
3. Przed usunięciem roli aplikacji upewnij się, że aplikacja jest zatrzymana lub ma inną rolę.
4. Hasła i dane dostępowe roli nie trafiają do raportu.
5. Zmiany w klastrze projektu opisz w `README.md` katalogu klastra.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropuser` · danaco-id-0129 · plik `references/audyt-roli.md`
