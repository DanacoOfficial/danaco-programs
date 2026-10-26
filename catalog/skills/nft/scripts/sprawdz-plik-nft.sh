#!/usr/bin/env bash
# skill: nft
# danaco-id: danaco-id-1208
# program: nft
# plik: scripts/sprawdz-plik-nft.sh
# Sprawdza plik reguł nftables bez roota i bez dotykania zapory hosta: ładuje go w nowej przestrzeni
# nazw użytkownika i sieci (unshare -rn), która znika po zakończeniu skryptu.
# Użycie: sprawdz-plik-nft.sh PLIK.nft [--pokaz|--json]
set -euo pipefail

plik="${1:?podaj plik reguł .nft}"
tryb="${2:-}"
[ -r "$plik" ] || { echo "BŁĄD: nie można odczytać $plik" >&2; exit 2; }
if ! unshare -rn true 2> /dev/null; then
  echo "BŁĄD: przestrzenie nazw użytkownika są niedostępne (unshare -rn)" >&2
  exit 2
fi

sciezka="$(cd "$(dirname "$plik")" && pwd)/$(basename "$plik")"
if ! unshare -rn nft -c -f "$sciezka"; then
  echo "wynik: błąd składni w $plik" >&2
  exit 1
fi
echo "wynik: składnia poprawna ($plik)" >&2

case "$tryb" in
  --pokaz) unshare -rn sh -c 'nft -f "$1" && nft -a list ruleset' sh "$sciezka" ;;
  --json) unshare -rn sh -c 'nft -f "$1" && nft -j list ruleset' sh "$sciezka" ;;
  "") ;;
  *) echo "BŁĄD: nieznany tryb $tryb (dozwolone: --pokaz, --json)" >&2; exit 2 ;;
esac

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `nft` · danaco-id-1208 · plik `scripts/sprawdz-plik-nft.sh`
