#!/usr/bin/env bash
# skill: bash
# danaco-id: danaco-id-0251
# program: bash
# plik: scripts/szkielet-skryptu.sh
# Szkielet skryptu operacyjnego: tryb ścisły, opcje, tryb na sucho, blokada przed równoległym uruchomieniem, dziennik i sprzątanie.
# Użycie: szkielet-skryptu.sh [-n] [-v] PLIK...   (-n tylko pokazuje polecenia, -v dopisuje szczegóły do dziennika)
set -euo pipefail

nazwa=$(basename "$0" .sh)
na_sucho=0
szczegoly=0

dziennik() {
    printf '%s %s: %s\n' "$(date +%H:%M:%S)" "$nazwa" "$*" >&2
}

wymagaj() {
    local polecenie
    for polecenie in "$@"; do
        command -v "$polecenie" >/dev/null 2>&1 || { dziennik "brak polecenia: $polecenie"; exit 127; }
    done
}

wykonaj() {
    if [ "$na_sucho" -eq 1 ]; then
        dziennik "na sucho: $*"
    else
        [ "$szczegoly" -eq 1 ] && dziennik "uruchamiam: $*"
        "$@"
    fi
}

while getopts ':nv' opcja; do
    case "$opcja" in
        n) na_sucho=1 ;;
        v) szczegoly=1 ;;
        *) dziennik "nieznana opcja: -$OPTARG"; exit 2 ;;
    esac
done
shift $((OPTIND - 1))
[ "$#" -ge 1 ] || { dziennik "podaj co najmniej jeden plik"; exit 2; }

wymagaj sha256sum flock
katalog_roboczy=$(mktemp -d "${TMPDIR:-/tmp}/${nazwa}.XXXXXX")
trap 'rm -rf -- "$katalog_roboczy"' EXIT

exec 9>"${TMPDIR:-/tmp}/${nazwa}.blokada"
flock -n 9 || { dziennik "inna kopia skryptu już działa"; exit 3; }

for plik in "$@"; do
    [ -f "$plik" ] || { dziennik "pomijam, brak pliku: $plik"; continue; }
    wykonaj sha256sum -- "$plik"
done
dziennik "gotowe"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bash` · danaco-id-0251 · plik `scripts/szkielet-skryptu.sh`
