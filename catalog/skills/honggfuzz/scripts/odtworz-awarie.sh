#!/usr/bin/env bash
# skill: honggfuzz
# danaco-id: danaco-id-1022
# program: honggfuzz
# plik: scripts/odtworz-awarie.sh
# Odtwarza zapisane awarie honggfuzz poza fuzzerem z pełnym raportem AddressSanitizer (z numerami linii).
# Użycie: odtworz-awarie.sh CEL KATALOG_AWARII
# Cel musi być zbudowany z -fsanitize=address i -g, tą samą nakładką co przy fuzzingu. Kod wyjścia: liczba odtworzonych awarii.
set -uo pipefail

if [ "$#" -ne 2 ]; then
  echo "użycie: $0 CEL KATALOG_AWARII" >&2
  exit 64
fi
cel=$1; kat=$2
symbolizator=$(command -v llvm-symbolizer || true)
odtworzone=0
for plik in "$kat"/*.fuzz; do
  [ -e "$plik" ] || { echo "brak plików awarii w $kat"; exit 0; }
  echo "== $(basename "$plik" | cut -c1-60)"
  ASAN_SYMBOLIZER_PATH="$symbolizator" ASAN_OPTIONS="symbolize=1:detect_leaks=0" \
    timeout 30 "$cel" "$plik" 2>&1 | grep -E "ERROR: AddressSanitizer|^\s+#[0-9]+ " | head -6
  if [ "${PIPESTATUS[0]}" -ne 0 ]; then
    odtworzone=$((odtworzone + 1))
  fi
done
echo "odtworzono awarii: $odtworzone"
exit "$odtworzone"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `honggfuzz` · danaco-id-1022 · plik `scripts/odtworz-awarie.sh`
