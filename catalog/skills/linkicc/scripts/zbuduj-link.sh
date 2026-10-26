#!/bin/bash
# skill: linkicc · danaco-id: danaco-id-0579 · program: linkicc · plik: scripts/zbuduj-link.sh
# Buduje profil device link z łańcucha profili i sprawdza go na kolorach testowych względem bezpośredniej konwersji transicc; kod 0 tylko, gdy plik powstał i różnica jest mała.
# Użycie: zbuduj-link.sh LINK.icc PROFIL1 PROFIL2 [PROFIL3…]; zmienne: INTENCJA (domyślnie 1), LIMIT_TUSZU (np. 300), PRECYZJA (0, 1, 2).
set -uo pipefail
link=${1:?użycie: zbuduj-link.sh LINK.icc PROFIL1 PROFIL2 [PROFIL3…]}
shift
[ "$#" -ge 2 ] || { echo "BŁĄD: potrzeba co najmniej dwóch profili" >&2; exit 2; }
for p in "$@"; do [ -f "$p" ] || { echo "BŁĄD: brak profilu $p (linkicc kończy się kodem 0 mimo braku pliku)" >&2; exit 2; }; done
opcje=(-t"${INTENCJA:-1}" -b -c"${PRECYZJA:-1}")
[ -n "${LIMIT_TUSZU:-}" ] && opcje+=(-k"$LIMIT_TUSZU")
rm -f "$link"
linkicc "${opcje[@]}" -o"$link" "$@" > /dev/null 2>&1
[ -s "$link" ] || { echo "BŁĄD: linkicc nie zapisał $link (profile muszą tworzyć ciąg zgodnych przestrzeni)" >&2; exit 1; }
echo "OK $link ($(stat -c %s "$link") B)"
if [ "$#" -eq 2 ]; then
  najwieksza=0
  for kolor in "255 0 0" "0 128 255" "128 64 32" "30 200 90"; do
    przez_link=$(echo "$kolor" | transicc -n -l"$link" 2>/dev/null)
    [ -n "$przez_link" ] || { echo "BŁĄD: transicc nie przeliczył koloru przez link (wejście linku musi być RGB; kolejność profili: wejściowy, potem wyjściowy)" >&2; exit 1; }
    wprost=$(echo "$kolor" | transicc -n -i"$1" -o"$2" -t"${INTENCJA:-1}" -b 2>/dev/null)
    roznica=$(paste <(echo "$przez_link" | tr -s ' ' '\n') <(echo "$wprost" | tr -s ' ' '\n') | awk 'NF==2{d=$1-$2; if (d<0) d=-d; if (d>m) m=d} END{printf "%.3f", m}')
    echo "kolor $kolor: link=[$przez_link] wprost=[$wprost] największa różnica $roznica"
    najwieksza=$(awk -v a="$najwieksza" -v b="$roznica" 'BEGIN{print (b > a) ? b : a}')
  done
  awk -v m="$najwieksza" 'BEGIN{ if (m > 1.0) { print "BŁĄD: link odbiega od konwersji wprost o " m " punktu procentowego"; exit 1 } else print "link zgodny z konwersją wprost (do " m " pp)" }'
fi
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
