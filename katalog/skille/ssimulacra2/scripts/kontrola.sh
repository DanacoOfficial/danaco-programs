#!/bin/bash
# skill: ssimulacra2
# danaco-id: danaco-id-0994
# program: ssimulacra2
# plik: scripts/kontrola.sh
# Kontrola jakości: każdy wariant musi mieć ssimulacra2 >= PROG względem wzorca.
# Użycie: kontrola.sh PROG WZORZEC WARIANT [WARIANT ...]
# Wypisuje "OK"/"ODRZUCONE" dla każdego pliku; kod 0 — wszystkie przeszły, 1 — co najmniej jeden
# odrzucony, 2 — błąd pomiaru (np. inne wymiary).
set -uo pipefail
prog=$1 wzorzec=$2; shift 2
kod=0
for f in "$@"; do
  if ! s=$(ssimulacra2 "$wzorzec" "$f" 2>&1); then
    echo "BLAD $f: $(echo "$s" | head -1)"; kod=2; continue
  fi
  if awk -v s="$s" -v p="$prog" 'BEGIN{exit !(s+0 >= p+0)}'; then
    echo "OK $f $s"
  else
    echo "ODRZUCONE $f $s < $prog"; [ "$kod" -eq 0 ] && kod=1
  fi
done
exit "$kod"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ssimulacra2` · danaco-id-0994 · plik `scripts/kontrola.sh`
