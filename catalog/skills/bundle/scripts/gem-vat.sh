#!/bin/sh
# skill: bundle
# danaco-id: danaco-id-0647
# program: bundle
# plik: scripts/gem-vat.sh
# Źródła małego gemu „vat” 0.1.0 w katalogu ./vat: vat.gemspec (wymagany Ruby >= 3.2)
# i lib/vat.rb. Wystarczą do gem build i do Gemfile z path: bez sieci.
set -eu
mkdir -p vat/lib
cat > vat/vat.gemspec <<'RB'
Gem::Specification.new do |s|
  s.name = "vat"
  s.version = "0.1.0"
  s.summary = "Liczenie kwot brutto"
  s.authors = ["Danaco"]
  s.homepage = "https://example.invalid/vat"
  s.license = "MIT"
  s.files = ["lib/vat.rb"]
  s.required_ruby_version = ">= 3.2"
end
RB
cat > vat/lib/vat.rb <<'RB'
module Vat
  def self.brutto(netto, stawka = 23) = (netto * (100 + stawka) / 100.0).round(2)
end
RB
echo "utworzono vat/vat.gemspec i vat/lib/vat.rb"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bundle` · danaco-id-0647 · plik `scripts/gem-vat.sh`
