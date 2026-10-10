#!/bin/bash
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/konwertuj.sh
#
# Bezpieczna konwersja LibreOffice bez okna: własny profil, limit czasu z SIGKILL, sprzątanie
# plików lu*.tmp po zawieszeniu i kontrola, czy każdy plik wynikowy powstał.
# Użycie: konwertuj.sh FORMAT KATALOG_WYNIKOW PLIK… (np. konwertuj.sh pdf pdf/ *.docx)
#   LO_LIMIT=120 (sekundy, domyślnie 120), LO_INFILTER="CSV:59,34,76,1,,1045" (filtr importu)
# Kod 0: wszystkie wyniki są; 1: brak któregoś wyniku; 124 lub 137: przekroczony limit czasu.
set -uo pipefail
[ $# -ge 3 ] || { sed -n '9,12p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }
format=$1; wyniki=$2; shift 2
mkdir -p "$wyniki"
profil=$(mktemp -d "${TMPDIR:-/tmp}/lo-profil.XXXXXX")
trap 'rm -r "$profil" >/dev/null 2>&1 || true' EXIT
filtr=(); [ -n "${LO_INFILTER:-}" ] && filtr=("--infilter=$LO_INFILTER")
timeout -k 3 "${LO_LIMIT:-120}" libreoffice --headless --norestore "-env:UserInstallation=file://$profil" \
  "${filtr[@]}" --convert-to "$format" --outdir "$wyniki" "$@" >/dev/null 2>&1
kod=$?
find "$wyniki" -maxdepth 1 \( -name 'lu*.tmp' -o -name '.~lock.*' \) -delete
[ $kod -eq 124 ] || [ $kod -eq 137 ] && { echo "przekroczony limit czasu (kod $kod)" >&2; exit $kod; }
rozszerzenie=${format%%:*}
brak=0
for plik in "$@"; do
  nazwa=$(basename "${plik%.*}").$rozszerzenie
  if [ -s "$wyniki/$nazwa" ]; then echo "ok: $wyniki/$nazwa"; else echo "brak wyniku: $nazwa" >&2; brak=1; fi
done
exit $brak

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/konwertuj.sh`
