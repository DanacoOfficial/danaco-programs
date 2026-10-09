---
name: rails
description: "Ruby on Rails 8.1.4 (Ruby 3.4.11, 66 gemów lokalnie) — nowe aplikacje i praca w projektach Rails: generatory, migracje, modele, kontrolery, testy, `runner`, tryb produkcyjny. Uczy aplikacji, która trzyma dane w ryzach: walidacje w modelu i ograniczenia w bazie (`null: false`, `add_check_constraint`, unikalne indeksy), polskie nazwy tabel przez inflektor (`kategorie`, `produkty`), testy wykrywające N+1 (21 zapytań → 2) i `strict_loading`, pułapka fixture'ów z generatora przy unikalnym indeksie, produkcja (`SECRET_KEY_BASE`, baza SQLite w `storage/`, `assume_ssl`/`force_ssl`, HSTS 2 lata, `/up`). Najważniejsza pułapka serwera: wywołuj `rails …`, nie `bin/rails …`. Sięgaj po ten skill przy „aplikacja Rails”, „model/migracja/scaffold”, „ActiveRecord”, „wdrożenie Rails”. Ruby bez frameworka → `ruby`; Django → `python-web`; PHP → `symfony`/`frankenphp`."
license: Ruby on Rails — MIT.
---

# rails — Ruby on Rails 8 na serwerze

## 1. Do czego i kiedy

Rails to framework MVC z ORM (ActiveRecord), migracjami, generatorami, testami (Minitest) i
domyślnym zestawem produkcyjnym Rails 8 (Propshaft, Puma, Solid Queue/Cache/Cable w pełnej
instalacji). Dobre dla aplikacji CRUD z logiką biznesową, paneli i API. Gotowe narzędzie zamiast
własnej aplikacji: zadania → `vikunja`, projekty → OpenProject (`aplikacje-referencyjne`).

## 2. Uruchamianie na serwerze — pułapka `bin/rails`

| Element | Wartość (sprawdzone 02.10.2026) |
|---|---|
| `rails` | nakładka `/danaco-nexus/danaco-programs/bin/rails`: Ruby 3.4.11, gemy z `/danaco-nexus/danaco-programs/kod/rails/srodowisko` + `GEM_HOME` konta |
| `rails --version` | `Rails 8.1.4` |
| `rails new app --minimal --skip-git --quiet` | 3,2 s, bez sieci |

**Zawsze `rails …`, nigdy `bin/rails …`.** Binstub projektu nie zna ścieżek gemów serwera:
`bin/rails --version` → `Could not find rails-8.1.4, actioncable-8.1.4, … (Bundler::GemNotFound)`.
`bundle exec rails …` zadziałało na koncie `admin` (w `GEM_HOME` konta są już gemy z wcześniejszych
instalacji); na świeżym koncie może dać ten sam błąd — wtedy `rails`.

Szum przy każdym poleceniu: `warning: already initialized constant RDoc::…` (dwie wersje `rdoc`:
w środowisku Rails i w `GEM_HOME` konta) — nieszkodliwe; `export RUBYOPT=-W0` je wycisza.

## 3. Zasady dobrej aplikacji Rails

1. **Dane pilnuje baza, nie tylko model**: `null: false`, `default`, unikalne indeksy,
   `add_check_constraint`, klucze obce (`references … foreign_key: true`). Walidacje modelu dają
   czytelne komunikaty, ograniczenia bazy — gwarancję (także przy `save(validate: false)`,
   `update_column`, imporcie SQL).
2. **Nazwy po polsku poprawnie albo po angielsku konsekwentnie**: domyślny inflektor robi z
   `Kategoria` tabelę `kategoria`, z `Klient` — `klients`. Polskie nazwy → wyjątki w
   `config/initializers/inflections.rb` **przed** pierwszym generatorem.
3. **Żadnych N+1**: `includes`/`preload` przy listach z relacjami; test liczy zapytania;
   `strict_loading` w miejscach krytycznych.
4. **Usuwanie z historią**: `dependent: :restrict_with_error` zamiast kaskadowego kasowania danych
   biznesowych.
5. **Pieniądze** `decimal` z `precision`/`scale`, nie `float`.
6. **Testy uruchamiane po każdej zmianie** (`rails test`) — także ścieżek błędów.
7. **Produkcja**: sekrety z `credentials` albo środowiska, baza z jawną ścieżką, aplikacja tylko
   na 127.0.0.1 za Caddy, `/up` do monitoringu.

## 4. Przepis główny (sprawdzone 02.10.2026)

### 4.1 Polskie nazwy tabel

```ruby
# config/initializers/inflections.rb  — przed generatorami
ActiveSupport::Inflector.inflections(:en) do |inflect|
  inflect.irregular "kategoria", "kategorie"
  inflect.irregular "produkt", "produkty"
  inflect.irregular "zamowienie", "zamowienia"
end
```

```bash
echo 'puts "Kategoria".tableize, "Produkt".tableize, "kategorie".classify' | rails runner -   # kategorie, produkty, Kategoria
rails g model Kategoria nazwa:string:uniq
rails g model Produkt nazwa:string 'cena:decimal{10,2}' kategoria:references aktywny:boolean
# → db/migrate/…_create_kategorie.rb, …_create_produkty.rb; klucz obcy do tabeli kategorie
```

Bez inflektora ten sam generator utworzył `create_table :kategoria`. `'cena:decimal{10,2}'` musi
być w cudzysłowie — bez niego powłoka rozwija nawiasy i generator zgłasza `unknown type
'decimal10'`. Niechciany model cofasz `rails destroy model Nazwa`.

### 4.2 Migracja z ograniczeniami i model

```ruby
create_table :produkty do |t|
  t.string :nazwa, null: false
  t.decimal :cena, precision: 10, scale: 2, null: false
  t.references :kategoria, null: false, foreign_key: true
  t.boolean :aktywny, null: false, default: true
  t.timestamps
end
add_check_constraint :produkty, "cena >= 0", name: "cena_nieujemna"
add_index :produkty, :aktywny
```

```ruby
class Produkt < ApplicationRecord
  belongs_to :kategoria
  validates :nazwa, presence: true, length: { maximum: 200 }
  validates :cena, numericality: { greater_than_or_equal_to: 0 }
  scope :aktywne, -> { where(aktywny: true) }
end
class Kategoria < ApplicationRecord
  has_many :produkty, dependent: :restrict_with_error
  validates :nazwa, presence: true, uniqueness: true
end
```

### 4.3 Testy, które wykrywają realne błędy

```ruby
test "ograniczenie w bazie dziala nawet z pominieciem walidacji" do
  assert_raises(ActiveRecord::StatementInvalid) { Produkt.new(nazwa: "X", cena: -1, kategoria: @kawa).save!(validate: false) }
end
test "bez N+1: dwa zapytania zamiast 21" do
  zapytania = 0
  licznik = ->(*, p) { zapytania += 1 unless p[:name] == "SCHEMA" }
  ActiveSupport::Notifications.subscribed(licznik, "sql.active_record") do
    Produkt.aktywne.includes(:kategoria).each { |p| p.kategoria.nazwa }
  end
  assert_equal 2, zapytania
end
test "strict_loading wykrywa leniwe ladowanie" do
  assert_raises(ActiveRecord::StrictLoadingViolationError) { Produkt.strict_loading.first.kategoria }
end
test "kategorii z produktami nie da sie usunac" do
  assert_not @kawa.destroy
end
```

```bash
rails db:migrate && rails test        # 5 runs, 9 assertions, 0 failures (1 s)
```

Ta sama pętla bez `includes` wykonała **21 zapytań** (1 + 20 kategorii), z `includes` — 2.

**Pułapka sprawdzona:** generator modelu tworzy `test/fixtures/kategorie.yml` z dwoma rekordami
`nazwa: MyString` — przy unikalnym indeksie **każdy** test pada z `RecordNotUnique: UNIQUE
constraint failed: kategorie.nazwa` (fixture'y ładują się przed każdym testem). Popraw fixture'y
na sensowne dane albo usuń je, jeśli testy tworzą dane same.

### 4.4 Kontroler JSON

```ruby
class ProduktyController < ApplicationController
  def index
    render json: Produkt.aktywne.includes(:kategoria).map { |p|
      { nazwa: p.nazwa, cena: format("%.2f", p.cena), kategoria: p.kategoria.nazwa } }
  end
end
# config/routes.rb: root "produkty#index"
```

`BigDecimal#to_s` daje `"1299.0"` — kwoty formatuj jawnie. Pełne API bez widoków: `rails new
api_app --api --minimal` (scaffold zwraca JSON, brak `app/views`).

### 4.5 Produkcja

```bash
export RAILS_ENV=production SECRET_KEY_BASE=$(openssl rand -hex 64)
# config/database.yml, sekcja production:  database: storage/production.sqlite3
rails db:prepare
rails assets:precompile                  # 0,4 s, public/assets/application-<hash>.css
rails server -b 127.0.0.1 -p 18130 -P tmp/pids/prod.pid
```

Sprawdzone zachowanie szablonu `--minimal`:
- bez ścieżki bazy w `production` `db:prepare` kończy się `ArgumentError: No database file
  specified` — w `--minimal` linia `database:` jest zakomentowana;
- `config.assume_ssl = true` + `config.force_ssl = true`: aplikacja **zakłada**, że stoi za
  proxy z TLS — żądanie `http://` bez nagłówka dostało 200 (bez przekierowania), a odpowiedzi
  mają `Strict-Transport-Security: max-age=63072000; includeSubDomains` (2 lata, z subdomenami).
  Dlatego: nasłuch tylko 127.0.0.1, przed nią Caddy z TLS; HSTS z `includeSubDomains` uzgodnij
  z właścicielem domeny (subdomeny bez HTTPS przestaną działać w przeglądarkach);
- nagłówki domyślne: `x-frame-options: SAMEORIGIN`, `x-content-type-options: nosniff`,
  `referrer-policy: strict-origin-when-cross-origin`;
- `/up` → 200 (sprawdzenie dla monitoringu i Caddy).

Sekrety aplikacji: `rails credentials:edit` (szyfrowany `config/credentials.yml.enc`, klucz
`config/master.key` — nigdy w repozytorium); odczyt bez edytora: `EDITOR=cat rails credentials:show`.

## 5. Praca agenta z aplikacją

- `rails runner -` ze stdin (heredoc) zamiast interaktywnego `rails console`.
- `rails routes | grep produkty`, `rails db:migrate:status`, `rails db:rollback` przed poprawką
  migracji, która nie trafiła jeszcze na produkcję (na produkcji — nowa migracja, nie edycja starej).
- `rails test` po każdej zmianie; przy PostgreSQL w produkcji testuj na PostgreSQL
  (`rails new --database=postgresql`, klaster próbny jak w skillu `python-web`).

## 6. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Bundler::GemNotFound … rails-8.1.4` | `bin/rails` | `rails …` |
| `unknown type 'decimal10'` | nawiasy rozwinięte przez powłokę | `'cena:decimal{10,2}'` |
| tabela `kategoria`/`klients` | inflektor angielski | `inflections.rb` przed generatorem |
| wszystkie testy: `RecordNotUnique` | fixture'y `MyString` × 2 | popraw/usuń fixture'y |
| `No database file specified` (production) | `--minimal` bez ścieżki | `database: storage/production.sqlite3` |
| lista strony wolna, setki zapytań w logu | N+1 | `includes`, test z licznikiem |
| `StrictLoadingViolationError` | leniwe ładowanie w trybie strict | `includes` w zapytaniu |
| dane łamią reguły mimo walidacji | brak ograniczeń w bazie | `null: false`, `check_constraint` |
| `warning: already initialized constant RDoc` | dwie wersje rdoc | `RUBYOPT=-W0` |

## 7. Łączenie z innymi programami

| Program / skill | Rola |
|---|---|
| `ruby`, `bundle` | interpreter i zależności spoza Rails |
| `caddy` | TLS przed Pumą (`reverse_proxy 127.0.0.1:PORT`) |
| `playwright-mcp`, `vnu` | test interfejsu i poprawność HTML |
| PostgreSQL (`initdb`, `pg_ctl`) | baza produkcyjna i próbna |
| `vite`, `shadcn` | osobny frontend dla `rails new --api` |

## 8. Licencja

Ruby on Rails — MIT; gemy mają własne licencje (`bundle licenses` w projekcie).
