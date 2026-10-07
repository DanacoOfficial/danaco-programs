---
skill: dropuser
danaco-id: danaco-id-0129
program: dropuser
plik: references/usuwanie-roli.md
temat: "Procedura usuwania roli PostgreSQL: odmowa z powodu obiektów, REASSIGN OWNED i DROP OWNED w każdej bazie, sesje, kolejność z dropdb"
---

# Procedura usuwania roli PostgreSQL

## Kiedy czytać ten plik

Czytaj go, gdy `dropuser` odmawia z komunikatem o obiektach roli (na przykład „owner of database”), gdy trzeba
usunąć konto aplikacji po wycofaniu usługi, albo gdy planujesz kolejność usuwania baz i ról. Sprawdzanie, co
rola posiada, opisuje `references/audyt-roli.md`, a przepisy `SKILL.md`.

## Dlaczego dropuser odmawia

`dropuser` wykonuje `DROP ROLE`. Rola, która jest właścicielem obiektów (baz, tabel, schematów, widoków) albo ma
nadane uprawnienia w jakiejkolwiek bazie klastra, nie może zostać usunięta. Pomiar: `dropuser sklep_app`
odmówił z komunikatem „owner of database sklep”. To zabezpieczenie przed pozostawieniem obiektów bez właściciela.

## Procedura krok po kroku

1. **Zbierz informacje.** Ustal klaster (`-h` i `-p`), nazwę roli i bazy, w których rola ma obiekty
   (patrz `references/audyt-roli.md`).
2. **Wybierz nowego właściciela.** Zwykle rola administracyjna projektu lub superużytkownik klastra.
3. **Przekaż obiekty.** W jednej z baz klastra, najlepiej w `postgres`, wykonaj
   `REASSIGN OWNED BY stara_rola TO nowa_rola`. Polecenie przekazuje własność obiektów w bieżącej bazie oraz
   obiektów współdzielonych, takich jak bazy danych należące do roli.
4. **Odbierz uprawnienia.** W każdej bazie klastra wykonaj `DROP OWNED BY stara_rola`. Polecenie usuwa
   obiekty, które pozostały, i uprawnienia nadane roli, w bieżącej bazie. Wykonuj je w każdej bazie, w której rola
   mogła mieć obiekty lub uprawnienia, w tym w `postgres` i w bazach szablonowych, jeśli rola tam coś miała.
5. **Usuń rolę.** `dropuser -h ... -p ... stara_rola`.
6. **Sprawdź.** `SELECT count(*) FROM pg_roles WHERE rolname = 'stara_rola'` zwraca 0.

Uwaga: `DROP OWNED` usuwa obiekty, które nie zostały wcześniej przekazane. Dlatego krok `REASSIGN OWNED`
wykonuj przed `DROP OWNED`, jeśli obiektów należy zachować.

## Sesje roli

Rola z aktywnymi sesjami też bywa przeszkodą w porządkowaniu. Sprawdź je i uzgodnij rozłączenie:

```sql
SELECT pid, datname, state FROM pg_stat_activity WHERE usename = 'stara_rola';
```

Aplikację korzystającą z roli zatrzymaj przed usunięciem roli, a konfigurację aplikacji zaktualizuj lub usuń.

## Opcja if-exists

`--if-exists` sprawia, że brak roli nie jest błędem. Pomiar: `dropuser --if-exists tester` usunął rolę testową,
a gdyby roli nie było, zakończyłby się bez błędu. Używaj jej w skryptach sprzątających role tymczasowe.

## Kolejność z dropdb

Gdy wycofujesz całą usługę (bazę i jej rolę), kolejność zależy od celu:

1. Jeśli bazy mają zostać usunięte: najpierw `dropdb` dla każdej bazy należącej do roli, potem `dropuser`.
2. Jeśli bazy mają zostać zachowane: `REASSIGN OWNED`, `DROP OWNED`, `dropuser`.
3. Kopię (`pg_dump -Fc`) wykonaj przed usunięciem bazy.

## Alternatywa: odebranie dostępu bez usuwania roli

Gdy trzeba tylko zablokować logowanie, zachowując obiekty i uprawnienia, wykonaj w `psql`:

```sql
ALTER ROLE stara_rola NOLOGIN;
```

Rola pozostaje w klastrze, ale nie może się zalogować. Taką zmianę można cofnąć poleceniem
`ALTER ROLE stara_rola LOGIN`. Jest to bezpieczniejsze od usunięcia, jeśli nie ma pewności, że rola nie jest
jeszcze potrzebna. Użytkownika MariaDB usuwa `mariadb -e 'DROP USER ...'`, a nie `dropuser`.

## Nieodwracalność

Usunięcie roli jest nieodwracalne: nie ma kosza ani cofnięcia. Hasło, ustawienia i przynależność do grup roli
znikają. Jeżeli rola może być jeszcze potrzebna, wybierz `NOLOGIN`. Przed usunięciem roli, która jest właścicielem
cennych obiektów, przekaż je (`REASSIGN OWNED`) i wykonaj kopię `pg_dump`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropuser` · danaco-id-0129 · plik `references/usuwanie-roli.md`
