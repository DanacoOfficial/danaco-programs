#!/bin/sh
# skill: qsv
# danaco-id: danaco-id-0204
# program: qsv
# plik: scripts/dane-probne.sh
#
# Tworzy w bieżącym katalogu pliki próbne używane w przepisach:
# dane.csv (id,klient,kwota,miasto; 5 wierszy, suma kwot 5350)
# oraz miasta.csv (słownik miasto,wojewodztwo).
set -eu

cat > dane.csv <<'EOF'
id,klient,kwota,miasto
1,Kowalski,1200,Gdansk
2,Nowak,1200,Gdansk
3,Kowalski,2500,Krakow
4,Nowak,200,Warszawa
5,Wisniewski,250,Warszawa
EOF

cat > miasta.csv <<'EOF'
miasto,wojewodztwo
Gdansk,pomorskie
Krakow,malopolskie
Warszawa,mazowieckie
EOF

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qsv` · danaco-id-0204 · plik `scripts/dane-probne.sh`
