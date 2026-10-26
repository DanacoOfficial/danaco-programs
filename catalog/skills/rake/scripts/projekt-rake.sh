#!/bin/sh
# skill: rake
# danaco-id: danaco-id-0845
# program: rake
# plik: scripts/projekt-rake.sh
# Zakłada w bieżącym katalogu mały projekt Ruby z Rakefile: zadanie testów Minitest (Rake::TestTask),
# reguła .md -> out/*.txt z zależnością od pliku źródłowego, zadanie z argumentem, CLEAN i zadanie bez opisu.
set -eu
mkdir -p lib test src
cat > Rakefile <<'RB'
require "rake/testtask"
require "rake/clean"

Rake::TestTask.new(:test) do |t|
  t.libs << "lib"
  t.pattern = "test/test_*.rb"
end

CLEAN.include("out/*.txt")
directory "out"

rule ".txt" => ->(cel) { cel.sub("out/", "src/").sub(/\.txt\z/, ".md") } do |t|
  File.write(t.name, File.read(t.source).upcase)
  puts "zbudowano #{t.name}"
end

desc "Konwertuje src/*.md do out/*.txt"
task build: ["out"] + FileList["src/*.md"].pathmap("out/%n.txt")

desc "Pozdrowienie z argumentem"
task :pozdrow, [:imie] do |_, args|
  puts "Cześć, #{args.fetch(:imie, 'świecie')}"
end

task :pomocnicze do
  puts "zadanie bez opisu"
end

task default: :test
RB
cat > lib/vat.rb <<'RB'
module Vat
  def self.brutto(netto) = (netto * 1.23).round(2)
end
RB
cat > test/test_vat.rb <<'RB'
require "minitest/autorun"
require "vat"

class TestVat < Minitest::Test
  def test_brutto = assert_equal(123.0, Vat.brutto(100))
end
RB
printf '# żółw\n' > src/notatka.md
echo "utworzono Rakefile, lib/vat.rb, test/test_vat.rb, src/notatka.md"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rake` · danaco-id-0845 · plik `scripts/projekt-rake.sh`
