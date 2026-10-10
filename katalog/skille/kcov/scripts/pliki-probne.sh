#!/bin/sh
# skill: kcov
# danaco-id: danaco-id-1031
# program: kcov
# plik: scripts/pliki-probne.sh
# Zakłada w KATALOG pliki do prób kcov: skrypt.sh (tryby dodaj, odejmij, nieznany z kodem 2;
# funkcja suma z gałęzią dla liczby ujemnej, której żaden tryb nie wywołuje) i program.c
# (funkcja znak z trzema gałęziami) skompilowany z -g do KATALOG/program.
# Użycie: pliki-probne.sh KATALOG
set -eu
K="${1:?podaj katalog}"
mkdir -p "$K"
cat > "$K/skrypt.sh" <<'SH'
#!/bin/bash
suma() {
  local a=$1 b=$2
  if [ "$a" -lt 0 ]; then
    a=$((-a))
  fi
  echo $((a + b))
}
tryb=${1:-dodaj}
if [ "$tryb" = "dodaj" ]; then
  suma 2 3
elif [ "$tryb" = "odejmij" ]; then
  echo $(( $2 - $3 ))
else
  echo "nieznany tryb"
  exit 2
fi
SH
chmod +x "$K/skrypt.sh"
cat > "$K/program.c" <<'C'
#include <stdio.h>
int znak(int x) {
    if (x < 0) return -1;
    if (x == 0) return 0;
    return 1;
}
int main(int argc, char **argv) {
    (void)argv;
    printf("%d\n", znak(argc - 2));
    return 0;
}
C
gcc -g -O0 "$K/program.c" -o "$K/program"
echo "$K"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kcov` · danaco-id-1031 · plik `scripts/pliki-probne.sh`
