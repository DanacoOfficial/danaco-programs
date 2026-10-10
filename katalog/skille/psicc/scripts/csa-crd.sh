#!/bin/bash
# skill: psicc · danaco-id: danaco-id-0595 · program: psicc · plik: scripts/csa-crd.sh
# Generuje zasoby PostScript z profili ICC i sprawdza je interpreterem: CSA z profilu wejściowego, CRD z profilu wyjściowego (drukarki), albo oba w jednym pliku.
# Użycie: csa-crd.sh WYJŚCIE.ps [-i PROFIL_WEJŚCIOWY] [-o PROFIL_WYJŚCIOWY] [intencja=1]; kod 0 tylko, gdy plik powstał i gs go wczytuje bez błędu.
set -uo pipefail
wy=${1:?użycie: csa-crd.sh WYJŚCIE.ps [-i PROFIL] [-o PROFIL] [intencja]}
shift
we=""
dr=""
while getopts "i:o:" opt; do
  case $opt in
    i) we=$OPTARG ;;
    o) dr=$OPTARG ;;
    *) exit 2 ;;
  esac
done
shift $((OPTIND - 1))
intencja=${1:-1}
[ -n "$we$dr" ] || { echo "BŁĄD: podaj -i (CSA), -o (CRD) albo oba" >&2; exit 2; }
opcje=(-t"$intencja")
[ -n "$we" ] && { [ -f "$we" ] || { echo "BŁĄD: brak profilu $we" >&2; exit 2; }; opcje+=(-i"$we"); }
[ -n "$dr" ] && { [ -f "$dr" ] || { echo "BŁĄD: brak profilu $dr" >&2; exit 2; }; opcje+=(-o"$dr" -b); }
rm -f "$wy"
psicc "${opcje[@]}" "$wy" > /dev/null 2>&1
[ -s "$wy" ] || { echo "BŁĄD: psicc nie zapisał $wy (kod wyjścia programu to zawsze 0)" >&2; exit 1; }
rodzaje=""
grep -q "CIEBased" "$wy" && rodzaje="CSA"
grep -q "ColorRenderingType" "$wy" && rodzaje="$rodzaje CRD"
echo "OK $wy ($(stat -c %s "$wy") B,$rodzaje)"
gs -q -dNODISPLAY -dBATCH -dNOPAUSE -dSAFER "$wy" 2>&1 | head -3
[ "${PIPESTATUS[0]}" -eq 0 ] || { echo "BŁĄD: gs nie wczytał $wy" >&2; exit 1; }
echo "gs wczytał plik bez błędu"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
