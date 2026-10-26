#!/bin/bash
# skill: butteraugli
# danaco-id: danaco-id-0949
# program: butteraugli
# plik: scripts/porownaj.sh
# Tabela jakości wariantów względem wzorca: rozmiar, ssimulacra2, butteraugli (maksimum) i 3-norma.
# Użycie: porownaj.sh WZORZEC WARIANT [WARIANT ...]   (wszystkie obrazy w tych samych wymiarach)
# Wariant w innych wymiarach albo nieczytelny dostaje wiersz z opisem błędu, reszta liczy się dalej.
set -uo pipefail
export LC_ALL=C
wzorzec=$1; shift
printf '%-28s %10s %12s %12s %8s\n' plik bajty ssimulacra2 butteraugli 3-norma
for f in "$@"; do
  if ! s=$(ssimulacra2 "$wzorzec" "$f" 2>&1); then
    printf '%-28s blad: %s\n' "$f" "$(echo "$s" | head -1)"
    continue
  fi
  b=$(butteraugli "$wzorzec" "$f" 2>&1)
  max=$(echo "$b" | sed -n 1p)
  n3=$(echo "$b" | sed -n 's/^3-norm: //p')
  printf '%-28s %10s %12.2f %12.3f %8.3f\n' "$f" "$(stat -c%s "$f")" "$s" "$max" "$n3"
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `butteraugli` · danaco-id-0949 · plik `scripts/porownaj.sh`
