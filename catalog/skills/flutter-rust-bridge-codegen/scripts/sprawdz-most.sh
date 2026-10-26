#!/usr/bin/env bash
# skill: flutter-rust-bridge-codegen
# danaco-id: danaco-id-0941
# program: flutter_rust_bridge_codegen
# plik: scripts/sprawdz-most.sh
# Sprawdza, czy każda funkcja pub fn z modułu api występuje w wygenerowanym frb_generated.rs.
# Użycie: sprawdz-most.sh KATALOG_CRATE [ŚCIEŻKA_API]   (domyślnie src/api.rs albo src/api/)
# Kod wyjścia: 0 wszystkie funkcje w moście, 1 brakujące funkcje lub pusty most, 2 błąd użycia.
set -euo pipefail

if [ "$#" -lt 1 ] || [ ! -d "$1" ]; then
  echo "BŁĄD: podaj katalog crate" >&2
  exit 2
fi

crate=$1
api=${2:-}
if [ -z "$api" ]; then
  if [ -f "$crate/src/api.rs" ]; then
    api="$crate/src/api.rs"
  elif [ -d "$crate/src/api" ]; then
    api="$crate/src/api"
  else
    echo "BŁĄD: brak src/api.rs ani src/api/ w $crate" >&2
    exit 2
  fi
fi

wygenerowany="$crate/src/frb_generated.rs"
if [ ! -f "$wygenerowany" ]; then
  echo "BŁĄD: brak $wygenerowany; uruchom generate" >&2
  exit 1
fi

funkcje=$(grep -rhoE 'pub fn [a-z_0-9]+' "$api" | awk '{ print $3 }' | sort -u)
if [ -z "$funkcje" ]; then
  echo "BŁĄD: w $api nie ma funkcji pub fn" >&2
  exit 1
fi

razem=0
brakujace=0
for funkcja in $funkcje; do
  razem=$((razem + 1))
  if ! grep -q "$funkcja" "$wygenerowany"; then
    echo "brak w moście: $funkcja" >&2
    brakujace=$((brakujace + 1))
  fi
done

echo "$(basename "$crate"): $((razem - brakujace)) z $razem funkcji jest w moście"
[ "$brakujace" -eq 0 ]

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `flutter-rust-bridge-codegen` · danaco-id-0941 · plik `scripts/sprawdz-most.sh`
