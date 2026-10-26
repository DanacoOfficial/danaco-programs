#!/bin/bash
# skill: evidence-nowy
# danaco-id: danaco-id-0131
# program: evidence-nowy
# plik: scripts/nowy-raport.sh
# Użycie: bash nowy-raport.sh KATALOG [DANE.csv]
# Zakłada projekt Evidence i nakłada wzorzec raportu z assets/wzorzec-raportu (wniosek, wskaźniki, wykres, filtr, tabela,
# paleta Okabe-Ito, jasny motyw bez przełącznika). Bez DANE.csv generuje dane przykładowe z paczki observable.
set -eu
katalog="${1:?podaj katalog docelowy (nie może istnieć)}"
dane="${2:-}"
paczka="$(cd "$(dirname "$0")/.." && pwd)"
evidence-nowy "$katalog"
cp "$paczka/assets/wzorzec-raportu/evidence.config.yaml" "$katalog/evidence.config.yaml"
# Klucz danaco-id w front matter z nagłówka paczki łamie budowę Evidence (myślnik w nazwie zmiennej), więc nagłówek jest usuwany.
sed '1,10{/^\(skill\|danaco-id\|program\|plik\|temat\):/d}' "$paczka/assets/wzorzec-raportu/pages/index.md" > "$katalog/pages/index.md"
rm -f "$katalog"/sources/faktury/*.csv
if [ -n "$dane" ]; then
  cp "$dane" "$katalog/sources/faktury/zamowienia.csv"
else
  python3 "$paczka/../observable/scripts/dane-przykladowe.py" > "$katalog/sources/faktury/zamowienia.csv"
fi
echo "projekt $katalog gotowy; dalej: bash $paczka/scripts/zbuduj-i-sprawdz.sh $katalog"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `evidence-nowy` · danaco-id-0131 · plik `scripts/nowy-raport.sh`
