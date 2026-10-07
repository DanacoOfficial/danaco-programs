#!/bin/sh
# skill: find
# danaco-id: danaco-id-0269
# program: find
# plik: scripts/zbuduj-drzewo.sh
# Użycie: zbuduj-drzewo.sh
# Tworzy w bieżącym katalogu drzewo próbne "drzewo" do przepisów skilla find:
#   a/plik1.txt, a/stary.txt (10 dni temu), a/notatka.md,
#   b/duzy.txt (200 KB), b/pusty.txt (0 B), b/plik3.txt,
#   "nazwa ze spacja/plik ze spacja.txt",
#   .git/config.txt i node_modules/modul.txt (katalogi do pominięcia).
# Wszystkie pliki tekstowe mają rozszerzenie .txt małymi literami.
set -e
mkdir -p drzewo/a drzewo/b drzewo/.git drzewo/node_modules "drzewo/nazwa ze spacja"
printf 'x' > drzewo/a/plik1.txt
printf 'x' > drzewo/a/stary.txt
touch -d '10 days ago' drzewo/a/stary.txt
printf 'x' > drzewo/a/notatka.md
head -c 204800 /dev/zero > drzewo/b/duzy.txt
: > drzewo/b/pusty.txt
printf 'x' > drzewo/b/plik3.txt
printf 'x' > "drzewo/nazwa ze spacja/plik ze spacja.txt"
printf 'x' > drzewo/.git/config.txt
printf 'x' > drzewo/node_modules/modul.txt

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `find` · danaco-id-0269 · plik `scripts/zbuduj-drzewo.sh`
