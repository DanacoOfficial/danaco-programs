---
name: rails
description: "Zakłada aplikacje Ruby on Rails 8.1 (Ruby 3.4) i pracuje w projektach Rails: generatory, migracje z ograniczeniami w bazie, modele z walidacją, testy Minitest, rails runner zamiast konsoli, tryb produkcyjny z SQLite w storage, HSTS i /up. Uczy polskich nazw tabel przez inflektor, wykrywania N+1 testem i pułapek serwera (rails zamiast bin/rails, fixture'y z generatora przy unikalnym indeksie). Używaj zawsze, gdy zadanie brzmi: aplikacja Rails, model, migracja albo scaffold, ActiveRecord, testy Rails, wdrożenie Rails, także gdy użytkownik nie wymienia Rails z nazwy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1101
  program: rails
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "8.1.4"
---

# rails — Ruby on Rails 8 na serwerze

Rails to framework MVC z ORM (ActiveRecord), migracjami, generatorami, testami (Minitest) i zestawem
produkcyjnym (Propshaft, Puma, Solid Queue, Cache i Cable w pełnej instalacji). Nakładka `rails`
uruchamia Ruby 3.4.11 z gemami środowiska `kod/rails/srodowisko` i `GEM_HOME` konta.

## Kiedy rails, a kiedy inny program

- **rails** — aplikacja CRUD z logiką biznesową, panel, API (`rails new --api`).
- **laravel**, **symfony** — PHP; **python-web**, **django-admin** — Django.
- **openproject-run** — gotowy system projektów na Rails; **vikunja** — zadania bez własnej aplikacji.

## Zasady pracy

1. **Zawsze `rails …`, nigdy `bin/rails …`.** Binstub projektu nie zna ścieżek gemów serwera:
   `bin/rails --version` kończy się `Bundler::GemNotFound`.
2. **`RUBYOPT=-W0` wycisza szum** `warning: already initialized constant RDoc::…` (dwie wersje
   `rdoc`: w środowisku Rails i w `GEM_HOME` konta).
3. **Polskie nazwy tabel ustaw w inflektorze przed pierwszym generatorem.** Domyślny inflektor robi
   z `Kategoria` tabelę `kategoria`, z `Klient` — `klients`. `scripts/nowa-aplikacja.sh` dopisuje
   wyjątki (`kategorie`, `produkty`, `zamowienia`, `klienci`).
4. **Dane pilnuje baza, nie tylko model:** `null: false`, unikalne indeksy,
   `add_check_constraint`, klucze obce; walidacje modelu dają komunikaty, ograniczenia bazy —
   gwarancję (także przy `save(validate: false)` i imporcie SQL).
5. **Fixture'y z generatora łamią unikalne indeksy.** `rails g model Kategoria nazwa:string:uniq`
   tworzy dwa rekordy `nazwa: MyString` — każdy test pada z `RecordNotUnique`. Popraw je na sensowne
   dane albo usuń.
6. **Typ z nawiasami w cudzysłowie:** `'cena:decimal{10,2}'` — bez niego powłoka rozwija nawiasy
   (`unknown type 'decimal10'`). Pieniądze `decimal`, nie `float`; kwoty formatuj jawnie
   (`BigDecimal#to_s` daje `"1299.0"`).
7. **W skryptach `rails runner -` ze standardowego wejścia** zamiast interaktywnej konsoli.
8. **Produkcja:** `SECRET_KEY_BASE` albo `credentials`, jawna ścieżka bazy w `production`
   (`--minimal` ma ją zakomentowaną: `No database file specified`), nasłuch tylko 127.0.0.1 za Caddy
   z TLS. `assume_ssl` i `force_ssl` dają nagłówek HSTS na 2 lata z `includeSubDomains` — uzgodnij to
   z właścicielem domeny.

## Przepisy

Nowa aplikacja z inflektorem, pułapka `bin/rails` i polskie nazwy tabel:

```bash przepis
# limit: 300
export RUBYOPT=-W0
# opcja-spoza-pomocy: --version — rails --help pokazuje tylko listę poleceń
rails --version
bash "$SKILL_DIR/scripts/nowa-aplikacja.sh" app && cd app
bin/rails --version > bin.log 2>&1 || grep -m1 -o 'Bundler::GemNotFound' bin.log
echo 'puts "Kategoria".tableize, "Klient".tableize' | rails runner - | tr '\n' ' '; echo
rails g model Produkt nazwa:string 'cena:decimal{10,2}' | grep -o 'create_produkty'
# oczekiwane: Rails 8.1.4
# oczekiwane: Bundler::GemNotFound
# oczekiwane: kategorie klienci
# oczekiwane: create_produkty
```

Fixture'y z generatora przy unikalnym indeksie: błąd każdego testu i naprawa danymi:

```bash przepis
# limit: 300
export RUBYOPT=-W0
bash "$SKILL_DIR/scripts/nowa-aplikacja.sh" app > /dev/null && cd app
rails g model Kategoria nazwa:string:uniq > /dev/null && rails db:migrate > /dev/null
cp "$SKILL_DIR/scripts/kategoria_test.rb" test/models/kategoria_test.rb
rails test > t1.log 2>&1 || grep -m1 -o 'UNIQUE constraint failed: kategorie.nazwa' t1.log
printf 'kawa:\n  nazwa: Kawa ziarnista\nherbata:\n  nazwa: Herbata\n' > test/fixtures/kategorie.yml
rails test 2>&1 | grep -oE '[0-9]+ runs, [0-9]+ assertions, 0 failures, 0 errors'
# oczekiwane: UNIQUE constraint failed: kategorie.nazwa
# oczekiwane: 2 runs, 2 assertions, 0 failures, 0 errors
```

Tryb produkcyjny: brak ścieżki bazy, poprawka, serwer na 127.0.0.1, `/up` i HSTS:

```bash przepis
# limit: 300
export RUBYOPT=-W0
bash "$SKILL_DIR/scripts/nowa-aplikacja.sh" app > /dev/null && cd app
export RAILS_ENV=production SECRET_KEY_BASE=$(openssl rand -hex 64)
rails db:prepare > p1.log 2>&1 || grep -m1 -o 'No database file specified' p1.log
sed -i '/^production:/,$ s|^  <<: \*default$|  <<: *default\n  database: storage/production.sqlite3|' config/database.yml
rails db:prepare > /dev/null
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
rails server -b 127.0.0.1 -p "$P" -P tmp/pids/prod.pid > serwer.log 2>&1 &
trap 'kill $(cat tmp/pids/prod.pid)' EXIT; sleep 10
curl -s -D - -o /dev/null "http://127.0.0.1:$P/up" | grep -iE '^HTTP|strict-transport' | tr -d '\r'
# oczekiwane: No database file specified
# oczekiwane: HTTP/1.1 200 OK
# oczekiwane: strict-transport-security: max-age=63072000; includeSubDomains
```

## Polecenia na co dzień

| Polecenie | Działanie |
|---|---|
| `rails new app --minimal --skip-git` (`--api`, `--database=postgresql`) | nowa aplikacja |
| `rails g model\|controller\|scaffold …`, `rails destroy …` | generatory i ich cofnięcie |
| `rails db:migrate`, `db:rollback`, `db:migrate:status`, `db:prepare` | migracje |
| `rails test` | testy Minitest |
| `rails runner -` | kod Ruby w aplikacji ze standardowego wejścia |
| `rails routes`, `rails credentials:edit` | trasy, szyfrowane sekrety |
| `rails server -b 127.0.0.1 -p N -P plik.pid` | serwer Puma |

Wzorcowa aplikacja (migracje z ograniczeniami, modele, testy N+1 i `strict_loading`, kontroler
JSON, sekrety): `references/aplikacja-wzorcowa.md`.

## Weryfikacja wyniku

`rails test` bez błędów (także ścieżek błędów), `rails db:migrate:status` bez oczekujących migracji,
lista z relacjami bez N+1 (test z licznikiem zapytań), w produkcji `/up` 200 za Caddy, serwer
zatrzymany po próbie.

## Pliki paczki

- `scripts/nowa-aplikacja.sh <katalog> [opcje]` — minimalna aplikacja z polskim inflektorem; użyj
  zamiast gołego `rails new`, gdy nazwy modeli są po polsku.
- `scripts/kategoria_test.rb` — test modelu z unikalną nazwą, do sprawdzenia fixture'ów.
- `references/aplikacja-wzorcowa.md` — czytaj przy projektowaniu modeli, migracji, testów
  i kontrolerów aplikacji klienta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rails` · danaco-id-1101 · plik `SKILL.md`
