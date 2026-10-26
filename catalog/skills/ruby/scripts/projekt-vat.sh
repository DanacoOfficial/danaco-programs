#!/bin/sh
# skill: ruby
# danaco-id: danaco-id-0854
# program: ruby
# plik: scripts/projekt-vat.sh
# Mały projekt Ruby w bieżącym katalogu: lib/vat.rb (stawki VAT z kontrolą argumentu)
# i test/test_vat.rb (Minitest: wynik poprawny i wyjątek przy nieznanej stawce).
set -eu
mkdir -p lib test
cat > lib/vat.rb <<'RB'
module Vat
  STAWKI = [0, 5, 8, 23].freeze

  def self.brutto(netto, stawka = 23)
    raise ArgumentError, "nieznana stawka #{stawka}" unless STAWKI.include?(stawka)

    (netto * (100 + stawka) / 100.0).round(2)
  end
end
RB
cat > test/test_vat.rb <<'RB'
require "minitest/autorun"
require "vat"

class TestVat < Minitest::Test
  def test_podstawowa = assert_equal(123.0, Vat.brutto(100))
  def test_zla_stawka = assert_raises(ArgumentError) { Vat.brutto(100, 7) }
end
RB
echo "utworzono lib/vat.rb i test/test_vat.rb"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ruby` · danaco-id-0854 · plik `scripts/projekt-vat.sh`
