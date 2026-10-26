#!/usr/bin/env bash
# skill: rails · danaco-id: danaco-id-1101 · program: rails · plik: scripts/nowa-aplikacja.sh
# Minimalna aplikacja Rails (SQLite, bez git) z polskimi liczbami mnogimi w inflektorze przed generatorami.
# Użycie: nowa-aplikacja.sh <katalog> [dodatkowe opcje rails new]
set -euo pipefail
KATALOG="${1:?użycie: nowa-aplikacja.sh <katalog> [opcje rails new]}"
shift
export RUBYOPT="${RUBYOPT:--W0}"
nice -n 10 rails new "$KATALOG" --minimal --skip-git --quiet "$@" > "$KATALOG.log" 2>&1
cat > "$KATALOG/config/initializers/inflections.rb" <<'RUBY'
ActiveSupport::Inflector.inflections(:en) do |inflect|
  inflect.irregular "kategoria", "kategorie"
  inflect.irregular "produkt", "produkty"
  inflect.irregular "zamowienie", "zamowienia"
  inflect.irregular "klient", "klienci"
end
RUBY
echo "aplikacja: $KATALOG"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rails` · danaco-id-1101 · plik `scripts/nowa-aplikacja.sh`
