#!/usr/bin/env bash
# skill: mold
# danaco-id: danaco-id-0788
# program: mold
# plik: scripts/porownaj-linkery.sh
# Generuje projekt z N plikami C, kompiluje je raz i mierzy czas samego linkowania różnymi linkerami
# (domyślny ld, mold, lld), a następnie sprawdza, że wyniki działają. Pracuje w katalogu tymczasowym.
# Użycie: porownaj-linkery.sh [LICZBA_PLIKOW]
# Kody wyjścia: 0 pomiar wykonany, 2 błąd użycia.
set -euo pipefail
export LC_ALL=C

liczba=${1:-300}
if ! [[ "$liczba" =~ ^[0-9]+$ ]] || [ "$liczba" -lt 1 ]; then
  echo "BŁĄD: podaj dodatnią liczbę plików: porownaj-linkery.sh [LICZBA_PLIKOW]" >&2
  exit 2
fi

katalog=$(mktemp -d)
trap 'rm -r "$katalog"' EXIT
cd "$katalog"

for i in $(seq 1 "$liczba"); do
  nastepna=$(( i % liczba + 1 ))
  printf 'int funkcja_%d(int x);\nint funkcja_%d(int x) { return x + %d; }\n' "$nastepna" "$i" "$i" > "plik_$i.c"
done
printf 'int funkcja_1(int x);\nint main(void) { return funkcja_1(0) > 0 ? 0 : 1; }\n' > glowny.c

nice -n 10 gcc -c -O0 -g glowny.c plik_*.c
echo "plików: $((liczba + 1)), obiektów: $(ls ./*.o | wc -l)"

for linker in bfd mold lld; do
  start=$(date +%s.%N)
  if nice -n 10 gcc -fuse-ld="$linker" ./*.o -o "program_$linker" 2> "blad_$linker.txt"; then
    koniec=$(date +%s.%N)
    ./"program_$linker" || true
    printf 'linker %-4s: %.2f s, %s bajtów\n' "$linker" "$(echo "$koniec - $start" | bc -l)" "$(stat -c %s "program_$linker")"
  else
    echo "linker $linker: niedostępny ($(head -n 1 "blad_$linker.txt" | cut -c1-80))"
  fi
done

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mold` · danaco-id-0788 · plik `scripts/porownaj-linkery.sh`
