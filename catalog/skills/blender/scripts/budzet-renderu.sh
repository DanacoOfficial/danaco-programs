#!/usr/bin/env bash
# skill: blender
# danaco-id: danaco-id-0006
# program: blender
# plik: scripts/budzet-renderu.sh
#
# Szacunek czasu finału Cycles z dwóch małych renderów (zanim zajmiesz serwer na godzinę).
# Model: czas ≈ narzut (start, BVH, ładowanie tekstur) + k · piksele · próbki. Dwa pomiary w 1/4
# rozdzielczości z P i 2P próbkami rozdzielają narzut od kosztu próbkowania.
# Użycie: budzet-renderu.sh SKRYPT.py SZERxWYS PROBKI [KLATKI=1] -- argumenty skryptu (bez -o/--rozdzielczosc/--probki)
#   Skrypt musi przyjmować --rozdzielczosc, --probki, -o (np. studio-produkt.py).
set -uo pipefail
SK=${1:?skrypt}; ROZ=${2:?SZERxWYS}; PR=${3:?próbki}; KL=${4:-1}
if [ $# -ge 4 ]; then shift 4; else shift 3; fi; [ "${1:-}" = "--" ] && shift
TU=$(dirname "$(readlink -f "$0")"); T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/accounts/$USER/tmp}/budzet.XXXX")
W=${ROZ%x*}; H=${ROZ#*x}; w=$((W/4)); h=$((H/4)); p=$(( PR/4 > 4 ? PR/4 : 4 ))
pomiar() { local s; s=$(date +%s.%N); bash "$TU/b8.sh" -P "$SK" -- "$@" > "$T/log" 2>&1 || { echo "BŁĄD: $T/log"; exit 1; }; echo "$(date +%s.%N) - $s" | bc; }
t1=$(pomiar "$@" --rozdzielczosc "${w}x${h}" --probki "$p" -o "$T/a.png")
t2=$(pomiar "$@" --rozdzielczosc "${w}x${h}" --probki "$((2*p))" -o "$T/b.png")
LC_ALL=C awk -v t1="$t1" -v t2="$t2" -v p="$p" -v w="$w" -v h="$h" -v W="$W" -v H="$H" -v P="$PR" -v N="$KL" 'BEGIN{
  k=(t2-t1)/(p*w*h); if (k<0) k=0; n=t1-k*p*w*h; if (n<0) n=0;
  f=n + k*P*W*H; printf "pomiary (%dx%d): %d próbek %.1f s, %d próbek %.1f s → narzut %.1f s\n", w, h, p, t1, 2*p, t2, n;
  printf "szacunek %s, %d próbek: %.0f s na klatkę", W"x"H, P, f;
  if (N>1) printf ", %d klatek: %.1f min (narzut sceny liczony raz: ~%.1f min)", N, f*N/60, (n + k*P*W*H*N)/60;
  printf "\nz zapasem +25%%: %.0f s na klatkę (odszumianie i pamięć rosną z pikselami szybciej niż w małym teście;\n sprawdzone: szacunek 79 s, rzeczywisty finał 95 s)\n", f*1.25}'
rm -r "$T" >/dev/null 2>&1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `blender` · danaco-id-0006 · plik `scripts/budzet-renderu.sh`
