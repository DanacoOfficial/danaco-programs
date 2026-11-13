#!/bin/bash
# skill: pdfimpose
# danaco-id: danaco-id-0430
# program: pdfimpose
# plik: scripts/makieta.sh
#
# Makieta impozycji: PDF z N ponumerowanymi stronami w formacie FORMAT, impozycja z podanymi opcjami
# pdfimpose i wypis, które strony leżą na każdej stronie arkusza (lewa -> prawa).
# Użycie: makieta.sh N FORMAT SCHEMAT [opcje pdfimpose...]
#   np.   makieta.sh 10 A5 saddle --signature 2x1 --last 1
# Wynik: lista "arkusz 1 przod: S10 S01" itd. oraz plik makieta-impose.pdf w bieżącym katalogu.
set -euo pipefail
n=$1; fmt=$2; schemat=$3; shift 3
tmp=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/makieta.XXXXXX")
trap 'rm -r "$tmp" >/dev/null 2>&1 || true' EXIT
{
  echo "<html><head><style>@page{size:$fmt;margin:0} div{height:100vh;display:flex;align-items:center;justify-content:center;font:bold 72pt sans-serif;border:2pt dashed #999;box-sizing:border-box;page-break-after:always}</style></head><body>"
  for i in $(seq 1 "$n"); do printf '<div>S%02d</div>\n' "$i"; done
  echo "</body></html>"
} > "$tmp/m.html"
weasyprint "$tmp/m.html" "$tmp/makieta.pdf" 2>/dev/null
pdfimpose "$schemat" "$@" -o makieta-impose.pdf "$tmp/makieta.pdf" 2>/dev/null
strony=$(pdfinfo makieta-impose.pdf | awk '/^Pages:/{print $2}')
echo "zrodlo: $n stron $fmt; wynik: $strony stron, $(pdfinfo makieta-impose.pdf | awk -F': *' '/^Page size/{print $2}')"
for p in $(seq 1 "$strony"); do
  strona=$(( (p + 1) / 2 )); bok=$([ $((p % 2)) -eq 1 ] && echo "przod" || echo "tyl  ")
  echo "arkusz $strona $bok: $(pdftotext -f "$p" -l "$p" -layout makieta-impose.pdf - | tr -s ' \n' ' ' | sed 's/^ //')"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pdfimpose` · danaco-id-0430 · plik `scripts/makieta.sh`
