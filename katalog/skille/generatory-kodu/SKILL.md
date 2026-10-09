---
name: generatory-kodu
description: "Generatory kodu z kontraktu: kiota 1.35 (klient API z OpenAPI dla Pythona, TypeScript, C#, Go, Javy… — z działającym wywołaniem przez kiota-bundle), sqlc 1.31 (typowany kod Go z SQL: zapytania sprawdzane względem schematu w czasie generowania, sqlc diff w CI) i flutter_rust_bridge_codegen 2.13 (most Flutter/Dart ↔ Rust; cargo-expand dostępny w katalogu). Uczy zasady „kontrakt źródłem prawdy”, kontroli dryfu wygenerowanego kodu i typowych pułapek. Sięgaj przy „wygeneruj klienta API”, „kod Go z zapytań SQL”, „most Flutter–Rust”, „kiota/sqlc/frb”."
---

# Generatory kodu: kiota, sqlc, flutter_rust_bridge

## 1. Zasada wspólna: kontrakt jest źródłem prawdy

Wszystkie trzy narzędzia zamieniają kontrakt (OpenAPI, schemat + zapytania SQL, sygnatury Rust) w
kod. Dobra praktyka jest ta sama:

1. Kontrakt w repozytorium, przeglądany jak kod (OpenAPI → `spectral lint`, SQL → testy na prawdziwym silniku).
2. Generowanie jednym poleceniem zapisanym w repozytorium (`go:generate`, `Makefile`, `mise run`).
3. Wygenerowanego kodu **nie edytuje się ręcznie**; rozszerzenia w osobnych plikach.
4. CI sprawdza dryf: ponowne generowanie + `git diff --exit-code` (albo `sqlc diff`).
5. Wersja generatora przypięta (wygenerowany kod zależy od niej i od wersji biblioteki uruchomieniowej).

| Kontrakt | Narzędzie | Alternatywy w katalogu |
|---|---|---|
| OpenAPI → klient w wielu językach | `kiota` | `openapi-generator`, `oapi-codegen` (Go, także serwer — skill `narzedzia-go-dodatkowe`) |
| SQL → kod Go | `sqlc` | ORM (inny model pracy) |
| Rust ↔ Dart/Flutter | `flutter_rust_bridge_codegen` | — |

Wersje (02.10.2026): `kiota 1.35.0`, `sqlc v1.31.1` (`sqlc version`; `--version` nie istnieje),
`flutter_rust_bridge_codegen 2.13.0`, `cargo-expand 1.0.126`. Sieć bezpośrednia; pamięci pakietów
Go i Cargo wspólne i zapisywalne dla grupy `programy-zapis` (prywatne `GOMODCACHE`/`CARGO_HOME`
niepotrzebne).

## 2. sqlc — SQL sprawdzany w czasie generowania

### 2.1 Przepis (sprawdzone 02.10.2026, SQLite)

```sql
-- schema.sql
CREATE TABLE faktury (id INTEGER PRIMARY KEY, numer TEXT NOT NULL UNIQUE, kwota_gr INTEGER NOT NULL, uwagi TEXT);
-- queries.sql
-- name: DodajFakture :one
INSERT INTO faktury (numer, kwota_gr, uwagi) VALUES (?, ?, ?) RETURNING *;
-- name: PobierzFakture :one
SELECT * FROM faktury WHERE id = ?;
-- name: SumaOd :one
SELECT CAST(COALESCE(SUM(kwota_gr), 0) AS INTEGER) AS suma FROM faktury WHERE id >= ?;
```

```yaml
# sqlc.yaml
version: "2"
sql:
  - engine: sqlite          # postgresql | mysql | sqlite — gramatyka i typy, bez łączenia z bazą
    schema: schema.sql
    queries: queries.sql
    gen:
      go: { package: db, out: db }
```

```bash
sqlc generate            # 0,12 s → db/db.go, db/models.go, db/queries.sql.go
go vet ./...
```

Wynik: `type Faktury struct { ID int64; Numer string; KwotaGr int64; Uwagi sql.NullString }` —
`NOT NULL` → typ prosty, kolumna dopuszczająca NULL → `sql.NullString`. Test na bazie w pamięci
(`modernc.org/sqlite`, schemat przez `//go:embed schema.sql`): wstawienie, naruszenie `UNIQUE`
zwrócone jako błąd, suma 12300 — `ok`.

### 2.2 Co sqlc łapie, czego nie

- **Łapie w czasie generowania:** literówki w kolumnach i tabelach
  (`queries.sql:4:29: column "identyfikator" does not exist`, kod 1), niezgodność liczby parametrów,
  typy wyników.
- **Nie łapie:** wydajności (brak indeksu — `EXPLAIN QUERY PLAN`/`EXPLAIN ANALYZE`), logiki zapytania,
  różnic dialektu, jeśli `engine` nie odpowiada bazie produkcyjnej. Testy na prawdziwym silniku
  pozostają obowiązkowe.
- Typ wyniku agregatu bywa zaskakujący: sprawdzone — `SELECT SUM(kwota_gr)` w SQLite dało
  `sql.NullFloat64` (SUM może zwrócić NULL i liczbę zmiennoprzecinkową); `CAST(COALESCE(SUM(…), 0) AS INTEGER) AS suma`
  daje `int64`. Nadawaj aliasy wyrażeniom, inaczej pola dostają nazwy typu `Column1`.

### 2.3 Dryf w CI

```bash
sqlc diff ; echo $?      # 0 — kod zgodny; 1 — ktoś zmienił queries.sql bez generate (wypisuje diff)
```

Migracje schematu trzymaj osobno (np. `migrations/`), a `schema:` wskazuj na katalog migracji —
sqlc odtwarza schemat z kolejnych plików.

## 3. kiota — klient API z OpenAPI

```bash
kiota generate -l python -d api.yaml -o klient -c FakturyKlient -n klient --clean-output   # 1,2 s
kiota info -l python -d api.yaml          # wymagane pakiety: microsoft-kiota-bundle (lub osobne abstractions, http, serializacja)
uv venv -q .venv && uv pip install -q --python .venv/bin/python microsoft-kiota-bundle    # 0,45 s
```

```python
from kiota_abstractions.authentication.anonymous_authentication_provider import AnonymousAuthenticationProvider
from kiota_http.httpx_request_adapter import HttpxRequestAdapter
from klient.faktury_klient import FakturyKlient
a = HttpxRequestAdapter(AnonymousAuthenticationProvider()); a.base_url = "http://127.0.0.1:11020"
f = await FakturyKlient(a).faktury.by_id(7).get()     # → Faktura FV/7 123.0 (sprawdzone z lokalnym serwerem)
```

Model użycia kiota: ścieżki jak w API (`faktury.by_id(7).get()`), uwierzytelnianie przez dostawcę
(`AnonymousAuthenticationProvider`, tokeny — `BaseBearerTokenAuthenticationProvider`), adapter HTTP
wymienny. Języki: `-l csharp|go|java|php|python|ruby|typescript|dart`. `kiota show -d api.yaml`
wyświetla drzewo ścieżek przed generowaniem; `--include-path`/`--exclude-path` ogranicza klienta do
części dużego API. Kontrakt przed generowaniem — `spectral lint` (skill `spectral`).

## 4. flutter_rust_bridge_codegen — most Flutter ↔ Rust

```bash
cargo new --lib most && cd most
printf 'mod frb_generated;\npub mod api;\n' > src/lib.rs           # funkcje w osobnym module!
printf 'pub fn powitaj(imie: String) -> String { format!("Witaj, {imie}") }\npub fn dodaj(a: i32, b: i32) -> i32 { a + b }\n' > src/api.rs
mkdir -p dart/lib/src && printf 'name: most_dart\nenvironment:\n  sdk: ">=3.0.0 <4.0.0"\n' > dart/pubspec.yaml
flutter_rust_bridge_codegen generate --rust-input crate::api --rust-root . \
  --dart-output dart/lib/src/rust --no-build-runner --no-dart-format          # 0,57 s, „Done!”
grep -c 'powitaj\|dodaj' src/frb_generated.rs                              # 8 — funkcje są w moście
```

Do `Cargo.toml` dopisz zależność w **tej samej wersji co generator** i typy biblioteki:

```toml
[dependencies]
flutter_rust_bridge = "=2.13.0"
[lib]
crate-type = ["cdylib", "staticlib", "rlib"]
```

`cargo build --release` → `target/release/libmost.so` (5,5 s). Sprawdzone 02.10.2026.

Pułapki:

- `--dart-output` musi leżeć w pakiecie Dart (katalog z `pubspec.yaml` wyżej) — inaczej
  „Fail to detect dart package from dart_file_path”.
- Funkcje bezpośrednio w `lib.rs` z `--rust-input crate::lib` dają kod 0 i **pusty** most —
  zawsze sprawdź `grep` nazw funkcji.
- Generator próbuje `flutter pub add flutter_rust_bridge` i na wspólnej instalacji Fluttera dostaje
  odmowę — loguje „Fail to auto_upgrade, but continue to run”; zależności Dart i Rust dopisz ręcznie.
- Generator wymaga `cargo-expand` — od 02.10.2026 jest w katalogu (`/danaco-nexus/danaco-programs/bin/cargo-expand`);
  wcześniej próbował `cargo install` do zamkniętego `/danaco-nexus/danaco-programs/kod/rust/cargo/bin` i padał
  z „Permission denied”.

Szczegółowy log pierwszych prób: `references/frb-wynik.md`.

## 5. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `sqlc --version` → unknown flag | inna składnia | `sqlc version` |
| `column "x" does not exist` (kod 1) | zapytanie niezgodne ze schematem | popraw SQL — po to jest sqlc |
| pole `Column1`, typ `sql.NullFloat64` dla sumy | brak aliasu / typu wyrażenia | `AS nazwa`, `CAST(COALESCE(…, 0) AS INTEGER)` |
| wygenerowany kod różni się w PR | brak ponownego generowania | `sqlc diff` / `git diff --exit-code` w CI |
| klient kiota nie importuje się | brak pakietów uruchomieniowych | `kiota info -l <język>`, `microsoft-kiota-bundle` |
| frb: pusty most przy kodzie 0 | zły `--rust-input` | moduł `api`, `crate::api` |
| frb: `Fail to detect dart package` | brak `pubspec.yaml` nad `--dart-output` | pakiet Dart |
| frb: błędy kompilacji `frb_generated.rs` | brak `flutter_rust_bridge` w zależnościach | `flutter_rust_bridge = "=2.13.0"` |

## 6. Łączenie z innymi programami

- `spectral`, `openapi-generator`, `narzedzia-go-dodatkowe` (oapi-codegen), `buf` (Protobuf).
- `go`, `uv`, `rust` — kompilacja i środowiska wygenerowanego kodu.
- `datasette` — podgląd danych testowych dla zapytań sqlc.

Licencje: kiota — MIT; sqlc — MIT; flutter_rust_bridge — MIT/Apache-2.0; cargo-expand — MIT/Apache-2.0.
