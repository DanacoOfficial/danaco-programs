#!/bin/sh
# skill: zbarimg
# danaco-id: danaco-id-0474
# program: zbarimg
# plik: scripts/odczytaj-kody.sh
#
# Odczytuje kody z podanych obrazów i wypisuje wiersz "plik: treść" dla każdego kodu. Obraz bez kodu
# daje wiersz "plik: brak" i kod wyjścia 1 na końcu. Użycie: odczytaj-kody.sh OBRAZ [OBRAZ...]

if [ "$#" -lt 1 ]; then
  echo "Użycie: odczytaj-kody.sh OBRAZ [OBRAZ...]" >&2
  exit 64
fi

brak=0
for obraz in "$@"; do
  if [ ! -f "$obraz" ]; then
    echo "$obraz: nie istnieje" >&2
    brak=$((brak + 1))
    continue
  fi
  wynik=$(zbarimg --raw -q "$obraz" 2>/dev/null)
  if [ -z "$wynik" ]; then
    echo "$obraz: brak"
    brak=$((brak + 1))
    continue
  fi
  printf '%s\n' "$wynik" | while IFS= read -r wiersz; do
    echo "$obraz: $wiersz"
  done
done

[ "$brak" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `zbarimg` · danaco-id-0474 · plik `scripts/odczytaj-kody.sh`
