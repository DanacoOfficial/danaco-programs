#!/bin/bash
# skill: fontra-workflow · danaco-id: danaco-id-0560 · program: fontra-workflow · plik: scripts/podzbior-kroju.sh
# Podzbiór glifów kroju (OTF, TTF, UFO, designspace, .fontra) do formatu źródłowego .fontra, .ufo albo .designspace przez fontra-workflow z kontrolą wyniku.
# Użycie: podzbior-kroju.sh ZRÓDŁO CEL GLIFY_PO_PRZECINKU [KATALOG_WYJŚCIOWY=.]; GLIFY to nazwy glifów, np. A,B,space,Aogonek. Zamiany złożone (np. Ą) ciągną glify składowe.
set -uo pipefail
zrodlo=${1:?użycie: podzbior-kroju.sh ZRÓDŁO CEL GLIFY [KATALOG]}
cel=${2:?brak nazwy wyniku (.fontra, .ufo albo .designspace)}
glify=${3:?brak listy glifów}
wyj=${4:-.}
case $cel in *.fontra|*.ufo|*.designspace) ;; *) echo "BŁĄD: zapis tylko do .fontra, .ufo albo .designspace (binarny krój zbuduj potem fontc)" >&2; exit 2 ;; esac
[ -e "$zrodlo" ] || { echo "BŁĄD: brak źródła $zrodlo" >&2; exit 2; }
mkdir -p "$wyj"
szablon=$(dirname "$(readlink -f "$0")")/../assets/podzbior.yaml
lista="[$glify]"
nice -n 10 fontra-workflow "$szablon" --output-dir "$wyj" --substitute "ZRODLO:$(readlink -f "$zrodlo")" --substitute "GLIFY:$lista" --substitute "CEL:$cel" > "$wyj/.log-fontra" 2>&1
kod=$?
if [ $kod -ne 0 ] || [ ! -e "$wyj/$cel" ]; then
  echo "BŁĄD: fontra-workflow zakończył się kodem $kod" >&2
  tail -3 "$wyj/.log-fontra" >&2
  rm -f "$wyj/.log-fontra"
  exit 1
fi
rm -f "$wyj/.log-fontra"
if [ -d "$wyj/$cel/glyphs" ]; then
  echo "OK $wyj/$cel ($(ls "$wyj/$cel/glyphs" | wc -l) glifów)"
else
  echo "OK $wyj/$cel"
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
