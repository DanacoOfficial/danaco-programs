#!/usr/bin/env bash
# skill: tr
# danaco-id: danaco-id-0226
# program: tr
# plik: scripts/sprawdz-tr.sh
# Pokazuje w jednym przebiegu, co tr robi poprawnie z ASCII i gdzie psuje polskie litery.
# Każdy wiersz wyniku ma postać "nazwa: wynik"; wynik dla polskich liter jest ilustracją pułapki.
echo "separator: $(echo 'a;b' | tr ';' ',')"
echo "wielkie ASCII: $(echo 'ala' | tr 'a-z' 'A-Z')"
echo "cyfry usunięte: $(echo 'a1b2c3' | tr -d '0-9')"
echo "spacje ściśnięte: $(printf 'a   b    c\n' | tr -s ' ')"
echo "nowe linie na przecinki: $(printf 'a\nb\nc\n' | tr '\n' ',')"
echo "CR usunięte (bajty): $(printf 'a\r\nb\r\n' | tr -d '\r' | wc -c)"
echo "polskie litery a-z: $(echo 'Zażółć' | tr 'a-z' 'A-Z')"
echo "polska litera w zbiorze: $(echo 'zażółć' | tr 'ż' 'z')"
echo "poprawna wielkość liter: $(echo 'Zażółć gęślą jaźń' | sed 's/.*/\U&/')"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tr` · danaco-id-0226 · plik `scripts/sprawdz-tr.sh`
