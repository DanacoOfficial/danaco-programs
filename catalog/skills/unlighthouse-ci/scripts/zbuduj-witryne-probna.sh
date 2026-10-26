#!/bin/bash
# skill: unlighthouse-ci
# danaco-id: danaco-id-1058
# program: unlighthouse-ci
# plik: scripts/zbuduj-witryne-probna.sh
# Tworzy statyczną witrynę próbną: strona główna z linkami do N kart produktu, robots.txt blokujący p2.
# Użycie: zbuduj-witryne-probna.sh KATALOG [N=12]
set -euo pipefail
kat=${1:?katalog witryny}
n=${2:-12}
mkdir -p "$kat/sklep"
{
  echo '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Sklep</title></head><body><h1>Sklep</h1><ul>'
  for i in $(seq "$n"); do echo "<li><a href=\"/sklep/p$i.html\">Produkt $i</a></li>"; done
  echo '</ul></body></html>'
} >"$kat/index.html"
for i in $(seq "$n"); do
  printf '<!doctype html><html lang="pl"><head><meta charset="utf-8"><title>Produkt %s</title></head><body><h1>Produkt %s</h1><a href="/">Wróć do sklepu</a></body></html>\n' "$i" "$i" >"$kat/sklep/p$i.html"
done
printf 'User-agent: *\nDisallow: /sklep/p2.html\n' >"$kat/robots.txt"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `unlighthouse-ci` · danaco-id-1058 · plik `scripts/zbuduj-witryne-probna.sh`
