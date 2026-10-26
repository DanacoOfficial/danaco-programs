# skill: rails · danaco-id: danaco-id-1101 · program: rails · plik: scripts/kategoria_test.rb
require "test_helper"

class KategoriaTest < ActiveSupport::TestCase
  test "nowa kategoria zapisuje sie" do
    assert Kategoria.create(nazwa: "Akcesoria").persisted?
  end

  test "nazwa jest unikalna w bazie" do
    assert_raises(ActiveRecord::RecordNotUnique) { Kategoria.create!(nazwa: kategorie(:kawa).nazwa) }
  end
end
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rails` · danaco-id-1101 · plik `scripts/kategoria_test.rb`
