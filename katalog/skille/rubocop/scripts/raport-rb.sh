#!/bin/sh
# skill: rubocop
# danaco-id: danaco-id-0853
# program: rubocop
# plik: scripts/raport-rb.sh
# Zakłada w bieżącym katalogu raport.rb z naruszeniami stylu (podwójne cudzysłowy, wynik = wynik + x)
# i doklejaniem do literału (s << tytul), na którym poprawka niebezpieczna psuje działanie programu,
# oraz .rubocop.yml włączający nowe reguły, żeby RuboCop nie wypisywał listy nieskonfigurowanych reguł.
set -eu
cat > raport.rb <<'RB'
def raport(tytul, liczby)
  s = "Raport: "
  s << tytul
  wynik = 0
  liczby.each { |x| wynik = wynik + x }
  puts s
  puts wynik
end
raport("maj", [1, 2, 3])
RB
printf 'AllCops:\n  NewCops: enable\n  TargetRubyVersion: 3.4\n' > .rubocop.yml
echo "utworzono raport.rb i .rubocop.yml"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rubocop` · danaco-id-0853 · plik `scripts/raport-rb.sh`
