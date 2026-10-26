#!/bin/sh
# skill: rsync
# danaco-id: danaco-id-0337
# program: rsync
# plik: scripts/wdrozenie-lokalne.sh
#
# Bezpieczne wdrożenie katalogu lokalnie: sprawdza, że źródło nie jest puste, zapisuje plan zmian (próba na
# sucho), wdraża cel jako lustro źródła z kopią nadpisanych i usuniętych plików, a na końcu sprawdza zgodność.
# Wypisuje wdrozenie-ok albo roznice-po-wdrozeniu. Kod wyjścia: 2 gdy źródło puste, 3 gdy są różnice.
# Użycie: wdrozenie-lokalne.sh ZRODLO CEL [WZORZEC_WYKLUCZENIA...]

if [ "$#" -lt 2 ]; then
  echo "Użycie: wdrozenie-lokalne.sh ZRODLO CEL [WZORZEC_WYKLUCZENIA...]" >&2
  exit 64
fi

zrodlo="${1%/}/"
cel="${2%/}/"
shift 2

for wzorzec in "$@"; do
  set -- "$@" "--exclude=$wzorzec"
  shift
done

if [ -z "$(ls -A "$zrodlo" 2>/dev/null)" ]; then
  echo "zrodlo-puste" >&2
  exit 2
fi

mkdir -p "$cel"
kopie="${TMPDIR:-.}/wdrozenie-kopia-$(date +%F-%H%M%S)"

rsync -a --delete "$@" --dry-run -i "$zrodlo" "$cel" > "$kopie.plan"
rsync -a --delete "$@" -b --backup-dir="$kopie" "$zrodlo" "$cel"

roznice=$(rsync -aic --delete "$@" --dry-run "$zrodlo" "$cel" | wc -l)
if [ "$roznice" -eq 0 ]; then
  echo "wdrozenie-ok"
else
  echo "roznice-po-wdrozeniu"
  exit 3
fi

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `rsync` · danaco-id-0337 · plik `scripts/wdrozenie-lokalne.sh`
