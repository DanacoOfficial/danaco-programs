---
name: atlas
description: "Zarządza schematem bazy danych deklaratywnie: inspekcja istniejącej bazy (schema inspect), różnica między stanami (schema diff), zastosowanie schematu z pliku SQL lub HCL (schema apply) dla SQLite, PostgreSQL i MariaDB (Atlas 1.3, wersja community). Używaj zawsze, gdy trzeba porównać schemat z bazą, wygenerować polecenia ALTER, wykryć dryf schematu albo zastosować zmianę z pliku, przy „migracja schematu”, „diff bazy”, „schema as code”. Migracje w pliku na dysku robi dbmate, kod z SQL sqlc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1290
  program: atlas
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "1.3.1"
---

# atlas: schemat bazy jako kod

Atlas porównuje dwa opisy schematu — bazę (`sqlite://plik.db`, `postgres://...`) i plik (`file://schemat.sql`) — i wylicza różnicę. Do planowania potrzebuje bazy pomocniczej (`--dev-url`): dla SQLite wystarczy `sqlite://dev?mode=memory`. Ta wersja (community) nie ma migracji w dół, widoków i wyzwalaczy; przy każdym uruchomieniu wypisuje na stderr uwagę o tym.

## Kiedy ten program, a kiedy inny

| Zadanie | Program |
|---|---|
| różnica schematu i deklaratywne zastosowanie | **atlas** |
| pliki migracji w górę i w dół | `dbmate` |
| kod Go z zapytań SQL | `sqlc` |
| kopia i odtworzenie danych | `pg_dump`, `sqlite3` |
| model danych z kodu w Pythonie | `alembic` |

## Przepisy

### Zastosowanie schematu z pliku SQL do SQLite

`schema apply` planuje zmiany względem bazy i wykonuje je po `--auto-approve`.

```bash przepis
cat > schemat.sql <<'E'
CREATE TABLE podmioty (
  id INTEGER PRIMARY KEY,
  nazwa TEXT NOT NULL,
  nip TEXT
);
E
atlas schema apply --url sqlite://probna.db --to file://schemat.sql --dev-url 'sqlite://dev?mode=memory' --auto-approve > /dev/null 2>&1
atlas schema inspect -u sqlite://probna.db 2>/dev/null | grep -E 'CREATE TABLE|table "podmioty"'
# oczekiwane: podmioty
```

### Brak dryfu i różnica po zmianie schematu

`schema diff` wypisuje polecenia SQL potrzebne, by baza dorównała plikowi; przy zgodności komunikat o synchronizacji.

```bash przepis
cat > schemat.sql <<'E'
CREATE TABLE podmioty (
  id INTEGER PRIMARY KEY,
  nazwa TEXT NOT NULL,
  nip TEXT
);
E
atlas schema apply --url sqlite://probna.db --to file://schemat.sql --dev-url 'sqlite://dev?mode=memory' --auto-approve > /dev/null 2>&1
atlas schema diff --from sqlite://probna.db --to file://schemat.sql --dev-url 'sqlite://dev?mode=memory' 2>/dev/null
sed -i 's/  nip TEXT/  nip TEXT,\n  telefon TEXT/' schemat.sql
atlas schema diff --from sqlite://probna.db --to file://schemat.sql --dev-url 'sqlite://dev?mode=memory' 2>/dev/null
# oczekiwane: Schemas are synced, no changes to be made.
# oczekiwane: ALTER TABLE `podmioty` ADD COLUMN `telefon` text NULL;
```

### Inspekcja bazy do pliku HCL

`schema inspect` zapisuje schemat w składni HCL albo SQL (`--format '{{ sql . }}'`).

```bash przepis
cat > schemat.sql <<'E'
CREATE TABLE podmioty (
  id INTEGER PRIMARY KEY,
  nazwa TEXT NOT NULL,
  nip TEXT
);
E
atlas schema apply --url sqlite://probna.db --to file://schemat.sql --dev-url 'sqlite://dev?mode=memory' --auto-approve > /dev/null 2>&1
atlas schema inspect -u sqlite://probna.db --format '{{ sql . }}' 2>/dev/null | grep -E 'CREATE TABLE'
# oczekiwane: CREATE TABLE `podmioty`
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--dev-url` jest wymagany do planowania | Atlas liczy różnicę na bazie pomocniczej | SQLite: `sqlite://dev?mode=memory`; PostgreSQL i MariaDB: osobna pusta baza |
| `--auto-approve` wykonuje zmiany bez pytania | inaczej `apply` czeka na potwierdzenie na terminalu | w skryptach używaj `diff` do przeglądu, `apply --auto-approve` po akceptacji |
| uwaga o wersji community na stderr | wersja bez migracji w dół, widoków i wyzwalaczy | wypisuje się przy każdym uruchomieniu; `2>/dev/null` w skryptach |
| zmiana kolumny w SQLite przebudowuje tabelę | SQLite nie obsługuje wszystkich ALTER | Atlas planuje kopię tabeli — sprawdź wynik `diff` przed `apply` |
| nazwy ograniczeń w SQLite jako cyfry | SQLite nie nazywa ograniczeń | nadawaj nazwy `CONSTRAINT nazwa` w pliku schematu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `atlas` · danaco-id-1290 · plik `SKILL.md`
