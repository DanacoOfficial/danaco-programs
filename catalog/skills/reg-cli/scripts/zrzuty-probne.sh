#!/usr/bin/env bash
# skill: reg-cli
# danaco-id: danaco-id-1052
# program: reg-cli
# plik: scripts/zrzuty-probne.sh
# Tworzy w bieżącym katalogu zestaw próbny: oczekiwane/ i aktualne/ z obrazami do porównania reg-cli.
# Zestaw: a.png (bez zmian), b.png (zmieniony kolor tła), s.png (mała zmiana: kwadrat 20x20 px),
# nowy.png (tylko w aktualne/), usuniety.png (tylko w oczekiwane/).
set -euo pipefail

mkdir -p oczekiwane aktualne
magick -size 320x200 xc:'#1a2b6d' -fill white -pointsize 28 -annotate +20+60 "Karta a" oczekiwane/a.png
cp oczekiwane/a.png aktualne/a.png
magick -size 320x200 xc:'#1a2b6d' -fill white -pointsize 28 -annotate +20+60 "Karta b" oczekiwane/b.png
magick -size 320x200 xc:'#2a2b6d' -fill white -pointsize 28 -annotate +20+60 "Karta b" aktualne/b.png
magick -size 200x100 xc:white oczekiwane/s.png
magick oczekiwane/s.png -fill black -draw "rectangle 10,10 29,29" aktualne/s.png
magick -size 100x50 xc:green aktualne/nowy.png
magick -size 100x50 xc:blue oczekiwane/usuniety.png
echo "zestaw próbny gotowy: oczekiwane/ aktualne/"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `reg-cli` · danaco-id-1052 · plik `scripts/zrzuty-probne.sh`
