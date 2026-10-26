#!/bin/sh
# skill: danaco-assets
# danaco-id: danaco-id-0100
# program: danaco-assets
# plik: scripts/zasoby-szukaj.sh
#
# Obejście na wypadek awarii danaco-assets (np. nieaktualne ścieżki manifestów): jedno zapytanie
# po wszystkich manifestach zasobów bezpośrednio przez jq. Wynik: rodzaj, id, ścieżka (tabulatory).
# Użycie: zasoby-szukaj.sh FRAZA

FRAZA="$1"

for wpis in \
  "biblioteka:/danaco-nexus/danaco-programs/assets/web-biblioteki/manifest.json:.pozycje" \
  "kroj:/danaco-nexus/danaco-programs/assets/kroje/manifest.json:.pozycje" \
  "grafika:/danaco-nexus/danaco-programs/assets/grafika/manifest.json:.pozycje" \
  "3d:/danaco-nexus/danaco-programs/assets/3d/manifest.json:.pozycje" \
  "ruch:/danaco-nexus/danaco-programs/assets/motion/manifest.json:.pozycje" \
  "dzwiek:/danaco-nexus/danaco-programs/assets/media/manifest.json:.pozycje" \
  "ikony:/danaco-nexus/danaco-programs/assets/web/ikony/manifest.json:.pozycje" \
  "szablon:/danaco-nexus/danaco-programs/assets/web/kit/catalog/kolekcja.json:.templates" \
; do
  rodzaj="${wpis%%:*}"
  reszta="${wpis#*:}"
  plik="${reszta%%:*}"
  klucz="${reszta##*:}"
  jq -r --arg f "$FRAZA" --arg r "$rodzaj" \
    "$klucz[]? | select((.wycofany // false) | not) | select(((.nazwa // \"\")+\" \"+(.opis // \"\")+\" \"+(.id // \"\")) | test(\$f; \"i\")) | \$r + \"\t\" + (.id // .nazwa) + \"\t\" + (.sciezka // \"\")" \
    "$plik" 2>/dev/null
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-assets` · danaco-id-0100 · plik `scripts/zasoby-szukaj.sh`
