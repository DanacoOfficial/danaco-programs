#!/bin/bash
# skill: danaco-quality-check
# danaco-id: danaco-id-0643
# program: danaco-quality-check
# plik: scripts/presubmit.sh
# Kontrola końcowa przed ogłoszeniem gotowości: kontrola obejść, kontrola z pomiarem jakości, lista zadań,
# liczby do raportu i stan drzewa roboczego.
# Użycie: presubmit.sh [KATALOG] [--base REWIZJA]   (domyślnie zmiany względem początku gałęzi)
set -uo pipefail
katalog=.
od=""
while [ $# -gt 0 ]; do
  case "$1" in
    --base) od=${2:?brak rewizji}; shift 2 ;;
    *) katalog=$1; shift ;;
  esac
done
skrypty=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$katalog" || exit 2
if [ -n "$od" ]; then
  tryb=(--quality --base "$od")
else
  tryb=(--pre-merge)
  od=HEAD
fi

kod=0
echo "== kontrola obejść"
python3 -I "$skrypty/bypass-check.py" --base "$od" || kod=1
echo "== danaco-quality-check ${tryb[*]}"
wynik=$(mktemp)
trap 'rm -f -- "$wynik"' EXIT
danaco-quality-check "${tryb[@]}" --json > "$wynik" 2> /dev/null
kod_kontroli=$?
if [ ! -s "$wynik" ]; then
  echo "kontrola nie zwróciła wyniku (kod $kod_kontroli)"
  exit 2
fi
python3 -I "$skrypty/task-report.py" "$wynik" || kod=1
echo "== stan drzewa"
git status --porcelain --ignored | grep -E '__pycache__|\.hypothesis|\.pytest_cache|\.stryker-tmp|(^|/)reports/' || echo "bez artefaktów narzędzi"
exit "$kod"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `danaco-quality-check` · danaco-id-0643 · plik `scripts/presubmit.sh`
