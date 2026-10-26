---
skill: rails
danaco-id: danaco-id-1101
program: rails
plik: references/aplikacja-wzorcowa.md
temat: "Migracje z ograniczeniami, modele z walidacją i relacjami, testy wykrywające N+1 i strict_loading, kontroler JSON, sekrety i produkcja"
---

# Wzorcowa aplikacja Rails

Kiedy czytać ten plik: przy projektowaniu modeli i migracji aplikacji klienta, przy pisaniu testów,
które mają łapać realne błędy, przy kontrolerach JSON i przed wdrożeniem produkcyjnym.

## Migracja z ograniczeniami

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

Na produkcji migracji, która już tam trafiła, nie edytuj — dopisz nową. Lokalnie przed poprawką:
`rails db:rollback`.

## Modele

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

`dependent: :restrict_with_error` zamiast kaskadowego kasowania danych biznesowych: kategorii
z produktami nie da się usunąć (`destroy` zwraca `false` z błędem w `errors`).

## Testy, które wykrywają realne błędy

```ruby
test "ograniczenie w bazie działa nawet z pominięciem walidacji" do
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

test "strict_loading wykrywa leniwe ładowanie" do
  assert_raises(ActiveRecord::StrictLoadingViolationError) { Produkt.strict_loading.first.kategoria }
end
```

Próba z 02.10.2026: ta sama pętla bez `includes` wykonała 21 zapytań (1 + 20 kategorii), z `includes`
— 2; pięć testów modelu w 1 s.

## Kontroler JSON

```ruby
class ProduktyController < ApplicationController
  def index
    render json: Produkt.aktywne.includes(:kategoria).map { |p|
      { nazwa: p.nazwa, cena: format("%.2f", p.cena), kategoria: p.kategoria.nazwa } }
  end
end
```

Pełne API bez widoków: `rails new api_app --api --minimal`.

## Sekrety i produkcja

- `rails credentials:edit` — szyfrowany `config/credentials.yml.enc`; klucz `config/master.key`
  nigdy w repozytorium; odczyt bez edytora: `EDITOR=cat rails credentials:show`.
- Baza produkcyjna z jawną ścieżką (`storage/production.sqlite3`) albo PostgreSQL
  (`rails new --database=postgresql`; testuj na tej samej bazie co produkcja).
- `rails assets:precompile` przed startem; serwer `-b 127.0.0.1`, przed nim Caddy z TLS
  (`reverse_proxy 127.0.0.1:PORT`).
- Domyślne nagłówki: `x-frame-options: SAMEORIGIN`, `x-content-type-options: nosniff`,
  `referrer-policy: strict-origin-when-cross-origin`, HSTS z `force_ssl`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Bundler::GemNotFound … rails-8.1.4` | `bin/rails` | `rails …` |
| `unknown type 'decimal10'` | nawiasy rozwinięte przez powłokę | `'cena:decimal{10,2}'` |
| tabela `kategoria` albo `klients` | inflektor angielski | `inflections.rb` przed generatorem |
| wszystkie testy: `RecordNotUnique` | fixture'y `MyString` × 2 | popraw albo usuń fixture'y |
| `No database file specified` | `--minimal` bez ścieżki bazy produkcyjnej | `database: storage/production.sqlite3` |
| setki zapytań w logu listy | N+1 | `includes`, test z licznikiem |
| dane łamią reguły mimo walidacji | brak ograniczeń w bazie | `null: false`, `check_constraint` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rails` · danaco-id-1101 · plik `references/aplikacja-wzorcowa.md`
